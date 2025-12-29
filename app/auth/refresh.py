from __future__ import annotations

import base64
import hmac
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from app.config import settings


def generate_refresh_token() -> str:
    # URL-safe random token
    raw = secrets.token_urlsafe(48)
    return raw


def hash_refresh_token(refresh_token: str) -> str:
    # HMAC for stable, non-reversible storage
    key = settings.REFRESH_TOKEN_HMAC_SECRET.encode("utf-8")
    msg = refresh_token.encode("utf-8")
    digest = hmac.new(key, msg, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(digest).decode("utf-8")


def refresh_expires_at() -> datetime:
    return datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
