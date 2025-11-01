"""Shared application infrastructure utilities."""

from __future__ import annotations

from .logger import get_logger  # noqa: F401
from .metrics import MetricsMiddleware, metrics_endpoint, user_signups_total  # noqa: F401

__all__ = [
    "get_logger",
    "MetricsMiddleware",
    "metrics_endpoint",
    "user_signups_total",
]


