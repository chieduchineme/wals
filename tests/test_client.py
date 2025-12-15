import responses
import pytest
from src.pulpo_client import PulpoClient


BASE = "https://eu.pulpo.co/api/v1"


@responses.activate
def test_add_stock_calls_correct_endpoint():
    client = PulpoClient(token="fake")
    responses.add(responses.POST, f"{BASE}/inventory/stocks/add", json={"ok": True}, status=200)
    r = client.add_stock(quantity=10, location_id=5, product_id=42)
    assert r == {"ok": True}


@responses.activate
def test_move_stock():
    client = PulpoClient(token="fake")
    responses.add(responses.POST, f"{BASE}/inventory/stocks/move", status=200)
    r = client.move_stock(origin_location_id=3, destination_location_id=5, quantity=10)
    assert r == {"status": "ok"}