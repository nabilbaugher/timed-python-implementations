# Level 2 tests for problem_8
# Run with: pytest test_level_2.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import InventoryManager


class TestLevel2:
    def test_add_item_restock_and_get_item(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 5)

        assert manager.get_item("sku-1") == {
            "sku": "sku-1",
            "name": "Keyboard",
            "total_quantity": 5,
            "reserved_quantity": 0,
            "available_quantity": 5,
        }

    def test_single_item_reserve_release_and_fulfill(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 5)

        assert manager.reserve("res-1", "sku-1", 2) is True
        assert manager.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "items": {"sku-1": 2},
            "status": "active",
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

    def test_reserve_returns_false_when_stock_is_insufficient(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 1)

        assert manager.reserve("res-1", "sku-1", 2) is False
        assert manager.get_reservation("res-1") is None

    def test_reserve_items_is_atomic_across_multiple_skus(self):
        manager = InventoryManager()
        manager.add_item("keyboard", "Keyboard")
        manager.add_item("mouse", "Mouse")
        manager.restock("keyboard", 5)
        manager.restock("mouse", 4)

        assert manager.reserve_items(
            "bundle-1",
            {"keyboard": 2, "mouse": 3},
        ) is True

        assert manager.get_reservation("bundle-1") == {
            "reservation_id": "bundle-1",
            "items": {"keyboard": 2, "mouse": 3},
            "status": "active",
        }
        assert manager.get_item("keyboard")["available_quantity"] == 3
        assert manager.get_item("mouse")["available_quantity"] == 1

    def test_reserve_items_returns_false_without_partial_updates(self):
        manager = InventoryManager()
        manager.add_item("keyboard", "Keyboard")
        manager.add_item("mouse", "Mouse")
        manager.restock("keyboard", 5)
        manager.restock("mouse", 1)

        assert manager.reserve_items(
            "bundle-1",
            {"keyboard": 2, "mouse": 3},
        ) is False

        assert manager.get_reservation("bundle-1") is None
        assert manager.get_item("keyboard")["available_quantity"] == 5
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

    def test_list_reservations_filters_by_status_and_sku(self):
        manager = InventoryManager()
        manager.add_item("keyboard", "Keyboard")
        manager.add_item("mouse", "Mouse")
        manager.restock("keyboard", 5)
        manager.restock("mouse", 5)
        manager.reserve("res-1", "keyboard", 1)
        manager.reserve_items("res-2", {"keyboard": 1, "mouse": 1})
        manager.reserve("res-3", "mouse", 1)
        manager.release("res-2")
        manager.fulfill("res-3")

        assert manager.list_reservations() == [
            {
                "reservation_id": "res-1",
                "items": {"keyboard": 1},
                "status": "active",
            },
            {
                "reservation_id": "res-2",
                "items": {"keyboard": 1, "mouse": 1},
                "status": "released",
            },
            {
                "reservation_id": "res-3",
                "items": {"mouse": 1},
                "status": "fulfilled",
            },
        ]
        assert [res["reservation_id"] for res in manager.list_reservations(sku="keyboard")] == [
            "res-1",
            "res-2",
        ]
        assert manager.list_reservations(status="released", sku="keyboard") == [
            {
                "reservation_id": "res-2",
                "items": {"keyboard": 1, "mouse": 1},
                "status": "released",
            }
        ]
        assert manager.list_reservations(sku="missing") == []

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
            manager.reserve("res-2", "missing", 1)

        with pytest.raises(ValueError):
            manager.reserve("res-1", "keyboard", 1)

        with pytest.raises(ValueError):
            manager.reserve_items("", {"keyboard": 1})

        with pytest.raises(ValueError):
            manager.reserve_items("bad-1", {})

        with pytest.raises(ValueError):
            manager.reserve_items("bad-2", {"   ": 1})

        with pytest.raises(ValueError):
            manager.reserve_items("bad-3", {"keyboard": 1, "missing": 1})

        with pytest.raises(ValueError):
            manager.reserve_items("bad-4", {"keyboard": 0})

        with pytest.raises(ValueError):
            manager.list_reservations(status="expired")

        with pytest.raises(ValueError):
            manager.list_reservations(sku="   ")

        assert manager.get_item("keyboard") == {
            "sku": "keyboard",
            "name": "Keyboard",
            "total_quantity": 3,
            "reserved_quantity": 1,
            "available_quantity": 2,
        }
        assert manager.get_reservation("bad-3") is None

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
        manager.reserve_items("res-1", {"keyboard": 1, "mouse": 1})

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
        }
