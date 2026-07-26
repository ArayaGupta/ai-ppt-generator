from datetime import timedelta

from app.core.config import Settings
from app.core.security import create_token, decode_token, hash_password, verify_password


def test_password_hashing_and_access_token() -> None:
    settings = Settings(database_url="sqlite+aiosqlite://", database_url_sync="sqlite://", jwt_secret_key="a" * 32)
    password_hash = hash_password("correct-horse-battery-staple")
    assert verify_password("correct-horse-battery-staple", password_hash)
    token, _, _ = create_token("user-id", "access", timedelta(minutes=5), settings)
    assert decode_token(token, "access", settings)["sub"] == "user-id"

