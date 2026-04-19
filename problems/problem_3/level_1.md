# Overview

Build an inventory reservation system that tracks stock for named items, lets callers create reservations against available stock, and records whether each reservation is active, released, or fulfilled.

## Class and method signatures

```python
class InventoryManager:
    def __init__(self) -> None
    def add_item(self, item_id: str, quantity: int) -> None
    def reserve(self, reservation_id: str, item_id: str, quantity: int) -> None
    def release(self, reservation_id: str) -> None
    def fulfill(self, reservation_id: str) -> None
    def get_item(self, item_id: str) -> dict | None
    def get_reservation(self, reservation_id: str) -> dict | None
```

## Behaviour specification

1. `add_item(item_id, quantity)` creates a new item with `total_quantity == quantity` and `available_quantity == quantity`.
2. `reserve(reservation_id, item_id, quantity)` creates a new reservation with status `"active"` against an existing item.
3. A successful reservation decreases that item's `available_quantity` by the reserved quantity.
4. Multiple active reservations may exist for the same item as long as enough stock is available.
5. `release(reservation_id)` changes an active reservation to `"released"` and returns its quantity to the item's `available_quantity`.
6. `fulfill(reservation_id)` changes an active reservation to `"fulfilled"`. A fulfilled reservation does not return stock to `available_quantity`.
7. `get_item(item_id)` returns `None` if the item does not exist.
8. If the item exists, `get_item(item_id)` returns a dictionary with exactly these keys: `item_id`, `total_quantity`, and `available_quantity`.
9. `get_reservation(reservation_id)` returns `None` if the reservation does not exist.
10. If the reservation exists, `get_reservation(reservation_id)` returns a dictionary with exactly these keys: `reservation_id`, `item_id`, `quantity`, and `status`.

## Error handling

- `add_item()` must raise `ValueError` if `item_id` is empty or contains only whitespace.
- `add_item()` must raise `ValueError` if `quantity <= 0`.
- `add_item()` must raise `ValueError` if `item_id` already exists.
- `reserve()` must raise `ValueError` if `reservation_id` is empty or contains only whitespace.
- `reserve()` must raise `ValueError` if `item_id` does not exist.
- `reserve()` must raise `ValueError` if `quantity <= 0`.
- `reserve()` must raise `ValueError` if `reservation_id` already exists.
- `reserve()` must raise `ValueError` if the item does not have enough available stock.
- `release()` must raise `ValueError` if `reservation_id` does not exist.
- `release()` must raise `ValueError` if the reservation is not currently `"active"`.
- `fulfill()` must raise `ValueError` if `reservation_id` does not exist.
- `fulfill()` must raise `ValueError` if the reservation is not currently `"active"`.
- Failed operations must not change system state.

## Notes

`available_quantity` represents how many units can be reserved immediately. Returned dictionaries should be safe for callers to inspect without mutating internal state.
