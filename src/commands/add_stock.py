from typing import Optional
from ..pulpo_client import PulpoClient


def interactive_add_stock(client: PulpoClient):
    """
    Interactive CLI helper to add stock using a PulpoClient instance.

    This function prompts the user for required and optional fields via
    standard input, performs basic presence validation, and then calls
    the Pulpo API to add stock.

    Required inputs:
        - quantity (int)
        - location_id (int)
        - product_id (int)

    Optional inputs:
        - batch_id (int)

    If any required field is omitted (empty input), the operation is
    aborted early with a message to the user.

    Args:
        client: An authenticated PulpoClient instance used to perform
                the add stock operation.

    Side Effects:
        - Reads from standard input
        - Writes prompts and responses to standard output
    """
    print("Add Stock: provide values or press ENTER to cancel optional fields.")
    q = input("quantity (integer) [required]: ")
    if not q:
        print("quantity is required. Aborting.")
        return
    quantity = int(q)
    loc = input("location_id (integer) [required]: ")
    if not loc:
        print("location_id is required. Aborting.")
        return
    location_id = int(loc)
    pid = input("product_id (integer) [required]: ")
    if not pid:
        print("product_id is required. Aborting.")
        return
    product_id = int(pid)
    batch = input("batch_id (integer) [optional - press ENTER to skip]: ")
    batch_id: Optional[int] = int(batch) if batch else None

    resp = client.add_stock(quantity=quantity, location_id=location_id, product_id=product_id, batch_id=batch_id)
    print("Response:", resp)
