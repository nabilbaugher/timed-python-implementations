# Overview

Build an inventory reservation system that tracks stock for catalog items and lets callers reserve, release, and fulfill held inventory.

## Class and method signatures

```python
class InventoryManager:
    def __init__(self) -> None
    def add_item(self, sku: str, name: str) -> None
    def restock(self, sku: str, quantity: int) -> None
    def reserve(self, reservation_id: str, sku: str, quantity: int) -> bool
    def release(self, reservation_id: str) -> None
    def fulfill(self, reservation_id: str) -> None
    def get_item(self, sku: str) -> dict | None
    def get_reservation(self, reservation_id: str) -> dict | None
```

## Behaviour specification

1. `add_item(sku, name)` creates a new item with `total_quantity`, `reserved_quantity`, and `available_quantity` all equal to `0`.
2. `restock(sku, quantity)` increases the item's `total_quantity` and `available_quantity` by `quantity`.
3. `reserve(reservation_id, sku, quantity)` creates an `"active"` reservation when the item has at least `quantity` available units.
4. A successful reservation increases the item's `reserved_quantity` by `quantity` and decreases its `available_quantity` by `quantity`.
5. `reserve()` returns `True` when it creates a reservation.
6. `reserve()` returns `False` when the item exists but does not have enough available stock. In this case, no reservation is created and item quantities are unchanged.
7. `release(reservation_id)` changes an `"active"` reservation to `"released"` and returns its units to available stock.
8. `fulfill(reservation_id)` changes an `"active"` reservation to `"fulfilled"` and permanently removes its units from both `total_quantity` and `reserved_quantity`.
9. Released and fulfilled reservations remain stored and visible through `get_reservation()`.
10. `get_item(sku)` returns `None` if the item does not exist.
11. If the item exists, `get_item(sku)` returns a dictionary with exactly these keys: `sku`, `name`, `total_quantity`, `reserved_quantity`, and `available_quantity`.
12. `get_reservation(reservation_id)` returns `None` if the reservation does not exist.
13. If the reservation exists, `get_reservation(reservation_id)` returns a dictionary with exactly these keys: `reservation_id`, `items`, and `status`.
14. The `items` value in a reservation dictionary is a dictionary mapping SKU strings to reserved quantities.

## Error handling

- `add_item()` must raise `ValueError` if `sku` is empty or contains only whitespace.
- `add_item()` must raise `ValueError` if `name` is empty or contains only whitespace.
- `add_item()` must raise `ValueError` if `sku` already exists.
- `restock()` must raise `ValueError` if `sku` is empty or contains only whitespace.
- `restock()` must raise `ValueError` if `sku` does not exist.
- `restock()` must raise `ValueError` if `quantity <= 0`.
- `reserve()` must raise `ValueError` if `reservation_id` is empty or contains only whitespace.
- `reserve()` must raise `ValueError` if `sku` is empty or contains only whitespace.
- `reserve()` must raise `ValueError` if `reservation_id` already exists.
- `reserve()` must raise `ValueError` if `sku` does not exist.
- `reserve()` must raise `ValueError` if `quantity <= 0`.
- `release()` must raise `ValueError` if `reservation_id` is empty or contains only whitespace.
- `release()` must raise `ValueError` if `reservation_id` does not exist.
- `release()` must raise `ValueError` if the reservation is not currently `"active"`.
- `fulfill()` must raise `ValueError` if `reservation_id` is empty or contains only whitespace.
- `fulfill()` must raise `ValueError` if `reservation_id` does not exist.
- `fulfill()` must raise `ValueError` if the reservation is not currently `"active"`.
- Failed operations must not change system state.

## Notes

Returned item and reservation dictionaries should be defensive copies rather than references to internal state. SKU and reservation IDs are case-sensitive.
