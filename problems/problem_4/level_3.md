# Overview

Keep all Level 2 behaviour and add explicit TTL-based key expiry using caller-supplied time values.

## Class and method signatures

```python
class ApiKeyManager:
    def __init__(self, default_ttl: int = 0) -> None
    def create_key(
        self,
        key_id: str,
        owner_id: str,
        scopes: list[str],
        current_time: int = 0,
        ttl: int | None = None,
    ) -> None
    def revoke_key(self, key_id: str) -> None
    def authorize(self, key_id: str, scope: str) -> bool
    def rotate_key(self, key_id: str, new_key_id: str, current_time: int = 0) -> None
    def get_key(self, key_id: str) -> dict | None
    def list_keys(
        self,
        owner_id: str | None = None,
        status: str | None = None,
    ) -> list[dict]
    def expire_keys(self, current_time: int) -> list[str]
```

## Behaviour specification

1. All Level 1 and Level 2 behaviour still applies.
2. `default_ttl` is a non-negative integer number of time units. When `default_ttl == 0`, keys created without an explicit `ttl` do not expire.
3. `create_key(..., current_time, ttl)` records the key's creation time. If `ttl is None`, the key uses `default_ttl`. If the effective TTL is `0`, that key never expires.
4. `rotate_key(..., current_time)` creates the replacement key at that time and copies the source key's TTL duration to the replacement key.
5. An active key is expired when its effective TTL is greater than `0` and `creation_time + ttl <= current_time`.
6. Expiry is checked only when `expire_keys(current_time)` is called. Keys do not expire automatically during `authorize()`, `get_key()`, `list_keys()`, `revoke_key()`, or `rotate_key()`.
7. `expire_keys(current_time)` changes every expired active key to `"expired"` and returns their `key_id` values in original key creation order.
8. Once a key has been expired by `expire_keys()`, `authorize()` must return `False` for that key.
9. In Level 3, valid `status` filters for `list_keys()` are `None`, `"active"`, `"revoked"`, `"rotated"`, and `"expired"`.
10. Keys that are old enough to expire but have not yet been processed by `expire_keys()` are still considered `"active"`.

## Error handling

- All Level 1 and Level 2 error handling still applies.
- `__init__()` must raise `ValueError` if `default_ttl < 0`.
- `create_key()` must raise `ValueError` if `current_time < 0`.
- `create_key()` must raise `ValueError` if `ttl` is not `None` and `ttl < 0`.
- `rotate_key()` must raise `ValueError` if `current_time < 0`.
- `expire_keys()` must raise `ValueError` if `current_time < 0`.
- `list_keys()` must raise `ValueError` for any `status` filter other than `None`, `"active"`, `"revoked"`, `"rotated"`, or `"expired"`.
- Failed operations must not change manager state.

## Notes

Use the explicit time parameters in tests instead of sleeping. Expiry is a lifecycle transition layered on top of the existing key model, not an automatic background task.