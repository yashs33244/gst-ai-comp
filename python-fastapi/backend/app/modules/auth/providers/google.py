"""Google OAuth 2.0 provider integration."""

from __future__ import annotations

import base64
import hashlib
import json
import secrets
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple

from authlib.integrations.httpx_client import AsyncOAuth2Client
from httpx import HTTPError
from starlette.datastructures import URL

from app.config import settings
from app.lib.logger import get_logger
from app.lib.redis_client import get_redis

logger = get_logger(__name__)


GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"

STATE_REDIS_PREFIX = "oauth:google:state:"
STATE_TTL_SECONDS = 600
STATE_RESULT_CACHE_PREFIX = "oauth:google:result:"
STATE_RESULT_CACHE_TTL = 30  # Cache successful result for 30 seconds to handle duplicate callbacks


class GoogleOAuthError(RuntimeError):
    """Base class for Google OAuth errors."""


class GoogleOAuthConfigurationError(GoogleOAuthError):
    """Raised when Google OAuth is not configured."""


class GoogleOAuthStateError(GoogleOAuthError):
    """Raised when OAuth state validation fails."""


class GoogleOAuthExchangeError(GoogleOAuthError):
    """Raised when exchanging authorization code fails."""


@dataclass(frozen=True, slots=True)
class GoogleTokens:
    """Normalized Google token response."""

    access_token: str
    refresh_token: Optional[str]
    expires_at: Optional[int]
    id_token: Optional[str]
    scope: Optional[str]
    token_type: Optional[str]

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GoogleTokens":
        expires_in = data.get("expires_in")
        expires_at: Optional[int] = None
        if isinstance(expires_in, (int, float)):
            expires_at = int(time.time() + float(expires_in))

        return cls(
            access_token=data["access_token"],
            refresh_token=data.get("refresh_token"),
            expires_at=expires_at,
            id_token=data.get("id_token"),
            scope=data.get("scope"),
            token_type=data.get("token_type"),
        )


@dataclass(frozen=True, slots=True)
class GoogleProfile:
    """Subset of Google user info required by the application."""

    subject: str
    email: str
    email_verified: bool
    full_name: Optional[str]
    avatar_url: Optional[str]

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GoogleProfile":
        email = data.get("email")
        if not email:
            raise GoogleOAuthExchangeError("Google account does not expose an email address")

        return cls(
            subject=data.get("sub") or data.get("id") or email,
            email=email,
            email_verified=bool(data.get("email_verified", False)),
            full_name=data.get("name"),
            avatar_url=data.get("picture"),
        )


def _generate_code_verifier() -> str:
    return secrets.token_urlsafe(64)


