import json
import re
from typing import Dict, Any, Optional
from pydantic import ValidationError
from src.data.models import InterventionResult, RankedProduct


def parse_intervention_response(content: str, candidate_map: Optional[Dict[str, Any]] = None) -> Optional[InterventionResult]:
    try:
        data = json.loads(content)
        return _validate_and_build(data, candidate_map or {})
    except (json.JSONDecodeError, ValidationError) as e:
        parsed = _regex_fallback(content)
        if parsed:
            try:
                return _validate_and_build(parsed, candidate_map or {})
            except ValidationError:
                pass
    return None


def _validate_and_build(data: dict, candidate_map: dict) -> InterventionResult:
    selected = []
    for i, sp in enumerate(data.get("selected_products", [])):
        pid = sp.get("product_id", "")
        product = candidate_map.get(pid, {})
        selected.append(RankedProduct(
            product_id=pid,
            rank=sp.get("rank", i + 1),
            score=sp.get("score", 0.5),
            name=sp.get("name", product.get("name", "")),
            price=sp.get("price", product.get("price", 0.0)),
        ))

    return InterventionResult(
        intervention_type=data.get("intervention_type", "product_recommendation"),
        selected_products=selected,
        explanation=data.get("explanation", ""),
        promo_headline=data.get("promo_headline", ""),
        promo_body=data.get("promo_body", ""),
        urgency=data.get("urgency", "medium"),
        channel=data.get("channel", "in_session_popup"),
    )


def _regex_fallback(content: str) -> Optional[dict]:
    patterns = {
        "intervention_type": r'"intervention_type"\s*:\s*"([^"]+)"',
        "explanation": r'"explanation"\s*:\s*"([^"]+)"',
        "promo_headline": r'"promo_headline"\s*:\s*"([^"]+)"',
        "promo_body": r'"promo_body"\s*:\s*"([^"]+)"',
        "urgency": r'"urgency"\s*:\s*"([^"]+)"',
        "channel": r'"channel"\s*:\s*"([^"]+)"',
    }
    data = {"selected_products": []}
    for key, pattern in patterns.items():
        match = re.search(pattern, content)
        if match:
            data[key] = match.group(1)

    product_matches = re.findall(r'"product_id"\s*:\s*"([^"]+)"', content)
    score_matches = re.findall(r'"score"\s*:\s*([\d.]+)', content)
    for i, pid in enumerate(product_matches[:3]):
        score = float(score_matches[i]) if i < len(score_matches) else 0.5
        data["selected_products"].append({
            "product_id": pid,
            "rank": i + 1,
            "score": score,
        })

    return data if data.get("intervention_type") else None
