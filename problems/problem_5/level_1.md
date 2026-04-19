# Overview

Build a coupon redemption system that stores named coupons, lets users redeem them while uses remain, and tracks whether each redemption is active or revoked.

## Class and method signatures

```python
class CouponManager:
    def __init__(self) -> None
    def create_coupon(self, coupon_id: str, max_uses: int) -> None
    def redeem(self, redemption_id: str, coupon_id: str, user_id: str) -> None
    def revoke_redemption(self, redemption_id: str) -> None
    def get_coupon(self, coupon_id: str) -> dict | None
    def get_redemption(self, redemption_id: str) -> dict | None
```

## Behaviour specification

1. `create_coupon(coupon_id, max_uses)` creates a new coupon with status `"active"`.
2. A new coupon starts with `remaining_uses == max_uses`.
3. `redeem(redemption_id, coupon_id, user_id)` creates a new redemption with status `"active"` for an existing coupon.
4. Each successful redemption decreases that coupon's `remaining_uses` by exactly `1`.
5. A coupon may be redeemed multiple times until its `remaining_uses` reaches `0`.
6. `revoke_redemption(redemption_id)` changes an active redemption to `"revoked"` and returns one use to that redemption's coupon.
7. `get_coupon(coupon_id)` returns `None` if the coupon does not exist.
8. If the coupon exists, `get_coupon(coupon_id)` returns a dictionary with exactly these keys: `coupon_id`, `max_uses`, `remaining_uses`, and `status`.
9. `get_redemption(redemption_id)` returns `None` if the redemption does not exist.
10. If the redemption exists, `get_redemption(redemption_id)` returns a dictionary with exactly these keys: `redemption_id`, `coupon_id`, `user_id`, and `status`.

## Error handling

- `create_coupon()` must raise `ValueError` if `coupon_id` is empty or contains only whitespace.
- `create_coupon()` must raise `ValueError` if `max_uses <= 0`.
- `create_coupon()` must raise `ValueError` if `coupon_id` already exists.
- `redeem()` must raise `ValueError` if `redemption_id` is empty or contains only whitespace.
- `redeem()` must raise `ValueError` if `coupon_id` is empty or contains only whitespace.
- `redeem()` must raise `ValueError` if `user_id` is empty or contains only whitespace.
- `redeem()` must raise `ValueError` if `redemption_id` already exists.
- `redeem()` must raise `ValueError` if `coupon_id` does not exist.
- `redeem()` must raise `ValueError` if the coupon has no remaining uses.
- `revoke_redemption()` must raise `ValueError` if `redemption_id` is empty or contains only whitespace.
- `revoke_redemption()` must raise `ValueError` if `redemption_id` does not exist.
- `revoke_redemption()` must raise `ValueError` if the redemption is not currently `"active"`.
- Failed operations must not change system state.

## Notes

Returned dictionaries should be safe for the caller to inspect without mutating internal state. Level 1 does not limit how many times the same `user_id` may redeem the same coupon as long as uses remain.
