import responses
from src.pulpo_client import PulpoClient
from src.commands.replenishment import check_and_replenish


BASE = "https://eu.pulpo.co/api/v1"


@responses.activate
def test_check_and_replenish_moves_when_needed():
    client = PulpoClient(token="fake")
    # thresholds: one product with product_id=100 and threshold 20
    responses.add(responses.GET, f"{BASE}/inventory/stocks/thresholds?location_id=5", json={"items": [{"product_id": 100, "quantity": 20}]}, status=200)
    # packing count low
    responses.add(responses.GET, f"{BASE}/inventory/stocks/count?product_id=100&location_id=5", json={"count": 5}, status=200)
    # production count sufficient
    responses.add(responses.GET, f"{BASE}/inventory/stocks/count?product_id=100&location_id=3", json={"count": 50}, status=200)
    # move endpoint
    responses.add(responses.POST, f"{BASE}/inventory/stocks/move", status=200)


    report = check_and_replenish(client, packing_location_id=5, production_location_id=3)
    assert any(r.get("product_id") == 100 for r in report["moved"])