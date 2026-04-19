# Overview

Keep all Level 3 behaviour and make the inventory manager safe to use from multiple Python threads at the same time.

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

1. All Level 1 through Level 3 behaviour still applies.
2. All public methods must be safe to call concurrently from multiple threads in a single Python process.
3. Concurrent `reserve()` calls must not oversell stock.
4. Concurrent `reserve()` calls must not create duplicate reservations with the same `reservation_id`.
5. Concurrent `release()`, `fulfill()`, and `expire_reservations()` calls must not move a reservation into more than one terminal status.
6. Concurrent `expire_reservations()` calls must not expire the same active reservation more than once.
7. When reservation-changing methods overlap, the system must remain internally consistent: item quantities must stay non-negative, no stock may be lost or created, and every reservation must finish in exactly one valid status.

## Error handling

- All Level 1 through Level 3 error handling still applies.
- A concurrency-safe implementation must preserve the same exceptions and return values described in earlier levels.

## Notes

You may assume a single Python process with shared memory. You do not need cross-process coordination or persistence.
