"""
tests/test_api_router.py — Integration tests for /api/teaser and /api/generate.
All Groq and Gumroad HTTP calls are mocked.
"""

import os
import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient

os.environ.setdefault("GROQ_API_KEY", "test-groq-key")
os.environ.setdefault("GUMROAD_ACCESS_TOKEN", "test-gumroad-token")
os.environ.setdefault("GUMROAD_PRODUCT_ID", "test-product-id")
os.environ.setdefault("GUMROAD_PRODUCT_URL", "https://test.gumroad.com/l/test")
os.environ.setdefault("DEBUG", "False")
os.environ.setdefault("ALLOWED_HOSTS", "localhost,testserver")


VALID_TEASER_BODY = {
    "topic": "How to grow on YouTube with zero subscribers",
    "tone": "educational",
    "duration_minutes": 10,
    "niche": "YouTube growth",
}

VALID_GENERATE_BODY = {
    "topic": "How to grow on YouTube with zero subscribers",
    "tone": "educational",
    "duration_minutes": 10,
    "niche": "YouTube growth",
    "hook_style": "question",
    "cta_goal": "subscribe",
    "license_key": "ABCD-1234-EFGH-5678",
}

MOCK_TEASER_RESPONSE = {"hook": "What if you could grow to 1,000 subscribers in 30 days?", "lines": ["Here is line one.", "Here is line two."]}
MOCK_SCRIPT_RESPONSE = {"script": "[HOOK]\nHook here.\n\n[INTRO]\nIntro here.\n\n[CTA]\nSubscribe!", "word_count": 120, "estimated_minutes": 0.9}


@pytest.fixture(scope="module")
def client():
    from app.main import app
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


def _mock_groq_teaser():
    return patch(
        "app.services.groq_service.GroqService.generate_teaser",
        new=AsyncMock(return_value=MOCK_TEASER_RESPONSE),
    )

def _mock_groq_script():
    return patch(
        "app.services.groq_service.GroqService.generate_full_script",
        new=AsyncMock(return_value=MOCK_SCRIPT_RESPONSE),
    )

def _mock_gumroad(valid: bool = True):
    return patch(
        "app.services.gumroad_service.GumroadService.verify_key",
        new=AsyncMock(return_value=valid),
    )


def test_teaser_valid_returns_200(client):
    with _mock_groq_teaser():
        r = client.post("/api/teaser", json=VALID_TEASER_BODY)
    assert r.status_code == 200
    data = r.json()
    assert "hook" in data
    assert "lines" in data
    assert len(data["lines"]) == 2


def test_teaser_missing_topic_returns_422(client):
    body = {**VALID_TEASER_BODY}
    del body["topic"]
    r = client.post("/api/teaser", json=body)
    assert r.status_code == 422


def test_teaser_topic_too_short_returns_422(client):
    body = {**VALID_TEASER_BODY, "topic": "ab"}  # min 3 chars
    r = client.post("/api/teaser", json=body)
    assert r.status_code == 422


def test_teaser_invalid_tone_returns_422(client):
    body = {**VALID_TEASER_BODY, "tone": "aggressive"}
    r = client.post("/api/teaser", json=body)
    assert r.status_code == 422


def test_generate_invalid_key_returns_402(client):
    with _mock_gumroad(valid=False):
        r = client.post("/api/generate", json=VALID_GENERATE_BODY)
    assert r.status_code == 402


def test_generate_valid_key_returns_200(client):
    with _mock_gumroad(valid=True), _mock_groq_script():
        r = client.post("/api/generate", json=VALID_GENERATE_BODY)
    assert r.status_code == 200
    data = r.json()
    assert "script" in data
    assert "word_count" in data
    assert "estimated_minutes" in data


def test_generate_groq_failure_returns_503(client):
    from app.services.groq_service import GroqServiceError
    with _mock_gumroad(valid=True):
        with patch(
            "app.services.groq_service.GroqService.generate_full_script",
            new=AsyncMock(side_effect=GroqServiceError("Groq failed")),
        ):
            r = client.post("/api/generate", json=VALID_GENERATE_BODY)
    assert r.status_code == 503


def test_generate_no_traceback_in_response(client):
    from app.services.groq_service import GroqServiceError
    with _mock_gumroad(valid=True):
        with patch(
            "app.services.groq_service.GroqService.generate_full_script",
            new=AsyncMock(side_effect=GroqServiceError("Groq failed")),
        ):
            r = client.post("/api/generate", json=VALID_GENERATE_BODY)
    assert "Traceback" not in r.text
    assert "test-groq-key" not in r.text


def test_generate_missing_license_key_returns_422(client):
    body = {**VALID_GENERATE_BODY}
    del body["license_key"]
    r = client.post("/api/generate", json=body)
    assert r.status_code == 422


def test_generate_short_license_key_returns_422(client):
    body = {**VALID_GENERATE_BODY, "license_key": "short"}
    r = client.post("/api/generate", json=body)
    assert r.status_code == 422
