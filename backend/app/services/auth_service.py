from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.exceptions import AuthenticationError, ConflictError, NotFoundError
from app.core.security import create_token, decode_token, digest_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self.session = session
        self.repository = UserRepository(session)
        self.settings = settings

    async def register(self, email: str, password: str, full_name: str) -> User:
        if await self.repository.get_by_email(email):
            raise ConflictError("An account with this email address already exists.")
        user = await self.repository.create(email, hash_password(password), full_name.strip())
        await self.session.commit()
        return user

    async def authenticate(self, email: str, password: str) -> User:
        user = await self.repository.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash) or not user.is_active:
            raise AuthenticationError("Invalid email or password.")
        return user

    async def issue_tokens(self, user: User) -> tuple[str, str, datetime]:
        access_token, _, _ = create_token(user.id.hex, "access", timedelta(minutes=self.settings.access_token_expire_minutes), self.settings)
        refresh_token, token_id, expires_at = create_token(user.id.hex, "refresh", timedelta(days=self.settings.refresh_token_expire_days), self.settings)
        await self.repository.create_refresh_session(user.id, token_id, digest_token(refresh_token), expires_at)
        await self.session.commit()
        return access_token, refresh_token, expires_at

    async def refresh(self, refresh_token: str) -> tuple[str, str, datetime, User]:
        try:
            payload = decode_token(refresh_token, "refresh", self.settings)
            user_id = UUID(payload["sub"])
        except (jwt.PyJWTError, ValueError) as error:
            raise AuthenticationError("Invalid refresh token.") from error
        token_session = await self.repository.get_refresh_session(payload["jti"])
        if token_session is None or token_session.revoked_at is not None or token_session.token_digest != digest_token(refresh_token) or token_session.expires_at <= datetime.now(UTC):
            raise AuthenticationError("Refresh token is expired or revoked.")
        token_session.revoked_at = datetime.now(UTC)
        user = await self.repository.get_by_id(user_id)
        if user is None or not user.is_active:
            raise AuthenticationError("Account is unavailable.")
        access, refreshed, expires = await self.issue_tokens(user)
        return access, refreshed, expires, user

    async def logout(self, refresh_token: str | None) -> None:
        if not refresh_token:
            return
        try:
            payload = decode_token(refresh_token, "refresh", self.settings)
        except jwt.PyJWTError:
            return
        token_session = await self.repository.get_refresh_session(payload["jti"])
        if token_session:
            token_session.revoked_at = datetime.now(UTC)
            await self.session.commit()

    async def get_current_user(self, user_id: UUID) -> User:
        user = await self.repository.get_by_id(user_id)
        if user is None or not user.is_active:
            raise NotFoundError("User not found.")
        return user

    async def update_profile(self, user: User, full_name: str | None, avatar_url: str | None) -> User:
        updated = await self.repository.update_profile(user, full_name, avatar_url)
        await self.session.commit()
        return updated

    async def change_password(self, user: User, current_password: str, new_password: str) -> None:
        if not verify_password(current_password, user.password_hash):
            raise AuthenticationError("Current password is incorrect.")
        user.password_hash = hash_password(new_password)
        await self.session.commit()

