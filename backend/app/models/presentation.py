from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, UUIDTimestampMixin

if TYPE_CHECKING:
    from app.models.user import User


class Presentation(UUIDTimestampMixin, Base):
    __tablename__ = "presentations"

    owner_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(250), nullable=False)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="draft", nullable=False, index=True)
    theme_id: Mapped[UUID | None] = mapped_column(nullable=True)
    generated_file_path: Mapped[str | None] = mapped_column(String(2048))
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    owner: Mapped[User] = relationship(back_populates="presentations")
    slides: Mapped[list[Slide]] = relationship(back_populates="presentation", cascade="all, delete-orphan", order_by="Slide.position")
    blueprint: Mapped[PresentationBlueprint | None] = relationship(back_populates="presentation", uselist=False, cascade="all, delete-orphan")


class PresentationBlueprint(UUIDTimestampMixin, Base):
    __tablename__ = "presentation_blueprints"

    presentation_id: Mapped[UUID] = mapped_column(ForeignKey("presentations.id", ondelete="CASCADE"), unique=True, nullable=False)
    blueprint: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    presentation: Mapped[Presentation] = relationship(back_populates="blueprint")


class Slide(UUIDTimestampMixin, Base):
    __tablename__ = "slides"

    presentation_id: Mapped[UUID] = mapped_column(ForeignKey("presentations.id", ondelete="CASCADE"), nullable=False, index=True)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    content: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    speaker_notes: Mapped[str | None] = mapped_column(Text)
    layout_type: Mapped[str] = mapped_column(String(64), default="content", nullable=False)
    presentation: Mapped[Presentation] = relationship(back_populates="slides")
