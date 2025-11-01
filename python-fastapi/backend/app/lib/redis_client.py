"""Redis client helpers."""

from __future__ import annotations

from typing import Optional

from redis.asyncio import Redis

from app.config import settings

_redis: Optional[Redis] = None


class RedisClientProxy:
    """Proxy exposing Redis coroutine methods lazily."""

    def __getattr__(self, item):
        async def call(*args, **kwargs):
            client = await get_redis()
            method = getattr(client, item)
            return await method(*args, **kwargs)

        return call


async def get_redis() -> Redis:
    """Return a shared Redis client instance."""

    global _redis
    if _redis is None:
        _redis = Redis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis


async def close_redis() -> None:
    """Close the shared Redis connection."""

    global _redis
    if _redis is not None:
        await _redis.close()
        _redis = None


redis_client = RedisClientProxy()


