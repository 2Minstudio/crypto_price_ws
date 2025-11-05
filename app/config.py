import os
import redis.asyncio as redis

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
BINANCE_WS_BASE = os.getenv("BINANCE_WS_BASE", "wss://stream.binance.com:9443")
MAX_WS_CONNECTIONS = int(os.getenv("MAX_WS_CONNECTIONS", "2"))

# Global Redis client
_redis_client: redis.Redis | None = None

async def init_redis(max_connections: int = 5) -> None:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(
            REDIS_URL,
            decode_responses=True,
            max_connections=max_connections,
            socket_timeout=5,
            retry_on_timeout=True,
        )
        print(f"Redis initialized: {REDIS_URL}")

async def get_redis() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        await init_redis()
    return _redis_client

async def close_redis() -> None:
    global _redis_client
    if _redis_client is not None:
        try:
            await _redis_client.close()
            print("Redis connection closed.")
        finally:
            _redis_client = None
