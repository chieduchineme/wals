"""
Pulpo Inventory Management CLI

This module provides a command-line interface for interacting with Pulpo’s
inventory system. It supports:

- Interactive authentication
- Adding stock to products
- Manually correcting stock levels
- Running stock replenishment (one-time or scheduled)

The CLI can be used in two modes:
1. Non-interactive (via argparse flags)
2. Interactive (menu-driven, if no flags are provided)
"""

import threading

from .pulpo_client import PulpoClient
from .commands.add_stock import interactive_add_stock
from .commands.correct_stock import interactive_correct_stock
from .commands.replenishment import (
    check_and_replenish,
    run_scheduled_replenishment,
)
from .config import DefaultZones

# Menu and action definitions

MENU_OPTIONS = [
    "Add stock to a product — prompt for quantity, location and product ID",
    "Make a manual stock correction — build a correction request and submit it",
    "Run the replenishment process — check packing thresholds and move stock from production when needed",
]

# Map human-friendly menu text to internal action keys
CHOICE_MAP = {
    MENU_OPTIONS[0]: "add",
    MENU_OPTIONS[1]: "correct",
    MENU_OPTIONS[2]: "replenish",
}


# Background replenishment

def start_background_replenishment(client: PulpoClient, days: int):
    """
    Start the scheduled replenishment worker in a background daemon thread.

    This allows replenishment checks to run periodically without blocking
    the main CLI process.

    Args:
        client (PulpoClient): Authenticated Pulpo API client
        days (int): Interval in days between replenishment checks
    """
    thread = threading.Thread(
        target=run_scheduled_replenishment,
        kwargs={
            "client": client,
            "days": days,
            "packing_location_id": DefaultZones.PACKING_LOCATION_ID,
            "production_location_id": DefaultZones.PRODUCTION_LOCATION_ID,
        },
        daemon=True,
    )
    thread.start()


# Interactive menu handling

def interactive_menu(client: PulpoClient):
    """
    Display an interactive numeric menu and execute the selected action.

    This is used when the CLI is started without --action arguments.
    """
    print("Choose an action:")
    for idx, option in enumerate(MENU_OPTIONS, start=1):
        print(f"({idx}) {option}")

    choice = input("Enter choice number or press ENTER to quit: ")
    if not choice:
        print("No choice provided. Exiting.")
        return

    try:
        action = CHOICE_MAP[MENU_OPTIONS[int(choice) - 1]]
    except (ValueError, IndexError):
        print("Invalid choice. Exiting.")
        return

    run_action(client, action, once=True)


# Action execution

def run_action(client: PulpoClient, action: str, once: bool, days: int = None):
    """
    Execute a specific inventory action.

    Args:
        client (PulpoClient): Authenticated Pulpo API client
        action (str): One of "add", "correct", or "replenish"
        once (bool): Whether replenishment should run once and exit
        days (int, optional): Schedule interval in days for replenishment
    """
    if action == "add":
        # Prompt user for product, quantity, and location
        interactive_add_stock(client)

    elif action == "correct":
        # Build and submit a manual stock correction
        interactive_correct_stock(client)

    elif action == "replenish":
        if once:
            # Run replenishment immediately and exit
            print("Running one-time replenishment...")
            report = check_and_replenish(
                client,
                DefaultZones.PACKING_LOCATION_ID,
                DefaultZones.PRODUCTION_LOCATION_ID,
            )
            print("Replenishment report:", report)
        else:
            # Start background scheduled replenishment
            print("Starting scheduled replenishment worker...")
            start_background_replenishment(
                client,
                days or DefaultZones.DEFAULT_SCHEDULE_DAYS,
            )
            print("Scheduled replenishment is running in background.")