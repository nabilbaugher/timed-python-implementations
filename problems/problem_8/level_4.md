# Overview

Keep all Level 3 behaviour and add an optional waitlist that can hold out-of-stock reservation requests and promote them when stock becomes available.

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
        allow_waitlist: bool = False,
    ) -> bool
    def reserve_items(
        self,
        reservation_id: str,
        items: dict[str, int],
        expires_at: int | None = None,
        allow_waitlist: bool = False,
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

1. All Level 1 through Level 3 behaviour still applies.
2. If `allow_waitlist=False`, `reserve()` and `reserve_items()` keep the Level 3 behaviour: insufficient stock returns `False` and creates no reservation.
3. If `allow_waitlist=True` and enough stock is available, `reserve()` and `reserve_items()` create an `"active"` reservation immediately and return `True`.
4. If `allow_waitlist=True` and at least one requested item lacks enough stock, `reserve()` and `reserve_items()` create a `"waiting"` reservation, reserve no stock, and return `True`.
5. Waiting reservations are stored in original creation order and are visible through `get_reservation()` and `list_reservations()`.
6. `restock()`, `release()`, and `expire()` must attempt to promote waiting reservations after they change stock availability.
7. A waiting reservation is promoted to `"active"` when every requested item has enough available stock. Promotion reserves the required stock for every item in that reservation.
8. Promotion scans waiting reservations in original creation order. A later waiting reservation may be promoted even if an earlier waiting reservation is still blocked by unavailable items.
9. `release()` may be called on a `"waiting"` reservation. It changes the reservation to `"released"` and does not change stock quantities.
10. `fulfill()` must still raise `ValueError` for any reservation that is not currently `"active"`.
11. `expire(current_time)` expires both `"active"` and `"waiting"` reservations whose `expires_at` value is not `None` and less than or equal to `current_time`.
12. Expiring a waiting reservation changes its status to `"expired"` and does not change stock quantities.
13. Promotion must not promote a waiting reservation that has already been released, fulfilled, or expired.
14. In Level 4, valid status filters are `"active"`, `"waiting"`, `"released"`, `"fulfilled"`, and `"expired"`.
15. The dictionaries returned by `get_reservation()` and `list_reservations()` must contain exactly these keys: `reservation_id`, `items`, `status`, and `expires_at`.

## Error handling

- All Level 1 through Level 3 error handling still applies.
- `list_reservations()` must raise `ValueError` for any `status` filter other than `None`, `"active"`, `"waiting"`, `"released"`, `"fulfilled"`, or `"expired"`.
- A failed operation must not trigger waitlist promotion.

## Notes

Waitlist promotion is automatic and happens only after successful `restock()`, `release()`, or `expire()` calls. Creating a new waiting reservation does not trigger promotion of existing waiting reservations.
