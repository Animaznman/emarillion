"""
Logging middleware for request tracing.
"""

import logging
import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("emarillion")


class LoggingMiddleware(BaseHTTPMiddleware):
    """Log every request with timing and response status."""

    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        logger.info(
            "%s %s",
            request.method,
            request.url.path,
        )
        response = await call_next(request)
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        logger.info(
            "%s %s -> %d  (%d ms)",
            request.method,
            request.url.path,
            response.status_code,
            elapsed_ms,
        )
        response.headers["X-Process-Time"] = str(elapsed_ms)
        return response
