# Overview

Keep all Level 3 behaviour and make the API key manager safe to use from multiple Python threads at the same time.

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

1. All Level 1 through Level 3 behaviour still applies.
2. All public methods must be safe to call concurrently from multiple threads in a single Python process.
3. Concurrent `create_key()` calls must not corrupt internal state or create duplicate keys with the same `key_id`.
4. Concurrent `rotate_key()` calls that target the same source key must create at most one replacement key.
5. Concurrent `expire_keys()` calls must not expire the same active key more than once.
6. When `revoke_key()`, `rotate_key()`, and `expire_keys()` overlap on the same active key, that key must finish in exactly one valid status, with no duplicate replacements and no partial state.
7. Concurrent `authorize()` calls may overlap with other methods, but they must always return a boolean and must not observe partially written key records.

## Error handling

- All Level 1 through Level 3 error handling still applies.
- A concurrency-safe implementation must preserve the same exceptions and return values described in earlier levels.

## Notes

You may assume a single Python process with shared memory. You do not need cross-process coordination or persistence.
