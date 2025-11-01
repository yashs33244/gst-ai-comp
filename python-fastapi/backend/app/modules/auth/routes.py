"""Authentication routes."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr
from fastapi.responses import JSONResponse, RedirectResponse
from app.lib.database import get_db
from app.lib.logger import get_logger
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

logger = get_logger(__name__)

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
    from app.lib.redis_client import get_redis
    import json
    import asyncio
    
    client = _get_google_client()
    redirect_hint: str | None = None
    redis = await get_redis()
    
    # Use state+code as unique identifier for this exact callback
    callback_id = f"{state}:{code[:20]}"
    callback_cache_key = f"oauth:google:callback:{callback_id}"
    callback_lock_key = f"oauth:google:lock:{callback_id}"
    
    # Check if we already processed this exact callback
    cached_result = await redis.get(callback_cache_key)
    if cached_result:
        logger.info("returning_cached_oauth_result", state=state[:16])
        result_data = json.loads(cached_result)
        success_url = client.build_success_redirect(
            result_data.get("redirect_to"),
            {
                "access_token": result_data["access_token"],
                "refresh_token": result_data["refresh_token"],
                "user_id": result_data["user_id"],
            },
        )
        return RedirectResponse(success_url, status_code=status.HTTP_302_FOUND)
    
    # Try to acquire lock (using SET NX - set if not exists)
    lock_acquired = await redis.set(callback_lock_key, "processing", nx=True, ex=10)
    
    if not lock_acquired:
        # Another request is already processing this callback
        # Wait for it to complete and check for cached result
        logger.info("waiting_for_concurrent_oauth_processing", state=state[:16])
        for attempt in range(20):  # Wait up to 10 seconds (20 * 0.5s)
            await asyncio.sleep(0.5)
            cached_result = await redis.get(callback_cache_key)
            if cached_result:
                logger.info("returning_cached_oauth_result_after_wait", state=state[:16], attempt=attempt)
                result_data = json.loads(cached_result)
                success_url = client.build_success_redirect(
                    result_data.get("redirect_to"),
                    {
                        "access_token": result_data["access_token"],
                        "refresh_token": result_data["refresh_token"],
                        "user_id": result_data["user_id"],
                    },
                )
                return RedirectResponse(success_url, status_code=status.HTTP_302_FOUND)
        
        # Timeout waiting for the other request
        logger.error("timeout_waiting_for_oauth_processing", state=state[:16])
        redirect_url = client.build_error_redirect(redirect_hint, "OAuth processing timeout")
        return RedirectResponse(redirect_url, status_code=status.HTTP_302_FOUND)

    # We have the lock, proceed with OAuth processing
    try:
        logger.info("processing_oauth_with_lock", state=state[:16])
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
        
        # Cache the successful result for duplicate requests
        result_to_cache = {
            "access_token": result["access_token"],
            "refresh_token": result["refresh_token"],
            "user_id": result["user"]["id"],
            "redirect_to": redirect_hint
        }
        await redis.set(callback_cache_key, json.dumps(result_to_cache), ex=60)
        logger.info("cached_oauth_result", state=state[:16])
        
        # Release lock
        await redis.delete(callback_lock_key)
        
        success_url = client.build_success_redirect(
            redirect_hint,
            {
                "access_token": result["access_token"],
                "refresh_token": result["refresh_token"],
                "user_id": result["user"]["id"],
            },
        )
        return RedirectResponse(success_url, status_code=status.HTTP_302_FOUND)
        
    except GoogleOAuthStateError as exc:
        await redis.delete(callback_lock_key)
        redirect_url = client.build_error_redirect(redirect_hint, str(exc))
        return RedirectResponse(redirect_url, status_code=status.HTTP_302_FOUND)
    except GoogleOAuthExchangeError as exc:
        await redis.delete(callback_lock_key)
        redirect_url = client.build_error_redirect(redirect_hint, str(exc))
        return RedirectResponse(redirect_url, status_code=status.HTTP_302_FOUND)
    except GoogleOAuthError as exc:
        await redis.delete(callback_lock_key)
        redirect_url = client.build_error_redirect(redirect_hint, str(exc))
        return RedirectResponse(redirect_url, status_code=status.HTTP_302_FOUND)
    except HTTPException as exc:
        await redis.delete(callback_lock_key)
        redirect_url = client.build_error_redirect(redirect_hint, exc.detail)
        return RedirectResponse(redirect_url, status_code=status.HTTP_302_FOUND)
    except Exception as exc:
        # Catch any unexpected errors and release lock
        await redis.delete(callback_lock_key)
        logger.error("unexpected_oauth_error", state=state[:16], error=str(exc))
        redirect_url = client.build_error_redirect(redirect_hint, "OAuth processing failed")
        return RedirectResponse(redirect_url, status_code=status.HTTP_302_FOUND)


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
    from app.lib.redis_client import get_redis
    
    # Check Redis
    redis_status = "ok"
    try:
        redis = await get_redis()
        await redis.set("health:check", "ok", ex=10)
        test_val = await redis.get("health:check")
        if test_val != "ok":
            redis_status = "error"
    except Exception as e:
        redis_status = f"error: {str(e)}"
    
    return {
        "status": "ok",
        "redis": redis_status
    }

