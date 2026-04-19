# Overview

Keep all Level 1 behaviour and add key rotation plus filtered listing of stored keys.

## Class and method signatures

```python
class ApiKeyManager:
    def __init__(self) -> None
    def create_key(self, key_id: str, owner_id: str, scopes: list[str]) -> None
    def revoke_key(self, key_id: str) -> None
    def authorize(self, key_id: str, scope: str) -> bool
    def rotate_key(self, key_id: str, new_key_id: str) -> None
    def get_key(self, key_id: str) -> dict | None
    def list_keys(
        self,
        owner_id: str | None = None,
        status: str | None = None,
    ) -> list[dict]
```

## Behaviour specification

1. All Level 1 behaviour still applies.
2. `rotate_key(key_id, new_key_id)` creates a new key from an existing active key.
3. The new key must copy the source key's `owner_id` and `scopes` in the same order.
4. After a successful rotation, the source key's status becomes `"rotated"` and the new key's status is `"active"`.
5. After a successful rotation, `authorize()` must return `False` for the old key and must keep returning the same scope results for the new key.
6. `list_keys()` returns every key in original key creation order.
7. `list_keys(owner_id="...")` returns only keys for that owner.
8. `list_keys(status="...")` returns only keys with that status.
9. If both filters are provided, `list_keys()` returns only keys matching both filters.
10. In Level 2, valid `status` filters are `None`, `"active"`, `"revoked"`, and `"rotated"`.
11. The dictionaries returned by `get_key()` and `list_keys()` must contain exactly these keys: `key_id`, `owner_id`, `scopes`, and `status`.
12. A successful rotation appends the new key to the end of the creation-order sequence used by `list_keys()`.

## Error handling

- All Level 1 error handling still applies.
- `rotate_key()` must raise `ValueError` if `key_id` is empty or contains only whitespace.
- `rotate_key()` must raise `ValueError` if `new_key_id` is empty or contains only whitespace.
- `rotate_key()` must raise `ValueError` if `key_id` does not exist.
- `rotate_key()` must raise `ValueError` if the source key is not currently `"active"`.
- `rotate_key()` must raise `ValueError` if `new_key_id` already exists.
- `list_keys()` must raise `ValueError` if `owner_id` is empty or contains only whitespace.
- `list_keys()` must raise `ValueError` for any `status` filter other than `None`, `"active"`, `"revoked"`, or `"rotated"`.
- Failed operations must not change manager state.

## Notes

Rotation is not a rename. The old key record remains available through `get_key()` and `list_keys()` so callers can inspect historical status.
