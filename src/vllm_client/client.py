import time
import json
import hashlib
from typing import Optional, List, Dict, Any
from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from src.config_loader import get_settings
from src.data.models import UserProfile, Product, InterventionContext, InterventionResult, RankedProduct


settings = get_settings()

_metrics_registry = {}


def _record_metric(name: str, value: float, labels: Optional[Dict[str, str]] = None):
    try:
        from prometheus_client import Histogram, Counter, Gauge
        label_keys = tuple(labels.keys()) if labels else ()
        label_vals = tuple(labels.values()) if labels else ()
        key = (name, label_keys)
        if key not in _metrics_registry:
            if "latency" in name or "duration" in name:
                _metrics_registry[key] = Histogram(name, name, label_keys)
            elif "total" in name or "count" in name:
                _metrics_registry[key] = Counter(name, name, label_keys)
            else:
                _metrics_registry[key] = Gauge(name, name, label_keys)
        metric = _metrics_registry[key]
        if hasattr(metric, "observe"):
            metric.observe(value)
        elif hasattr(metric, "inc"):
            metric.inc(value)
        else:
            metric.set(value)
    except Exception:
        pass


class VLLMClient:
    def __init__(self):
        self.client = AsyncOpenAI(
            base_url=settings.vllm_base_url,
            api_key="not-needed",
            timeout=settings.vllm_timeout,
        )
        self.model = settings.vllm_model
        self._cache: Dict[str, InterventionResult] = {}

    async def health_check(self) -> bool:
        try:
            models = await self.client.models.list()
            return any(m.id == self.model for m in models.data)
        except Exception:
            return False

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((TimeoutError, ConnectionError)),
    )
    async def rank_and_explain(
        self,
        user_profile: UserProfile,
        candidates: List[Product],
        context: InterventionContext,
    ) -> InterventionResult:
        start = time.monotonic()
        cache_key = self._build_cache_key(user_profile, context)

        if cache_key in self._cache:
            _record_metric("vllm_cache_hit_total", 1)
            return self._cache[cache_key]

        prompt = self._build_prompt(user_profile, candidates, context)

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self._load_system_prompt()},
                {"role": "user", "content": prompt},
            ],
            temperature=settings.vllm_temperature,
            max_tokens=settings.vllm_max_tokens,
            response_format={"type": "json_object"},
        )

        latency = time.monotonic() - start
        content = response.choices[0].message.content
        usage = response.usage

        _record_metric("vllm_request_duration_seconds", latency, {"model": self.model})
        if usage:
            _record_metric("vllm_tokens_total", usage.total_tokens)
            _record_metric("vllm_prompt_tokens_total", usage.prompt_tokens)
            _record_metric("vllm_completion_tokens_total", usage.completion_tokens)

        result = self._parse_response(content, candidates)

        self._cache[cache_key] = result
        return result

    def _build_cache_key(self, user_profile: UserProfile, context: InterventionContext) -> str:
        raw = f"{user_profile.user_id}:{context.flow_type}:{context.current_category}"
        return hashlib.md5(raw.encode()).hexdigest()

    def _load_system_prompt(self) -> str:
        try:
            with open("config/prompts.yaml") as f:
                import yaml
                prompts = yaml.safe_load(f)
                return prompts.get("system_prompt", "")
        except Exception:
            return "You are a personalization engine for an e-commerce platform."

    def _build_prompt(
        self, user_profile: UserProfile, candidates: List[Product], context: InterventionContext
    ) -> str:
        viewed = [c.name for c in candidates[:5]]
        candidates_json = json.dumps(
            [{"product_id": p.product_id, "name": p.name, "category": p.category, "price": p.price}
             for p in candidates[:20]],
            indent=2,
        )

        return (
            f"USER PROFILE:\n"
            f"- Segment: {user_profile.segment}\n"
            f"- Preferred Categories: {', '.join(user_profile.preferred_categories)}\n"
            f"- Price Sensitivity: {user_profile.price_sensitivity:.1f}/1.0\n"
            f"- Brand Affinity: {user_profile.brand_affinity}\n"
            f"- Avg Order Value: ${user_profile.avg_order_value:.2f}\n"
            f"- Days Since Last Purchase: {user_profile.days_since_last_purchase}\n\n"
            f"CURRENT BEHAVIOR ({context.flow_type}):\n"
            f"- Current Category: {context.current_category}\n"
            f"- Dwell Time: {context.dwell_time_ms}ms\n"
            f"- Products Viewed: {viewed}\n"
            f"- Cart Contents: {context.cart_contents}\n"
            f"- Search Queries: {', '.join(context.search_queries)}\n\n"
            f"CANDIDATE PRODUCTS ({len(candidates)} items):\n"
            f"{candidates_json}\n\n"
            f"TASK: Select the best intervention type, rank top 3 products,\n"
            f"generate personalized explanation and promotional copy.\n"
            f"Match the tone to the {user_profile.segment} segment."
        )

    def _parse_response(self, content: str, candidates: List[Product]) -> InterventionResult:
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            data = self._fallback_parse(content)

        candidate_map = {p.product_id: p for p in candidates}
        selected = []
        for i, sp in enumerate(data.get("selected_products", [])):
            pid = sp.get("product_id", "")
            rank = sp.get("rank", i + 1)
            score = sp.get("score", 0.5)
            product = candidate_map.get(pid)
            selected.append(RankedProduct(
                product_id=pid,
                rank=rank,
                score=score,
                name=product.name if product else sp.get("name", ""),
                price=product.price if product else sp.get("price", 0.0),
            ))

        return InterventionResult(
            intervention_type=data.get("intervention_type", "product_recommendation"),
            selected_products=selected,
            explanation=data.get("explanation", "Recommended just for you"),
            promo_headline=data.get("promo_headline", "Special offer for you"),
            promo_body=data.get("promo_body", "Check out these personalized recommendations"),
            urgency=data.get("urgency", "medium"),
            channel=data.get("channel", "in_session_popup"),
        )

    def _fallback_parse(self, content: str) -> dict:
        import re
        data = {}
        pairs = re.findall(r'"(\w+)":\s*"([^"]*)"', content)
        for k, v in pairs:
            data[k] = v
        data["intervention_type"] = data.get("intervention_type", "product_recommendation")
        data["selected_products"] = []
        return data

    def clear_cache(self):
        self._cache.clear()
