import os
from functools import lru_cache


@lru_cache
def is_tracing_enabled() -> bool:
    api_key = os.getenv("LANGSMITH_API_KEY", "")
    tracing = os.getenv("LANGSMITH_TRACING", "false").lower()
    return bool(api_key) and tracing == "true"


def get_tracing_config() -> dict:
    if not is_tracing_enabled():
        return {"tracing_enabled": False}

    return {
        "tracing_enabled": True,
        "api_key": os.getenv("LANGSMITH_API_KEY"),
        "project": os.getenv("LANGSMITH_PROJECT", "personalization-hackathon"),
        "endpoint": os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com"),
    }
