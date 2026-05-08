"""
tests/test_gumroad_service.py — Unit tests for GumroadService.
All Gumroad HTTP calls are mocked. No real network calls.
"""

import pytest
import httpx
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.gumroad_service import GumroadService, GumroadServiceError


def _make_service() -> GumroadService:
    return GumroadService(access_token="test-token", product_id="test-product")


def _mock_gumroad_response(success: bool, status_code: int = 200) -> MagicMock:
    mock_resp = MagicMock()
    mock_resp.status_code = status_code
    mock_resp.json.return_value = {"success": success, "purchase": {}}
    if status_code >= 400:
        mock_resp.raise_for_status.side_effect = httpx.HTTPStatusError(
            f"HTTP {status_code}", request=MagicMock(), response=mock_resp
        )
    else:
        mock_resp.raise_for_status = MagicMock()
    return mock_resp


@pytest.mark.asyncio
async def test_valid_key_returns_true():
    mock_resp = _mock_gumroad_response(success=True)
    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_resp)):
        result = await _make_service().verify_key("VALID-KEY-1234-ABCD")
    assert result is True


@pytest.mark.asyncio
async def test_invalid_key_returns_false():
    mock_resp = _mock_gumroad_response(success=False)
    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_resp)):
        result = await _make_service().verify_key("INVALID-KEY-XXXX")
    assert result is False


@pytest.mark.asyncio
async def test_404_returns_false_not_exception():
    mock_resp = _mock_gumroad_response(success=False, status_code=404)
    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_resp)):
        # Should return False, not raise
        result = await _make_service().verify_key("NONEXISTENT-KEY")
    assert result is False


@pytest.mark.asyncio
async def test_network_timeout_raises_service_error():
    with patch(
        "httpx.AsyncClient.post",
        new=AsyncMock(side_effect=httpx.TimeoutException("timeout")),
    ):
        with pytest.raises(GumroadServiceError):
            await _make_service().verify_key("ANY-KEY")


@pytest.mark.asyncio
async def test_license_key_not_in_error_message():
    secret_key = "SECRET-LICENSE-KEY-9999"
    with patch(
        "httpx.AsyncClient.post",
        new=AsyncMock(side_effect=httpx.TimeoutException("timeout")),
    ):
        try:
            await _make_service().verify_key(secret_key)
        except GumroadServiceError as e:
            assert secret_key not in str(e)
