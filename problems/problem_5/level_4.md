# Overview

Keep all Level 3 behaviour and make the coupon manager safe to use from multiple Python threads at the same time.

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

1. All Level 1 through Level 3 behaviour still applies.
2. All public methods must be safe to call concurrently from multiple threads in a single Python process.
3. Concurrent `redeem()` calls must not create more successful redemptions than the coupon has available uses.
4. Concurrent `redeem()` calls must not create duplicate redemptions with the same `redemption_id`.
5. Concurrent `revoke_redemption()` calls must not return the same coupon use more than once.
6. When `redeem()`, `deactivate_coupon()`, and `revoke_redemption()` overlap, the system must remain internally consistent.
7. For every coupon at every observable point, `remaining_uses` must stay between `0` and `max_uses`, inclusive.
8. For every coupon at every observable point, `remaining_uses` must equal `max_uses - number_of_active_redemptions_for_that_coupon`.

## Error handling

- All Level 1 through Level 3 error handling still applies.
- A concurrency-safe implementation must preserve the same exceptions and return values described in earlier levels.

## Notes

You may assume a single Python process with shared memory. You do not need cross-process coordination or persistence.
