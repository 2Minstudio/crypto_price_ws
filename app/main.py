import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from .binance_listener import start_binance_listener
from .broadcaster import create_broadcaster
from .cache import cache_price, fetch_cached_price
from .config import init_redis, close_redis


app = FastAPI(title="Crypto Price WebSocket")
register, unregister, broadcast = create_broadcaster()
queue = asyncio.Queue()
symbols = ["btcusdt", "ethusdt"]


@app.on_event("startup")
async def startup():
    await init_redis()
    async def consume_queue():
        while True:
            msg = await queue.get()
            await cache_price(msg["symbol"], msg)
            await broadcast(msg)

    asyncio.create_task(start_binance_listener(symbols, queue))
    asyncio.create_task(consume_queue())


@app.on_event("shutdown")
async def shutdown():
    await close_redis()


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


