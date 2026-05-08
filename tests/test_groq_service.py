"""
tests/test_groq_service.py — Unit tests for GroqService.
All Groq HTTP calls are mocked. No real network calls.
"""

import json
import pytest
import httpx
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.groq_service import GroqService, GroqServiceError


def _make_service() -> GroqService:
    return GroqService(api_key="test-key-123", model="llama-3.3-70b-versatile")


def _mock_groq_response(content: str) -> MagicMock:
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": content}}]
    }
    mock_response.raise_for_status = MagicMock()
    return mock_response


@pytest.mark.asyncio
async def test_generate_teaser_returns_hook_and_lines():
    payload = {"hook": "What if everything you knew about sleep was wrong?", "lines": ["Line one here.", "Line two here."]}
    mock_resp = _mock_groq_response(json.dumps(payload))
    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_resp)):
        result = await _make_service().generate_teaser("sleep hacks", "educational", 10, "health")
    assert result["hook"] == payload["hook"]
    assert len(result["lines"]) == 2


@pytest.mark.asyncio
async def test_generate_teaser_invalid_json_raises():
    mock_resp = _mock_groq_response("not valid json at all")
    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_resp)):
        with pytest.raises(GroqServiceError):
            await _make_service().generate_teaser("topic", "educational", 5, "niche")


@pytest.mark.asyncio
async def test_generate_full_script_returns_dict():
    script_text = "[HOOK]\nThis is the hook.\n\n[INTRO]\nIntro here.\n\n[CTA]\nSubscribe now."
    mock_resp = _mock_groq_response(script_text)
    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_resp)):
        result = await _make_service().generate_full_script(
            "YouTube growth", "educational", 10, "creators", "question", "subscribe"
        )
    assert "script" in result
    assert "word_count" in result
    assert "estimated_minutes" in result
    assert result["word_count"] > 0


@pytest.mark.asyncio
async def test_groq_5xx_raises_service_error():
    mock_resp = MagicMock()
    mock_resp.status_code = 500
    mock_resp.raise_for_status.side_effect = httpx.HTTPStatusError(
        "Server Error", request=MagicMock(), response=mock_resp
    )
    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_resp)):
        with pytest.raises(GroqServiceError):
            await _make_service().generate_teaser("topic", "educational", 5, "niche")


@pytest.mark.asyncio
async def test_never_exposes_api_key_in_error():
    mock_resp = _mock_groq_response("invalid json {{")
    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_resp)):
        try:
            await _make_service().generate_teaser("topic", "educational", 5, "niche")
        except GroqServiceError as e:
            assert "test-key-123" not in str(e)
