# Overview

Keep all Level 1 behaviour and add resource moves plus filtered listing of grants.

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
    ) -> None
    def revoke_access(self, grant_id: str) -> None
    def check_access(self, user_id: str, resource_id: str, permission: str) -> bool
    def get_resource(self, resource_id: str) -> dict | None
    def get_grant(self, grant_id: str) -> dict | None
    def list_grants(
        self,
        user_id: str | None = None,
        resource_id: str | None = None,
        permission: str | None = None,
        status: str | None = None,
    ) -> list[dict]
```

## Behaviour specification

1. All Level 1 behaviour still applies.
2. `move_resource(resource_id, new_parent_id)` changes the resource's parent. When `new_parent_id is None`, the resource becomes a root resource.
3. Moving a resource also moves its entire subtree. The descendants keep their same relative structure.
4. After a successful move, `check_access()` must use the new ancestry immediately.
5. A resource cannot be moved under itself.
6. A resource cannot be moved under any of its own descendants.
7. `list_grants()` returns every grant in original grant creation order.
8. `list_grants(user_id="...")` returns only grants for that user.
9. `list_grants(resource_id="...")` returns only grants attached to that resource.
10. `list_grants(permission="...")` returns only grants with that permission.
11. `list_grants(status="...")` returns only grants with that status.
12. If multiple filters are provided, `list_grants()` returns only grants matching all provided filters.
13. In Level 2, valid `status` filters are `"active"` and `"revoked"`.
14. The dictionaries returned by `list_grants()` must contain exactly these keys: `grant_id`, `user_id`, `resource_id`, `permission`, and `status`.
15. A `user_id`, `resource_id`, or `permission` filter for unknown data returns an empty list.

## Error handling

- All Level 1 error handling still applies.
- `move_resource()` must raise `ValueError` if `resource_id` is empty or contains only whitespace.
- `move_resource()` must raise `ValueError` if `resource_id` does not exist.
- `move_resource()` must raise `ValueError` if `new_parent_id` is not `None` and is empty or contains only whitespace.
- `move_resource()` must raise `ValueError` if `new_parent_id` does not exist.
- `move_resource()` must raise `ValueError` if `new_parent_id` is the same resource as `resource_id`.
- `move_resource()` must raise `ValueError` if `new_parent_id` is a descendant of `resource_id`.
- `list_grants()` must raise `ValueError` if `user_id` is empty or contains only whitespace.
- `list_grants()` must raise `ValueError` if `resource_id` is empty or contains only whitespace.
- `list_grants()` must raise `ValueError` if `permission` is empty or contains only whitespace.
- `list_grants()` must raise `ValueError` for any `status` filter other than `None`, `"active"`, or `"revoked"`.
- Failed operations must not change system state.

## Notes

Moving resources changes only the tree structure. Existing grants stay attached to the same `resource_id` records, but the effective inherited access seen by `check_access()` may change because the ancestry changed.
