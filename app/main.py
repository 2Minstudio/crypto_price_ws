import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from .binance_listener import start_binance_listener
from .broadcaster import create_broadcaster
from .cache import cache_price, fetch_cached_price
from .config import init_redis, close_redis, get_redis, MAX_WS_CONNECTIONS

register, unregister, broadcast, get_active_count = create_broadcaster()
queue = asyncio.Queue(maxsize=100)
symbols = ["btcusdt", "ethusdt", "bnbusdt"]


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("App starting...")
    await init_redis()

    async def consume_queue():
        while True:
            msg = await queue.get()
            try:
                await cache_price(msg["symbol"], msg)
                await broadcast(msg)
                await asyncio.sleep(0.05)
            except Exception as e:
                print("Error in consume_queue:", e)

    tasks = [
        asyncio.create_task(start_binance_listener(symbols, queue)),
        asyncio.create_task(consume_queue()),
    ]
    print("Background tasks started.")
    try:
        yield
    finally:
        for t in tasks:
            t.cancel()
        await close_redis()
        print("App shutting down.")


app = FastAPI(title="Crypto Price WebSocket", lifespan=lifespan)

@app.get("/")
async def root():
    return {"status": "alive"}

@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    if get_active_count() >= MAX_WS_CONNECTIONS:
        await ws.close(code=1008)
        return
    params = ws.query_params
    try:
        pairs = params.getlist("pair")
    except Exception:
        single = params.get("pair")
        pairs = [single] if single else []

    subscriptions = None
    if pairs:
        subscriptions = [s.strip().lower() for s in pairs if s and s.strip()]

    await register(ws, subscriptions)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        await unregister(ws)

@app.get("/price/{symbol}")
async def get_price(symbol: str):
    normalized = symbol.lower()
    if normalized not in symbols:
        raise HTTPException(status_code=400, detail=f"Unsupported pair: {symbol}")
    data = await fetch_cached_price(normalized)
    if data is None:
        raise HTTPException(status_code=404, detail=f"No price available yet for {symbol}")
    return data