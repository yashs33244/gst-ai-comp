"""Authentication service."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status
from datetime import datetime, timedelta
from app.models.user import Account, User, Session, VerificationToken, PasswordResetToken
from app.modules.auth.utils import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    generate_token,
    generate_device_id,
)
from app.lib.logger import get_logger
from app.lib.metrics import user_signups_total
import os
from typing import Optional

from app.modules.auth.providers.google import GoogleTokens

logger = get_logger(__name__)

ACCOUNT_LOCKOUT_ATTEMPTS = int(os.getenv("ACCOUNT_LOCKOUT_ATTEMPTS", "5"))
ACCOUNT_LOCKOUT_DURATION_MINUTES = int(os.getenv("ACCOUNT_LOCKOUT_DURATION_MINUTES", "30"))
VERIFICATION_TOKEN_EXPIRE_HOURS = int(os.getenv("VERIFICATION_TOKEN_EXPIRE_HOURS", "24"))
PASSWORD_RESET_TOKEN_EXPIRE_HOURS = int(os.getenv("PASSWORD_RESET_TOKEN_EXPIRE_HOURS", "1"))


class AuthService:
    """Authentication service."""

    @staticmethod
    async def signup(
        db: AsyncSession, email: str, password: str, ip_address: str | None = None
    ) -> dict:
        """Register a new user with email/password."""
        # Check if user exists
        result = await db.execute(select(User).where(User.email == email))
        existing_user = result.scalar_one_or_none()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

        # Create user
        password_hash = hash_password(password)
        user = User(email=email, password_hash=password_hash)
        db.add(user)
        await db.flush()

        # Create verification token
        token = generate_token()
        expires_at = datetime.utcnow() + timedelta(hours=VERIFICATION_TOKEN_EXPIRE_HOURS)
        verification = VerificationToken(email=email, token=token, expires_at=expires_at)
        db.add(verification)

        await db.commit()
        await db.refresh(user)

        user_signups_total.labels(method="email").inc()
        logger.info("user_signup", user_id=user.id, email=email, ip_address=ip_address)

        return {
            "user_id": user.id,
            "email": user.email,
            "verification_token": token,
        }

    @staticmethod
    async def login(
        db: AsyncSession,
        email: str,
        password: str,
        device_id: str | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> dict:
        """Login with email/password."""
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user or not user.password_hash:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
            )

        # Check if account is locked
        if user.locked and user.locked_until:
            if datetime.utcnow() < user.locked_until:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Account is locked. Try again later.",
                )
            else:
                # Unlock account
                user.locked = False
                user.locked_until = None
                user.failed_login_attempts = 0

        # Verify password
        if not verify_password(password, user.password_hash):
            # Increment failed attempts
            user.failed_login_attempts += 1

            if user.failed_login_attempts >= ACCOUNT_LOCKOUT_ATTEMPTS:
                user.locked = True
                user.locked_until = datetime.utcnow() + timedelta(
                    minutes=ACCOUNT_LOCKOUT_DURATION_MINUTES
                )
                await db.commit()
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Account locked due to too many failed login attempts",
                )

            await db.commit()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
            )

        # Reset failed attempts on successful login
        user.failed_login_attempts = 0

        # Check 2FA
        if user.two_factor_enabled:
            await db.commit()
            return {
                "requires_2fa": True,
                "user_id": user.id,
            }

        # Create session
        access_token = create_access_token({"sub": user.id, "email": user.email})
        refresh_token = create_refresh_token({"sub": user.id})

        session = Session(
            user_id=user.id,
            refresh_token=refresh_token,
            device_id=device_id or generate_device_id(),
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=datetime.utcnow() + timedelta(days=7),
        )
        db.add(session)
        await db.commit()

        logger.info("user_login", user_id=user.id, email=email, ip_address=ip_address)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "email": user.email,
                "email_verified": user.email_verified,
            },
        }

    @staticmethod
    async def verify_email(db: AsyncSession, token: str) -> dict:
        """Verify email with token."""
        result = await db.execute(select(VerificationToken).where(VerificationToken.token == token))
        verification = result.scalar_one_or_none()

        if not verification:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid verification token",
            )

        if datetime.utcnow() > verification.expires_at:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Verification token expired",
            )

        # Update user
        result = await db.execute(select(User).where(User.email == verification.email))
        user = result.scalar_one_or_none()

        if user:
            user.email_verified = True

        # Delete token
        await db.delete(verification)
        await db.commit()

        logger.info("email_verified", email=verification.email)

        return {"message": "Email verified successfully"}

    @staticmethod
    async def forgot_password(db: AsyncSession, email: str) -> dict:
        """Request password reset."""
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user:
            # Don't reveal if user exists
            return {"message": "If the email exists, a reset link will be sent"}

        # Create reset token
        token = generate_token()
        expires_at = datetime.utcnow() + timedelta(hours=PASSWORD_RESET_TOKEN_EXPIRE_HOURS)
        reset_token = PasswordResetToken(user_id=user.id, token=token, expires_at=expires_at)
        db.add(reset_token)
        await db.commit()

        logger.info("password_reset_requested", user_id=user.id, email=email)

        return {"message": "If the email exists, a reset link will be sent", "token": token}

    @staticmethod
    async def reset_password(db: AsyncSession, token: str, new_password: str) -> dict:
        """Reset password with token."""
        result = await db.execute(
            select(PasswordResetToken).where(PasswordResetToken.token == token)
        )
        reset_token = result.scalar_one_or_none()

        if not reset_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid reset token",
            )

        if datetime.utcnow() > reset_token.expires_at:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reset token expired",
            )

        # Update password
        result = await db.execute(select(User).where(User.id == reset_token.user_id))
        user = result.scalar_one_or_none()

        if user:
            user.password_hash = hash_password(new_password)
            user.failed_login_attempts = 0
            user.locked = False
            user.locked_until = None

        # Delete token
        await db.delete(reset_token)
        await db.commit()

        logger.info("password_reset", user_id=user.id if user else None)

        return {"message": "Password reset successfully"}

    @staticmethod
    async def oauth_login(
        db: AsyncSession,
        *,
        provider: str,
        provider_account_id: str,
        email: str,
        email_verified: bool,
        full_name: Optional[str],
        avatar_url: Optional[str],
        tokens: GoogleTokens,
    ) -> dict:
        """Authenticate or register a user via an OAuth provider."""

        account_result = await db.execute(
            select(Account)
            .options(selectinload(Account.user))
            .where(
                Account.provider == provider,
                Account.provider_account_id == provider_account_id,
            )
        )
        account = account_result.scalar_one_or_none()
        user: Optional[User] = None
        new_user = False

        if account:
            account.access_token = tokens.access_token
            account.refresh_token = tokens.refresh_token
            account.expires_at = tokens.expires_at
            account.scope = tokens.scope
            account.token_type = tokens.token_type
            account.id_token = tokens.id_token

            user = account.user
            if user is None:
                user_result = await db.execute(select(User).where(User.id == account.user_id))
                user = user_result.scalar_one_or_none()
            
            # Update profile information on login
            if user and full_name and not user.full_name:
                user.full_name = full_name
            if user and avatar_url and not user.avatar_url:
                user.avatar_url = avatar_url
            if user and email_verified and not user.email_verified:
                user.email_verified = True
        else:
            user_result = await db.execute(select(User).where(User.email == email))
            user = user_result.scalar_one_or_none()

            if user is None:
                user = User(
                    email=email,
                    email_verified=email_verified,
                    password_hash=None,
                    full_name=full_name,
                    avatar_url=avatar_url,
                )
                db.add(user)
                await db.flush()
                new_user = True
            else:
                if email_verified and not user.email_verified:
                    user.email_verified = True
                if full_name and not user.full_name:
                    user.full_name = full_name
                if avatar_url and not user.avatar_url:
                    user.avatar_url = avatar_url

            account = Account(
                user_id=user.id,
                provider=provider,
                provider_account_id=provider_account_id,
                refresh_token=tokens.refresh_token,
                access_token=tokens.access_token,
                expires_at=tokens.expires_at,
                token_type=tokens.token_type,
                scope=tokens.scope,
                id_token=tokens.id_token,
            )
            db.add(account)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="User account could not be retrieved",
            )

        if user.locked:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is locked",
            )

        access_token = create_access_token({"sub": user.id, "email": user.email})
        refresh_token = create_refresh_token({"sub": user.id})

        session = Session(
            user_id=user.id,
            refresh_token=refresh_token,
            device_id=generate_device_id(),
            expires_at=datetime.utcnow() + timedelta(days=7),
        )
        db.add(session)

        await db.commit()

        if new_user:
            user_signups_total.labels(method=provider).inc()
            logger.info("user_signup", user_id=user.id, email=email, provider=provider)
        else:
            logger.info("user_login", user_id=user.id, email=email, provider=provider)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "email": user.email,
                "email_verified": user.email_verified,
                "full_name": full_name,
                "avatar_url": avatar_url,
            },
        }

