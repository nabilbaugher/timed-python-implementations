# Overview

Build a hierarchical permission manager that stores resources in a parent-child tree, records user grants on those resources, and answers whether a user has a permission on a resource through direct or inherited access.

## Class and method signatures

```python
class PermissionManager:
    def __init__(self) -> None
    def create_resource(self, resource_id: str, parent_id: str | None = None) -> None
    def grant_access(
        self,
        grant_id: str,
        user_id: str,
        resource_id: str,
        permission: str,
    ) -> None
    def revoke_access(self, grant_id: str) -> None
    def check_access(self, user_id: str, resource_id: str, permission: str) -> bool
    def get_resource(self, resource_id: str) -> dict | None
    def get_grant(self, grant_id: str) -> dict | None
```

## Behaviour specification

1. `create_resource(resource_id, parent_id)` creates a new resource. When `parent_id is None`, the resource is created as a root resource.
2. When `parent_id` is provided, the parent resource must already exist.
3. `grant_access(grant_id, user_id, resource_id, permission)` creates a new grant with status `"active"` for an existing resource.
4. `check_access(user_id, resource_id, permission)` returns `True` when there is at least one active grant for that `user_id` and `permission` on the resource itself or on any ancestor of that resource.
5. Access inheritance flows only from ancestor to descendant. A grant on a child resource does not grant access to its parent or siblings.
6. `revoke_access(grant_id)` changes an active grant to `"revoked"`.
7. Revoked grants no longer authorize access.
8. `check_access()` returns `False` if the target resource does not exist.
9. `get_resource(resource_id)` returns `None` if the resource does not exist.
10. If the resource exists, `get_resource(resource_id)` returns a dictionary with exactly these keys: `resource_id` and `parent_id`.
11. `get_grant(grant_id)` returns `None` if the grant does not exist.
12. If the grant exists, `get_grant(grant_id)` returns a dictionary with exactly these keys: `grant_id`, `user_id`, `resource_id`, `permission`, and `status`.

## Error handling

- `create_resource()` must raise `ValueError` if `resource_id` is empty or contains only whitespace.
- `create_resource()` must raise `ValueError` if `resource_id` already exists.
- `create_resource()` must raise `ValueError` if `parent_id` is not `None` and is empty or contains only whitespace.
- `create_resource()` must raise `ValueError` if `parent_id` does not exist.
- `grant_access()` must raise `ValueError` if `grant_id` is empty or contains only whitespace.
- `grant_access()` must raise `ValueError` if `user_id` is empty or contains only whitespace.
- `grant_access()` must raise `ValueError` if `resource_id` is empty or contains only whitespace.
- `grant_access()` must raise `ValueError` if `permission` is empty or contains only whitespace.
- `grant_access()` must raise `ValueError` if `grant_id` already exists.
- `grant_access()` must raise `ValueError` if `resource_id` does not exist.
- `revoke_access()` must raise `ValueError` if `grant_id` is empty or contains only whitespace.
- `revoke_access()` must raise `ValueError` if `grant_id` does not exist.
- `revoke_access()` must raise `ValueError` if the grant is not currently `"active"`.
- `check_access()` must raise `ValueError` if `user_id` is empty or contains only whitespace.
- `check_access()` must raise `ValueError` if `resource_id` is empty or contains only whitespace.
- `check_access()` must raise `ValueError` if `permission` is empty or contains only whitespace.
- Failed operations must not change system state.

## Notes

Returned dictionaries should be safe for the caller to inspect without mutating internal state. Multiple different grants may exist for the same user, resource, and permission as long as their `grant_id` values are different.
