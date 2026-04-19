# Level 2 tests for problem_5
# Run with: pytest test_level_2.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import CouponManager


class TestLevel2:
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
