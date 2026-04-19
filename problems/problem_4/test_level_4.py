# Level 4 tests for problem_4
# Run with: pytest test_level_4.py -v
# Depends on: solution.py in the same directory

import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from solution import ApiKeyManager


class TestLevel4:
    def test_create_key_and_authorize_scope(self):
        manager = ApiKeyManager()
        manager.create_key("key-1", "owner-1", ["read", "write"])

        assert manager.authorize("key-1", "read") is True
        assert manager.authorize("key-1", "write") is True
        assert manager.get_key("key-1") == {
            "key_id": "key-1",
            "owner_id": "owner-1",
            "scopes": ["read", "write"],
            "status": "active",
        }

    def test_authorize_returns_false_for_missing_scope_missing_key_and_revoked_key(self):
        manager = ApiKeyManager()
        manager.create_key("key-1", "owner-1", ["read"])

        assert manager.authorize("missing", "read") is False
        assert manager.authorize("key-1", "write") is False

        manager.revoke_key("key-1")

        assert manager.authorize("key-1", "read") is False

    def test_get_key_returns_none_for_missing_key(self):
        manager = ApiKeyManager()

        assert manager.get_key("missing") is None

    def test_duplicate_key_id_fails_without_overwriting(self):
        manager = ApiKeyManager()
        manager.create_key("key-1", "owner-1", ["read"])

        with pytest.raises(ValueError):
            manager.create_key("key-1", "owner-2", ["write"])

        assert manager.get_key("key-1") == {
            "key_id": "key-1",
            "owner_id": "owner-1",
            "scopes": ["read"],
            "status": "active",
        }

    def test_blank_ids_and_invalid_scopes_fail_without_creating_keys(self):
        manager = ApiKeyManager()

        with pytest.raises(ValueError):
            manager.create_key("", "owner-1", ["read"])

        with pytest.raises(ValueError):
            manager.create_key("key-1", "   ", ["read"])

        with pytest.raises(ValueError):
            manager.create_key("key-2", "owner-1", [])

        with pytest.raises(ValueError):
            manager.create_key("key-3", "owner-1", ["read", ""])

        with pytest.raises(ValueError):
            manager.create_key("key-4", "owner-1", ["read", "read"])

        assert manager.get_key("key-1") is None
        assert manager.get_key("key-2") is None
        assert manager.get_key("key-3") is None
        assert manager.get_key("key-4") is None

    def test_revoke_missing_or_non_active_key_fails_without_state_change(self):
        manager = ApiKeyManager()
        manager.create_key("key-1", "owner-1", ["read"])

        with pytest.raises(ValueError):
            manager.revoke_key("missing")

        manager.revoke_key("key-1")

        with pytest.raises(ValueError):
            manager.revoke_key("key-1")

        assert manager.get_key("key-1") == {
            "key_id": "key-1",
            "owner_id": "owner-1",
            "scopes": ["read"],
            "status": "revoked",
        }

    def test_authorize_rejects_blank_inputs(self):
        manager = ApiKeyManager()
        manager.create_key("key-1", "owner-1", ["read"])

        with pytest.raises(ValueError):
            manager.authorize("", "read")

        with pytest.raises(ValueError):
            manager.authorize("key-1", "   ")

        assert manager.get_key("key-1") == {
            "key_id": "key-1",
            "owner_id": "owner-1",
            "scopes": ["read"],
            "status": "active",
        }

    def test_returned_scopes_are_defensive_copies(self):
        manager = ApiKeyManager()
        manager.create_key("key-1", "owner-1", ["read", "write"])

        record = manager.get_key("key-1")
        assert record is not None
        record["scopes"].append("admin")

        assert manager.get_key("key-1") == {
            "key_id": "key-1",
            "owner_id": "owner-1",
            "scopes": ["read", "write"],
            "status": "active",
        }

    def test_rotate_key_creates_replacement_and_deactivates_old_key(self):
        manager = ApiKeyManager()
        manager.create_key("key-1", "owner-1", ["read", "write"])

        manager.rotate_key("key-1", "key-2")

        assert manager.get_key("key-1") == {
            "key_id": "key-1",
            "owner_id": "owner-1",
            "scopes": ["read", "write"],
            "status": "rotated",
        }
        assert manager.get_key("key-2") == {
            "key_id": "key-2",
            "owner_id": "owner-1",
            "scopes": ["read", "write"],
            "status": "active",
        }
        assert manager.authorize("key-1", "read") is False
        assert manager.authorize("key-2", "read") is True

    def test_list_keys_returns_all_in_creation_order(self):
        manager = ApiKeyManager()
        manager.create_key("key-1", "owner-a", ["read"])
        manager.create_key("key-2", "owner-b", ["write"])
        manager.rotate_key("key-1", "key-3")
        manager.revoke_key("key-2")

        assert manager.list_keys() == [
            {
                "key_id": "key-1",
                "owner_id": "owner-a",
                "scopes": ["read"],
                "status": "rotated",
            },
            {
                "key_id": "key-2",
                "owner_id": "owner-b",
                "scopes": ["write"],
                "status": "revoked",
            },
            {
                "key_id": "key-3",
                "owner_id": "owner-a",
                "scopes": ["read"],
                "status": "active",
            },
        ]

    def test_list_keys_can_filter_by_owner_and_status(self):
        manager = ApiKeyManager()
        manager.create_key("key-1", "owner-a", ["read"])
        manager.create_key("key-2", "owner-b", ["write"])
        manager.create_key("key-3", "owner-a", ["admin"])
        manager.rotate_key("key-1", "key-4")
        manager.revoke_key("key-2")

        assert manager.list_keys(owner_id="owner-a") == [
            {
                "key_id": "key-1",
                "owner_id": "owner-a",
                "scopes": ["read"],
                "status": "rotated",
            },
            {
                "key_id": "key-3",
                "owner_id": "owner-a",
                "scopes": ["admin"],
                "status": "active",
            },
            {
                "key_id": "key-4",
                "owner_id": "owner-a",
                "scopes": ["read"],
                "status": "active",
            },
        ]
        assert manager.list_keys(status="revoked") == [
            {
                "key_id": "key-2",
                "owner_id": "owner-b",
                "scopes": ["write"],
                "status": "revoked",
            }
        ]
        assert manager.list_keys(owner_id="owner-a", status="active") == [
            {
                "key_id": "key-3",
                "owner_id": "owner-a",
                "scopes": ["admin"],
                "status": "active",
            },
            {
                "key_id": "key-4",
                "owner_id": "owner-a",
                "scopes": ["read"],
                "status": "active",
            },
        ]

    def test_invalid_rotate_and_list_inputs_fail_without_state_change(self):
        manager = ApiKeyManager()
        manager.create_key("key-1", "owner-a", ["read"])
        manager.revoke_key("key-1")

        with pytest.raises(ValueError):
            manager.rotate_key("missing", "key-2")

        with pytest.raises(ValueError):
            manager.rotate_key("key-1", "key-2")

        with pytest.raises(ValueError):
            manager.rotate_key("key-1", "   ")

        with pytest.raises(ValueError):
            manager.list_keys(owner_id="")

        with pytest.raises(ValueError):
            manager.list_keys(status="unknown")

        assert manager.list_keys() == [
            {
                "key_id": "key-1",
                "owner_id": "owner-a",
                "scopes": ["read"],
                "status": "revoked",
            }
        ]

    def test_expire_keys_marks_due_active_keys_and_returns_creation_order(self):
        manager = ApiKeyManager(default_ttl=5)
        manager.create_key("key-1", "owner-a", ["read"], current_time=0)
        manager.create_key("key-2", "owner-b", ["write"], current_time=3)
        manager.create_key("key-3", "owner-c", ["admin"], current_time=3, ttl=2)

        assert manager.expire_keys(current_time=4) == []
        assert manager.expire_keys(current_time=5) == ["key-1", "key-3"]
        assert manager.get_key("key-1") == {
            "key_id": "key-1",
            "owner_id": "owner-a",
            "scopes": ["read"],
            "status": "expired",
        }
        assert manager.get_key("key-2") == {
            "key_id": "key-2",
            "owner_id": "owner-b",
            "scopes": ["write"],
            "status": "active",
        }
        assert manager.get_key("key-3") == {
            "key_id": "key-3",
            "owner_id": "owner-c",
            "scopes": ["admin"],
            "status": "expired",
        }
        assert manager.authorize("key-1", "read") is False
        assert manager.authorize("key-2", "write") is True

    def test_expiry_is_checked_only_when_expire_method_runs(self):
        manager = ApiKeyManager(default_ttl=5)
        manager.create_key("key-1", "owner-a", ["read"], current_time=0)

        assert manager.authorize("key-1", "read") is True
        assert manager.get_key("key-1") == {
            "key_id": "key-1",
            "owner_id": "owner-a",
            "scopes": ["read"],
            "status": "active",
        }
        assert manager.list_keys(status="active") == [
            {
                "key_id": "key-1",
                "owner_id": "owner-a",
                "scopes": ["read"],
                "status": "active",
            }
        ]

    def test_rotate_key_inherits_ttl_duration_from_source_key(self):
        manager = ApiKeyManager()
        manager.create_key("key-1", "owner-a", ["read"], current_time=0, ttl=4)

        manager.rotate_key("key-1", "key-2", current_time=3)

        assert manager.expire_keys(current_time=6) == []
        assert manager.expire_keys(current_time=7) == ["key-2"]
        assert manager.get_key("key-1") == {
            "key_id": "key-1",
            "owner_id": "owner-a",
            "scopes": ["read"],
            "status": "rotated",
        }
        assert manager.get_key("key-2") == {
            "key_id": "key-2",
            "owner_id": "owner-a",
            "scopes": ["read"],
            "status": "expired",
        }

    def test_zero_ttl_disables_expiry_for_that_key(self):
        manager = ApiKeyManager(default_ttl=5)
        manager.create_key("key-1", "owner-a", ["read"], current_time=0, ttl=0)
        manager.create_key("key-2", "owner-b", ["write"], current_time=0)

        assert manager.expire_keys(current_time=10) == ["key-2"]
        assert manager.get_key("key-1") == {
            "key_id": "key-1",
            "owner_id": "owner-a",
            "scopes": ["read"],
            "status": "active",
        }
        assert manager.get_key("key-2") == {
            "key_id": "key-2",
            "owner_id": "owner-b",
            "scopes": ["write"],
            "status": "expired",
        }

    def test_negative_time_and_ttl_inputs_fail_without_state_change(self):
        with pytest.raises(ValueError):
            ApiKeyManager(default_ttl=-1)

        manager = ApiKeyManager(default_ttl=5)

        with pytest.raises(ValueError):
            manager.create_key("key-1", "owner-a", ["read"], current_time=-1)

        with pytest.raises(ValueError):
            manager.create_key("key-1", "owner-a", ["read"], ttl=-1)

        manager.create_key("key-1", "owner-a", ["read"], current_time=0)

        with pytest.raises(ValueError):
            manager.rotate_key("key-1", "key-2", current_time=-1)

        with pytest.raises(ValueError):
            manager.expire_keys(current_time=-1)

        assert manager.get_key("key-1") == {
            "key_id": "key-1",
            "owner_id": "owner-a",
            "scopes": ["read"],
            "status": "active",
        }

    def test_expired_keys_are_listed_and_cannot_be_revoked_or_rotated(self):
        manager = ApiKeyManager(default_ttl=2)
        manager.create_key("key-1", "owner-a", ["read"], current_time=0)

        assert manager.expire_keys(current_time=2) == ["key-1"]
        assert manager.list_keys(status="expired") == [
            {
                "key_id": "key-1",
                "owner_id": "owner-a",
                "scopes": ["read"],
                "status": "expired",
            }
        ]

        with pytest.raises(ValueError):
            manager.revoke_key("key-1")

        with pytest.raises(ValueError):
            manager.rotate_key("key-1", "key-2", current_time=3)

        assert manager.authorize("key-1", "read") is False

    def test_concurrent_unique_creations_preserve_all_keys(self):
        manager = ApiKeyManager()

        sys.setswitchinterval(1e-6)
        start_barrier = threading.Barrier(12)
        errors: list[BaseException] = []
        results_lock = threading.Lock()

        def worker(index: int):
            try:
                start_barrier.wait()
                manager.create_key(f"key-{index}", f"owner-{index % 3}", ["read"])
            except BaseException as exc:
                with results_lock:
                    errors.append(exc)

        with ThreadPoolExecutor(max_workers=12) as executor:
            futures = [executor.submit(worker, index) for index in range(48)]
            for future in futures:
                future.result()

        assert errors == []
        keys = manager.list_keys()
        assert len(keys) == 48
        assert len({record["key_id"] for record in keys}) == 48
        assert all(record["status"] == "active" for record in keys)

    def test_concurrent_duplicate_key_id_creates_only_one_key(self):
        manager = ApiKeyManager()

        sys.setswitchinterval(1e-6)
        start_barrier = threading.Barrier(8)
        successes = 0
        errors: list[BaseException] = []
        results_lock = threading.Lock()

        def worker():
            nonlocal successes
            try:
                start_barrier.wait()
                manager.create_key("shared-key", "owner-a", ["read"])
                with results_lock:
                    successes += 1
            except BaseException as exc:
                with results_lock:
                    errors.append(exc)

        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = [executor.submit(worker) for _ in range(8)]
            for future in futures:
                future.result()

        assert successes == 1
        assert len(errors) == 7
        assert all(isinstance(exc, ValueError) for exc in errors)
        assert manager.list_keys() == [
            {
                "key_id": "shared-key",
                "owner_id": "owner-a",
                "scopes": ["read"],
                "status": "active",
            }
        ]

    def test_concurrent_expire_keys_expires_each_key_at_most_once(self):
        manager = ApiKeyManager(default_ttl=1)
        for index in range(24):
            manager.create_key(
                f"key-{index}",
                f"owner-{index % 4}",
                ["read"],
                current_time=0,
            )

        sys.setswitchinterval(1e-6)
        start_barrier = threading.Barrier(6)
        expired_batches: list[list[str]] = []
        errors: list[BaseException] = []
        results_lock = threading.Lock()

        def worker():
            try:
                start_barrier.wait()
                expired = manager.expire_keys(current_time=2)
                with results_lock:
                    expired_batches.append(expired)
            except BaseException as exc:
                with results_lock:
                    errors.append(exc)

        with ThreadPoolExecutor(max_workers=6) as executor:
            futures = [executor.submit(worker) for _ in range(6)]
            for future in futures:
                future.result()

        flattened = [key_id for batch in expired_batches for key_id in batch]
        assert errors == []
        assert len(flattened) == 24
        assert len(set(flattened)) == 24
        assert len(manager.list_keys(status="expired")) == 24

    def test_concurrent_rotations_of_same_key_create_at_most_one_replacement(self):
        manager = ApiKeyManager()
        manager.create_key("key-1", "owner-a", ["read", "write"])

        sys.setswitchinterval(1e-6)
        start_barrier = threading.Barrier(6)
        successes = 0
        errors: list[BaseException] = []
        results_lock = threading.Lock()

        def worker(index: int):
            nonlocal successes
            try:
                start_barrier.wait()
                manager.rotate_key("key-1", f"key-new-{index}")
                with results_lock:
                    successes += 1
            except BaseException as exc:
                with results_lock:
                    errors.append(exc)

        with ThreadPoolExecutor(max_workers=6) as executor:
            futures = [executor.submit(worker, index) for index in range(6)]
            for future in futures:
                future.result()

        assert successes == 1
        assert len(errors) == 5
        assert all(isinstance(exc, ValueError) for exc in errors)
        assert manager.get_key("key-1") == {
            "key_id": "key-1",
            "owner_id": "owner-a",
            "scopes": ["read", "write"],
            "status": "rotated",
        }
        active_keys = manager.list_keys(status="active")
        assert len(active_keys) == 1
        assert active_keys[0]["owner_id"] == "owner-a"
        assert active_keys[0]["scopes"] == ["read", "write"]
