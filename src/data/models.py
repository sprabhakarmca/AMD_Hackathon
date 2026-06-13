from datetime import datetime
from typing import Dict, List, Optional, Literal, Any
from pydantic import BaseModel, Field


class UserEvent(BaseModel):
    user_id: str
    session_id: str
    timestamp: datetime
    event_type: Literal["view", "add_to_cart", "remove_from_cart", "purchase", "search", "category_browse"]
    product_id: Optional[str] = None
    category: Optional[str] = None
    dwell_time_ms: Optional[int] = None
    search_query: Optional[str] = None
    price: Optional[float] = None
    referrer: Optional[str] = None


class Product(BaseModel):
    product_id: str
    name: str
    category: str
    subcategory: str
    price: float
    brand: str
    attributes: Dict[str, Any] = Field(default_factory=dict)
    popularity_score: float = 0.0
    image_url: Optional[str] = None


class UserProfile(BaseModel):
    user_id: str
    segment: str
    preferred_categories: List[str]
    price_sensitivity: float
    brand_affinity: Dict[str, float]
    avg_order_value: float
    days_since_last_purchase: int
    lifetime_value: float
    total_purchases: int = 0
    recent_searches: List[str] = Field(default_factory=list)


class SessionState(BaseModel):
    session_id: str
    user_id: str
    start_time: datetime
    events: List[UserEvent] = Field(default_factory=list)
    cart: List[str] = Field(default_factory=list)
    total_dwell_ms: int = 0
    has_purchase: bool = False
    duration_minutes: float = 0.0

    def views_by_category(self) -> Dict[str, int]:
        counts = {}
        for e in self.events:
            if e.event_type == "view" and e.category:
                counts[e.category] = counts.get(e.category, 0) + 1
        return counts

    def get_product_dwell_time(self, product_id: str) -> int:
        product_views = [e for e in self.events if e.product_id == product_id and e.dwell_time_ms is not None]
        return sum(e.dwell_time_ms for e in product_views)

    def view_count_in_category(self, category: str) -> int:
        return len([e for e in self.events if e.category == category and e.event_type == "view"])


class InterventionContext(BaseModel):
    flow_type: Literal["realtime_dwell", "session_end_abandon", "return_visit"]
    current_category: str
    dwell_time_ms: int
    viewed_products: List[str]
    cart_contents: List[str]
    search_queries: List[str] = Field(default_factory=list)
    referrer: Optional[str] = None
    session_duration_min: float = 0.0


class RankedProduct(BaseModel):
    product_id: str
    rank: int
    score: float
    name: str = ""
    price: float = 0.0


class InterventionResult(BaseModel):
    intervention_type: Literal["product_recommendation", "category_promo", "cart_recovery", "loyalty_offer"]
    selected_products: List[RankedProduct]
    explanation: str
    promo_headline: str
    promo_body: str
    urgency: Literal["low", "medium", "high"]
    channel: Literal["in_session_popup", "email", "push", "hero_banner"]


class Intervention(BaseModel):
    id: str
    user_id: str
    session_id: str
    flow_type: str
    variant: str
    result: InterventionResult
    triggered_at: datetime
    expires_at: datetime
    delivered: bool = False
    converted: bool = False
    revenue: float = 0.0


class ABVariant(BaseModel):
    variant_id: str
    enabled_flows: List[str]

    @property
    def is_control(self) -> bool:
        return len(self.enabled_flows) == 0


class SimulationResult(BaseModel):
    variant_id: str
    total_revenue: float
    total_conversions: int
    total_sessions: int
    conversion_rate: float
    revenue_per_session: float
    segment_breakdown: Dict[str, "SegmentResult"]

    def lift_vs(self, other: "SimulationResult") -> float:
        if other.revenue_per_session == 0:
            return 0.0
        return (self.revenue_per_session - other.revenue_per_session) / other.revenue_per_session


class SegmentResult(BaseModel):
    segment: str
    sessions: int
    conversions: int
    revenue: float
    conversion_rate: float
    revenue_per_session: float
