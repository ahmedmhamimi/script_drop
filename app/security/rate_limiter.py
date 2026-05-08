"""
app/security/rate_limiter.py — slowapi per-IP rate limiter setup.
Exports: limiter, RateLimitMiddleware, rate_limit_exceeded_handler.
"""

from slowapi import Limiter
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request
from fastapi.responses import JSONResponse

limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])

RateLimitMiddleware = SlowAPIMiddleware


async def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    return JSONResponse(
        status_code=429,
        content={"error": "rate_limit_exceeded", "detail": "Too many requests. Please slow down."},
        headers={"Retry-After": "60"},
    )
