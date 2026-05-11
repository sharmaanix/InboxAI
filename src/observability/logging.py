"""Structured JSON logging with request correlation.

Every log line includes a `request_id` and optional `user_id`, propagated
through async tasks via ContextVars. In production this enables grepping
the entire trace of one request across the whole system.
"""

import logging
from uuid import uuid4
from contextvars import ContextVar
import sys
from typing import Any

import structlog

request_id_ctx: ContextVar[str] = ContextVar("request_id", default="-")
user_id_ctx: ContextVar[str] = ContextVar("user_id", default="-")

def _add_request_context(
    _logger: Any,
    _method_name: str,
    event_dict: dict[str, Any],
) -> dict[str, Any]:
    """Attach the current request_id and user_id to every log event."""
    event_dict["request_id"] = request_id_ctx.get()
    event_dict["user_id"] = user_id_ctx.get()
    return event_dict

def configure_logging(level: str = "INFO", *, json_logs: bool = True)->None:
    """Configure structlog. Call once at app startup."""

    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout, # output to stdout, not stderr
        level=getattr(logging, level),
    )

    processors: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        _add_request_context,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    if json_logs:
        processors.append(structlog.processors.JSONRenderer())
    else:
        processors.append(structlog.dev.ConsoleRenderer(colors=True))
    
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(logging, level)
        ),
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

def new_request_id() -> str:
    """Generate a new request_id and store it in the current context."""
    rid = uuid4().hex
    request_id_ctx.set(rid)
    return rid
        
