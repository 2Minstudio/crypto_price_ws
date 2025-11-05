# Crypto Price WebSocket App

FastAPI service that streams live crypto prices over WebSocket and exposes a REST endpoint for the latest cached price. Prices are sourced from Binance and cached in Redis.

## Run locally

```bash
# from repo root or this folder
cd crypto_price_ws

# create and activate venv
python3 -m venv .venv
source .venv/bin/activate

# install deps
pip install -r requirements.txt

# run server
uvicorn app.main:app --reload
```

## Docker

```bash
docker compose up --build
```

- App: http://localhost:8000
- WebSocket: ws://localhost:8000/ws
- REST: http://localhost:8000/price/btcusdt

## Deployed (Render)
- Base URL: https://crypto-price-ws.onrender.com/
- WebSocket:
  - wss://crypto-price-ws.onrender.com/ws
  - wss://crypto-price-ws.onrender.com/ws?pair=btcusdt&pair=ethusdt
- REST:
  - https://crypto-price-ws.onrender.com/price/btcusdt

## Postman collection
- Use this collection to test both WebSocket and REST: [Stackera Postman Collection](https://www.postman.com/api-team-7496/stackera/overview)

## WebSocket usage
- Endpoint: `ws://localhost:8000/ws`
- Subscribe to specific pairs using repeated query params:
  - `ws://localhost:8000/ws?pair=btcusdt&pair=ethusdt`
- If no `pair` is provided, you will receive all supported pairs.
- Currently supported pairs (default): `btcusdt`, `ethusdt`, `bnbusdt`

Examples (both local and deployed):
```text
# Local
ws://localhost:8000/ws
ws://localhost:8000/ws?pair=btcusdt&pair=ethusdt

# Deployed
wss://crypto-price-ws.onrender.com/ws
wss://crypto-price-ws.onrender.com/ws?pair=btcusdt&pair=ethusdt
```

Example message:
```json
{"symbol":"btcusdt","price":"67890.12","change":"0.35","timestamp":"2025-11-05T12:34:56.789012"}
```

Connection limits:
- Configurable via `MAX_WS_CONNECTIONS` (default 2). New connections are closed when the cap is reached.

## Env
- `REDIS_URL` (default: `redis://localhost:6379`, in compose uses `redis://redis:6379`)
- `BINANCE_WS_BASE` (default: `wss://stream.binance.us:9443`)
- `MAX_WS_CONNECTIONS` (default: `2`)

## REST API
- Endpoint: `GET /price/{symbol}`
  - Returns the latest cached price for `symbol`.
  - Error `400` if the pair is unsupported.

Examples (both local and deployed):
```bash
# Local
curl http://localhost:8000/price/btcusdt
curl http://localhost:8000/price/ethusdt

# Deployed
curl https://crypto-price-ws.onrender.com/price/btcusdt
curl https://crypto-price-ws.onrender.com/price/ethusdt
```

## Run tests

```bash
# in project folder
cd crypto_price_ws

# with venv
source .venv/bin/activate  # if you use a venv
pip install -r requirements.txt
pytest -q

# or without venv
python3 -m pip install -r requirements.txt
python3 -m pytest -q
```

## Ideas to improve/optimize

- Redis Pub/Sub for fanout:
  - Use Redis pub/sub (or Redis Streams) to decouple producer, cache, and broadcaster. One task ingests Binance and publishes, multiple app instances subscribe and broadcast.
- Broadcast subscribers abstraction:
  - Track per-symbol subscribers and only push matching messages. Use a dict of symbol -> set[WebSocket] to avoid scanning all connections.
- Resilience:
  - Auto-reconnect Binance with jittered backoff, validate payloads, guard against partial data.
- Horizontal scaling:
  - Run multiple app replicas behind a load balancer, share state via Redis (pub/sub) so all nodes broadcast consistently.


