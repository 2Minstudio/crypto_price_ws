import json
from .config import get_redis


async def cache_price(symbol, data):
    redis = await get_redis()
    await redis.set(f"price:{symbol}", json.dumps(data))


async def fetch_cached_price(symbol):
    redis = await get_redis()
    cached = await redis.get(f"price:{symbol}")
    return json.loads(cached) if cached else None


