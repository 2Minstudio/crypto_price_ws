import os
import redis.asyncio as redis

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

_redis_client: redis.Redis | None = None


async def init_redis(max_connections: int = 10) -> None:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(
            REDIS_URL,
            decode_responses=True,
            max_connections=max_connections,
        )


async def get_redis() -> redis.Redis:
    if _redis_client is None:
        await init_redis()
    return _redis_client  # type: ignore[return-value]


async def close_redis() -> None:
    global _redis_client
    if _redis_client is not None:
        await _redis_client.close()
        _redis_client = None
