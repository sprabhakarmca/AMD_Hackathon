import uuid
from datetime import datetime, timedelta
from typing import Optional, List
from src.intervention.base import BaseIntervention
from src.data.models import UserEvent, SessionState, Intervention, InterventionContext, Product
from src.vllm_client.client import VLLMClient
from src.vllm_client.fallback import PopularityFallback
from src.config_loader import get_settings


settings = get_settings()


class RealTimeIntervention(BaseIntervention):
    def __init__(self, vllm_client: VLLMClient, catalog: List[Product]):
        self.vllm = vllm_client
        self.catalog = catalog
        self.fallback = PopularityFallback()
        self.dwell_threshold = settings.intervention_realtime_dwell_threshold_ms
        self.max_product_views = settings.intervention_realtime_max_product_views
        self.ttl_minutes = settings.intervention_realtime_ttl_minutes

    def flow_type(self) -> str:
        return "realtime"

    async def evaluate(self, event: UserEvent, session: SessionState) -> Optional[Intervention]:
        if event.event_type != "view" or not event.product_id:
            return None

        dwell = session.get_product_dwell_time(event.product_id)
        if dwell < self.dwell_threshold:
            return None

        category = event.category or ""
        if session.view_count_in_category(category) > self.max_product_views:
            return None

        candidates = [p for p in self.catalog if p.category == category][:20]
        if not candidates:
            return None

        try:
            result = await self.vllm.rank_and_explain(
                user_profile=None,
                candidates=candidates,
                context=InterventionContext(
                    flow_type="realtime_dwell",
                    current_category=category,
                    dwell_time_ms=dwell,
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
            flow_type="realtime",
            variant="treatment",
            result=result,
            triggered_at=datetime.now(),
            expires_at=datetime.now() + timedelta(minutes=self.ttl_minutes),
        )
