# Level 4 tests for problem_8
# Run with: pytest test_level_4.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import InventoryManager


class TestLevel4:
    def test_single_item_reserve_release_and_fulfill(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 5)

        assert manager.reserve("res-1", "sku-1", 2) is True
        assert manager.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "items": {"sku-1": 2},
            "status": "active",
            "expires_at": None,
        }

        manager.release("res-1")
        assert manager.get_item("sku-1")["available_quantity"] == 5

        manager.reserve("res-2", "sku-1", 3)
        manager.fulfill("res-2")
        assert manager.get_item("sku-1") == {
            "sku": "sku-1",
            "name": "Keyboard",
            "total_quantity": 2,
            "reserved_quantity": 0,
            "available_quantity": 2,
        }

    def test_reserve_items_is_atomic_and_can_be_listed(self):
        manager = InventoryManager()
        manager.add_item("keyboard", "Keyboard")
        manager.add_item("mouse", "Mouse")
        manager.restock("keyboard", 5)
        manager.restock("mouse", 4)

        assert manager.reserve_items(
            "bundle-1",
            {"keyboard": 2, "mouse": 3},
        ) is True
        assert manager.reserve_items(
            "bundle-2",
            {"keyboard": 10, "mouse": 1},
        ) is False

        assert manager.list_reservations(sku="keyboard") == [
            {
                "reservation_id": "bundle-1",
                "items": {"keyboard": 2, "mouse": 3},
                "status": "active",
                "expires_at": None,
            }
        ]
        assert manager.get_item("mouse")["available_quantity"] == 1

    def test_expire_releases_due_active_reservations_in_creation_order(self):
        manager = InventoryManager()
        manager.add_item("keyboard", "Keyboard")
        manager.add_item("mouse", "Mouse")
        manager.restock("keyboard", 5)
        manager.restock("mouse", 5)
        manager.reserve("res-1", "keyboard", 2, expires_at=10)
        manager.reserve_items("res-2", {"keyboard": 1, "mouse": 2}, expires_at=5)
        manager.reserve("res-3", "mouse", 1, expires_at=None)

        assert manager.expire(10) == ["res-1", "res-2"]
        assert manager.expire(10) == []
        assert manager.get_reservation("res-1")["status"] == "expired"
        assert manager.get_reservation("res-3")["status"] == "active"
        assert manager.get_item("keyboard")["available_quantity"] == 5

    def test_waitlisted_single_item_reservation_promotes_on_restock(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")

        assert manager.reserve("wait-1", "sku-1", 2, allow_waitlist=True) is True

        assert manager.get_reservation("wait-1") == {
            "reservation_id": "wait-1",
            "items": {"sku-1": 2},
            "status": "waiting",
            "expires_at": None,
        }
        assert manager.get_item("sku-1")["reserved_quantity"] == 0

        manager.restock("sku-1", 2)

        assert manager.get_reservation("wait-1") == {
            "reservation_id": "wait-1",
            "items": {"sku-1": 2},
            "status": "active",
            "expires_at": None,
        }
        assert manager.get_item("sku-1") == {
            "sku": "sku-1",
            "name": "Keyboard",
            "total_quantity": 2,
            "reserved_quantity": 2,
            "available_quantity": 0,
        }

    def test_waitlisted_multi_item_reservation_promotes_when_all_items_available(self):
        manager = InventoryManager()
        manager.add_item("keyboard", "Keyboard")
        manager.add_item("mouse", "Mouse")
        manager.restock("keyboard", 1)

        assert manager.reserve_items(
            "bundle-1",
            {"keyboard": 1, "mouse": 1},
            allow_waitlist=True,
        ) is True

        assert manager.get_reservation("bundle-1")["status"] == "waiting"
        assert manager.get_item("keyboard")["reserved_quantity"] == 0

        manager.restock("mouse", 1)

        assert manager.get_reservation("bundle-1")["status"] == "active"
        assert manager.get_item("keyboard")["reserved_quantity"] == 1
        assert manager.get_item("mouse")["reserved_quantity"] == 1

    def test_allow_waitlist_false_preserves_insufficient_stock_behaviour(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")

        assert manager.reserve("res-1", "sku-1", 1) is False
        assert manager.reserve_items("res-2", {"sku-1": 1}) is False

        assert manager.get_reservation("res-1") is None
        assert manager.get_reservation("res-2") is None

    def test_waitlist_promotion_scans_in_creation_order_but_can_skip_blocked_requests(self):
        manager = InventoryManager()
        manager.add_item("keyboard", "Keyboard")
        manager.add_item("mouse", "Mouse")
        manager.reserve_items(
            "blocked-first",
            {"keyboard": 1, "mouse": 1},
            allow_waitlist=True,
        )
        manager.reserve("ready-second", "keyboard", 1, allow_waitlist=True)

        manager.restock("keyboard", 1)

        assert manager.get_reservation("blocked-first")["status"] == "waiting"
        assert manager.get_reservation("ready-second")["status"] == "active"
        assert manager.get_item("keyboard")["available_quantity"] == 0

    def test_release_and_expire_trigger_waitlist_promotion(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 2)
        manager.reserve("active-1", "sku-1", 2)
        manager.reserve("wait-1", "sku-1", 1, allow_waitlist=True)
        manager.reserve("wait-2", "sku-1", 1, expires_at=10, allow_waitlist=True)

        manager.release("active-1")

        assert manager.get_reservation("wait-1")["status"] == "active"
        assert manager.get_reservation("wait-2")["status"] == "active"
        assert manager.get_item("sku-1")["available_quantity"] == 0

        assert manager.expire(10) == ["wait-2"]
        assert manager.get_item("sku-1")["available_quantity"] == 1

    def test_waiting_reservation_can_be_released_or_expired_without_stock_changes(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.reserve("wait-release", "sku-1", 1, allow_waitlist=True)
        manager.reserve("wait-expire", "sku-1", 1, expires_at=5, allow_waitlist=True)

        manager.release("wait-release")
        assert manager.expire(5) == ["wait-expire"]

        assert manager.get_reservation("wait-release")["status"] == "released"
        assert manager.get_reservation("wait-expire")["status"] == "expired"
        assert manager.get_item("sku-1") == {
            "sku": "sku-1",
            "name": "Keyboard",
            "total_quantity": 0,
            "reserved_quantity": 0,
            "available_quantity": 0,
        }

    def test_list_reservations_accepts_waiting_status_filter(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.reserve("wait-1", "sku-1", 1, allow_waitlist=True)

        assert manager.list_reservations(status="waiting") == [
            {
                "reservation_id": "wait-1",
                "items": {"sku-1": 1},
                "status": "waiting",
                "expires_at": None,
            }
        ]

    def test_invalid_inputs_do_not_trigger_waitlist_promotion(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.reserve("wait-1", "sku-1", 1, allow_waitlist=True)

        with pytest.raises(ValueError):
            manager.restock("sku-1", 0)

        with pytest.raises(ValueError):
            manager.reserve("bad", "missing", 1, allow_waitlist=True)

        with pytest.raises(ValueError):
            manager.list_reservations(status="cancelled")

        assert manager.get_reservation("wait-1")["status"] == "waiting"
        assert manager.get_item("sku-1")["available_quantity"] == 0

    def test_fulfill_requires_active_reservation_even_with_waitlist(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.reserve("wait-1", "sku-1", 1, allow_waitlist=True)

        with pytest.raises(ValueError):
            manager.fulfill("wait-1")

        manager.restock("sku-1", 1)
        manager.fulfill("wait-1")

        assert manager.get_reservation("wait-1")["status"] == "fulfilled"

    def test_returned_dictionaries_are_defensive_copies(self):
        manager = InventoryManager()
        manager.add_item("keyboard", "Keyboard")
        manager.add_item("mouse", "Mouse")
        manager.restock("keyboard", 3)
        manager.restock("mouse", 3)
        manager.reserve_items("res-1", {"keyboard": 1, "mouse": 1}, expires_at=5)

        item = manager.get_item("keyboard")
        reservation = manager.get_reservation("res-1")
        listed = manager.list_reservations()[0]

        assert item is not None
        assert reservation is not None

        item["available_quantity"] = 99
        reservation["items"]["keyboard"] = 99
        listed["items"]["mouse"] = 99

        assert manager.get_item("keyboard")["available_quantity"] == 2
        assert manager.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "items": {"keyboard": 1, "mouse": 1},
            "status": "active",
            "expires_at": 5,
        }
