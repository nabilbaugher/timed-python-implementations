# Overview

Build an API key manager that stores named keys for owners, checks whether a key authorizes a requested scope, and tracks whether each key is active or revoked.

## Class and method signatures

```python
class ApiKeyManager:
    def __init__(self) -> None
    def create_key(self, key_id: str, owner_id: str, scopes: list[str]) -> None
    def revoke_key(self, key_id: str) -> None
    def authorize(self, key_id: str, scope: str) -> bool
    def get_key(self, key_id: str) -> dict | None
```

## Behaviour specification

1. `create_key(key_id, owner_id, scopes)` creates a new key with status `"active"`.
2. Each key belongs to exactly one `owner_id` and stores its scopes in the same order they were provided.
3. `authorize(key_id, scope)` returns `True` only when the key exists, the key is currently `"active"`, and the requested scope is present on that key.
4. `authorize()` returns `False` if the key does not exist.
5. `authorize()` returns `False` if the key exists but is not currently `"active"`.
6. `authorize()` returns `False` if the key exists and is active but does not contain the requested scope.
7. `revoke_key(key_id)` changes an active key's status to `"revoked"`.
8. `get_key(key_id)` returns `None` if the key does not exist.
9. If the key exists, `get_key(key_id)` returns a dictionary with exactly these keys: `key_id`, `owner_id`, `scopes`, and `status`.

## Error handling

- `create_key()` must raise `ValueError` if `key_id` is empty or contains only whitespace.
- `create_key()` must raise `ValueError` if `owner_id` is empty or contains only whitespace.
- `create_key()` must raise `ValueError` if `scopes` is empty.
- `create_key()` must raise `ValueError` if any scope is empty or contains only whitespace.
- `create_key()` must raise `ValueError` if `scopes` contains duplicates.
- `create_key()` must raise `ValueError` if `key_id` already exists.
- `revoke_key()` must raise `ValueError` if `key_id` is empty or contains only whitespace.
- `revoke_key()` must raise `ValueError` if `key_id` does not exist.
- `revoke_key()` must raise `ValueError` if the key is not currently `"active"`.
- `authorize()` must raise `ValueError` if `key_id` is empty or contains only whitespace.
- `authorize()` must raise `ValueError` if `scope` is empty or contains only whitespace.
- Failed operations must not change manager state.

## Notes

Returned dictionaries should be safe for the caller to inspect without mutating internal state. `authorize()` is a read-only check: it does not record usage or change any key status at this level.
