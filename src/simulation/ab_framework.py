import hashlib
from typing import List, Callable, Optional
from src.data.models import UserProfile, SessionState, ABVariant, Intervention


class ABFramework:
    def __init__(self, salt: str = "hackathon_2024", treatment_ratio: float = 0.5):
        self.salt = salt
        self.treatment_ratio = treatment_ratio

    def assign_variant(self, user_id: str) -> ABVariant:
        hash_val = int(hashlib.md5(f"{user_id}:{self.salt}".encode()).hexdigest(), 16)
        if hash_val % 1000 < int(self.treatment_ratio * 1000):
            return ABVariant(variant_id="treatment", enabled_flows=["realtime", "session_end", "return_visit"])
        return ABVariant(variant_id="control", enabled_flows=[])

    def evaluate(
        self,
        user: UserProfile,
        sessions: List[SessionState],
        intervention_fn: Callable,
    ) -> dict:
        variant = self.assign_variant(user.user_id)
        results = {
            "user_id": user.user_id,
            "variant": variant.variant_id,
            "total_sessions": len(sessions),
            "conversions": 0,
            "revenue": 0.0,
            "interventions_triggered": 0,
        }

        for session in sessions:
            if session.has_purchase:
                results["conversions"] += 1
                for event in session.events:
                    if event.event_type == "purchase" and event.price:
                        results["revenue"] += event.price

            if not variant.is_control and intervention_fn:
                for event in session.events:
                    try:
                        intervention = intervention_fn(event, session)
                        if intervention:
                            results["interventions_triggered"] += 1
                    except Exception:
                        pass

        return results
