from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.user import RefreshSession, User, UserPreferences


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_email(self, email: str) -> User | None:
        result = await self.session.execute(select(User).where(User.email == email.lower()).options(selectinload(User.preferences)))
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: UUID) -> User | None:
        result = await self.session.execute(select(User).where(User.id == user_id).options(selectinload(User.preferences)))
        return result.scalar_one_or_none()

    async def create(self, email: str, password_hash: str, full_name: str) -> User:
        user = User(email=email.lower(), password_hash=password_hash, full_name=full_name, preferences=UserPreferences())
        self.session.add(user)
        await self.session.flush()
        return user

    async def update_profile(self, user: User, full_name: str | None, avatar_url: str | None) -> User:
        if full_name is not None:
            user.full_name = full_name
        if avatar_url is not None:
            user.avatar_url = avatar_url
        await self.session.flush()
        return user

    async def create_refresh_session(self, user_id: UUID, token_id: str, token_digest: str, expires_at: object) -> RefreshSession:
        refresh_session = RefreshSession(user_id=user_id, token_id=token_id, token_digest=token_digest, expires_at=expires_at)
        self.session.add(refresh_session)
        await self.session.flush()
        return refresh_session

    async def get_refresh_session(self, token_id: str) -> RefreshSession | None:
        result = await self.session.execute(select(RefreshSession).where(RefreshSession.token_id == token_id))
        return result.scalar_one_or_none()

