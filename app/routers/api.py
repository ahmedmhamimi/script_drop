"""
app/routers/api.py — JSON API routes.
POST /api/teaser  — free hook preview (rate limited 10/min)
POST /api/generate — full script after Gumroad key validation (rate limited 5/min)
"""

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator, model_validator

from app.config import get_settings
from app.security.incident_logger import log_incident
from app.security.rate_limiter import limiter
from app.services.groq_service import GroqService, GroqServiceError
from app.services.gumroad_service import GumroadService, GumroadServiceError

router = APIRouter(prefix="/api")

ToneType = Literal["educational", "entertaining", "motivational", "storytelling", "listicle"]
HookType = Literal["question", "stat", "bold_claim", "story", "controversy"]
CtaType = Literal["subscribe", "like", "comment", "visit_link", "buy_product"]


class TeaserRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=200)
    tone: ToneType
    duration_minutes: int = Field(..., ge=1, le=60)
    niche: str = Field(..., min_length=2, max_length=100)

    @field_validator("topic", "niche", mode="before")
    @classmethod
    def strip_strings(cls, v: str) -> str:
        return v.strip() if isinstance(v, str) else v


class GenerateRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=200)
    tone: ToneType
    duration_minutes: int = Field(..., ge=1, le=60)
    niche: str = Field(..., min_length=2, max_length=100)
    hook_style: HookType
    cta_goal: CtaType
    license_key: str = Field(..., min_length=10, max_length=100)

    @field_validator("topic", "niche", "license_key", mode="before")
    @classmethod
    def strip_strings(cls, v: str) -> str:
        return v.strip() if isinstance(v, str) else v


def _get_groq(settings=Depends(get_settings)) -> GroqService:
    return GroqService(api_key=settings.groq_api_key, model=settings.groq_model)


def _get_gumroad(settings=Depends(get_settings)) -> GumroadService:
    return GumroadService(
        access_token=settings.gumroad_access_token,
        product_id=settings.gumroad_product_id,
    )


@router.post("/teaser")
@limiter.limit("10/minute")
async def teaser(
    request: Request,
    body: TeaserRequest,
    groq: GroqService = Depends(_get_groq),
) -> JSONResponse:
    try:
        result = await groq.generate_teaser(
            topic=body.topic,
            tone=body.tone,
            duration_minutes=body.duration_minutes,
            niche=body.niche,
        )
        return JSONResponse(result)
    except GroqServiceError:
        log_incident("unexpected_exception", "warning", request, notes="Groq teaser failed")
        raise HTTPException(status_code=503, detail="Script generation temporarily unavailable.")


@router.post("/generate")
@limiter.limit("5/minute")
async def generate(
    request: Request,
    body: GenerateRequest,
    groq: GroqService = Depends(_get_groq),
    gumroad: GumroadService = Depends(_get_gumroad),
) -> JSONResponse:
    # Step 1: validate license key
    try:
        valid = await gumroad.verify_key(body.license_key)
    except GumroadServiceError:
        log_incident("unexpected_exception", "warning", request, notes="Gumroad verify failed")
        raise HTTPException(status_code=503, detail="Payment verification temporarily unavailable.")

    if not valid:
        log_incident(
            "authz_failure",
            "warning",
            request,
            notes=f"Invalid license key length={len(body.license_key)}",
        )
        raise HTTPException(status_code=402, detail="Invalid or already-used license key.")

    # Step 2: generate full script
    try:
        result = await groq.generate_full_script(
            topic=body.topic,
            tone=body.tone,
            duration_minutes=body.duration_minutes,
            niche=body.niche,
            hook_style=body.hook_style,
            cta_goal=body.cta_goal,
        )
        return JSONResponse(result)
    except GroqServiceError:
        log_incident("unexpected_exception", "warning", request, notes="Groq full script failed")
        raise HTTPException(status_code=503, detail="Script generation temporarily unavailable.")
