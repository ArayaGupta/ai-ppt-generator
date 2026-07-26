from __future__ import annotations

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from passlib.context import CryptContext

from app.core.config import Settings

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return password_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return password_context.verify(password, password_hash)


def create_token(subject: str, token_type: str, expires_delta: timedelta, settings: Settings) -> tuple[str, str, datetime]:
    expires_at = datetime.now(UTC) + expires_delta
    token_id = secrets.token_urlsafe(24)
    payload: dict[str, Any] = {"sub": subject, "type": token_type, "jti": token_id, "exp": expires_at, "iat": datetime.now(UTC)}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm), token_id, expires_at


def decode_token(token: str, expected_type: str, settings: Settings) -> dict[str, Any]:
    payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
    if payload.get("type") != expected_type or not payload.get("sub") or not payload.get("jti"):
        raise jwt.InvalidTokenError("Invalid token claims")
    return payload


def digest_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

