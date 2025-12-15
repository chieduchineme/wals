from typing import List, Dict
from ..pulpo_client import PulpoClient


def interactive_correct_stock(client: PulpoClient):
    """
    Interactive CLI helper to perform a stock correction operation.

    This function guides the user through building a stock correction
    payload by prompting for required metadata and one or more item
    corrections. Once collected, the payload is sent to the Pulpo API
    using the provided PulpoClient.

    Required inputs:
        - warehouse_id (int)
        - reason_codes (list of integer IDs, comma-separated)

    Item inputs (repeated until user stops):
        - product_id (int)
        - location_id (int)
        - quantity (int)
        - batch_id (int, optional)

    Each item represents a stock adjustment at a specific location.
    If a batch_id is provided, it is included as an item_batches
    structure using the same quantity.

    If any required top-level field is omitted, the operation is
    aborted early with a message to the user.

    Args:
        client: An authenticated PulpoClient instance used to execute
                the stock correction request.

    Side Effects:
        - Reads from standard input
        - Writes prompts and responses to standard output
    """
    print("Stock Correction — you'll be prompted for warehouse_id, reason_codes (list of ids) and items.")
    warehouse = input("warehouse_id (integer) [required]: ")
    if not warehouse:
        print("warehouse_id required. Aborting.")
        return
    warehouse_id = int(warehouse)
    reason_input = input("reason_codes (comma separated integers) [required]: ")
    if not reason_input:
        print("reason_codes required. Aborting.")
        return
    reason_codes = [{"id": int(x.strip())} for x in reason_input.split(",") if x.strip()]

    items: List[Dict] = []
    while True:
        add = input("Add item? (y/N): ") or "n"
        if add.lower() != "y":
            break
        product_id = int(input(" product_id (integer): "))
        location_id = int(input(" location_id (integer): "))
        quantity = int(input(" quantity (integer): "))
        batch_id_input = input(" batch_id (integer) [optional]: ")
        item = {"product_id": product_id, "location_id": location_id, "quantity": quantity}
        if batch_id_input:
            item["item_batches"] = [{"batch_id": int(batch_id_input), "quantity": quantity}]
        items.append(item)

    payload = {"warehouse_id": warehouse_id, "reason_codes": reason_codes, "items": items}
    resp = client.correct_stock(payload)
    print("Response:", resp)
