import json
import schedule
import time
import time
from pathlib import Path
from typing import List, Dict
from ..pulpo_client import PulpoClient
from ..config import DefaultZones

STATE_FILE = Path("replenishment_state.json")


def _load_state() -> Dict:
    """
    Load the persisted replenishment state from disk.

    The state file is used to track when the replenishment logic last ran
    and how many times it has executed.

    Returns:
        A dictionary containing at least:
            - run_index: Number of completed runs
            - last_run_ts: Unix timestamp of the last execution

        If the state file does not exist, a default initial state is
        returned.
    """
    if not STATE_FILE.exists():
        return {"run_index": 0, "last_run_ts": 0}
    return json.loads(STATE_FILE.read_text())


def _save_state(state: Dict) -> None:
    """
    Persist the replenishment state to disk.

    Args:
        state: State dictionary to serialize and write to the state file.
    """
    STATE_FILE.write_text(json.dumps(state, indent=2))


def check_and_replenish(client: PulpoClient, packing_location_id: int, production_location_id: int, force: bool = False) -> Dict[str, List[Dict]]:
    """
    Check stock thresholds and replenish packing locations if needed.

    This function compares current stock levels at the packing location
    against configured thresholds. If stock is below threshold and
    sufficient stock exists at the production location, stock is moved
    automatically.

    Execution is rate-limited using a persisted timestamp unless
    force=True is specified.

    Args:
        client: Authenticated PulpoClient instance.
        packing_location_id: Location ID representing the packing area.
        production_location_id: Location ID representing the production area.
        force: If True, bypasses the interval check and forces execution.

    Returns:
        A report dictionary containing details of the run, including:
            - checked: Products evaluated against thresholds
            - moved: Products for which stock was moved
            - skipped: Information about skipped runs (if applicable)
            - run_index: Incremented execution counter
            - timestamp: Unix timestamp of execution

        If execution is skipped due to interval constraints, a dictionary
        describing the skip reason is returned instead.
    """
    state = _load_state()
    now = int(time.time())
    interval_seconds = DefaultZones.DEFAULT_SCHEDULE_DAYS * 86400

    if not force and now - state["last_run_ts"] < interval_seconds:
        return {"skipped": True, "reason": "interval_not_elapsed", "state": state}

    report = {"checked": [], "moved": [], "skipped": []}

    thresholds = client.get_thresholds(location_id=packing_location_id)
    items = thresholds.get("items", [])

    for t in items:
        product_id = t.get("product_id")
        threshold_amount = t.get("quantity")
        if not product_id or threshold_amount is None:
            continue

        packing_count = client.get_count(product_id=product_id, location_id=packing_location_id).get("count", 0)

        report["checked"].append({
            "product_id": product_id,
            "threshold": threshold_amount,
            "packing_count": packing_count,
        })

        if packing_count < threshold_amount:
            production_count = client.get_count(product_id=product_id, location_id=production_location_id).get("count", 0)
            if production_count >= threshold_amount:
                client.move_stock(
                    origin_location_id=production_location_id,
                    destination_location_id=packing_location_id,
                    quantity=threshold_amount,
                )
                report["moved"].append({"product_id": product_id, "quantity": threshold_amount})

    state["run_index"] += 1
    state["last_run_ts"] = now
    _save_state(state)

    report["run_index"] = state["run_index"]
    report["timestamp"] = now
    return report


def start_background_worker(client: PulpoClient):
    """
    Execute a single background replenishment check on startup.

    This helper is intended to be called once during application startup.
    It respects the persisted execution interval and only performs
    replenishment if enough time has elapsed since the last run.

    Args:
        client: Authenticated PulpoClient instance.

    Returns:
        The result of the replenishment check, which may indicate a
        skipped run or include a replenishment report.
    """
    result = check_and_replenish(
        client,
        DefaultZones.PACKING_LOCATION_ID,
        DefaultZones.PRODUCTION_LOCATION_ID,
        force=False,
    )
    return result


def run_scheduled_replenishment(client: PulpoClient, days: int = DefaultZones.DEFAULT_SCHEDULE_DAYS, packing_location_id: int = DefaultZones.PACKING_LOCATION_ID, production_location_id: int = DefaultZones.PRODUCTION_LOCATION_ID):
    """
    Start a long-running scheduled replenishment worker.

    This function uses the `schedule` library to periodically execute
    the replenishment logic at a fixed interval. It blocks the current
    thread and runs until interrupted by the user.

    Args:
        client: Authenticated PulpoClient instance.
        days: Interval in days between replenishment runs.
        packing_location_id: Location ID representing the packing area.
        production_location_id: Location ID representing the production area.

    Side Effects:
        - Starts an infinite loop
        - Prints status and reports to standard output
        - Performs stock movements via the Pulpo API
    """

    def job():
        print(f"Running replenishment job at {time.ctime()}")
        report = check_and_replenish(client, packing_location_id, production_location_id)
        print("Report:", report)

    schedule.every(days).days.do(job)
    print(f"Scheduler started — will run every {days} day(s). Press Ctrl+C to stop.")
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        print("Scheduler stopped.")
