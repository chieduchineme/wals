import argparse

from .pulpo_client import PulpoClient
from .auth import authenticate_interactive
from .cli_helpers import CHOICE_MAP,run_action, interactive_menu
from .config import DefaultZones

# CLI entry point

def main():
    """
    CLI entry point.

    Parses command-line arguments, authenticates the user, and dispatches
    the requested inventory action. If no action is provided, an interactive
    menu is shown.
    """
    parser = argparse.ArgumentParser(
        description="Pulpo Inventory Management CLI"
    )

    parser.add_argument(
        "--action",
        choices=list(CHOICE_MAP.keys()),
        help=(
            "Choose the functionality to run. "
            "Use the full descriptive sentence exactly as shown."
        ),
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run replenishment once and exit.",
    )
    parser.add_argument(
        "--days",
        type=int,
        default=DefaultZones.DEFAULT_SCHEDULE_DAYS,
        help="Schedule interval in days for replenishment.",
    )

    args = parser.parse_args()

    # Authenticate before performing any action
    client = PulpoClient()
    print("Authenticate first — credentials will be requested interactively.")
    authenticate_interactive(client)
    print("Authenticated successfully.")

    # Non-interactive CLI usage
    if args.action:
        action_key = CHOICE_MAP[args.action]
        run_action(
            client,
            action=action_key,
            once=args.once,
            days=args.days,
        )
    else:
        # Interactive fallback
        interactive_menu(client)


if __name__ == "__main__":
    main()
