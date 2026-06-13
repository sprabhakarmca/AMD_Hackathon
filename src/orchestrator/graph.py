from typing import List
from langgraph.graph import StateGraph
from src.orchestrator.state import InterventionState
from src.orchestrator.nodes import (
    classify_event_node,
    route_node,
    aggregate_node,
)
from src.intervention.realtime import RealTimeIntervention
from src.intervention.session_end import SessionEndIntervention
from src.intervention.return_visit import ReturnVisitIntervention
from src.data.models import Product


def should_run_realtime(state: InterventionState) -> str:
    if "realtime" in state.get("active_flows", []):
        return "realtime"
    return "skip_realtime"


def should_run_session_end(state: InterventionState) -> str:
    if "session_end" in state.get("active_flows", []):
        return "session_end"
    return "skip_session_end"


def should_run_return_visit(state: InterventionState) -> str:
    if "return_visit" in state.get("active_flows", []):
        return "return_visit"
    return "skip_return_visit"


def build_graph(vllm_client, catalog: List[Product]) -> StateGraph:
    realtime = RealTimeIntervention(vllm_client, catalog)
    session_end = SessionEndIntervention(vllm_client, catalog)
    return_visit = ReturnVisitIntervention(vllm_client, catalog)

    workflow = StateGraph(InterventionState)

    workflow.add_node("classify", classify_event_node)
    workflow.add_node("route", route_node)
    workflow.add_node("aggregate", aggregate_node)

    async def realtime_wrapper(state: InterventionState) -> InterventionState:
        return await realtime_node(state, realtime)

    async def session_end_wrapper(state: InterventionState) -> InterventionState:
        return await session_end_node(state, session_end)

    async def return_visit_wrapper(state: InterventionState) -> InterventionState:
        return await return_visit_node(state, return_visit)

    def skip(state: InterventionState) -> InterventionState:
        return state

    workflow.add_node("realtime", realtime_wrapper)
    workflow.add_node("session_end", session_end_wrapper)
    workflow.add_node("return_visit", return_visit_wrapper)
    workflow.add_node("skip_realtime", skip)
    workflow.add_node("skip_session_end", skip)
    workflow.add_node("skip_return_visit", skip)

    workflow.set_entry_point("classify")
    workflow.add_edge("classify", "route")
    workflow.add_conditional_edges("route", should_run_realtime, {
        "realtime": "realtime",
        "skip_realtime": "skip_realtime",
    })
    workflow.add_conditional_edges("realtime", should_run_session_end, {
        "session_end": "session_end",
        "skip_session_end": "skip_session_end",
    })
    workflow.add_conditional_edges("skip_realtime", should_run_session_end, {
        "session_end": "session_end",
        "skip_session_end": "skip_session_end",
    })
    workflow.add_conditional_edges("session_end", should_run_return_visit, {
        "return_visit": "return_visit",
        "skip_return_visit": "skip_return_visit",
    })
    workflow.add_conditional_edges("skip_session_end", should_run_return_visit, {
        "return_visit": "return_visit",
        "skip_return_visit": "skip_return_visit",
    })
    workflow.add_edge("return_visit", "aggregate")
    workflow.add_edge("skip_return_visit", "aggregate")

    workflow.set_finish_point("aggregate")

    return workflow.compile()


async def realtime_node(state: InterventionState, flow: RealTimeIntervention) -> InterventionState:
    event = state.get("current_event")
    session = state.get("session")
    if event and session:
        try:
            intervention = await flow.evaluate(event, session)
            if intervention:
                variant = state.get("ab_variant")
                if variant:
                    intervention.variant = variant.variant_id
                state["interventions"].append(intervention)
        except Exception as e:
            state["errors"].append(f"realtime_node error: {str(e)}")
    return state


async def session_end_node(state: InterventionState, flow: SessionEndIntervention) -> InterventionState:
    event = state.get("current_event")
    session = state.get("session")
    if event and session:
        try:
            intervention = await flow.evaluate(event, session)
            if intervention:
                variant = state.get("ab_variant")
                if variant:
                    intervention.variant = variant.variant_id
                state["interventions"].append(intervention)
        except Exception as e:
            state["errors"].append(f"session_end_node error: {str(e)}")
    return state


async def return_visit_node(state: InterventionState, flow: ReturnVisitIntervention) -> InterventionState:
    event = state.get("current_event")
    session = state.get("session")
    if event and session:
        try:
            intervention = await flow.evaluate(event, session)
            if intervention:
                variant = state.get("ab_variant")
                if variant:
                    intervention.variant = variant.variant_id
                state["interventions"].append(intervention)
        except Exception as e:
            state["errors"].append(f"return_visit_node error: {str(e)}")
    return state
