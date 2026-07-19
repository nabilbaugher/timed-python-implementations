# Overview

Keep all Level 2 behaviour and add expiring reservations using explicit time values supplied by the caller.

## Class and method signatures

```python
class InventoryManager:
    def __init__(self) -> None
    def add_item(self, sku: str, name: str) -> None
    def restock(self, sku: str, quantity: int) -> None
    def reserve(
        self,
        reservation_id: str,
        sku: str,
        quantity: int,
        expires_at: int | None = None,
    ) -> bool
    def reserve_items(
        self,
        reservation_id: str,
        items: dict[str, int],
        expires_at: int | None = None,
    ) -> bool
    def expire(self, current_time: int) -> list[str]
    def release(self, reservation_id: str) -> None
    def fulfill(self, reservation_id: str) -> None
    def get_item(self, sku: str) -> dict | None
    def get_reservation(self, reservation_id: str) -> dict | None
    def list_reservations(
        self,
        status: str | None = None,
        sku: str | None = None,
    ) -> list[dict]
```

## Behaviour specification

1. All Level 1 and Level 2 behaviour still applies.
2. `expires_at` is either `None` or a non-negative integer time value.
3. Reservations with `expires_at=None` never expire.
4. `expire(current_time)` finds every `"active"` reservation whose `expires_at` value is not `None` and less than or equal to `current_time`.
5. Expiring a reservation changes its status to `"expired"` and returns its units to available stock, the same stock effect as `release()`.
6. `expire()` returns the expired reservation IDs in original reservation creation order.
7. Calling `expire()` more than once for the same `current_time` must not expire the same reservation twice.
8. Released, fulfilled, and already expired reservations are ignored by `expire()`.
9. In Level 3, valid status filters are `"active"`, `"released"`, `"fulfilled"`, and `"expired"`.
10. The dictionaries returned by `get_reservation()` and `list_reservations()` must contain exactly these keys: `reservation_id`, `items`, `status`, and `expires_at`.

## Error handling

- All Level 1 and Level 2 error handling still applies.
- `reserve()` must raise `ValueError` if `expires_at` is not `None` and `expires_at < 0`.
- `reserve_items()` must raise `ValueError` if `expires_at` is not `None` and `expires_at < 0`.
- `expire()` must raise `ValueError` if `current_time < 0`.
- `list_reservations()` must raise `ValueError` for any `status` filter other than `None`, `"active"`, `"released"`, `"fulfilled"`, or `"expired"`.
- Failed operations must not change system state.

## Notes

Time is checked only when `expire()` is called. A reservation can remain `"active"` past its `expires_at` value until the caller explicitly expires it.
