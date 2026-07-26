from __future__ import annotations

from fastapi import APIRouter
from sqlalchemy import text

from app.api.dependencies import SessionDependency
from app.schemas.common import ApiResponse

router = APIRouter(tags=["System"])


@router.get("/health", response_model=ApiResponse[dict[str, str]])
async def health(session: SessionDependency) -> ApiResponse[dict[str, str]]:
    await session.execute(text("SELECT 1"))
    return ApiResponse(data={"status": "healthy"})

