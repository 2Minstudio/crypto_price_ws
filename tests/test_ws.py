import pytest
from starlette.websockets import WebSocketDisconnect
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_ws_connect_all_pairs():
    with client.websocket_connect("/ws") as ws:
        # Connection should open successfully, no need to receive.
        ws.send_text("ping")


def test_ws_connect_filtered_pairs():
    with client.websocket_connect("/ws?pair=btcusdt&pair=ethusdt") as ws:
        ws.send_text("ping")


def test_ws_connection_limit_reached():
    # Open up to the configured limit (default 2), then ensure next connection is rejected
    with client.websocket_connect("/ws") as ws1:
        with client.websocket_connect("/ws") as ws2:
            with pytest.raises(WebSocketDisconnect):
                with client.websocket_connect("/ws"):
                    pass

