from fastapi import APIRouter
from src.vllm_client.client import VLLMClient
from src.vllm_client.fallback import PopularityFallback
from src.data.models import Product


router = APIRouter()

_client = VLLMClient()
_fallback = PopularityFallback()


@router.post("/recommend")
async def get_recommendations(user_id: str = "", category: str = "", n: int = 5):
    try:
        products = [Product(
            product_id=f"sku_{i:05d}",
            name=f"Sample Product {i}", category=category or "general",
            subcategory="", price=49.99, brand="Default",
            popularity_score=0.5,
        ) for i in range(n)]
        result = _fallback.rank(products, n=min(n, 3))
        return {"user_id": user_id, "recommendations": result.model_dump()}
    except Exception as e:
        return {"error": str(e)}
