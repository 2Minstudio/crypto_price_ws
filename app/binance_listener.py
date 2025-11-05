import aiohttp, asyncio, json
from datetime import datetime


async def start_binance_listener(symbols, queue):
    url = f"wss://stream.binance.com:9443/stream?streams={'/'.join([f'{s}@ticker' for s in symbols])}"
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect(url) as ws:
            async for msg in ws:
                if msg.type == aiohttp.WSMsgType.TEXT:
                    payload = json.loads(msg.data)
                    data = payload.get("data", {})
                    formatted = {
                        "symbol": (data.get("s") or "").lower(),
                        "price": data.get("c"),
                        "change": data.get("P"),
                        "timestamp": datetime.utcnow().isoformat()
                    }
                    await queue.put(formatted)


