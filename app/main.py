"""
app/main.py — FastAPI application factory.
Registers routers, middleware, static files, and exception handlers.
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from slowapi.errors import RateLimitExceeded

from app.routers import api, pages
from app.security.headers import SecurityHeadersMiddleware
from app.security.rate_limiter import RateLimitMiddleware, limiter, rate_limit_exceeded_handler

app = FastAPI(
    title="ScriptDrop",
    description="YouTube Script Writer — One-time payment, no account needed.",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

# Rate limiter state
app.state.limiter = limiter

# Middleware (applied in reverse order — last added = first executed)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RateLimitMiddleware)

# Exception handlers
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)

# Static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Routers
app.include_router(pages.router)
app.include_router(api.router)
