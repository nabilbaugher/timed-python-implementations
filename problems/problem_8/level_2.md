# Overview

Keep all Level 1 behaviour and add atomic multi-item reservations plus reservation listing.

## Class and method signatures

```python
class InventoryManager:
    def __init__(self) -> None
    def add_item(self, sku: str, name: str) -> None
    def restock(self, sku: str, quantity: int) -> None
    def reserve(self, reservation_id: str, sku: str, quantity: int) -> bool
    def reserve_items(self, reservation_id: str, items: dict[str, int]) -> bool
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

1. All Level 1 behaviour still applies.
2. `reserve_items(reservation_id, items)` creates one `"active"` reservation containing every requested SKU and quantity.
3. `reserve_items()` is atomic. It succeeds only when every requested SKU exists and has enough available stock.
4. A successful multi-item reservation updates every involved item's `reserved_quantity` and `available_quantity`.
5. `reserve_items()` returns `True` when it creates a reservation.
6. `reserve_items()` returns `False` when all requested SKUs exist but at least one item lacks enough available stock. In this case, no reservation is created and all item quantities are unchanged.
7. `release()` and `fulfill()` must apply to every item in the reservation.
8. `list_reservations()` returns all reservations in original creation order.
9. `list_reservations(status="...")` returns only reservations with that status.
10. `list_reservations(sku="...")` returns only reservations that include that SKU.
11. If both filters are provided, `list_reservations()` returns only reservations matching both filters.
12. In Level 2, valid status filters are `"active"`, `"released"`, and `"fulfilled"`.
13. A `sku` filter for an unknown item returns an empty list.
14. The dictionaries returned by `get_reservation()` and `list_reservations()` must contain exactly these keys: `reservation_id`, `items`, and `status`.

## Error handling

- All Level 1 error handling still applies.
- `reserve_items()` must raise `ValueError` if `reservation_id` is empty or contains only whitespace.
- `reserve_items()` must raise `ValueError` if `reservation_id` already exists.
- `reserve_items()` must raise `ValueError` if `items` is empty.
- `reserve_items()` must raise `ValueError` if any SKU in `items` is empty or contains only whitespace.
- `reserve_items()` must raise `ValueError` if any SKU in `items` does not exist.
- `reserve_items()` must raise `ValueError` if any requested quantity is `<= 0`.
- `list_reservations()` must raise `ValueError` for any `status` filter other than `None`, `"active"`, `"released"`, or `"fulfilled"`.
- `list_reservations()` must raise `ValueError` if `sku` is not `None` and is empty or contains only whitespace.
- Failed operations must not change system state.

## Notes

`reserve(reservation_id, sku, quantity)` is equivalent to a one-item reservation. The order of keys inside the `items` dictionary does not affect reservation creation order.
