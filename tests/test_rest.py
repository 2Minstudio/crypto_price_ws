from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_price_unsupported_pair_returns_400():
    resp = client.get("/price/notapair")
    assert resp.status_code == 400
    data = resp.json()
    assert "Unsupported pair" in data.get("detail", "")


def test_price_supported_pair_returns_200_or_404():
    # Depending on external stream timing, price may or may not be cached yet.
    resp = client.get("/price/btcusdt")
    assert resp.status_code in (200, 404)

