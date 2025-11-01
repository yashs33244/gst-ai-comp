"""Logging utilities built on top of structlog."""

from __future__ import annotations

import logging
from typing import Optional

import structlog

_CONFIGURED = False


def _configure_logging(level: str = "INFO") -> None:
    """Configure structlog and stdlib logging once."""

    global _CONFIGURED
    if _CONFIGURED:
        return

    resolved_level = getattr(logging, level.upper(), logging.INFO)

    logging.basicConfig(
        format="%(message)s",
        level=resolved_level,
    )

    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.dev.ConsoleRenderer(colors=False),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(resolved_level),
        cache_logger_on_first_use=True,
    )

    _CONFIGURED = True


def get_logger(name: Optional[str] = None, level: str = "INFO") -> structlog.BoundLogger:
    """Return a configured structlog logger."""

    _configure_logging(level=level)
    logger_name = name or __name__
    return structlog.get_logger(logger_name)


