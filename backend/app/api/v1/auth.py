from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Cookie, Response, status

from app.api.dependencies import AuthServiceDependency
from app.core.exceptions import AuthenticationError
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])
RefreshCookie = Annotated[str | None, Cookie(alias="refresh_token")]


def set_refresh_cookie(response: Response, token: str, max_age: int, secure: bool) -> None:
    response.set_cookie(key="refresh_token", value=token, httponly=True, secure=secure, samesite="lax", max_age=max_age, path="/api/v1/auth")


@router.post("/register", response_model=ApiResponse[UserResponse], status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, service: AuthServiceDependency) -> ApiResponse[UserResponse]:
    user = await service.register(payload.email, payload.password, payload.full_name)
    return ApiResponse(data=UserResponse.model_validate(user))


@router.post("/login", response_model=ApiResponse[TokenResponse])
async def login(payload: LoginRequest, response: Response, service: AuthServiceDependency) -> ApiResponse[TokenResponse]:
    user = await service.authenticate(payload.email, payload.password)
    access_token, refresh_token, _ = await service.issue_tokens(user)
    set_refresh_cookie(response, refresh_token, service.settings.refresh_token_expire_days * 86400, service.settings.app_env == "production")
    return ApiResponse(data=TokenResponse(access_token=access_token, expires_in=service.settings.access_token_expire_minutes * 60, user=UserResponse.model_validate(user)))


@router.post("/refresh", response_model=ApiResponse[TokenResponse])
async def refresh(response: Response, refresh_token: RefreshCookie, service: AuthServiceDependency) -> ApiResponse[TokenResponse]:
    if not refresh_token:
        raise AuthenticationError("Refresh token is required.")
    access_token, next_refresh_token, _, user = await service.refresh(refresh_token)
    set_refresh_cookie(response, next_refresh_token, service.settings.refresh_token_expire_days * 86400, service.settings.app_env == "production")
    return ApiResponse(data=TokenResponse(access_token=access_token, expires_in=service.settings.access_token_expire_minutes * 60, user=UserResponse.model_validate(user)))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response, refresh_token: RefreshCookie, service: AuthServiceDependency) -> Response:
    await service.logout(refresh_token)
    response.delete_cookie("refresh_token", path="/api/v1/auth")
    return response
