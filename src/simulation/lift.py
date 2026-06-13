from typing import List, Dict
from src.data.models import SimulationResult, SegmentResult
import math


def calculate_lift(control: SimulationResult, treatment: SimulationResult) -> dict:
    rev_lift = treatment.revenue_per_session / control.revenue_per_session - 1 if control.revenue_per_session > 0 else 0
    conv_lift = treatment.conversion_rate / control.conversion_rate - 1 if control.conversion_rate > 0 else 0

    return {
        "revenue_lift_pct": round(rev_lift * 100, 2),
        "conversion_lift_pct": round(conv_lift * 100, 2),
        "control_revenue_per_session": round(control.revenue_per_session, 4),
        "treatment_revenue_per_session": round(treatment.revenue_per_session, 4),
        "control_conversion_rate": round(control.conversion_rate, 4),
        "treatment_conversion_rate": round(treatment.conversion_rate, 4),
        "is_significant": conv_lift > 0.05,
    }


def calculate_segment_lifts(
    control_segments: Dict[str, SegmentResult],
    treatment_segments: Dict[str, SegmentResult],
) -> Dict[str, dict]:
    lifts = {}
    all_segments = set(list(control_segments.keys()) + list(treatment_segments.keys()))
    for seg in all_segments:
        c = control_segments.get(seg, SegmentResult(segment=seg, sessions=0, conversions=0, revenue=0.0, conversion_rate=0.0, revenue_per_session=0.0))
        t = treatment_segments.get(seg, SegmentResult(segment=seg, sessions=0, conversions=0, revenue=0.0, conversion_rate=0.0, revenue_per_session=0.0))
        rev_lift = (t.revenue_per_session / c.revenue_per_session - 1) if c.revenue_per_session > 0 else 0
        conv_lift = (t.conversion_rate / c.conversion_rate - 1) if c.conversion_rate > 0 else 0
        lifts[seg] = {
            "revenue_lift_pct": round(rev_lift * 100, 2),
            "conversion_lift_pct": round(conv_lift * 100, 2),
            "control_rps": round(c.revenue_per_session, 4),
            "treatment_rps": round(t.revenue_per_session, 4),
            "control_cr": round(c.conversion_rate, 4),
            "treatment_cr": round(t.conversion_rate, 4),
        }
    return lifts


def aggregate_results(results: List[dict]) -> SimulationResult:
    total_revenue = sum(r["revenue"] for r in results)
    total_conversions = sum(r["conversions"] for r in results)
    total_sessions = sum(r["total_sessions"] for r in results)
    variant = results[0]["variant"] if results else "unknown"

    return SimulationResult(
        variant_id=variant,
        total_revenue=total_revenue,
        total_conversions=total_conversions,
        total_sessions=total_sessions,
        conversion_rate=total_conversions / total_sessions if total_sessions > 0 else 0,
        revenue_per_session=total_revenue / total_sessions if total_sessions > 0 else 0,
        segment_breakdown={},
    )
