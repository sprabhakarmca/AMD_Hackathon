from typing import List
from src.data.models import Product, InterventionResult, RankedProduct


class PopularityFallback:
    def rank(self, candidates: List[Product], n: int = 3) -> InterventionResult:
        sorted_candidates = sorted(candidates, key=lambda p: p.popularity_score, reverse=True)
        selected = [
            RankedProduct(
                product_id=p.product_id,
                rank=i + 1,
                score=p.popularity_score,
                name=p.name,
                price=p.price,
            )
            for i, p in enumerate(sorted_candidates[:n])
        ]
        return InterventionResult(
            intervention_type="product_recommendation",
            selected_products=selected,
            explanation="Popular picks based on what others are viewing",
            promo_headline="Trending now",
            promo_body="Check out what others are loving",
            urgency="medium",
            channel="in_session_popup",
        )


class LightFMFallback:
    """Stub for LightFM collaborative filtering fallback (optional dependency)."""

    def __init__(self):
        self.model = None
        self._available = False
        self._check_availability()

    def _check_availability(self):
        try:
            from lightfm import LightFM
            self._available = True
        except ImportError:
            self._available = False

    @property
    def available(self) -> bool:
        return self._available

    def train(self, interactions, n_components: int = 30, epochs: int = 10):
        if not self._available:
            return
        from lightfm import LightFM
        self.model = LightFM(no_components=n_components)
        self.model.fit(interactions, epochs=epochs)

    def rank(self, candidates: List[Product], user_id: str, n: int = 3) -> InterventionResult:
        if not self._available or self.model is None:
            fallback = PopularityFallback()
            return fallback.rank(candidates, n)

        sorted_candidates = sorted(candidates, key=lambda p: p.popularity_score, reverse=True)
        selected = [
            RankedProduct(
                product_id=p.product_id,
                rank=i + 1,
                score=p.popularity_score,
                name=p.name,
                price=p.price,
            )
            for i, p in enumerate(sorted_candidates[:n])
        ]
        return InterventionResult(
            intervention_type="product_recommendation",
            selected_products=selected,
            explanation="Recommended based on your preferences",
            promo_headline="Picked for you",
            promo_body="We think you'll love these",
            urgency="medium",
            channel="in_session_popup",
        )
