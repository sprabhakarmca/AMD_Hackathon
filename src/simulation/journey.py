import random
from typing import List, Tuple
from src.data.models import UserProfile, Product, UserEvent, SessionState
from datetime import datetime, timedelta


ARCHETYPES = {
    "quick_bounce": {"weight": 0.30, "n_events": (1, 3), "purchase_prob": 0.02},
    "deep_browse_abandon": {"weight": 0.25, "n_events": (5, 15), "purchase_prob": 0.05},
    "cart_abandon": {"weight": 0.20, "n_events": (8, 20), "purchase_prob": 0.10},
    "multi_session_return": {"weight": 0.15, "n_events": (10, 25), "purchase_prob": 0.35},
    "loyal_buyer": {"weight": 0.10, "n_events": (15, 40), "purchase_prob": 0.70},
}


class JourneySimulator:
    def __init__(self, users: List[UserProfile], products: List[Product], seed: int = 42):
        self.users = users
        self.products = products
        random.seed(seed)

    def pick_archetype(self) -> str:
        names = list(ARCHETYPES.keys())
        weights = [ARCHETYPES[n]["weight"] for n in names]
        return random.choices(names, weights=weights, k=1)[0]

    def generate_session(self, user: UserProfile, archetype: str, session_id: str, base_time: datetime) -> SessionState:
        config = ARCHETYPES[archetype]
        n_events = random.randint(*config["n_events"])
        cart = []
        session = SessionState(session_id=session_id, user_id=user.user_id, start_time=base_time)

        for i in range(n_events):
            category = random.choice(user.preferred_categories) if user.preferred_categories else "electronics"
            category_products = [p for p in self.products if p.category == category]
            product = random.choice(category_products) if category_products else random.choice(self.products)

            event_type = random.choices(
                ["view", "add_to_cart", "search", "purchase"],
                weights=[0.5, 0.2, 0.2, 0.1],
                k=1,
            )[0]

            event = UserEvent(
                user_id=user.user_id,
                session_id=session_id,
                timestamp=base_time + timedelta(seconds=i * 30),
                event_type=event_type,
                product_id=product.product_id,
                category=product.category,
                dwell_time_ms=random.randint(5000, 120000),
                price=product.price,
            )

            session.events.append(event)
            if event_type == "add_to_cart":
                session.cart.append(product.product_id)
            elif event_type == "purchase":
                session.has_purchase = True

            if random.random() < config["purchase_prob"]:
                purchase_event = UserEvent(
                    user_id=user.user_id,
                    session_id=session_id,
                    timestamp=base_time + timedelta(seconds=i * 30 + 5),
                    event_type="purchase",
                    product_id=product.product_id,
                    category=product.category,
                    price=product.price,
                )
                session.events.append(purchase_event)
                session.has_purchase = True
                break

        session.duration_minutes = (session.events[-1].timestamp - session.start_time).total_seconds() / 60
        return session

    def simulate(self, n_sessions_per_user: int = 5) -> List[Tuple[UserProfile, List[SessionState]]]:
        results = []
        base_time = datetime(2024, 6, 1)
        for user in self.users:
            sessions = []
            for i in range(n_sessions_per_user):
                archetype = self.pick_archetype()
                session_id = f"sim_{user.user_id}_{i}"
                session_time = base_time + timedelta(hours=i * 48)
                session = self.generate_session(user, archetype, session_id, session_time)
                sessions.append(session)
            results.append((user, sessions))
        return results
