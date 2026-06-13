from fastapi import APIRouter, HTTPException
from src.data.models import UserEvent
from datetime import datetime


router = APIRouter()


_events_store: list = []
_sessions: dict = {}


@router.post("/events")
async def ingest_event(event: UserEvent):
    _events_store.append(event)

    session_id = event.session_id
    if session_id not in _sessions:
        from src.data.models import SessionState
        _sessions[session_id] = SessionState(
            session_id=session_id,
            user_id=event.user_id,
            start_time=datetime.now(),
        )
    session = _sessions[session_id]
    session.events.append(event)

    if event.event_type == "add_to_cart" and event.product_id:
        session.cart.append(event.product_id)
    elif event.event_type == "remove_from_cart" and event.product_id:
        if event.product_id in session.cart:
            session.cart.remove(event.product_id)
    elif event.event_type == "purchase":
        session.has_purchase = True

    if event.dwell_time_ms:
        session.total_dwell_ms += event.dwell_time_ms

    return {"status": "accepted", "session_id": session_id, "events_count": len(_events_store)}
