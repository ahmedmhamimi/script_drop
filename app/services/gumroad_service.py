"""
app/services/gumroad_service.py — Gumroad license key verification.
Returns True/False for key validity. Raises GumroadServiceError only on network failures.
"""

import httpx


class GumroadServiceError(Exception):
    """Raised only on network/transport failures, never on invalid keys."""
    pass


class GumroadService:
    _VERIFY_URL = "https://api.gumroad.com/v2/licenses/verify"

    def __init__(self, access_token: str, product_id: str) -> None:
        self._access_token = access_token
        self._product_id = product_id

    async def verify_key(self, license_key: str) -> bool:
        """
        Returns True if the license key is valid for this product.
        Returns False if invalid/used/expired.
        Raises GumroadServiceError on network failure only.
        Never logs the license key value.
        """
        payload = {
            "product_id": self._product_id,
            "license_key": license_key.strip(),
            "access_token": self._access_token,
        }
        try:
            async with httpx.AsyncClient(timeout=15, verify=True) as client:
                r = await client.post(self._VERIFY_URL, data=payload)
                # Gumroad returns 404 for invalid keys — treat as False, not error
                if r.status_code == 404:
                    return False
                r.raise_for_status()
                data = r.json()
                return bool(data.get("success", False))
        except httpx.HTTPStatusError as e:
            if e.response.status_code in (400, 401, 404):
                return False
            raise GumroadServiceError(
                f"Gumroad HTTP error {e.response.status_code}"
            ) from e
        except httpx.TimeoutException as e:
            raise GumroadServiceError("Gumroad request timed out") from e
        except GumroadServiceError:
            raise
        except Exception as e:
            raise GumroadServiceError(
                f"Gumroad unexpected error: {type(e).__name__}"
            ) from e
