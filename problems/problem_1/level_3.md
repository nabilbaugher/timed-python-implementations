# Problem 1, Level 3: Scheduled Payments

Add support for payments that are created now and executed later.

Support the following additional operations:

- `schedule_transfer(from_wallet_id: str, to_wallet_id: str, amount: int, execute_at: int) -> str`
- `run_scheduled_payments(current_time: int) -> list[str]`

Rules:

- `execute_at` and `current_time` are integer timestamps.
- `schedule_transfer` creates a pending transfer and returns a unique scheduled payment id.
- `run_scheduled_payments(current_time)` executes every pending scheduled transfer with `execute_at <= current_time`.
- Scheduled transfers must execute in ascending `execute_at` order.
- If multiple scheduled transfers have the same `execute_at`, they must execute in creation order.
- The returned list contains the ids of scheduled payments that executed successfully during that call.
- A successful scheduled transfer must appear in transaction history.

Error handling:

- Scheduling should fail for missing wallets, non-positive amounts, or transfers from a wallet to itself.
- If a scheduled payment becomes due but the source wallet has insufficient funds at execution time, it should be skipped and marked failed.
- A failed scheduled payment must not be retried on future calls.

All Level 1 and Level 2 behavior must continue to work.
