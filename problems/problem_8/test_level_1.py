# Level 1 tests for problem_8
# Run with: pytest test_level_1.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import InventoryManager


class TestLevel1:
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

    def test_reserve_updates_quantities_and_stores_reservation(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 5)

        assert manager.reserve("res-1", "sku-1", 2) is True

        assert manager.get_item("sku-1") == {
            "sku": "sku-1",
            "name": "Keyboard",
            "total_quantity": 5,
            "reserved_quantity": 2,
            "available_quantity": 3,
        }
        assert manager.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "items": {"sku-1": 2},
            "status": "active",
        }

    def test_reserve_returns_false_when_stock_is_insufficient(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 1)

        assert manager.reserve("res-1", "sku-1", 2) is False

        assert manager.get_reservation("res-1") is None
        assert manager.get_item("sku-1") == {
            "sku": "sku-1",
            "name": "Keyboard",
            "total_quantity": 1,
            "reserved_quantity": 0,
            "available_quantity": 1,
        }

    def test_release_returns_reserved_stock_to_available(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 5)
        manager.reserve("res-1", "sku-1", 2)

        manager.release("res-1")

        assert manager.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "items": {"sku-1": 2},
            "status": "released",
        }
        assert manager.get_item("sku-1") == {
            "sku": "sku-1",
            "name": "Keyboard",
            "total_quantity": 5,
            "reserved_quantity": 0,
            "available_quantity": 5,
        }

    def test_fulfill_consumes_reserved_stock(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 5)
        manager.reserve("res-1", "sku-1", 2)

        manager.fulfill("res-1")

        assert manager.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "items": {"sku-1": 2},
            "status": "fulfilled",
        }
        assert manager.get_item("sku-1") == {
            "sku": "sku-1",
            "name": "Keyboard",
            "total_quantity": 3,
            "reserved_quantity": 0,
            "available_quantity": 3,
        }

    def test_missing_item_and_reservation_return_none(self):
        manager = InventoryManager()

        assert manager.get_item("missing") is None
        assert manager.get_reservation("missing") is None

    def test_add_item_rejects_invalid_and_duplicate_values(self):
        manager = InventoryManager()

        with pytest.raises(ValueError):
            manager.add_item("", "Keyboard")

        with pytest.raises(ValueError):
            manager.add_item("   ", "Keyboard")

        with pytest.raises(ValueError):
            manager.add_item("sku-1", "")

        manager.add_item("sku-1", "Keyboard")

        with pytest.raises(ValueError):
            manager.add_item("sku-1", "Another Keyboard")

    def test_restock_requires_existing_item_and_positive_quantity(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")

        with pytest.raises(ValueError):
            manager.restock("", 1)

        with pytest.raises(ValueError):
            manager.restock("missing", 1)

        with pytest.raises(ValueError):
            manager.restock("sku-1", 0)

        assert manager.get_item("sku-1") == {
            "sku": "sku-1",
            "name": "Keyboard",
            "total_quantity": 0,
            "reserved_quantity": 0,
            "available_quantity": 0,
        }

    def test_reserve_rejects_invalid_inputs_without_changing_state(self):
        manager = InventoryManager()
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 3)
        manager.reserve("res-1", "sku-1", 1)

        with pytest.raises(ValueError):
            manager.reserve("", "sku-1", 1)

        with pytest.raises(ValueError):
            manager.reserve("res-2", "   ", 1)

        with pytest.raises(ValueError):
            manager.reserve("res-2", "missing", 1)

        with pytest.raises(ValueError):
            manager.reserve("res-2", "sku-1", 0)

        with pytest.raises(ValueError):
            manager.reserve("res-1", "sku-1", 1)

        assert manager.get_item("sku-1") == {
            "sku": "sku-1",
            "name": "Keyboard",
            "total_quantity": 3,
            "reserved_quantity": 1,
            "available_quantity": 2,
        }
        assert manager.get_reservation("res-2") is None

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
        manager.add_item("sku-1", "Keyboard")
        manager.restock("sku-1", 3)
        manager.reserve("res-1", "sku-1", 1)

        item = manager.get_item("sku-1")
        reservation = manager.get_reservation("res-1")

        assert item is not None
        assert reservation is not None

        item["available_quantity"] = 99
        reservation["items"]["sku-1"] = 99
        reservation["status"] = "tampered"

        assert manager.get_item("sku-1") == {
            "sku": "sku-1",
            "name": "Keyboard",
            "total_quantity": 3,
            "reserved_quantity": 1,
            "available_quantity": 2,
        }
        assert manager.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "items": {"sku-1": 1},
            "status": "active",
        }
