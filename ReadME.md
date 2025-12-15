# Pulpo Inventory CLI

Interactive CLI to work with the Pulpo Inventory API (https://eu.pulpo.co/api/v1).


## What the script does on startup

1. Prompts the user to authenticate via POST /auth ( password ).
2. Immediately starts a background replenishment worker.
3. The worker:
   - Uses a persisted state file to determine the last replenishment run timestamp and run index.
   - Checks whether the configured interval (default: 10 days) has elapsed.
   - Runs replenishment only if the interval has elapsed.
4. After authentication, the user is shown an interactive numeric menu for manual actions.



## Interactive menu

After authentication you will see:  

Choose an action:
(1.) Add stock to a product — prompt for quantity, location and product ID
(POST /inventory/stocks/add)
(2.) Make a manual stock correction — build a correction request and submit it
(POST /inventory/stocks/correct)
(3.) Run the replenishment process once — force an immediate replenishment

You only need to type 1, 2, or 3 and press ENTER.


## Replenishment behavior

- A background replenishment worker always starts automatically after login.
- The worker persists its state to disk:
  - run_index
  - last_run_timestamp
- Before running, the worker checks:

now - last_run_timestamp >= schedule_interval_days


- If the condition is not met, the run is skipped.

- Option (3) in the menu forces a replenishment run immediately and increments the run index.


 The replenishment logic uses:

   GET /inventory/stocks/thresholds
   GET /inventory/stocks/count
   POST /inventory/stocks/move

## Running the CLI through interactive prompts


python -m src.cli

No command-line flags are required. All interaction is numeric and prompt-driven.

## Running the CLI Directly

python -m src.cli --action "Add stock to a product — prompt for quantity, location and product ID"

python -m src.cli --action "Make a manual stock correction — build a correction request and submit it"

running replenishment once:

python -m src.cli --action "Run the replenishment process — check packing thresholds and move stock from production when needed" --once

running the scheduler every N days (default 10):

python -m src.cli --action "Run the replenishment process — check packing thresholds and move stock from production when needed" --days 10


## Tests

Using pytest, we test mock the functionalities and validate:
- Correct endpoint usage
- Replenishment logic
- Threshold-based stock moves


 All prompts clearly state the expected data type (integer, string, optional).
 Optional parameters can be skipped by pressing ENTER.
 The background worker runs as a daemon thread; stopping the CLI stops the worker.