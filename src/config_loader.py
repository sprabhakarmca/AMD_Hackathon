import os
import yaml
from pathlib import Path
from functools import lru_cache
from typing import Any, Dict
from pydantic_settings import BaseSettings


def flatten_config(d: Dict[str, Any], parent_key: str = "", sep: str = "_") -> Dict[str, Any]:
    """Flatten nested dict for pydantic Settings compatibility."""
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_config(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)


def load_yaml_config(config_path: Path) -> Dict[str, Any]:
    if config_path.exists():
        with open(config_path) as f:
            return yaml.safe_load(f) or {}
    return {}


class Settings(BaseSettings):
    vllm_base_url: str = "http://localhost:8000/v1"
    vllm_model: str = "qwen2.5-14b-instruct-awq"
    vllm_timeout: int = 30
    vllm_max_retries: int = 3
    vllm_temperature: float = 0.3
    vllm_max_tokens: int = 1024
    vllm_cache_ttl_seconds: int = 300

    intervention_realtime_dwell_threshold_ms: int = 60000
    intervention_realtime_max_product_views: int = 2
    intervention_realtime_channel: str = "in_session_popup"
    intervention_realtime_ttl_minutes: int = 5
    intervention_realtime_enabled: bool = True

    intervention_session_end_min_category_views: int = 3
    intervention_session_end_min_session_duration_min: int = 2
    intervention_session_end_channel: str = "email_push"
    intervention_session_end_ttl_days: int = 7
    intervention_session_end_enabled: bool = True

    intervention_return_visit_lookback_days: int = 30
    intervention_return_visit_min_prior_category_views: int = 2
    intervention_return_visit_channel: str = "hero_banner"
    intervention_return_visit_ttl_hours: int = 24
    intervention_return_visit_enabled: bool = True

    ab_test_salt: str = "hackathon_2024"
    ab_test_treatment_ratio: float = 0.5

    api_host: str = "0.0.0.0"
    api_port: int = 8080
    api_cors_origins: str = "*"
    api_log_level: str = "INFO"

    dashboard_host: str = "0.0.0.0"
    dashboard_port: int = 8501
    dashboard_theme: str = "dark"

    observability_metrics_port: int = 9090
    observability_trace_sampling_rate: float = 0.1
    observability_log_format: str = "json"

    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0

    model_download_path: str = "./models/qwen2.5-14b-awq"
    model_quantization: str = "awq"
    model_gpu_memory_utilization: float = 0.85
    model_max_model_len: int = 8192
    model_tensor_parallel_size: int = 1
    model_rocm_arch: str = "gfx942"

    data_n_users: int = 1000
    data_n_products: int = 5000
    data_n_sessions: int = 50000
    data_output_dir: str = "./data"
    data_seed: int = 42

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    base_config = load_yaml_config(Path("config/settings.yaml"))
    env = os.getenv("APP_ENV", "local")
    env_config = load_yaml_config(Path(f"config/environments/{env}.yaml"))
    merged = {**base_config, **env_config}
    flattened = flatten_config(merged)
    return Settings(**flattened)
