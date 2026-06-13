import time
import uuid
import logging
from typing import Callable
from fastapi import Request, Response
from prometheus_client import CollectorRegistry, Counter, Histogram, Gauge
from starlette.middleware.base import BaseHTTPMiddleware


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("personalization_api")

registry = CollectorRegistry()

http_request_duration = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["method", "endpoint", "status"],
    registry=registry,
)
http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
    registry=registry,
)
active_requests = Gauge(
    "active_requests",
    "Currently active requests",
    registry=registry,
)

intervention_triggered_total = Counter(
    "intervention_triggered_total",
    "Interventions triggered",
    ["flow_type"],
    registry=registry,
)
intervention_conversion_total = Counter(
    "intervention_conversion_total",
    "Interventions that led to conversion",
    ["flow_type", "variant"],
    registry=registry,
)
intervention_revenue_usd = Counter(
    "intervention_revenue_usd",
    "Revenue attributed to interventions",
    ["flow_type", "variant"],
    registry=registry,
)
intervention_latency_seconds = Histogram(
    "intervention_latency_seconds",
    "Intervention evaluation latency",
    ["flow_type"],
    registry=registry,
)

cache_hit_rate = Gauge(
    "cache_hit_rate",
    "Cache hit ratio for vLLM responses",
    registry=registry,
)
vllm_request_duration = Histogram(
    "vllm_request_duration_seconds",
    "vLLM request latency",
    ["model"],
    registry=registry,
)
vllm_tokens_total = Counter(
    "vllm_tokens_total",
    "Total tokens processed by vLLM",
    ["type"],
    registry=registry,
)


class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request_id = str(uuid.uuid4())[:8]
        start = time.monotonic()
        active_requests.inc()

        logger.info("request_start request_id=%s method=%s path=%s", request_id, request.method, request.url.path)
        try:
            response = await call_next(request)
            duration = time.monotonic() - start
            http_request_duration.labels(
                method=request.method,
                endpoint=request.url.path,
                status=response.status_code,
            ).observe(duration)
            http_requests_total.labels(
                method=request.method,
                endpoint=request.url.path,
                status=response.status_code,
            ).inc()
            logger.info("request_end request_id=%s status=%s duration_ms=%.2f", request_id, response.status_code, duration * 1000)
            return response
        except Exception as e:
            duration = time.monotonic() - start
            http_request_duration.labels(
                method=request.method,
                endpoint=request.url.path,
                status=500,
            ).observe(duration)
            logger.error("request_error request_id=%s error=%s duration_ms=%.2f", request_id, str(e), duration * 1000)
            raise
        finally:
            active_requests.inc(-1)
