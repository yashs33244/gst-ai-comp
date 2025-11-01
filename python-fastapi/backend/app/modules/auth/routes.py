"""Authentication routes."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr
from fastapi.responses import JSONResponse, RedirectResponse
from app.lib.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.modules.auth.providers.google import (
    GoogleOAuthClient,
    GoogleOAuthConfigurationError,
    GoogleOAuthError,
    GoogleOAuthExchangeError,
    GoogleOAuthStateError,
)
from app.modules.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


class SignupRequest(BaseModel):
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class VerifyEmailRequest(BaseModel):
    token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    password: str


def _get_google_client() -> GoogleOAuthClient:
    try:
        return GoogleOAuthClient()
    except GoogleOAuthConfigurationError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(data: SignupRequest, db: AsyncSession = Depends(get_db)):
    """Register a new user."""
    return await AuthService.signup(db, data.email, data.password)


@router.post("/login")
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Login with email/password."""
    return await AuthService.login(db, data.email, data.password)


@router.post("/verify-email")
async def verify_email(data: VerifyEmailRequest, db: AsyncSession = Depends(get_db)):
    """Verify email with token."""
    return await AuthService.verify_email(db, data.token)


@router.post("/forgot-password")
async def forgot_password(data: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    """Request password reset."""
    return await AuthService.forgot_password(db, data.email)


@router.post("/reset-password")
async def reset_password(data: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    """Reset password with token."""
    return await AuthService.reset_password(db, data.token, data.password)


@router.get("/google")
async def google_oauth_start(
    redirect_to: str | None = Query(None, alias="redirectTo"),
):
    """Begin Google OAuth by returning an authorization URL."""

    client = _get_google_client()
    url, _ = await client.create_authorization_url(redirect_to=redirect_to)
    return JSONResponse({"success": True, "url": url})


@router.get("/google/callback")
async def google_oauth_callback(
    code: str,
    state: str,
    db: AsyncSession = Depends(get_db),
):
    """Handle Google OAuth callback and redirect to frontend."""

    client = _get_google_client()
    redirect_hint: str | None = None

    try:
        tokens, payload = await client.exchange_code(code=code, state=state)
        redirect_hint = payload.get("redirect_to") if isinstance(payload, dict) else None
        profile = await client.fetch_profile(tokens)
        result = await AuthService.oauth_login(
            db,
            provider="google",
            provider_account_id=profile.subject,
            email=profile.email,
            email_verified=profile.email_verified,
            full_name=profile.full_name,
            avatar_url=profile.avatar_url,
            tokens=tokens,
        )
    except GoogleOAuthStateError as exc:
        redirect_url = client.build_error_redirect(redirect_hint, str(exc))
        return RedirectResponse(redirect_url, status_code=status.HTTP_302_FOUND)
    except GoogleOAuthExchangeError as exc:
        redirect_url = client.build_error_redirect(redirect_hint, str(exc))
        return RedirectResponse(redirect_url, status_code=status.HTTP_302_FOUND)
    except GoogleOAuthError as exc:
        redirect_url = client.build_error_redirect(redirect_hint, str(exc))
        return RedirectResponse(redirect_url, status_code=status.HTTP_302_FOUND)
    except HTTPException as exc:
        redirect_url = client.build_error_redirect(redirect_hint, exc.detail)
        return RedirectResponse(redirect_url, status_code=status.HTTP_302_FOUND)

    success_url = client.build_success_redirect(
        redirect_hint,
        {
            "access_token": result["access_token"],
            "refresh_token": result["refresh_token"],
            "user_id": result["user"]["id"],
        },
    )
    return RedirectResponse(success_url, status_code=status.HTTP_302_FOUND)


@router.get("/me")
async def get_profile(user: User = Depends(get_current_user)):
    """Get current user profile."""
    return {
        "id": str(user.id),
        "email": user.email,
        "name": user.full_name or user.email.split('@')[0],
        "full_name": user.full_name,
        "avatar": user.avatar_url,
        "avatar_url": user.avatar_url,
        "email_verified": user.email_verified,
        "emailVerified": user.email_verified,
        "two_factor_enabled": user.two_factor_enabled,
        "twoFactorEnabled": user.two_factor_enabled,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "createdAt": user.created_at.isoformat() if user.created_at else None,
        "updated_at": user.updated_at.isoformat() if user.updated_at else None,
        "updatedAt": user.updated_at.isoformat() if user.updated_at else None,
    }


@router.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}

