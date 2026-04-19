# Level 1 tests for problem_3
# Run with: pytest test_level_1.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import InventoryManager


class TestLevel1:
    def test_add_item_and_create_reservation(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 10)

        inventory.reserve("res-1", "widget", 3)

        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 10,
            "available_quantity": 7,
        }
        assert inventory.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "item_id": "widget",
            "quantity": 3,
            "status": "active",
        }

    def test_multiple_reservations_reduce_available_quantity(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 9)

        inventory.reserve("res-1", "widget", 2)
        inventory.reserve("res-2", "widget", 4)

        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 9,
            "available_quantity": 3,
        }

    def test_release_restores_stock(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 8)
        inventory.reserve("res-1", "widget", 5)

        inventory.release("res-1")

        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 8,
            "available_quantity": 8,
        }
        assert inventory.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "item_id": "widget",
            "quantity": 5,
            "status": "released",
        }

    def test_fulfill_keeps_stock_reserved(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 8)
        inventory.reserve("res-1", "widget", 5)

        inventory.fulfill("res-1")

        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 8,
            "available_quantity": 3,
        }
        assert inventory.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "item_id": "widget",
            "quantity": 5,
            "status": "fulfilled",
        }

    def test_get_methods_return_none_for_missing_ids(self):
        inventory = InventoryManager()

        assert inventory.get_item("missing-item") is None
        assert inventory.get_reservation("missing-reservation") is None

    def test_duplicate_item_id_fails_without_overwriting(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 4)

        with pytest.raises(ValueError):
            inventory.add_item("widget", 10)

        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 4,
            "available_quantity": 4,
        }

    def test_duplicate_reservation_id_fails_without_state_change(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 8)
        inventory.reserve("res-1", "widget", 2)

        with pytest.raises(ValueError):
            inventory.reserve("res-1", "widget", 1)

        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 8,
            "available_quantity": 6,
        }
        assert inventory.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "item_id": "widget",
            "quantity": 2,
            "status": "active",
        }

    def test_reserve_requires_existing_item_and_sufficient_stock(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 5)

        with pytest.raises(ValueError):
            inventory.reserve("res-1", "missing", 1)

        with pytest.raises(ValueError):
            inventory.reserve("res-2", "widget", 6)

        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 5,
            "available_quantity": 5,
        }
        assert inventory.get_reservation("res-1") is None
        assert inventory.get_reservation("res-2") is None

    def test_blank_ids_and_nonpositive_quantities_fail(self):
        inventory = InventoryManager()

        with pytest.raises(ValueError):
            inventory.add_item("", 3)

        with pytest.raises(ValueError):
            inventory.add_item("   ", 3)

        with pytest.raises(ValueError):
            inventory.add_item("widget", 0)

        inventory.add_item("widget", 5)

        with pytest.raises(ValueError):
            inventory.reserve("", "widget", 1)

        with pytest.raises(ValueError):
            inventory.reserve("   ", "widget", 1)

        with pytest.raises(ValueError):
            inventory.reserve("res-1", "widget", 0)

        with pytest.raises(ValueError):
            inventory.reserve("res-2", "widget", -1)

        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 5,
            "available_quantity": 5,
        }

    def test_release_and_fulfill_require_active_reservation(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 10)
        inventory.reserve("res-1", "widget", 3)
        inventory.reserve("res-2", "widget", 4)

        with pytest.raises(ValueError):
            inventory.release("missing")

        with pytest.raises(ValueError):
            inventory.fulfill("missing")

        inventory.release("res-1")
        inventory.fulfill("res-2")

        with pytest.raises(ValueError):
            inventory.release("res-1")

        with pytest.raises(ValueError):
            inventory.fulfill("res-1")

        with pytest.raises(ValueError):
            inventory.release("res-2")

        with pytest.raises(ValueError):
            inventory.fulfill("res-2")

        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 10,
            "available_quantity": 6,
        }
