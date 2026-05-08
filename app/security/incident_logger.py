"""
app/security/incident_logger.py — Non-blocking security incident logger.
Writes structured JSON to stdout. Never raises to caller.
"""

import asyncio
import json
import sys
from datetime import datetime, timezone
from typing import Optional

from starlette.requests import Request

_REDACT_HEADER_VALUES = {"authorization", "cookie", "x-api-key"}


def _sanitize_headers(headers: dict) -> dict:
    return {
        k: "[REDACTED]" if k.lower() in _REDACT_HEADER_VALUES else v
        for k, v in headers.items()
    }


async def _write_log(record: dict) -> None:
    try:
        line = json.dumps(record, ensure_ascii=False)
        print(line, file=sys.stdout, flush=True)
    except Exception:
        pass


def log_incident(
    event_type: str,
    severity: str,
    request: Request,
    notes: str = "",
    user_id: Optional[str] = None,
) -> None:
    """
    Fire-and-forget security event logger. Never raises.
    event_type: auth_failure | authz_failure | rate_limit_hit | validation_failure |
                suspicious_input | unexpected_exception
    severity: info | warning | critical
    """
    try:
        record = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "event": event_type,
            "sev": severity,
            "ip": request.client.host if request.client else "unknown",
            "ua": request.headers.get("user-agent", "")[:256],
            "method": request.method,
            "path": str(request.url.path),
            "notes": notes[:500],
            "user_id": user_id,
        }
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                asyncio.create_task(_write_log(record))
            else:
                loop.run_until_complete(_write_log(record))
        except RuntimeError:
            print(json.dumps(record), flush=True)
    except Exception:
        pass
