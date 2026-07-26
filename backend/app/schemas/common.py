from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    data: T


class ErrorResponse(BaseModel):
    error: str
    code: str
    details: list[dict[str, object]] | None = None