def _generate_code_challenge(code_verifier: str) -> str:
    digest = hashlib.sha256(code_verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


class GoogleOAuthClient:
    """Coordinator for Google OAuth flows."""

    def __init__(self) -> None:
        if not settings.google_client_id or not settings.google_client_secret:
            raise GoogleOAuthConfigurationError("Google OAuth is not configured")
        if not settings.google_redirect_uri:
            raise GoogleOAuthConfigurationError("Google redirect URI is not configured")

    @property
    def callback_url(self) -> str:
        return settings.google_redirect_uri

    @property
    def default_frontend_redirect(self) -> URL:
        return URL(settings.frontend_url.rstrip("/") + "/auth/callback")

    async def _store_state(self, state: str, payload: Dict[str, Any]) -> None:
        redis = await get_redis()
        key = f"{STATE_REDIS_PREFIX}{state}"
        await redis.set(key, json.dumps(payload), ex=STATE_TTL_SECONDS)
        logger.info("oauth_state_stored", state=state[:16], key=key, ttl=STATE_TTL_SECONDS)

    async def _consume_state(self, state: str) -> Dict[str, Any]:
        redis = await get_redis()
        key = f"{STATE_REDIS_PREFIX}{state}"
        logger.info("oauth_state_lookup", state=state[:16], key=key)
        
        # Check if we have a cached result from a recent successful callback
        # This handles duplicate callback requests (common with OAuth)
        cache_key = f"{STATE_RESULT_CACHE_PREFIX}{state}"
        cached_result = await redis.get(cache_key)
        if cached_result is not None:
            logger.info("oauth_state_from_cache", state=state[:16])
            try:
                return json.loads(cached_result)
            except json.JSONDecodeError:
                pass  # Fall through to regular flow
        
        payload = await redis.get(key)
        if payload is None:
            logger.error("oauth_state_not_found", state=state[:16])
            raise GoogleOAuthStateError("Invalid or expired OAuth state")
        
        # Delete the state token (one-time use)
        await redis.delete(key)
        
        # Cache the result for a short time to handle duplicate callbacks
        await redis.set(cache_key, payload, ex=STATE_RESULT_CACHE_TTL)
        
        logger.info("oauth_state_consumed", state=state[:16])
        try:
            return json.loads(payload)
        except json.JSONDecodeError as exc:
            raise GoogleOAuthStateError("Corrupted OAuth state payload") from exc

    async def create_authorization_url(self, redirect_to: Optional[str] = None) -> Tuple[str, str]:
        """Generate Google authorization URL and state."""

        state = secrets.token_urlsafe(32)
        code_verifier = _generate_code_verifier()
        code_challenge = _generate_code_challenge(code_verifier)

        await self._store_state(
            state,
            {
                "code_verifier": code_verifier,
                "redirect_to": redirect_to,
            },
        )

        client = self._build_client()
        try:
            url, _ = client.create_authorization_url(
                GOOGLE_AUTH_URL,
                state=state,
                scope="openid email profile",
                code_challenge=code_challenge,
                code_challenge_method="S256",
                access_type="offline",
                prompt="consent",
            )
        finally:
            await client.aclose()

        return url, state

    async def exchange_code(self, code: str, state: str) -> Tuple[GoogleTokens, Dict[str, Any]]:
        """Exchange authorization code for tokens after validating state."""

        payload = await self._consume_state(state)
        code_verifier = payload.get("code_verifier")
        if not code_verifier:
            raise GoogleOAuthStateError("OAuth state missing PKCE verifier")

        client = self._build_client()
        try:
            token_dict = await client.fetch_token(
                GOOGLE_TOKEN_URL,
                code=code,
                code_verifier=code_verifier,
            )
        except HTTPError as exc:
            logger.error("google_oauth_fetch_token_failed", error=str(exc))
            raise GoogleOAuthExchangeError("Failed to exchange authorization code") from exc
        finally:
            await client.aclose()

        tokens = GoogleTokens.from_dict(token_dict)
        return tokens, payload

    async def fetch_profile(self, tokens: GoogleTokens) -> GoogleProfile:
        """Retrieve user profile using Google tokens."""

        client = self._build_client(tokens=tokens)
        try:
            response = await client.get(GOOGLE_USERINFO_URL)
            response.raise_for_status()
        except HTTPError as exc:
            logger.error("google_oauth_userinfo_failed", error=str(exc))
            raise GoogleOAuthExchangeError("Failed to fetch user profile from Google") from exc
        finally:
            await client.aclose()

        return GoogleProfile.from_dict(response.json())

    def build_success_redirect(self, redirect_to: Optional[str], payload: Dict[str, str]) -> str:
        target = URL(redirect_to) if redirect_to else self.default_frontend_redirect
        return str(target.include_query_params(**payload))

    def build_error_redirect(self, redirect_to: Optional[str], message: str) -> str:
        target = URL(redirect_to) if redirect_to else self.default_frontend_redirect
        return str(target.include_query_params(error=message))

    def _build_client(self, tokens: Optional[GoogleTokens] = None) -> AsyncOAuth2Client:
        client_kwargs = {
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "redirect_uri": settings.google_redirect_uri,
        }

        if tokens:
            client_kwargs.update(
                token={
                    "access_token": tokens.access_token,
                    "refresh_token": tokens.refresh_token,
                    "token_type": tokens.token_type,
                }
            )

        return AsyncOAuth2Client(**client_kwargs)


