"""Optional Sentry error and performance reporting."""

import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.starlette import StarletteIntegration

from app.core.config import Settings

_initialized = False


def _traces_sample_rate(settings: Settings) -> float:
    if settings.is_production:
        return 0.1
    if settings.debug:
        return 1.0
    return 0.0


def configure_sentry(settings: Settings) -> None:
    global _initialized
    if _initialized or not settings.sentry_dsn:
        return

    sentry_sdk.init(
        dsn=settings.sentry_dsn,
        environment=settings.environment,
        traces_sample_rate=_traces_sample_rate(settings),
        integrations=[
            FastApiIntegration(),
            StarletteIntegration(),
        ],
    )
    _initialized = True
