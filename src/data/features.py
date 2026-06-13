import pandas as pd
import numpy as np
from typing import Dict, List


def compute_user_features(events_df: pd.DataFrame, users_df: pd.DataFrame) -> pd.DataFrame:
    user_features = users_df.copy()

    agg = events_df.groupby("user_id").agg(
        total_views=("event_type", lambda x: (x == "view").sum()),
        total_purchases_events=("event_type", lambda x: (x == "purchase").sum()),
        total_dwell_ms=("dwell_time_ms", "sum"),
        avg_dwell_ms=("dwell_time_ms", "mean"),
        revenue_sum=("price", lambda x: x[events_df.loc[x.index, "event_type"] == "purchase"].sum()),
        unique_categories=("category", "nunique"),
    ).reset_index()

    user_features = user_features.merge(agg, on="user_id", how="left").fillna(0)
    return user_features


def compute_product_features(events_df: pd.DataFrame, products_df: pd.DataFrame) -> pd.DataFrame:
    product_features = products_df.copy()

    agg = events_df.groupby("product_id").agg(
        view_count=("event_type", lambda x: (x == "view").sum()),
        cart_adds=("event_type", lambda x: (x == "add_to_cart").sum()),
        purchase_count=("event_type", lambda x: (x == "purchase").sum()),
        total_dwell=("dwell_time_ms", "sum"),
    ).reset_index()

    product_features = product_features.merge(agg, on="product_id", how="left").fillna(0)

    if product_features["view_count"].sum() > 0:
        product_features["view_rate"] = product_features["view_count"] / product_features["view_count"].sum()
    else:
        product_features["view_rate"] = 0

    product_features["conversion_rate"] = np.where(
        product_features["view_count"] > 0,
        product_features["purchase_count"] / product_features["view_count"],
        0,
    )

    return product_features
