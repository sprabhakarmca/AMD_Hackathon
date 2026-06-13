import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Tuple

from src.data.models import UserProfile, Product, UserEvent


SEGMENTS = ["price_sensitive", "brand_loyal", "explorer", "impulse_buyer", "high_value"]
SEGMENT_WEIGHTS = [0.25, 0.20, 0.20, 0.15, 0.20]

CATEGORIES = {
    "electronics": ["headphones", "phones", "laptops", "tablets", "cameras"],
    "apparel": ["shirts", "shoes", "jackets", "accessories", "watches"],
    "home": ["kitchen", "furniture", "decor", "lighting", "bedding"],
}

BRANDS = {
    "electronics": ["Sony", "Samsung", "Apple", "Bose", "LG", "JBL", "Dell", "HP"],
    "apparel": ["Nike", "Adidas", "Levis", "Zara", "H&M", "Puma", "UnderArmour"],
    "home": ["IKEA", "Philips", "Dyson", "KitchenAid", "Cuisinart", "Vitamix"],
}

JOURNEY_ARCHETYPES = {
    "quick_bounce": {"weight": 0.30, "min_events": 1, "max_events": 3, "purchase_chance": 0.02},
    "deep_browse_abandon": {"weight": 0.25, "min_events": 5, "max_events": 15, "purchase_chance": 0.05},
    "cart_abandon": {"weight": 0.20, "min_events": 8, "max_events": 20, "purchase_chance": 0.10},
    "multi_session_return": {"weight": 0.15, "min_events": 10, "max_events": 25, "purchase_chance": 0.35},
    "loyal_buyer": {"weight": 0.10, "min_events": 15, "max_events": 40, "purchase_chance": 0.70},
}


def pick_archetype() -> str:
    archetypes = list(JOURNEY_ARCHETYPES.keys())
    weights = [JOURNEY_ARCHETYPES[a]["weight"] for a in archetypes]
    return random.choices(archetypes, weights=weights, k=1)[0]


def generate_products(n: int = 5000, seed: int = 42) -> List[Product]:
    random.seed(seed)
    np.random.seed(seed)
    products = []
    for i in range(n):
        category = random.choice(list(CATEGORIES.keys()))
        subcategory = random.choice(CATEGORIES[category])
        brand = random.choice(BRANDS[category])
        price = round(np.random.lognormal(mean=np.log(50), sigma=0.8), 2)
        products.append(Product(
            product_id=f"sku_{i:05d}",
            name=f"{brand} {subcategory.title()} {i % 100 + 1}",
            category=category,
            subcategory=subcategory,
            price=price,
            brand=brand,
            popularity_score=random.random(),
            attributes={"color": random.choice(["black", "white", "blue", "red", "green"])},
        ))
    return products


def generate_user_profiles(n: int = 1000, seed: int = 42) -> List[UserProfile]:
    random.seed(seed)
    np.random.seed(seed)
    users = []
    for i in range(n):
        segment = random.choices(SEGMENTS, weights=SEGMENT_WEIGHTS, k=1)[0]
        users.append(UserProfile(
            user_id=f"user_{i:05d}",
            segment=segment,
            preferred_categories=random.sample(list(CATEGORIES.keys()), k=random.randint(1, 3)),
            price_sensitivity=random.uniform(0.1, 1.0),
            brand_affinity={b: random.random() for b in random.sample(BRANDS[random.choice(list(CATEGORIES.keys()))], k=3)},
            avg_order_value=round(np.random.lognormal(mean=np.log(50), sigma=0.5), 2),
            days_since_last_purchase=random.randint(0, 90),
            lifetime_value=round(np.random.lognormal(mean=np.log(200), sigma=0.8), 2),
            total_purchases=random.randint(0, 20),
        ))
    return users


def generate_session_events(
    user: UserProfile, products: List[Product], archetype: str, session_id: str, base_time: datetime
) -> List[UserEvent]:
    events = []
    config = JOURNEY_ARCHETYPES[archetype]
    n_events = random.randint(config["min_events"], config["max_events"])
    cart = []
    current_time = base_time

    # Pick a primary category for this session
    primary_category = user.preferred_categories[0] if user.preferred_categories else "electronics"
    category_products = [p for p in products if p.category == primary_category]

    for j in range(n_events):
        dwell = random.randint(5_000, 120_000)
        event_type = random.choices(
            ["view", "add_to_cart", "remove_from_cart", "search", "purchase", "category_browse"],
            weights=[0.50, 0.15, 0.05, 0.15, 0.10 if config["purchase_chance"] > random.random() else 0.05, 0.05],
            k=1
        )[0]

        if event_type in ("view", "add_to_cart"):
            product = random.choice(category_products) if category_products else random.choice(products)
            events.append(UserEvent(
                user_id=user.user_id,
                session_id=session_id,
                timestamp=current_time,
                event_type=event_type,
                product_id=product.product_id,
                category=product.category,
                dwell_time_ms=dwell,
                price=product.price,
            ))
            if event_type == "add_to_cart":
                cart.append(product.product_id)
        elif event_type == "remove_from_cart" and cart:
            removed = cart.pop()
            events.append(UserEvent(
                user_id=user.user_id,
                session_id=session_id,
                timestamp=current_time,
                event_type="remove_from_cart",
                product_id=removed,
            ))
        elif event_type == "search":
            query = random.choice([f"{primary_category} deals", f"best {primary_category}", "top rated"])
            events.append(UserEvent(
                user_id=user.user_id,
                session_id=session_id,
                timestamp=current_time,
                event_type="search",
                search_query=query,
            ))
        elif event_type == "purchase" and cart:
            for pid in cart:
                p = next((p for p in products if p.product_id == pid), None)
                if p:
                    events.append(UserEvent(
                        user_id=user.user_id,
                        session_id=session_id,
                        timestamp=current_time,
                        event_type="purchase",
                        product_id=pid,
                        category=p.category,
                        price=p.price,
                    ))
            events.append(UserEvent(
                user_id=user.user_id,
                session_id=session_id,
                timestamp=current_time,
                event_type="category_browse",
                category=primary_category,
            ))
        current_time += timedelta(seconds=random.randint(10, 300))

    return events


def generate_all_data(
    n_users: int = 1000,
    n_products: int = 5000,
    n_sessions: int = 50000,
    output_dir: str = "./data",
    seed: int = 42,
) -> Tuple[str, str, str]:
    random.seed(seed)
    np.random.seed(seed)

    products = generate_products(n_products)
    users = generate_user_profiles(n_users)

    all_events = []
    base_time = datetime(2024, 6, 1)

    for i in range(n_sessions):
        user = random.choice(users)
        archetype = pick_archetype()
        session_id = f"session_{i:06d}"
        session_time = base_time + timedelta(hours=random.randint(0, 720))
        events = generate_session_events(user, products, archetype, session_id, session_time)
        all_events.extend(events)

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    users_df = pd.DataFrame([u.model_dump() for u in users])
    products_df = pd.DataFrame([p.model_dump() for p in products])
    events_df = pd.DataFrame([e.model_dump() for e in all_events])

    events_df["timestamp"] = pd.to_datetime(events_df["timestamp"])

    users_path = str(out / "users.parquet")
    products_path = str(out / "products.parquet")
    events_path = str(out / "events.parquet")

    users_df.to_parquet(users_path)
    products_df.to_parquet(products_path)
    events_df.to_parquet(events_path)

    return users_path, products_path, events_path


if __name__ == "__main__":
    paths = generate_all_data()
    print(f"Generated data files:")
    for p in paths:
        print(f"  {p}")
