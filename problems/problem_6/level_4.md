# Overview

Keep all Level 3 behaviour and make the permission manager safe to use from multiple Python threads at the same time.

## Class and method signatures

```python
class PermissionManager:
    def __init__(self) -> None
    def create_resource(self, resource_id: str, parent_id: str | None = None) -> None
    def move_resource(self, resource_id: str, new_parent_id: str | None) -> None
    def grant_access(
        self,
        grant_id: str,
        user_id: str,
        resource_id: str,
        permission: str,
        starts_at: int | None = None,
        expires_at: int | None = None,
    ) -> None
    def revoke_access(self, grant_id: str) -> None
    def check_access(
        self,
        user_id: str,
        resource_id: str,
        permission: str,
        current_time: int = 0,
    ) -> bool
    def get_resource(self, resource_id: str) -> dict | None
    def get_grant(self, grant_id: str) -> dict | None
    def list_grants(
        self,
        user_id: str | None = None,
        resource_id: str | None = None,
        permission: str | None = None,
        status: str | None = None,
    ) -> list[dict]
    def list_accessible_resources(
        self,
        user_id: str,
        permission: str,
        current_time: int,
    ) -> list[dict]
```

## Behaviour specification

1. All Level 1 through Level 3 behaviour still applies.
2. All public methods must be safe to call concurrently from multiple threads in a single Python process.
3. Concurrent `create_resource()` calls must not corrupt the resource forest or create duplicate resources with the same `resource_id`.
4. Concurrent `grant_access()` calls must not create duplicate grants with the same `grant_id`.
5. Concurrent `revoke_access()` calls must not revoke the same active grant more than once.
6. Concurrent `move_resource()` calls must not create cycles and must not leave any resource pointing to a missing parent.
7. When `move_resource()`, `grant_access()`, and `revoke_access()` overlap with `check_access()` or `list_accessible_resources()`, read operations must always return a boolean or a list and must not observe partially written state.
8. At every observable point, the resource hierarchy must remain a forest: every resource has at most one parent, every non-`None` parent must exist, and no resource may become its own ancestor.

## Error handling

- All Level 1 through Level 3 error handling still applies.
- A concurrency-safe implementation must preserve the same exceptions and return values described in earlier levels.

## Notes

You may assume a single Python process with shared memory. You do not need cross-process coordination or persistence.
