# Overview

Keep all Level 2 behaviour and add expiring reservation holds using explicit time values supplied by the caller.

## Class and method signatures

```python
class InventoryManager:
    def __init__(self, hold_timeout: int = 0) -> None
    def add_item(self, item_id: str, quantity: int) -> None
    def restock(self, item_id: str, quantity: int) -> None
    def reserve(
        self,
        reservation_id: str,
        item_id: str,
        quantity: int,
        current_time: int = 0,
    ) -> None
    def release(self, reservation_id: str) -> None
    def fulfill(self, reservation_id: str) -> None
    def get_item(self, item_id: str) -> dict | None
    def get_reservation(self, reservation_id: str) -> dict | None
    def list_reservations(
        self,
        item_id: str | None = None,
        status: str | None = None,
    ) -> list[dict]
    def expire_reservations(self, current_time: int) -> list[str]
```

## Behaviour specification

1. All Level 1 and Level 2 behaviour still applies.
2. `hold_timeout` is a non-negative integer number of time units.
3. A successful `reserve(..., current_time)` call records that reservation's creation time.
4. An active reservation is expired when `creation_time + hold_timeout <= current_time`.
5. Expiry is checked only when `expire_reservations(current_time)` is called. Reservations do not expire automatically during `reserve()`, `release()`, `fulfill()`, `get_item()`, `get_reservation()`, or `list_reservations()`.
6. `expire_reservations(current_time)` changes every expired active reservation to `"expired"` and returns their `reservation_id` values.
7. When a reservation expires, its quantity is returned to the item's `available_quantity`.
8. The list returned by `expire_reservations()` must be ordered by original reservation creation order.
9. In Level 3, valid `status` filters for `list_reservations()` are `"active"`, `"released"`, `"fulfilled"`, and `"expired"`.
10. If `hold_timeout == 0`, expiry is disabled: `expire_reservations()` must always return an empty list and must not change any reservation status.

## Error handling

- All Level 1 and Level 2 error handling still applies.
- `__init__()` must raise `ValueError` if `hold_timeout < 0`.
- `reserve()` must raise `ValueError` if `current_time < 0`.
- `expire_reservations()` must raise `ValueError` if `current_time < 0`.
- `list_reservations()` must raise `ValueError` for any `status` filter other than `None`, `"active"`, `"released"`, `"fulfilled"`, or `"expired"`.
- Failed operations must not change system state.

## Notes

Use the explicit time parameters in tests instead of sleeping. A reservation that is old enough to expire but has not yet been processed by `expire_reservations()` is still considered `"active"`.
