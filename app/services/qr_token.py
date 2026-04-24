from __future__ import annotations

import hashlib
import hmac
from datetime import datetime
from uuid import UUID

from app.config import get_settings


settings = get_settings()


def _sign_session_hex(session_hex: str) -> str:
    digest = hmac.new(
        key=settings.jwt_secret.encode("utf-8"),
        msg=session_hex.encode("utf-8"),
        digestmod=hashlib.sha256,
    ).hexdigest()
    return digest[:12]


def create_session_token(session_id: UUID, expires_at: datetime) -> str:
    """
    Create a compact token safe for Telegram deep-link payload limits.
    The signature prevents tampering; expiry is still enforced from the session record.
    """
    _ = expires_at
    session_hex = session_id.hex
    signature = _sign_session_hex(session_hex)
    return f"{session_hex}{signature}"


def create_short_lived_token(session_id: UUID, ttl_seconds: int = 75) -> str:
    _ = ttl_seconds
    return create_session_token(session_id=session_id, expires_at=datetime.utcnow())


def parse_session_token(token: str) -> UUID | None:
    if len(token) < 44:
        return None

    session_hex = token[:32]
    signature = token[32:]
    expected = _sign_session_hex(session_hex)
    if not hmac.compare_digest(signature, expected):
        return None

    try:
        return UUID(hex=session_hex)
    except ValueError:
        return None

