"""
tests/test_pages_router.py — Integration tests for HTML page routes.
Uses FastAPI TestClient. No real Groq or Gumroad calls.
"""

import os
import pytest
from fastapi.testclient import TestClient

# Set required env vars before importing app
os.environ.setdefault("GROQ_API_KEY", "test-groq-key")
os.environ.setdefault("GUMROAD_ACCESS_TOKEN", "test-gumroad-token")
os.environ.setdefault("GUMROAD_PRODUCT_ID", "test-product-id")
os.environ.setdefault("GUMROAD_PRODUCT_URL", "https://test.gumroad.com/l/test")
os.environ.setdefault("DEBUG", "False")
os.environ.setdefault("ALLOWED_HOSTS", "localhost,testserver")


@pytest.fixture(scope="module")
def client():
    from app.main import app
    with TestClient(app) as c:
        yield c


def test_home_200(client):
    r = client.get("/")
    assert r.status_code == 200


def test_home_has_h1(client):
    r = client.get("/")
    assert "<h1" in r.text


def test_home_has_canonical(client):
    r = client.get("/")
    assert 'rel="canonical"' in r.text


def test_home_has_og_image(client):
    r = client.get("/")
    assert "og:image" in r.text


def test_home_faq_schema(client):
    r = client.get("/")
    assert "FAQPage" in r.text


def test_home_software_schema(client):
    r = client.get("/")
    assert "SoftwareApplication" in r.text


def test_security_csp_header(client):
    r = client.get("/")
    assert "Content-Security-Policy" in r.headers


def test_security_hsts_header(client):
    r = client.get("/")
    assert "Strict-Transport-Security" in r.headers


def test_security_xframe_header(client):
    r = client.get("/")
    assert r.headers.get("X-Frame-Options") == "DENY"


def test_sitemap_returns_xml(client):
    r = client.get("/sitemap.xml")
    assert r.status_code == 200
    assert "application/xml" in r.headers.get("content-type", "")
    assert "scriptdrop.vamimi.com" in r.text
    assert "<url>" in r.text


def test_robots_txt(client):
    r = client.get("/robots.txt")
    assert r.status_code == 200
    assert "Sitemap:" in r.text
    assert "Disallow: /api/" in r.text


@pytest.mark.parametrize("path", [
    "/how-it-works",
    "/features",
    "/faq",
    "/blog",
    "/about",
    "/privacy-policy",
    "/terms-of-service",
])
def test_all_static_pages_200(client, path):
    r = client.get(path)
    assert r.status_code == 200, f"Expected 200 for {path}, got {r.status_code}"


def test_faq_has_faqpage_schema(client):
    r = client.get("/faq")
    assert "FAQPage" in r.text


def test_faq_has_multiple_questions(client):
    r = client.get("/faq")
    # Count <details> elements — each is a Q&A
    count = r.text.count("<details")
    assert count >= 10, f"Expected at least 10 FAQ items, found {count}"
