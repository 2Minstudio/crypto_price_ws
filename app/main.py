import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from .binance_listener import start_binance_listener
from .broadcaster import create_broadcaster
from .cache import cache_price, fetch_cached_price
from .config import init_redis, close_redis, get_redis

app = FastAPI(title="Crypto Price WebSocket")
register, unregister, broadcast = create_broadcaster()
queue = asyncio.Queue(maxsize=100)
symbols = ["btcusdt", "ethusdt"]

@app.on_event("startup")
async def startup():
    print("App starting...")

    await init_redis()

    async def consume_queue():
        redis = await get_redis()
        while True:
            msg = await queue.get()
            try:
                await cache_price(msg["symbol"], msg)
                await broadcast(msg)
                # slight delay to prevent Redis connection flooding
                await asyncio.sleep(0.05)
            except Exception as e:
                print("Error in consume_queue:", e)

    asyncio.create_task(start_binance_listener(symbols, queue))
    asyncio.create_task(consume_queue())
    print("Background tasks started.")

@app.on_event("shutdown")
async def shutdown():
    await close_redis()
    print("App shutting down.")

@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await register(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        await unregister(ws)

@app.get("/price/{symbol}")
async def get_price(symbol: str):
    return await fetch_cached_price(symbol.lower())