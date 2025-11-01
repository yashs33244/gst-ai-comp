"""User management routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr
from typing import Optional
from app.lib.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.modules.auth.utils import hash_password, verify_password
from datetime import datetime

router = APIRouter(prefix="/users", tags=["users"])


class UpdateProfileRequest(BaseModel):
    """Update profile request model."""
    name: Optional[str] = None
    full_name: Optional[str] = None
    bio: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    """Change password request model."""
    current_password: str
    new_password: str


class ChangeEmailRequest(BaseModel):
    """Change email request model."""
    new_email: EmailStr
    password: str


class DeleteAccountRequest(BaseModel):
    """Delete account request model."""
    password: str


@router.get("/profile")
async def get_user_profile(user: User = Depends(get_current_user)):
    """Get detailed user profile."""
    return {
        "id": str(user.id),
        "email": user.email,
        "name": user.full_name or user.email.split('@')[0],
        "full_name": user.full_name,
        "avatar": user.avatar_url,
        "avatar_url": user.avatar_url,
        "bio": "",  # Add bio field to User model if needed
        "phone": "",  # Add phone field to User model if needed
        "email_verified": user.email_verified,
        "emailVerified": user.email_verified,
        "two_factor_enabled": user.two_factor_enabled,
        "twoFactorEnabled": user.two_factor_enabled,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "createdAt": user.created_at.isoformat() if user.created_at else None,
        "updated_at": user.updated_at.isoformat() if user.updated_at else None,
        "updatedAt": user.updated_at.isoformat() if user.updated_at else None,
    }


@router.put("/profile")
@router.patch("/profile")
async def update_user_profile(
    data: UpdateProfileRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update user profile."""
    
    if data.name is not None or data.full_name is not None:
        user.full_name = data.full_name or data.name
    
    if data.avatar_url is not None:
        user.avatar_url = data.avatar_url
    
    user.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(user)
    
    return {
        "id": str(user.id),
        "email": user.email,
        "name": user.full_name or user.email.split('@')[0],
        "full_name": user.full_name,
        "avatar": user.avatar_url,
        "avatar_url": user.avatar_url,
        "bio": data.bio or "",
        "phone": data.phone or "",
        "email_verified": user.email_verified,
        "emailVerified": user.email_verified,
        "two_factor_enabled": user.two_factor_enabled,
        "twoFactorEnabled": user.two_factor_enabled,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "createdAt": user.created_at.isoformat() if user.created_at else None,
        "updated_at": user.updated_at.isoformat() if user.updated_at else None,
        "updatedAt": user.updated_at.isoformat() if user.updated_at else None,
    }


@router.post("/change-password")
async def change_password(
    data: ChangePasswordRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Change user password."""
    
    # Check if user has a password (not OAuth-only)
    if not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot change password for OAuth-only accounts",
        )
    
    # Verify current password
    if not verify_password(data.current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect",
        )
    
    # Update password
    user.password_hash = hash_password(data.new_password)
    user.updated_at = datetime.utcnow()
    
    await db.commit()
    
    return {"message": "Password changed successfully"}


@router.post("/change-email")
async def change_email(
    data: ChangeEmailRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Change user email (requires password verification)."""
    
    # Check if user has a password (not OAuth-only)
    if not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot verify password for OAuth-only accounts. Please use a different method.",
        )
    
    # Verify password
    if not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Password is incorrect",
        )
    
    # Check if new email is already in use
    from sqlalchemy import select as sql_select
    result = await db.execute(
        sql_select(User).where(User.email == data.new_email)
    )
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already in use",
        )
    
    # Update email and mark as unverified
    user.email = data.new_email
    user.email_verified = False
    user.updated_at = datetime.utcnow()
    
    await db.commit()
    
    # TODO: Send verification email
    
    return {
        "message": "Email changed successfully. Please verify your new email address.",
        "email": user.email,
    }


@router.delete("/account")
async def delete_account(
    data: DeleteAccountRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete user account (requires password verification for security)."""
    
    # For OAuth-only accounts, skip password verification
    if user.password_hash:
        if not verify_password(data.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Password is incorrect",
            )
    
    # Delete user (cascade will handle related records)
    await db.delete(user)
    await db.commit()
    
    return {"message": "Account deleted successfully"}


@router.get("/dashboard/stats")
async def get_dashboard_stats(user: User = Depends(get_current_user)):
    """Get dashboard statistics for the user."""
    
    account_age_days = (datetime.utcnow() - user.created_at).days if user.created_at else 0
    
    return {
        "account_status": "active" if not user.locked else "locked",
        "email_verified": user.email_verified,
        "two_factor_enabled": user.two_factor_enabled,
        "account_age_days": account_age_days,
        "last_login": user.updated_at.isoformat() if user.updated_at else None,
        "total_sessions": 0,  # TODO: Implement session tracking
        "total_logins": 0,  # TODO: Implement login tracking
    }


@router.get("/settings")
async def get_user_settings(user: User = Depends(get_current_user)):
    """Get user settings."""
    
    return {
        "id": str(user.id),
        "email": user.email,
        "email_verified": user.email_verified,
        "two_factor_enabled": user.two_factor_enabled,
        "notifications": {
            "email_notifications": True,  # TODO: Add to User model
            "security_alerts": True,
            "product_updates": False,
        },
        "privacy": {
            "profile_visibility": "private",  # TODO: Add to User model
            "show_email": False,
        },
        "security": {
            "password_set": user.password_hash is not None,
            "last_password_change": user.updated_at.isoformat() if user.updated_at else None,
            "active_sessions": 1,  # TODO: Implement session tracking
        },
    }

