# Level 4 tests for problem_3
# Run with: pytest test_level_4.py -v
# Depends on: solution.py in the same directory

import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from solution import InventoryManager


class TestLevel4:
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

    def test_restock_increases_total_and_available_quantity(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 5)
        inventory.reserve("res-1", "widget", 2)

        inventory.restock("widget", 4)

        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 9,
            "available_quantity": 7,
        }

    def test_list_reservations_returns_all_in_creation_order(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 10)
        inventory.add_item("gizmo", 6)
        inventory.reserve("res-1", "widget", 2)
        inventory.reserve("res-2", "gizmo", 1)
        inventory.reserve("res-3", "widget", 3)
        inventory.release("res-1")
        inventory.fulfill("res-2")

        assert inventory.list_reservations() == [
            {
                "reservation_id": "res-1",
                "item_id": "widget",
                "quantity": 2,
                "status": "released",
            },
            {
                "reservation_id": "res-2",
                "item_id": "gizmo",
                "quantity": 1,
                "status": "fulfilled",
            },
            {
                "reservation_id": "res-3",
                "item_id": "widget",
                "quantity": 3,
                "status": "active",
            },
        ]

    def test_list_reservations_can_filter_by_item_and_status(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 10)
        inventory.add_item("gizmo", 10)
        inventory.reserve("res-1", "widget", 2)
        inventory.reserve("res-2", "gizmo", 3)
        inventory.reserve("res-3", "widget", 1)
        inventory.release("res-1")
        inventory.fulfill("res-2")

        assert inventory.list_reservations(item_id="widget") == [
            {
                "reservation_id": "res-1",
                "item_id": "widget",
                "quantity": 2,
                "status": "released",
            },
            {
                "reservation_id": "res-3",
                "item_id": "widget",
                "quantity": 1,
                "status": "active",
            },
        ]
        assert inventory.list_reservations(status="fulfilled") == [
            {
                "reservation_id": "res-2",
                "item_id": "gizmo",
                "quantity": 3,
                "status": "fulfilled",
            }
        ]
        assert inventory.list_reservations(item_id="widget", status="active") == [
            {
                "reservation_id": "res-3",
                "item_id": "widget",
                "quantity": 1,
                "status": "active",
            }
        ]

    def test_list_unknown_item_returns_empty_list(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 3)
        inventory.reserve("res-1", "widget", 1)

        assert inventory.list_reservations(item_id="missing") == []

    def test_invalid_status_filter_and_restock_inputs_fail_without_state_change(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 5)
        inventory.reserve("res-1", "widget", 2)

        with pytest.raises(ValueError):
            inventory.restock("missing", 1)

        with pytest.raises(ValueError):
            inventory.restock("widget", 0)

        with pytest.raises(ValueError):
            inventory.restock("", 1)

        with pytest.raises(ValueError):
            inventory.list_reservations(status="unknown")

        with pytest.raises(ValueError):
            inventory.list_reservations(item_id="   ")

        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 5,
            "available_quantity": 3,
        }
        assert inventory.list_reservations() == [
            {
                "reservation_id": "res-1",
                "item_id": "widget",
                "quantity": 2,
                "status": "active",
            }
        ]

    def test_expire_reservations_restores_stock_for_due_active_holds(self):
        inventory = InventoryManager(hold_timeout=5)
        inventory.add_item("widget", 10)
        inventory.reserve("res-1", "widget", 2, current_time=0)
        inventory.reserve("res-2", "widget", 3, current_time=4)

        assert inventory.expire_reservations(current_time=4) == []
        assert inventory.expire_reservations(current_time=5) == ["res-1"]
        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 10,
            "available_quantity": 7,
        }
        assert inventory.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "item_id": "widget",
            "quantity": 2,
            "status": "expired",
        }
        assert inventory.get_reservation("res-2") == {
            "reservation_id": "res-2",
            "item_id": "widget",
            "quantity": 3,
            "status": "active",
        }

    def test_expire_reservations_returns_ids_in_creation_order(self):
        inventory = InventoryManager(hold_timeout=5)
        inventory.add_item("widget", 20)
        inventory.reserve("res-1", "widget", 2, current_time=0)
        inventory.reserve("res-2", "widget", 2, current_time=0)
        inventory.reserve("res-3", "widget", 2, current_time=3)

        assert inventory.expire_reservations(current_time=5) == ["res-1", "res-2"]
        assert inventory.expire_reservations(current_time=8) == ["res-3"]

    def test_expiry_is_checked_only_when_expire_method_runs(self):
        inventory = InventoryManager(hold_timeout=5)
        inventory.add_item("widget", 6)
        inventory.reserve("res-1", "widget", 2, current_time=0)

        assert inventory.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "item_id": "widget",
            "quantity": 2,
            "status": "active",
        }
        assert inventory.list_reservations(status="active") == [
            {
                "reservation_id": "res-1",
                "item_id": "widget",
                "quantity": 2,
                "status": "active",
            }
        ]
        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 6,
            "available_quantity": 4,
        }

    def test_zero_hold_timeout_disables_expiry(self):
        inventory = InventoryManager(hold_timeout=0)
        inventory.add_item("widget", 7)
        inventory.reserve("res-1", "widget", 3, current_time=1)

        assert inventory.expire_reservations(current_time=100) == []
        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 7,
            "available_quantity": 4,
        }
        assert inventory.get_reservation("res-1") == {
            "reservation_id": "res-1",
            "item_id": "widget",
            "quantity": 3,
            "status": "active",
        }

    def test_negative_time_arguments_and_timeout_fail_without_state_change(self):
        with pytest.raises(ValueError):
            InventoryManager(hold_timeout=-1)

        inventory = InventoryManager(hold_timeout=5)
        inventory.add_item("widget", 8)

        with pytest.raises(ValueError):
            inventory.reserve("res-1", "widget", 2, current_time=-1)

        inventory.reserve("res-1", "widget", 2, current_time=0)

        with pytest.raises(ValueError):
            inventory.expire_reservations(current_time=-1)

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

    def test_expired_reservations_are_listed_and_cannot_be_fulfilled_or_released(self):
        inventory = InventoryManager(hold_timeout=5)
        inventory.add_item("widget", 8)
        inventory.reserve("res-1", "widget", 3, current_time=0)

        assert inventory.expire_reservations(current_time=5) == ["res-1"]
        assert inventory.list_reservations(status="expired") == [
            {
                "reservation_id": "res-1",
                "item_id": "widget",
                "quantity": 3,
                "status": "expired",
            }
        ]

        with pytest.raises(ValueError):
            inventory.release("res-1")

        with pytest.raises(ValueError):
            inventory.fulfill("res-1")

        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 8,
            "available_quantity": 8,
        }

    def test_concurrent_unique_reservations_do_not_oversell_stock(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 20)

        sys.setswitchinterval(1e-6)
        start_barrier = threading.Barrier(10)
        successes: list[str] = []
        errors: list[BaseException] = []
        results_lock = threading.Lock()

        def worker(index: int):
            try:
                start_barrier.wait()
                inventory.reserve(f"res-{index}", "widget", 1)
                with results_lock:
                    successes.append(f"res-{index}")
            except BaseException as exc:
                with results_lock:
                    errors.append(exc)

        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(worker, index) for index in range(40)]
            for future in futures:
                future.result()

        assert len(successes) == 20
        assert len(set(successes)) == 20
        assert all(isinstance(exc, ValueError) for exc in errors)
        assert len(errors) == 20
        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 20,
            "available_quantity": 0,
        }

    def test_concurrent_duplicate_reservation_id_creates_only_one_reservation(self):
        inventory = InventoryManager()
        inventory.add_item("widget", 10)

        sys.setswitchinterval(1e-6)
        start_barrier = threading.Barrier(6)
        successes = 0
        errors: list[BaseException] = []
        results_lock = threading.Lock()

        def worker():
            nonlocal successes
            try:
                start_barrier.wait()
                inventory.reserve("shared-id", "widget", 1)
                with results_lock:
                    successes += 1
            except BaseException as exc:
                with results_lock:
                    errors.append(exc)

        with ThreadPoolExecutor(max_workers=6) as executor:
            futures = [executor.submit(worker) for _ in range(6)]
            for future in futures:
                future.result()

        assert successes == 1
        assert all(isinstance(exc, ValueError) for exc in errors)
        assert len(errors) == 5
        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 10,
            "available_quantity": 9,
        }
        assert inventory.get_reservation("shared-id") == {
            "reservation_id": "shared-id",
            "item_id": "widget",
            "quantity": 1,
            "status": "active",
        }

    def test_concurrent_expire_reservations_expires_each_hold_once(self):
        inventory = InventoryManager(hold_timeout=1)
        inventory.add_item("widget", 24)
        for index in range(24):
            inventory.reserve(f"res-{index}", "widget", 1, current_time=0)

        sys.setswitchinterval(1e-6)
        start_barrier = threading.Barrier(6)
        expired_batches: list[list[str]] = []
        errors: list[BaseException] = []
        results_lock = threading.Lock()

        def worker():
            try:
                start_barrier.wait()
                expired = inventory.expire_reservations(current_time=2)
                with results_lock:
                    expired_batches.append(expired)
            except BaseException as exc:
                with results_lock:
                    errors.append(exc)

        with ThreadPoolExecutor(max_workers=6) as executor:
            futures = [executor.submit(worker) for _ in range(6)]
            for future in futures:
                future.result()

        flattened = [reservation_id for batch in expired_batches for reservation_id in batch]
        assert errors == []
        assert len(flattened) == 24
        assert len(set(flattened)) == 24
        assert inventory.get_item("widget") == {
            "item_id": "widget",
            "total_quantity": 24,
            "available_quantity": 24,
        }
        assert inventory.list_reservations(status="expired")
        assert len(inventory.list_reservations(status="expired")) == 24
