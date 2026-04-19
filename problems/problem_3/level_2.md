# Overview

Keep all Level 1 behaviour and add restocking plus filtered listing of reservations.

## Class and method signatures

```python
class InventoryManager:
    def __init__(self) -> None
    def add_item(self, item_id: str, quantity: int) -> None
    def restock(self, item_id: str, quantity: int) -> None
    def reserve(self, reservation_id: str, item_id: str, quantity: int) -> None
    def release(self, reservation_id: str) -> None
    def fulfill(self, reservation_id: str) -> None
    def get_item(self, item_id: str) -> dict | None
    def get_reservation(self, reservation_id: str) -> dict | None
    def list_reservations(
        self,
        item_id: str | None = None,
        status: str | None = None,
    ) -> list[dict]
```

## Behaviour specification

1. All Level 1 behaviour still applies.
2. `restock(item_id, quantity)` increases both `total_quantity` and `available_quantity` for an existing item by `quantity`.
3. `list_reservations()` returns every reservation in original reservation creation order.
4. `list_reservations(item_id="...")` returns only reservations for that item.
5. `list_reservations(status="...")` returns only reservations with that status.
6. If both filters are provided, `list_reservations()` returns only reservations matching both filters.
7. In Level 2, valid `status` filters are `"active"`, `"released"`, and `"fulfilled"`.
8. The dictionaries returned by `list_reservations()` must contain exactly these keys: `reservation_id`, `item_id`, `quantity`, and `status`.
9. An `item_id` filter for an unknown item returns an empty list.

## Error handling

- All Level 1 error handling still applies.
- `restock()` must raise `ValueError` if `item_id` is empty or contains only whitespace.
- `restock()` must raise `ValueError` if `item_id` does not exist.
- `restock()` must raise `ValueError` if `quantity <= 0`.
- `list_reservations()` must raise `ValueError` if `item_id` is empty or contains only whitespace.
- `list_reservations()` must raise `ValueError` for any `status` filter other than `None`, `"active"`, `"released"`, or `"fulfilled"`.
- Failed operations must not change system state.

## Notes

Restocking affects item quantities only. Existing reservation records and their order do not change.
