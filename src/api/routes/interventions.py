from fastapi import APIRouter
from typing import List
from src.data.models import Intervention


router = APIRouter()

_interventions_store: List[Intervention] = []


@router.get("/interventions/{user_id}")
async def get_interventions(user_id: str):
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)

    active = [
        inv for inv in _interventions_store
        if inv.user_id == user_id and inv.expires_at >= now
    ]
    return {
        "user_id": user_id,
        "interventions": [inv.model_dump() for inv in active],
        "count": len(active),
    }


def store_intervention(intervention: Intervention):
    _interventions_store.append(intervention)


def get_all_interventions() -> List[Intervention]:
    return _interventions_store
