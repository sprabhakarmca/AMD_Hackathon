import hashlib
from typing import List, Optional
from src.orchestrator.state import InterventionState
from src.intervention.realtime import RealTimeIntervention
from src.intervention.session_end import SessionEndIntervention
from src.intervention.return_visit import ReturnVisitIntervention
from src.data.models import ABVariant


def classify_event_node(state: InterventionState) -> InterventionState:
    event = state.get("current_event")
    if event:
        state["metadata"]["event_type"] = event.event_type
        state["metadata"]["category"] = event.category or ""
    return state


def route_node(state: InterventionState) -> InterventionState:
    user_id = state["user_id"]
    salt = "hackathon_2024"
    hash_val = int(hashlib.md5(f"{user_id}:{salt}".encode()).hexdigest(), 16)
    ratio = 0.5

    if hash_val % 1000 < int(ratio * 1000):
        variant = ABVariant(variant_id="treatment", enabled_flows=["realtime", "session_end", "return_visit"])
    else:
        variant = ABVariant(variant_id="control", enabled_flows=[])

    state["ab_variant"] = variant
    state["active_flows"] = variant.enabled_flows
    return state


async def realtime_node(state: InterventionState, flow: RealTimeIntervention) -> InterventionState:
    event = state.get("current_event")
    session = state.get("session")
    if not event or not session:
        state["errors"].append("Missing event or session for realtime flow")
        return state
    try:
        intervention = await flow.evaluate(event, session)
        if intervention:
            intervention.variant = state["ab_variant"].variant_id if state.get("ab_variant") else "control"
            state["interventions"].append(intervention)
    except Exception as e:
        state["errors"].append(f"realtime_node error: {str(e)}")
    return state


async def session_end_node(state: InterventionState, flow: SessionEndIntervention) -> InterventionState:
    event = state.get("current_event")
    session = state.get("session")
    if not event or not session:
        state["errors"].append("Missing event or session for session_end flow")
        return state
    try:
        intervention = await flow.evaluate(event, session)
        if intervention:
            intervention.variant = state["ab_variant"].variant_id if state.get("ab_variant") else "control"
            state["interventions"].append(intervention)
    except Exception as e:
        state["errors"].append(f"session_end_node error: {str(e)}")
    return state


async def return_visit_node(state: InterventionState, flow: ReturnVisitIntervention) -> InterventionState:
    event = state.get("current_event")
    session = state.get("session")
    if not event or not session:
        state["errors"].append("Missing event or session for return_visit flow")
        return state
    try:
        intervention = await flow.evaluate(event, session)
        if intervention:
            intervention.variant = state["ab_variant"].variant_id if state.get("ab_variant") else "control"
            state["interventions"].append(intervention)
    except Exception as e:
        state["errors"].append(f"return_visit_node error: {str(e)}")
    return state


def aggregate_node(state: InterventionState) -> InterventionState:
    seen = set()
    deduped = []
    for inv in state["interventions"]:
        key = f"{inv.flow_type}:{inv.session_id}"
        if key not in seen:
            seen.add(key)
            deduped.append(inv)
    state["interventions"] = deduped
    state["metadata"]["intervention_count"] = len(deduped)
    state["metadata"]["flow_types"] = list(set(i.flow_type for i in deduped))
    return state
