# Overview

Keep all Level 1 behaviour and add coupon deactivation plus filtered listing of redemptions.

## Class and method signatures

```python
class CouponManager:
    def __init__(self) -> None
    def create_coupon(self, coupon_id: str, max_uses: int) -> None
    def deactivate_coupon(self, coupon_id: str) -> None
    def redeem(self, redemption_id: str, coupon_id: str, user_id: str) -> None
    def revoke_redemption(self, redemption_id: str) -> None
    def get_coupon(self, coupon_id: str) -> dict | None
    def get_redemption(self, redemption_id: str) -> dict | None
    def list_redemptions(
        self,
        coupon_id: str | None = None,
        user_id: str | None = None,
        status: str | None = None,
    ) -> list[dict]
```

## Behaviour specification

1. All Level 1 behaviour still applies.
2. `deactivate_coupon(coupon_id)` changes an active coupon's status to `"inactive"`.
3. An inactive coupon cannot be redeemed.
4. `list_redemptions()` returns every redemption in original redemption creation order.
5. `list_redemptions(coupon_id="...")` returns only redemptions for that coupon.
6. `list_redemptions(user_id="...")` returns only redemptions for that user.
7. `list_redemptions(status="...")` returns only redemptions with that status.
8. If multiple filters are provided, `list_redemptions()` returns only redemptions matching all provided filters.
9. In Level 2, valid `status` filters are `"active"` and `"revoked"`.
10. The dictionaries returned by `list_redemptions()` must contain exactly these keys: `redemption_id`, `coupon_id`, `user_id`, and `status`.
11. A `coupon_id` or `user_id` filter for unknown data returns an empty list.

## Error handling

- All Level 1 error handling still applies.
- `deactivate_coupon()` must raise `ValueError` if `coupon_id` is empty or contains only whitespace.
- `deactivate_coupon()` must raise `ValueError` if `coupon_id` does not exist.
- `deactivate_coupon()` must raise `ValueError` if the coupon is not currently `"active"`.
- `list_redemptions()` must raise `ValueError` if `coupon_id` is empty or contains only whitespace.
- `list_redemptions()` must raise `ValueError` if `user_id` is empty or contains only whitespace.
- `list_redemptions()` must raise `ValueError` for any `status` filter other than `None`, `"active"`, or `"revoked"`.
- Failed operations must not change system state.

## Notes

Deactivating a coupon affects only future redemptions. Existing redemption records keep their current status until they are explicitly revoked.
