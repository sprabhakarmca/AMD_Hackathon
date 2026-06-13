import time
import uuid
import structlog
from typing import Callable
from fastapi import Request, Response
from prometheus_client import CollectorRegistry, Counter, Histogram, Gauge
from starlette.middleware.base import BaseHTTPMiddleware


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


structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request_id = str(uuid.uuid4())[:8]
        start = time.monotonic()
        active_requests.inc()

        with structlog.contextvars.bound_contextvars(request_id=request_id):
            logger.info("request_start", method=request.method, path=request.url.path)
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
                logger.info("request_end", status=response.status_code, duration_ms=round(duration * 1000, 2))
                return response
            except Exception as e:
                duration = time.monotonic() - start
                http_request_duration.labels(
                    method=request.method,
                    endpoint=request.url.path,
                    status=500,
                ).observe(duration)
                logger.error("request_error", error=str(e), duration_ms=round(duration * 1000, 2))
                raise
            finally:
                active_requests.inc(-1)
