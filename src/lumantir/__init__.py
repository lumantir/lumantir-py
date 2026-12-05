"""Lumantir for Python: the world, live, from your terminal and your code.

    from lumantir import Lumantir
    lm = Lumantir()              # reads LUMANTIR_API_KEY
    print(lm.now().answer)

Get your key at https://lumantir.com/en/agente/
"""
__version__ = "0.1.0"

from .client import (  # noqa: E402
    KEY_URL, AuthError, DataUnavailable, Forecast, Level, Lumantir, LumantirError, PlanError, RateLimitError, Report, Section,
    ToolUnavailable, World, resolve_region,
)

__all__ = ["Lumantir", "World", "Report", "Section", "Forecast", "Level", "LumantirError", "AuthError", "PlanError",
           "RateLimitError", "ToolUnavailable", "DataUnavailable", "resolve_region", "KEY_URL", "__version__"]
