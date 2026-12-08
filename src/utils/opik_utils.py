"""Opik configuration helpers. Tracing is active only when OPIK_API_KEY is set."""

import logging
from collections.abc import Callable
from typing import TypeVar

import opik

from ..config.settings import settings

logger = logging.getLogger(__name__)

F = TypeVar("F", bound=Callable)


def is_opik_enabled() -> bool:
    """Return True when Opik monitoring is configured."""
    return settings.opik_api_key is not None


def configure_opik() -> bool:
    """Configure Opik from settings. Returns False when monitoring is not configured."""
    if not is_opik_enabled():
        return False
    try:
        opik.configure(
            api_key=settings.opik_api_key.get_secret_value() if settings.opik_api_key else None,
            workspace=settings.opik_workspace,
            use_local=False,
            force=True,
        )
    except Exception:
        logger.warning("Could not configure Opik; continuing without monitoring.")
        return False
    return True


def _traced(span_type: str) -> Callable[[F], F]:
    """Build a decorator that applies Opik tracing only when monitoring is configured."""

    def decorator(fn: F) -> F:
        if is_opik_enabled():
            return opik.track(type=span_type, project_name=settings.opik_project_name)(fn)
        return fn

    return decorator


trace_tool = _traced("tool")
trace_llm = _traced("llm")
