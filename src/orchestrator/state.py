from typing import TypedDict, List, Optional, Dict, Any
from src.data.models import UserEvent, SessionState, UserProfile, Intervention, ABVariant


class InterventionState(TypedDict):
    user_id: str
    session_id: str
    current_event: Optional[UserEvent]
    session: Optional[SessionState]
    user_profile: Optional[UserProfile]
    ab_variant: Optional[ABVariant]
    active_flows: List[str]
    interventions: List[Intervention]
    errors: List[str]
    metadata: Dict[str, Any]
    done: bool
