from __future__ import annotations

from fastapi import APIRouter, status

from app.api.dependencies import AuthServiceDependency, CurrentUser
from app.schemas.auth import ChangePasswordRequest, UpdateProfileRequest, UserResponse
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=ApiResponse[UserResponse])
async def get_me(user: CurrentUser) -> ApiResponse[UserResponse]:
    return ApiResponse(data=UserResponse.model_validate(user))


@router.patch("/me", response_model=ApiResponse[UserResponse])
async def update_me(payload: UpdateProfileRequest, user: CurrentUser, service: AuthServiceDependency) -> ApiResponse[UserResponse]:
    updated = await service.update_profile(user, payload.full_name, payload.avatar_url)
    return ApiResponse(data=UserResponse.model_validate(updated))


@router.post("/me/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(payload: ChangePasswordRequest, user: CurrentUser, service: AuthServiceDependency) -> None:
    await service.change_password(user, payload.current_password, payload.new_password)

