# Crypto Price WebSocket App

A FastAPI app streaming Binance BTC/USDT and ETH/USDT prices over WebSocket and caching latest prices in Redis.

## Run locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Docker

```bash
docker compose up --build
```

- App: http://localhost:8000
- WebSocket: ws://localhost:8000/ws
- REST: http://localhost:8000/price/btcusdt

## Env
- REDIS_URL (default: redis://localhost:6379, in compose uses redis://redis:6379)


