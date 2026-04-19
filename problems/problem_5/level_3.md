# Overview

Keep all Level 2 behaviour and add scheduled availability windows using explicit time values supplied by the caller.

## Class and method signatures

```python
class CouponManager:
    def __init__(self) -> None
    def create_coupon(
        self,
        coupon_id: str,
        max_uses: int,
        starts_at: int | None = None,
        expires_at: int | None = None,
    ) -> None
    def deactivate_coupon(self, coupon_id: str) -> None
    def redeem(
        self,
        redemption_id: str,
        coupon_id: str,
        user_id: str,
        current_time: int = 0,
    ) -> None
    def revoke_redemption(self, redemption_id: str) -> None
    def get_coupon(self, coupon_id: str) -> dict | None
    def get_redemption(self, redemption_id: str) -> dict | None
    def list_redemptions(
        self,
        coupon_id: str | None = None,
        user_id: str | None = None,
        status: str | None = None,
    ) -> list[dict]
    def list_available_coupons(self, current_time: int) -> list[dict]
```

## Behaviour specification

1. All Level 1 and Level 2 behaviour still applies.
2. `starts_at` and `expires_at` are optional non-negative integer time values.
3. A coupon is currently available at `current_time` only when all of the following are true:
   - the coupon status is `"active"`
   - `remaining_uses > 0`
   - `current_time >= starts_at` when `starts_at` is provided
   - `current_time < expires_at` when `expires_at` is provided
4. `redeem(..., current_time)` must succeed only when the target coupon is currently available at that time.
5. A coupon created without `starts_at` or `expires_at` is always time-eligible.
6. `list_available_coupons(current_time)` returns every currently available coupon in original coupon creation order.
7. The dictionaries returned by `list_available_coupons()` must contain exactly these keys: `coupon_id`, `max_uses`, `remaining_uses`, and `status`.
8. Coupons that are inactive, exhausted, not yet started, or already expired must not appear in `list_available_coupons()`.
9. Availability is checked only when `redeem()` or `list_available_coupons()` is called. There is no background expiration process.

## Error handling

- All Level 1 and Level 2 error handling still applies.
- `create_coupon()` must raise `ValueError` if `starts_at` is not `None` and `starts_at < 0`.
- `create_coupon()` must raise `ValueError` if `expires_at` is not `None` and `expires_at < 0`.
- `create_coupon()` must raise `ValueError` if both `starts_at` and `expires_at` are provided and `expires_at <= starts_at`.
- `redeem()` must raise `ValueError` if `current_time < 0`.
- `redeem()` must raise `ValueError` if the coupon is not currently available at `current_time`.
- `list_available_coupons()` must raise `ValueError` if `current_time < 0`.
- Failed operations must not change system state.

## Notes

Use the explicit time parameters in tests instead of sleeping. `expires_at` is exclusive, so a coupon with `expires_at == 20` is no longer available at `current_time == 20`.
