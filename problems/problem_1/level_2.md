# Problem 1, Level 2: Transfers and Transaction History

Add support for moving money between wallets and inspecting wallet history.

Support the following additional operations:

- `transfer(from_wallet_id: str, to_wallet_id: str, amount: int) -> str`
- `get_transactions(wallet_id: str) -> list[dict]`

Rules:

- `transfer` moves funds from one wallet to another atomically.
- It returns a unique `transaction_id` for the transfer.
- `get_transactions` returns all successful transactions involving the wallet, in the order they were applied.
- Transaction history must include deposits, withdrawals, and transfers.
- Each transaction record must include:
  - a unique transaction id
  - the operation type
  - the wallet id or wallet ids involved
  - the amount

Error handling:

- Transfers should fail if either wallet does not exist.
- Transfers should fail if `from_wallet_id == to_wallet_id`.
- Transfers should fail if the source wallet has insufficient funds.
- Failed transfers must not partially apply.

All Level 1 behavior must continue to work.
