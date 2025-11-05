import os
import aioredis


REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")


async def get_redis():
    return await aioredis.from_url(REDIS_URL, decode_responses=True)


