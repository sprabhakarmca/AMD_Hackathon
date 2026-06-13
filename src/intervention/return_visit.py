import uuid
from datetime import datetime, timedelta
from typing import Optional, List
from src.intervention.base import BaseIntervention
from src.data.models import UserEvent, SessionState, Intervention, InterventionContext, Product
from src.vllm_client.client import VLLMClient
from src.vllm_client.fallback import PopularityFallback
from src.config_loader import get_settings


settings = get_settings()


class ReturnVisitIntervention(BaseIntervention):
    def __init__(self, vllm_client: VLLMClient, catalog: List[Product]):
        self.vllm = vllm_client
        self.catalog = catalog
        self.fallback = PopularityFallback()
        self.lookback_days = settings.intervention_return_visit_lookback_days
        self.min_prior_views = settings.intervention_return_visit_min_prior_category_views
        self.ttl_hours = settings.intervention_return_visit_ttl_hours

    def flow_type(self) -> str:
        return "return_visit"

    async def evaluate(self, event: UserEvent, session: SessionState) -> Optional[Intervention]:
        if event.event_type != "category_browse" and event.event_type != "view":
            return None

        category = event.category or ""
        candidates = [p for p in self.catalog if p.category == category][:20]
        if not candidates:
            return None

        try:
            result = await self.vllm.rank_and_explain(
                user_profile=None,
                candidates=candidates,
                context=InterventionContext(
                    flow_type="return_visit",
                    current_category=category,
                    dwell_time_ms=session.total_dwell_ms,
                    viewed_products=[e.product_id or "" for e in session.events if e.event_type == "view"],
                    cart_contents=session.cart,
                ),
            )
        except Exception:
            result = self.fallback.rank(candidates)

        return Intervention(
            id=str(uuid.uuid4()),
            user_id=event.user_id,
            session_id=event.session_id,
            flow_type="return_visit",
            variant="treatment",
            result=result,
            triggered_at=datetime.now(),
            expires_at=datetime.now() + timedelta(hours=self.ttl_hours),
        )
