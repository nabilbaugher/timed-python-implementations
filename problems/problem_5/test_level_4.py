# Level 4 tests for problem_5
# Run with: pytest test_level_4.py -v
# Depends on: solution.py in the same directory

import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from solution import CouponManager


class TestLevel4:
    def test_create_coupon_and_redeem(self):
        manager = CouponManager()
        manager.create_coupon("save-10", 2)

        manager.redeem("red-1", "save-10", "user-1")

        assert manager.get_coupon("save-10") == {
            "coupon_id": "save-10",
            "max_uses": 2,
            "remaining_uses": 1,
            "status": "active",
        }
        assert manager.get_redemption("red-1") == {
            "redemption_id": "red-1",
            "coupon_id": "save-10",
            "user_id": "user-1",
            "status": "active",
        }

    def test_multiple_redemptions_consume_remaining_uses(self):
        manager = CouponManager()
        manager.create_coupon("flash", 2)

        manager.redeem("red-1", "flash", "user-1")
        manager.redeem("red-2", "flash", "user-2")

        with pytest.raises(ValueError):
            manager.redeem("red-3", "flash", "user-3")

        assert manager.get_coupon("flash") == {
            "coupon_id": "flash",
            "max_uses": 2,
            "remaining_uses": 0,
            "status": "active",
        }

    def test_revoke_redemption_restores_one_use(self):
        manager = CouponManager()
        manager.create_coupon("save-20", 1)
        manager.redeem("red-1", "save-20", "user-1")

        manager.revoke_redemption("red-1")

        assert manager.get_coupon("save-20") == {
            "coupon_id": "save-20",
            "max_uses": 1,
            "remaining_uses": 1,
            "status": "active",
        }
        assert manager.get_redemption("red-1") == {
            "redemption_id": "red-1",
            "coupon_id": "save-20",
            "user_id": "user-1",
            "status": "revoked",
        }

    def test_get_methods_return_none_for_missing_ids(self):
        manager = CouponManager()

        assert manager.get_coupon("missing-coupon") is None
        assert manager.get_redemption("missing-redemption") is None

    def test_duplicate_coupon_and_redemption_ids_fail_without_overwriting(self):
        manager = CouponManager()
        manager.create_coupon("save-10", 3)
        manager.redeem("red-1", "save-10", "user-1")

        with pytest.raises(ValueError):
            manager.create_coupon("save-10", 5)

        with pytest.raises(ValueError):
            manager.redeem("red-1", "save-10", "user-2")

        assert manager.get_coupon("save-10") == {
            "coupon_id": "save-10",
            "max_uses": 3,
            "remaining_uses": 2,
            "status": "active",
        }
        assert manager.get_redemption("red-1") == {
            "redemption_id": "red-1",
            "coupon_id": "save-10",
            "user_id": "user-1",
            "status": "active",
        }

    def test_blank_ids_and_invalid_max_uses_fail_without_state_change(self):
        manager = CouponManager()

        with pytest.raises(ValueError):
            manager.create_coupon("", 1)

        with pytest.raises(ValueError):
            manager.create_coupon("   ", 1)

        with pytest.raises(ValueError):
            manager.create_coupon("save-10", 0)

        manager.create_coupon("save-20", 2)

        with pytest.raises(ValueError):
            manager.redeem("", "save-20", "user-1")

        with pytest.raises(ValueError):
            manager.redeem("red-1", "   ", "user-1")

        with pytest.raises(ValueError):
            manager.redeem("red-2", "save-20", "")

        assert manager.get_coupon("save-10") is None
        assert manager.get_coupon("save-20") == {
            "coupon_id": "save-20",
            "max_uses": 2,
            "remaining_uses": 2,
            "status": "active",
        }
        assert manager.get_redemption("red-1") is None
        assert manager.get_redemption("red-2") is None

    def test_redeem_requires_existing_coupon_and_remaining_capacity(self):
        manager = CouponManager()
        manager.create_coupon("flash", 1)
        manager.redeem("red-1", "flash", "user-1")

        with pytest.raises(ValueError):
            manager.redeem("red-2", "missing", "user-2")

        with pytest.raises(ValueError):
            manager.redeem("red-3", "flash", "user-3")

        assert manager.get_coupon("flash") == {
            "coupon_id": "flash",
            "max_uses": 1,
            "remaining_uses": 0,
            "status": "active",
        }
        assert manager.get_redemption("red-2") is None
        assert manager.get_redemption("red-3") is None

    def test_revoke_missing_or_non_active_redemption_fails_without_state_change(self):
        manager = CouponManager()
        manager.create_coupon("save-10", 1)
        manager.redeem("red-1", "save-10", "user-1")

        with pytest.raises(ValueError):
            manager.revoke_redemption("missing")

        manager.revoke_redemption("red-1")

        with pytest.raises(ValueError):
            manager.revoke_redemption("red-1")

        assert manager.get_coupon("save-10") == {
            "coupon_id": "save-10",
            "max_uses": 1,
            "remaining_uses": 1,
            "status": "active",
        }

    def test_returned_dictionaries_are_defensive_copies(self):
        manager = CouponManager()
        manager.create_coupon("save-10", 2)
        manager.redeem("red-1", "save-10", "user-1")

        coupon = manager.get_coupon("save-10")
        redemption = manager.get_redemption("red-1")

        assert coupon is not None
        assert redemption is not None

        coupon["remaining_uses"] = 99
        redemption["status"] = "tampered"

        assert manager.get_coupon("save-10") == {
            "coupon_id": "save-10",
            "max_uses": 2,
            "remaining_uses": 1,
            "status": "active",
        }
        assert manager.get_redemption("red-1") == {
            "redemption_id": "red-1",
            "coupon_id": "save-10",
            "user_id": "user-1",
            "status": "active",
        }

    def test_deactivate_coupon_blocks_future_redemptions(self):
        manager = CouponManager()
        manager.create_coupon("flash", 2)
        manager.redeem("red-1", "flash", "user-1")

        manager.deactivate_coupon("flash")

        with pytest.raises(ValueError):
            manager.redeem("red-2", "flash", "user-2")

        assert manager.get_coupon("flash") == {
            "coupon_id": "flash",
            "max_uses": 2,
            "remaining_uses": 1,
            "status": "inactive",
        }
        assert manager.get_redemption("red-2") is None

    def test_list_redemptions_returns_all_in_creation_order(self):
        manager = CouponManager()
        manager.create_coupon("flash", 4)
        manager.create_coupon("save", 4)
        manager.redeem("red-1", "flash", "user-1")
        manager.redeem("red-2", "save", "user-2")
        manager.redeem("red-3", "flash", "user-1")
        manager.revoke_redemption("red-2")

        assert manager.list_redemptions() == [
            {
                "redemption_id": "red-1",
                "coupon_id": "flash",
                "user_id": "user-1",
                "status": "active",
            },
            {
                "redemption_id": "red-2",
                "coupon_id": "save",
                "user_id": "user-2",
                "status": "revoked",
            },
            {
                "redemption_id": "red-3",
                "coupon_id": "flash",
                "user_id": "user-1",
                "status": "active",
            },
        ]

    def test_list_redemptions_can_filter_by_coupon_user_and_status(self):
        manager = CouponManager()
        manager.create_coupon("flash", 5)
        manager.create_coupon("save", 5)
        manager.redeem("red-1", "flash", "user-1")
        manager.redeem("red-2", "save", "user-2")
        manager.redeem("red-3", "flash", "user-2")
        manager.revoke_redemption("red-2")

        assert manager.list_redemptions(coupon_id="flash") == [
            {
                "redemption_id": "red-1",
                "coupon_id": "flash",
                "user_id": "user-1",
                "status": "active",
            },
            {
                "redemption_id": "red-3",
                "coupon_id": "flash",
                "user_id": "user-2",
                "status": "active",
            },
        ]
        assert manager.list_redemptions(user_id="user-2") == [
            {
                "redemption_id": "red-2",
                "coupon_id": "save",
                "user_id": "user-2",
                "status": "revoked",
            },
            {
                "redemption_id": "red-3",
                "coupon_id": "flash",
                "user_id": "user-2",
                "status": "active",
            },
        ]
        assert manager.list_redemptions(status="revoked") == [
            {
                "redemption_id": "red-2",
                "coupon_id": "save",
                "user_id": "user-2",
                "status": "revoked",
            }
        ]
        assert manager.list_redemptions(coupon_id="flash", user_id="user-2") == [
            {
                "redemption_id": "red-3",
                "coupon_id": "flash",
                "user_id": "user-2",
                "status": "active",
            }
        ]

    def test_list_redemptions_unknown_filters_return_empty_lists(self):
        manager = CouponManager()
        manager.create_coupon("flash", 2)
        manager.redeem("red-1", "flash", "user-1")

        assert manager.list_redemptions(coupon_id="missing") == []
        assert manager.list_redemptions(user_id="missing-user") == []

    def test_invalid_deactivate_and_listing_inputs_fail_without_state_change(self):
        manager = CouponManager()
        manager.create_coupon("flash", 2)
        manager.redeem("red-1", "flash", "user-1")

        with pytest.raises(ValueError):
            manager.deactivate_coupon("")

        with pytest.raises(ValueError):
            manager.deactivate_coupon("missing")

        manager.deactivate_coupon("flash")

        with pytest.raises(ValueError):
            manager.deactivate_coupon("flash")

        with pytest.raises(ValueError):
            manager.list_redemptions(coupon_id="   ")

        with pytest.raises(ValueError):
            manager.list_redemptions(user_id="")

        with pytest.raises(ValueError):
            manager.list_redemptions(status="inactive")

        assert manager.get_coupon("flash") == {
            "coupon_id": "flash",
            "max_uses": 2,
            "remaining_uses": 1,
            "status": "inactive",
        }

    def test_scheduled_coupon_is_redeemable_only_within_its_window(self):
        manager = CouponManager()
        manager.create_coupon("windowed", 2, starts_at=10, expires_at=20)
        manager.create_coupon("boundary", 1, expires_at=20)

        with pytest.raises(ValueError):
            manager.redeem("red-1", "windowed", "user-1", current_time=9)

        manager.redeem("red-2", "windowed", "user-1", current_time=10)

        with pytest.raises(ValueError):
            manager.redeem("red-3", "windowed", "user-2", current_time=20)

        with pytest.raises(ValueError):
            manager.redeem("red-4", "boundary", "user-3", current_time=20)

        assert manager.get_coupon("windowed") == {
            "coupon_id": "windowed",
            "max_uses": 2,
            "remaining_uses": 1,
            "status": "active",
        }
        assert manager.get_redemption("red-1") is None
        assert manager.get_redemption("red-2") == {
            "redemption_id": "red-2",
            "coupon_id": "windowed",
            "user_id": "user-1",
            "status": "active",
        }
        assert manager.get_redemption("red-3") is None
        assert manager.get_redemption("red-4") is None

    def test_list_available_coupons_respects_time_windows_status_and_remaining_uses(self):
        manager = CouponManager()
        manager.create_coupon("always-on", 3)
        manager.create_coupon("future", 2, starts_at=10)
        manager.create_coupon("expiring", 2, expires_at=8)
        manager.create_coupon("windowed", 2, starts_at=4, expires_at=12)
        manager.create_coupon("sold-out", 1)
        manager.create_coupon("inactive", 2)

        manager.redeem("red-1", "sold-out", "user-1", current_time=5)
        manager.deactivate_coupon("inactive")

        assert manager.list_available_coupons(5) == [
            {
                "coupon_id": "always-on",
                "max_uses": 3,
                "remaining_uses": 3,
                "status": "active",
            },
            {
                "coupon_id": "expiring",
                "max_uses": 2,
                "remaining_uses": 2,
                "status": "active",
            },
            {
                "coupon_id": "windowed",
                "max_uses": 2,
                "remaining_uses": 2,
                "status": "active",
            },
        ]

        assert manager.list_available_coupons(10) == [
            {
                "coupon_id": "always-on",
                "max_uses": 3,
                "remaining_uses": 3,
                "status": "active",
            },
            {
                "coupon_id": "future",
                "max_uses": 2,
                "remaining_uses": 2,
                "status": "active",
            },
            {
                "coupon_id": "windowed",
                "max_uses": 2,
                "remaining_uses": 2,
                "status": "active",
            },
        ]

    def test_invalid_schedule_and_time_inputs_fail_without_state_change(self):
        manager = CouponManager()

        with pytest.raises(ValueError):
            manager.create_coupon("bad-start", 1, starts_at=-1)

        with pytest.raises(ValueError):
            manager.create_coupon("bad-expiry", 1, expires_at=-1)

        with pytest.raises(ValueError):
            manager.create_coupon("bad-window", 1, starts_at=5, expires_at=5)

        manager.create_coupon("good", 2, starts_at=3, expires_at=9)

        with pytest.raises(ValueError):
            manager.redeem("red-1", "good", "user-1", current_time=-1)

        with pytest.raises(ValueError):
            manager.list_available_coupons(-1)

        assert manager.get_coupon("bad-start") is None
        assert manager.get_coupon("bad-expiry") is None
        assert manager.get_coupon("bad-window") is None
        assert manager.get_coupon("good") == {
            "coupon_id": "good",
            "max_uses": 2,
            "remaining_uses": 2,
            "status": "active",
        }

    def test_concurrent_redeem_does_not_oversubscribe_coupon(self):
        manager = CouponManager()
        manager.create_coupon("flash", 2)
        barrier = threading.Barrier(5)

        def attempt(index):
            barrier.wait()
            try:
                manager.redeem(f"red-{index}", "flash", f"user-{index}")
                return "success"
            except ValueError:
                return "error"

        with ThreadPoolExecutor(max_workers=5) as executor:
            results = list(executor.map(attempt, range(5)))

        assert results.count("success") == 2
        assert results.count("error") == 3
        assert manager.get_coupon("flash") == {
            "coupon_id": "flash",
            "max_uses": 2,
            "remaining_uses": 0,
            "status": "active",
        }
        assert len(manager.list_redemptions(status="active")) == 2

    def test_concurrent_duplicate_redemption_id_only_one_succeeds(self):
        manager = CouponManager()
        manager.create_coupon("flash", 5)
        barrier = threading.Barrier(4)

        def attempt(index):
            barrier.wait()
            try:
                manager.redeem("shared-redemption", "flash", f"user-{index}")
                return "success"
            except ValueError:
                return "error"

        with ThreadPoolExecutor(max_workers=4) as executor:
            results = list(executor.map(attempt, range(4)))

        assert results.count("success") == 1
        assert results.count("error") == 3
        assert manager.get_coupon("flash") == {
            "coupon_id": "flash",
            "max_uses": 5,
            "remaining_uses": 4,
            "status": "active",
        }
        assert manager.get_redemption("shared-redemption") is not None
        assert len(manager.list_redemptions()) == 1

    def test_concurrent_revoke_returns_use_only_once(self):
        manager = CouponManager()
        manager.create_coupon("flash", 3)
        manager.redeem("red-1", "flash", "user-1")
        barrier = threading.Barrier(4)

        def attempt(_):
            barrier.wait()
            try:
                manager.revoke_redemption("red-1")
                return "success"
            except ValueError:
                return "error"

        with ThreadPoolExecutor(max_workers=4) as executor:
            results = list(executor.map(attempt, range(4)))

        assert results.count("success") == 1
        assert results.count("error") == 3
        assert manager.get_coupon("flash") == {
            "coupon_id": "flash",
            "max_uses": 3,
            "remaining_uses": 3,
            "status": "active",
        }
        assert manager.get_redemption("red-1") == {
            "redemption_id": "red-1",
            "coupon_id": "flash",
            "user_id": "user-1",
            "status": "revoked",
        }

    def test_concurrent_deactivate_and_redeem_preserve_consistent_state(self):
        manager = CouponManager()
        manager.create_coupon("flash", 1)
        barrier = threading.Barrier(2)

        def deactivate():
            barrier.wait()
            manager.deactivate_coupon("flash")
            return "deactivated"

        def redeem():
            barrier.wait()
            try:
                manager.redeem("red-1", "flash", "user-1")
                return "redeemed"
            except ValueError:
                return "failed"

        with ThreadPoolExecutor(max_workers=2) as executor:
            deactivate_future = executor.submit(deactivate)
            redeem_future = executor.submit(redeem)
            assert deactivate_future.result() == "deactivated"
            redeem_result = redeem_future.result()

        coupon = manager.get_coupon("flash")
        redemptions = manager.list_redemptions()

        assert coupon == {
            "coupon_id": "flash",
            "max_uses": 1,
            "remaining_uses": 0 if redeem_result == "redeemed" else 1,
            "status": "inactive",
        }
        if redeem_result == "redeemed":
            assert redemptions == [
                {
                    "redemption_id": "red-1",
                    "coupon_id": "flash",
                    "user_id": "user-1",
                    "status": "active",
                }
            ]
        else:
            assert redemptions == []
