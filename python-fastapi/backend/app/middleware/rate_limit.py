"""Rate limiting middleware using Redis."""
from fastapi import HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from app.lib.redis_client import redis_client
import time
import os

RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
RATE_LIMIT_WINDOW = int(os.getenv("RATE_LIMIT_WINDOW", "60"))  # seconds


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware."""

    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting for health checks
        if request.url.path in ["/health", "/metrics"]:
            return await call_next(request)
        
        # Get client identifier (IP address)
        client_ip = request.client.host if request.client else "unknown"
        key = f"rate_limit:{client_ip}"
        
        try:
            # Get current count
            current = await redis_client.get(key)
            
            if current is None:
                # First request in window
                await redis_client.setex(key, RATE_LIMIT_WINDOW, "1")
            else:
                count = int(current)
                
                if count >= RATE_LIMIT_REQUESTS:
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail="Rate limit exceeded. Please try again later.",
                        headers={"Retry-After": str(RATE_LIMIT_WINDOW)},
                    )
                
                # Increment counter
                await redis_client.incr(key)
        
        except HTTPException:
            raise
        except Exception:
            # If Redis is down, don't block requests - continue without rate limiting
            pass
        
        # Always call next middleware/route handler
        response = await call_next(request)
        return response

