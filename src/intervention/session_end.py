import uuid
from datetime import datetime, timedelta
from typing import Optional, List
from src.intervention.base import BaseIntervention
from src.data.models import SessionState, Intervention, InterventionContext, Product, UserEvent
from src.vllm_client.client import VLLMClient
from src.vllm_client.fallback import PopularityFallback
from src.config_loader import get_settings


settings = get_settings()


class SessionEndIntervention(BaseIntervention):
    def __init__(self, vllm_client: VLLMClient, catalog: List[Product]):
        self.vllm = vllm_client
        self.catalog = catalog
        self.fallback = PopularityFallback()
        self.min_category_views = settings.intervention_session_end_min_category_views
        self.min_duration = settings.intervention_session_end_min_session_duration_min
        self.ttl_days = settings.intervention_session_end_ttl_days

    def flow_type(self) -> str:
        return "session_end"

    async def evaluate(self, event: UserEvent, session: SessionState) -> Optional[Intervention]:
        if session.has_purchase:
            return None

        if session.duration_minutes < self.min_duration:
            return None

        category_views = session.views_by_category()
        if not category_views:
            return None

        top_category = max(category_views, key=category_views.get)
        if category_views[top_category] < self.min_category_views:
            return None

        candidates = [p for p in self.catalog if p.category == top_category][:20]
        if not candidates:
            return None

        try:
            result = await self.vllm.rank_and_explain(
                user_profile=None,
                candidates=candidates,
                context=InterventionContext(
                    flow_type="session_end_abandon",
                    current_category=top_category,
                    dwell_time_ms=session.total_dwell_ms,
                    viewed_products=[e.product_id or "" for e in session.events if e.event_type == "view"],
                    cart_contents=session.cart,
                    session_duration_min=session.duration_minutes,
                ),
            )
        except Exception:
            result = self.fallback.rank(candidates)

        return Intervention(
            id=str(uuid.uuid4()),
            user_id=session.user_id,
            session_id=session.session_id,
            flow_type="session_end",
            variant="treatment",
            result=result,
            triggered_at=datetime.now(),
            expires_at=datetime.now() + timedelta(days=self.ttl_days),
        )
