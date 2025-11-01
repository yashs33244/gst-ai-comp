"""Prometheus metrics utilities and middleware."""

from __future__ import annotations

import time
from typing import Awaitable, Callable

from fastapi import Request
from fastapi.responses import Response, PlainTextResponse
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest


REQUEST_LATENCY = Histogram(
    "http_request_latency_seconds",
    "Latency of HTTP requests in seconds.",
    labelnames=("method", "path", "status"),
)

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total count of HTTP requests.",
    labelnames=("method", "path", "status"),
)

user_signups_total = Counter(
    "user_signups_total",
    "Total number of user signups grouped by method.",
    labelnames=("method",),
)


class MetricsMiddleware:
    """FastAPI middleware capturing Prometheus metrics."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]):
        start_time = time.perf_counter()
        response = await call_next(request)

        duration = time.perf_counter() - start_time
        method = request.method
        path = request.url.path
        status_code = response.status_code

        REQUEST_LATENCY.labels(method=method, path=path, status=str(status_code)).observe(duration)
        REQUEST_COUNT.labels(method=method, path=path, status=str(status_code)).inc()

        return response


def metrics_endpoint() -> Response:
    """Expose Prometheus metrics as a FastAPI endpoint response."""

    data = generate_latest()
    return PlainTextResponse(data, media_type=CONTENT_TYPE_LATEST)


