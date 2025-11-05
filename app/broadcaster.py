from fastapi import WebSocket


def create_broadcaster():
    active_clients = set()

    async def register(ws: WebSocket):
        await ws.accept()
        active_clients.add(ws)

    async def unregister(ws: WebSocket):
        active_clients.remove(ws)

    async def broadcast(message: dict):
        disconnected = []
        for ws in active_clients:
            try:
                await ws.send_json(message)
            except Exception:
                disconnected.append(ws)
        for ws in disconnected:
            await unregister(ws)

    return register, unregister, broadcast


