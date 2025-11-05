from fastapi import WebSocket


def create_broadcaster():
    active_clients = {}

    async def register(ws: WebSocket, subscriptions=None):
        await ws.accept()
        if subscriptions is None:
            active_clients[ws] = None
        else:
            active_clients[ws] = {s.lower() for s in subscriptions if s}

    async def unregister(ws: WebSocket):
        if ws in active_clients:
            del active_clients[ws]

    async def broadcast(message: dict):
        symbol = (message.get("symbol") or "").lower()
        disconnected = []
        for ws, subs in list(active_clients.items()):
            try:
                if subs is None or symbol in subs:
                    await ws.send_json(message)
            except Exception:
                disconnected.append(ws)
        for ws in disconnected:
            await unregister(ws)

    def get_active_count() -> int:
        return len(active_clients)

    return register, unregister, broadcast, get_active_count


