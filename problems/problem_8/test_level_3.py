# Level 3 tests for problem_8
# Run with: pytest test_level_3.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import InventoryManager


class TestLevel3:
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

    def test_release_and_fulfill_apply_to_every_item_in_reservation(self):
        manager = InventoryManager()
        manager.add_item("keyboard", "Keyboard")
        manager.add_item("mouse", "Mouse")
        manager.restock("keyboard", 5)
        manager.restock("mouse", 5)
        manager.reserve_items("released", {"keyboard": 2, "mouse": 1})
        manager.reserve_items("fulfilled", {"keyboard": 1, "mouse": 2})

        manager.release("released")
        manager.fulfill("fulfilled")

        assert manager.get_item("keyboard") == {
            "sku": "keyboard",
            "name": "Keyboard",
            "total_quantity": 4,
            "reserved_quantity": 0,
            "available_quantity": 4,
        }
        assert manager.get_item("mouse") == {
            "sku": "mouse",
            "name": "Mouse",
            "total_quantity": 3,
            "reserved_quantity": 0,
            "available_quantity": 3,
        }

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

        assert manager.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "items": {"keyboard": 2},
            "status": "expired",
            "expires_at": 10,
        }
        assert manager.get_reservation("res-2")["status"] == "expired"
        assert manager.get_reservation("res-3")["status"] == "active"
        assert manager.get_item("keyboard") == {
            "sku": "keyboard",
            "name": "Keyboard",
            "total_quantity": 5,
            "reserved_quantity": 0,
            "available_quantity": 5,
        }
        assert manager.get_item("mouse")["available_quantity"] == 4

    def test_expire_is_idempotent_and_ignores_non_active_reservations(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 5)
        manager.reserve("released", "sku-1", 1, expires_at=5)
        manager.reserve("fulfilled", "sku-1", 1, expires_at=5)
        manager.reserve("active", "sku-1", 1, expires_at=5)
        manager.release("released")
        manager.fulfill("fulfilled")

        assert manager.expire(5) == ["active"]
        assert manager.expire(5) == []
        assert manager.get_reservation("released")["status"] == "released"
        assert manager.get_reservation("fulfilled")["status"] == "fulfilled"

    def test_list_reservations_accepts_expired_status_filter(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 3)
        manager.reserve("res-1", "sku-1", 1, expires_at=1)
        manager.reserve("res-2", "sku-1", 1)

        manager.expire(1)

        assert manager.list_reservations(status="expired") == [
            {
                "reservation_id": "res-1",
                "items": {"sku-1": 1},
                "status": "expired",
                "expires_at": 1,
            }
        ]
        assert [res["reservation_id"] for res in manager.list_reservations(sku="sku-1")] == [
            "res-1",
            "res-2",
        ]

    def test_invalid_inputs_do_not_change_state(self):
        manager = InventoryManager()
        manager.add_item("keyboard", "Keyboard")
        manager.add_item("mouse", "Mouse")
        manager.restock("keyboard", 3)
        manager.restock("mouse", 3)
        manager.reserve("res-1", "keyboard", 1)

        with pytest.raises(ValueError):
            manager.add_item("", "Invalid")

        with pytest.raises(ValueError):
            manager.restock("keyboard", 0)

        with pytest.raises(ValueError):
            manager.reserve("", "keyboard", 1)

        with pytest.raises(ValueError):
            manager.reserve("res-2", "keyboard", 1, expires_at=-1)

        with pytest.raises(ValueError):
            manager.reserve_items("bad-1", {})

        with pytest.raises(ValueError):
            manager.reserve_items("bad-2", {"keyboard": 1}, expires_at=-1)

        with pytest.raises(ValueError):
            manager.reserve_items("bad-3", {"keyboard": 1, "missing": 1})

        with pytest.raises(ValueError):
            manager.expire(-1)

        with pytest.raises(ValueError):
            manager.list_reservations(status="waiting")

        assert manager.get_item("keyboard") == {
            "sku": "keyboard",
            "name": "Keyboard",
            "total_quantity": 3,
            "reserved_quantity": 1,
            "available_quantity": 2,
        }
        assert manager.get_reservation("bad-2") is None

    def test_release_and_fulfill_require_active_reservations(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 3)
        manager.reserve("released", "sku-1", 1)
        manager.reserve("fulfilled", "sku-1", 1)

        with pytest.raises(ValueError):
            manager.release("")

        with pytest.raises(ValueError):
            manager.release("missing")

        with pytest.raises(ValueError):
            manager.fulfill("")

        with pytest.raises(ValueError):
            manager.fulfill("missing")

        manager.release("released")
        manager.fulfill("fulfilled")

        with pytest.raises(ValueError):
            manager.release("released")

        with pytest.raises(ValueError):
            manager.fulfill("fulfilled")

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
