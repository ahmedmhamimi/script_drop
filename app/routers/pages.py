"""
app/routers/pages.py — All HTML page routes. Renders Jinja2 templates.
No business logic. Delegates to templates only.
"""

from datetime import date

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates

from app.config import get_settings

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

BASE_URL = "https://scriptdrop.vamimi.com"


def _ctx(request: Request, **kwargs) -> dict:
    return {"request": request, **kwargs}


def _resp(template: str, ctx: dict):
    """Wrapper for TemplateResponse using the updated Starlette API."""
    return templates.TemplateResponse(template, ctx)


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    settings = get_settings()

    return _resp(
        "index.html",
        _ctx(
            request,
            page_title="YouTube Script Writer for Creators — ScriptDrop",
            meta_description="Generate a full YouTube script in 30 seconds. Enter your topic, tone and niche — ScriptDrop writes a structured, ready-to-record script instantly. No account needed.",
            canonical_url=f"{BASE_URL}/",
            gumroad_url=settings.gumroad_product_url,
        ),
    )


@router.get("/how-it-works", response_class=HTMLResponse)
async def how_it_works(request: Request):
    return _resp(
        "how_it_works.html",
        _ctx(
            request,
            page_title="How ScriptDrop Works — YouTube Script in 30 Seconds",
            meta_description="See exactly how ScriptDrop turns your topic and tone into a full YouTube script: fill the form, preview the hook, pay once, download your script. No account needed.",
            canonical_url=f"{BASE_URL}/how-it-works",
        ),
    )


@router.get("/features", response_class=HTMLResponse)
async def features(request: Request):
    return _resp(
        "features.html",
        _ctx(
            request,
            page_title="ScriptDrop Features — AI YouTube Script Generator",
            meta_description="ScriptDrop gives you hook styles, tone control, section structure, CTA optimization, and instant download — everything a YouTube creator needs to write faster.",
            canonical_url=f"{BASE_URL}/features",
        ),
    )


@router.get("/faq", response_class=HTMLResponse)
async def faq(request: Request):
    return _resp(
        "faq.html",
        _ctx(
            request,
            page_title="ScriptDrop FAQ — YouTube Script Writer Questions Answered",
            meta_description="Answers to every question about ScriptDrop: how the license key works, what the script includes, what to expect, and how to get started without an account.",
            canonical_url=f"{BASE_URL}/faq",
        ),
    )


@router.get("/blog", response_class=HTMLResponse)
async def blog(request: Request):
    return _resp(
        "blog_index.html",
        _ctx(
            request,
            page_title="ScriptDrop Blog — YouTube Script Writing Tips for Creators",
            meta_description="Tips, guides, and strategies for YouTube creators who want to write faster, rank better, and grow their channels with structured, well-crafted scripts.",
            canonical_url=f"{BASE_URL}/blog",
        ),
    )


@router.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    return _resp(
        "about.html",
        _ctx(
            request,
            page_title="About ScriptDrop — Built by Ahmed Mohamed Hamimi",
            meta_description="ScriptDrop was built by Ahmed Mohamed Hamimi to help YouTube creators stop staring at blank pages and start publishing structured scripts faster, with no account needed.",
            canonical_url=f"{BASE_URL}/about",
        ),
    )


@router.get("/privacy-policy", response_class=HTMLResponse)
async def privacy_policy(request: Request):
    return _resp(
        "privacy_policy.html",
        _ctx(
            request,
            page_title="Privacy Policy — ScriptDrop",
            meta_description="ScriptDrop privacy policy: what data we collect, how we use it, and how to contact us. We do not store your scripts or personal data permanently.",
            canonical_url=f"{BASE_URL}/privacy-policy",
        ),
    )


@router.get("/terms-of-service", response_class=HTMLResponse)
async def terms_of_service(request: Request):
    return _resp(
        "terms_of_service.html",
        _ctx(
            request,
            page_title="Terms of Service — ScriptDrop",
            meta_description="ScriptDrop terms of service: no liability, no uptime guarantee, no refund guarantee. Use ScriptDrop at your own risk. Read before using the service.",
            canonical_url=f"{BASE_URL}/terms-of-service",
        ),
    )