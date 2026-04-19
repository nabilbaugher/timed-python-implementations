# Overview

Keep all Level 2 behaviour and add scheduled grant availability using explicit time values supplied by the caller.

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

1. All Level 1 and Level 2 behaviour still applies.
2. `starts_at` and `expires_at` are optional non-negative integer time values.
3. A grant currently authorizes access at `current_time` only when all of the following are true:
   - the grant status is `"active"`
   - `current_time >= starts_at` when `starts_at` is provided
   - `current_time < expires_at` when `expires_at` is provided
4. `check_access(..., current_time)` returns `True` only when there is at least one currently authorizing grant for that user and permission on the resource itself or on any ancestor of that resource.
5. A grant created without `starts_at` or `expires_at` is always time-eligible.
6. `list_accessible_resources(user_id, permission, current_time)` returns every resource the user can currently access for that permission in original resource creation order.
7. The dictionaries returned by `list_accessible_resources()` must contain exactly these keys: `resource_id` and `parent_id`.
8. Each resource appears at most once in `list_accessible_resources()`, even if multiple grants authorize it.
9. Resources whose only matching grants are revoked, not yet started, or already expired must not appear in `list_accessible_resources()`.
10. Availability is checked only when `check_access()` or `list_accessible_resources()` is called. There is no background expiration process.

## Error handling

- All Level 1 and Level 2 error handling still applies.
- `grant_access()` must raise `ValueError` if `starts_at` is not `None` and `starts_at < 0`.
- `grant_access()` must raise `ValueError` if `expires_at` is not `None` and `expires_at < 0`.
- `grant_access()` must raise `ValueError` if both `starts_at` and `expires_at` are provided and `expires_at <= starts_at`.
- `check_access()` must raise `ValueError` if `current_time < 0`.
- `list_accessible_resources()` must raise `ValueError` if `user_id` is empty or contains only whitespace.
- `list_accessible_resources()` must raise `ValueError` if `permission` is empty or contains only whitespace.
- `list_accessible_resources()` must raise `ValueError` if `current_time < 0`.
- Failed operations must not change system state.

## Notes

Use the explicit time parameters in tests instead of sleeping. `expires_at` is exclusive, so a grant with `expires_at == 20` no longer authorizes access at `current_time == 20`.
