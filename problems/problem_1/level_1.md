# Problem 1, Level 1: Wallets and Basic Money Movement

Build a wallet ledger system that tracks customer balances.

Support the following operations:

- `create_wallet(wallet_id: str) -> None`
- `deposit(wallet_id: str, amount: int) -> int`
- `withdraw(wallet_id: str, amount: int) -> int`
- `get_balance(wallet_id: str) -> int`

Rules:

- A wallet starts with balance `0`.
- `deposit` adds funds and returns the updated balance.
- `withdraw` removes funds and returns the updated balance.
- `get_balance` returns the current balance for the wallet.
- Amounts are integers representing cents.

Error handling:

- Creating a wallet that already exists should fail.
- Depositing to or withdrawing from a missing wallet should fail.
- `amount <= 0` should fail.
- Withdrawing more than the current balance should fail.
- Failed operations must not change system state.
