from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.config_loader import get_settings
from src.api.routes import events, interventions, recommend, metrics
from src.api.middleware.observability import ObservabilityMiddleware
from src.data.generator import generate_all_data


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    import os
    if not os.path.exists("data/users.parquet"):
        generate_all_data(
            n_users=settings.data_n_users,
            n_products=settings.data_n_products,
            n_sessions=settings.data_n_sessions,
            seed=settings.data_seed,
        )
    yield


app = FastAPI(
    title="AI Personalization API",
    description="Product recommendations and personalized promotions using LLM",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(ObservabilityMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(events.router, prefix="/api/v1", tags=["Events"])
app.include_router(interventions.router, prefix="/api/v1", tags=["Interventions"])
app.include_router(recommend.router, prefix="/api/v1", tags=["Recommendations"])
app.include_router(metrics.router, prefix="", tags=["Metrics"])


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "personalization-api"}
