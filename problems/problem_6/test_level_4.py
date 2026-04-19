# Level 4 tests for problem_6
# Run with: pytest test_level_4.py -v
# Depends on: solution.py in the same directory

import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from solution import PermissionManager


class TestLevel4:
    def test_create_resources_and_inherit_access_from_ancestor(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.create_resource("project", parent_id="root")
        manager.create_resource("doc", parent_id="project")
        manager.grant_access("grant-1", "user-1", "root", "read")

        assert manager.check_access("user-1", "root", "read") is True
        assert manager.check_access("user-1", "project", "read") is True
        assert manager.check_access("user-1", "doc", "read") is True
        assert manager.get_resource("doc") == {
            "resource_id": "doc",
            "parent_id": "project",
        }
        assert manager.get_grant("grant-1") == {
            "grant_id": "grant-1",
            "user_id": "user-1",
            "resource_id": "root",
            "permission": "read",
            "status": "active",
        }

    def test_child_grant_does_not_grant_access_to_parent_or_sibling(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.create_resource("project-a", parent_id="root")
        manager.create_resource("project-b", parent_id="root")
        manager.create_resource("doc-a", parent_id="project-a")
        manager.grant_access("grant-1", "user-1", "project-a", "write")

        assert manager.check_access("user-1", "project-a", "write") is True
        assert manager.check_access("user-1", "doc-a", "write") is True
        assert manager.check_access("user-1", "root", "write") is False
        assert manager.check_access("user-1", "project-b", "write") is False

    def test_revoke_access_removes_authorization(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.create_resource("doc", parent_id="root")
        manager.grant_access("grant-1", "user-1", "root", "read")

        manager.revoke_access("grant-1")

        assert manager.check_access("user-1", "root", "read") is False
        assert manager.check_access("user-1", "doc", "read") is False
        assert manager.get_grant("grant-1") == {
            "grant_id": "grant-1",
            "user_id": "user-1",
            "resource_id": "root",
            "permission": "read",
            "status": "revoked",
        }

    def test_check_access_returns_false_for_missing_resource_and_missing_match(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.grant_access("grant-1", "user-1", "root", "read")

        assert manager.check_access("user-1", "missing", "read") is False
        assert manager.check_access("user-2", "root", "read") is False
        assert manager.check_access("user-1", "root", "write") is False

    def test_get_methods_return_none_for_missing_ids(self):
        manager = PermissionManager()

        assert manager.get_resource("missing-resource") is None
        assert manager.get_grant("missing-grant") is None

    def test_duplicate_resource_and_grant_ids_fail_without_overwriting(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.grant_access("grant-1", "user-1", "root", "read")

        with pytest.raises(ValueError):
            manager.create_resource("root")

        with pytest.raises(ValueError):
            manager.grant_access("grant-1", "user-2", "root", "write")

        assert manager.get_resource("root") == {
            "resource_id": "root",
            "parent_id": None,
        }
        assert manager.get_grant("grant-1") == {
            "grant_id": "grant-1",
            "user_id": "user-1",
            "resource_id": "root",
            "permission": "read",
            "status": "active",
        }

    def test_create_resource_requires_existing_parent_and_non_blank_ids(self):
        manager = PermissionManager()

        with pytest.raises(ValueError):
            manager.create_resource("")

        with pytest.raises(ValueError):
            manager.create_resource("   ")

        with pytest.raises(ValueError):
            manager.create_resource("child", parent_id="   ")

        with pytest.raises(ValueError):
            manager.create_resource("child", parent_id="missing")

        manager.create_resource("root")
        manager.create_resource("child", parent_id="root")

        assert manager.get_resource("child") == {
            "resource_id": "child",
            "parent_id": "root",
        }

    def test_grant_access_requires_existing_resource_and_non_blank_inputs(self):
        manager = PermissionManager()
        manager.create_resource("root")

        with pytest.raises(ValueError):
            manager.grant_access("", "user-1", "root", "read")

        with pytest.raises(ValueError):
            manager.grant_access("grant-1", "   ", "root", "read")

        with pytest.raises(ValueError):
            manager.grant_access("grant-2", "user-1", "", "read")

        with pytest.raises(ValueError):
            manager.grant_access("grant-3", "user-1", "root", "   ")

        with pytest.raises(ValueError):
            manager.grant_access("grant-4", "user-1", "missing", "read")

        assert manager.get_grant("grant-1") is None
        assert manager.get_grant("grant-2") is None
        assert manager.get_grant("grant-3") is None
        assert manager.get_grant("grant-4") is None

    def test_revoke_requires_existing_active_grant(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.grant_access("grant-1", "user-1", "root", "read")

        with pytest.raises(ValueError):
            manager.revoke_access("missing")

        manager.revoke_access("grant-1")

        with pytest.raises(ValueError):
            manager.revoke_access("grant-1")

        assert manager.get_grant("grant-1") == {
            "grant_id": "grant-1",
            "user_id": "user-1",
            "resource_id": "root",
            "permission": "read",
            "status": "revoked",
        }

    def test_check_access_rejects_blank_inputs(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.grant_access("grant-1", "user-1", "root", "read")

        with pytest.raises(ValueError):
            manager.check_access("", "root", "read")

        with pytest.raises(ValueError):
            manager.check_access("user-1", "   ", "read")

        with pytest.raises(ValueError):
            manager.check_access("user-1", "root", "")

        assert manager.get_grant("grant-1") == {
            "grant_id": "grant-1",
            "user_id": "user-1",
            "resource_id": "root",
            "permission": "read",
            "status": "active",
        }

    def test_returned_dictionaries_are_defensive_copies(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.grant_access("grant-1", "user-1", "root", "read")

        resource = manager.get_resource("root")
        grant = manager.get_grant("grant-1")

        assert resource is not None
        assert grant is not None

        resource["parent_id"] = "tampered"
        grant["status"] = "tampered"

        assert manager.get_resource("root") == {
            "resource_id": "root",
            "parent_id": None,
        }
        assert manager.get_grant("grant-1") == {
            "grant_id": "grant-1",
            "user_id": "user-1",
            "resource_id": "root",
            "permission": "read",
            "status": "active",
        }

    def test_move_resource_updates_inherited_access_immediately(self):
        manager = PermissionManager()
        manager.create_resource("root-a")
        manager.create_resource("root-b")
        manager.create_resource("project", parent_id="root-a")
        manager.create_resource("doc", parent_id="project")
        manager.grant_access("grant-a", "user-1", "root-a", "read")
        manager.grant_access("grant-b", "user-1", "root-b", "write")

        assert manager.check_access("user-1", "doc", "read") is True
        assert manager.check_access("user-1", "doc", "write") is False

        manager.move_resource("project", "root-b")

        assert manager.get_resource("project") == {
            "resource_id": "project",
            "parent_id": "root-b",
        }
        assert manager.check_access("user-1", "doc", "read") is False
        assert manager.check_access("user-1", "doc", "write") is True

    def test_move_resource_moves_entire_subtree_and_can_make_resource_root(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.create_resource("folder", parent_id="root")
        manager.create_resource("subfolder", parent_id="folder")
        manager.create_resource("doc", parent_id="subfolder")
        manager.grant_access("grant-1", "user-1", "root", "read")

        manager.move_resource("folder", None)

        assert manager.get_resource("folder") == {
            "resource_id": "folder",
            "parent_id": None,
        }
        assert manager.get_resource("subfolder") == {
            "resource_id": "subfolder",
            "parent_id": "folder",
        }
        assert manager.get_resource("doc") == {
            "resource_id": "doc",
            "parent_id": "subfolder",
        }
        assert manager.check_access("user-1", "doc", "read") is False

    def test_move_resource_rejects_missing_inputs_and_cycles(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.create_resource("child", parent_id="root")
        manager.create_resource("grandchild", parent_id="child")

        with pytest.raises(ValueError):
            manager.move_resource("", "root")

        with pytest.raises(ValueError):
            manager.move_resource("missing", "root")

        with pytest.raises(ValueError):
            manager.move_resource("child", "   ")

        with pytest.raises(ValueError):
            manager.move_resource("child", "missing")

        with pytest.raises(ValueError):
            manager.move_resource("child", "child")

        with pytest.raises(ValueError):
            manager.move_resource("root", "grandchild")

        assert manager.get_resource("root") == {
            "resource_id": "root",
            "parent_id": None,
        }
        assert manager.get_resource("child") == {
            "resource_id": "child",
            "parent_id": "root",
        }

    def test_list_grants_returns_all_in_creation_order(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.create_resource("child", parent_id="root")
        manager.grant_access("grant-1", "user-1", "root", "read")
        manager.grant_access("grant-2", "user-2", "child", "write")
        manager.grant_access("grant-3", "user-1", "child", "read")
        manager.revoke_access("grant-2")

        assert manager.list_grants() == [
            {
                "grant_id": "grant-1",
                "user_id": "user-1",
                "resource_id": "root",
                "permission": "read",
                "status": "active",
            },
            {
                "grant_id": "grant-2",
                "user_id": "user-2",
                "resource_id": "child",
                "permission": "write",
                "status": "revoked",
            },
            {
                "grant_id": "grant-3",
                "user_id": "user-1",
                "resource_id": "child",
                "permission": "read",
                "status": "active",
            },
        ]

    def test_list_grants_can_filter_by_user_resource_permission_and_status(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.create_resource("child", parent_id="root")
        manager.grant_access("grant-1", "user-1", "root", "read")
        manager.grant_access("grant-2", "user-2", "child", "write")
        manager.grant_access("grant-3", "user-1", "child", "read")
        manager.revoke_access("grant-2")

        assert manager.list_grants(user_id="user-1") == [
            {
                "grant_id": "grant-1",
                "user_id": "user-1",
                "resource_id": "root",
                "permission": "read",
                "status": "active",
            },
            {
                "grant_id": "grant-3",
                "user_id": "user-1",
                "resource_id": "child",
                "permission": "read",
                "status": "active",
            },
        ]
        assert manager.list_grants(resource_id="child", permission="write") == [
            {
                "grant_id": "grant-2",
                "user_id": "user-2",
                "resource_id": "child",
                "permission": "write",
                "status": "revoked",
            }
        ]
        assert manager.list_grants(status="active", permission="read") == [
            {
                "grant_id": "grant-1",
                "user_id": "user-1",
                "resource_id": "root",
                "permission": "read",
                "status": "active",
            },
            {
                "grant_id": "grant-3",
                "user_id": "user-1",
                "resource_id": "child",
                "permission": "read",
                "status": "active",
            },
        ]

    def test_invalid_list_grants_inputs_fail_without_state_change(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.grant_access("grant-1", "user-1", "root", "read")

        with pytest.raises(ValueError):
            manager.list_grants(user_id="")

        with pytest.raises(ValueError):
            manager.list_grants(resource_id="   ")

        with pytest.raises(ValueError):
            manager.list_grants(permission="")

        with pytest.raises(ValueError):
            manager.list_grants(status="unknown")

        assert manager.list_grants() == [
            {
                "grant_id": "grant-1",
                "user_id": "user-1",
                "resource_id": "root",
                "permission": "read",
                "status": "active",
            }
        ]
        assert manager.list_grants(user_id="missing") == []
        assert manager.list_grants(resource_id="missing") == []
        assert manager.list_grants(permission="admin") == []

    def test_check_access_uses_time_windows(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.create_resource("doc", parent_id="root")
        manager.grant_access(
            "grant-1",
            "user-1",
            "root",
            "read",
            starts_at=10,
            expires_at=20,
        )

        assert manager.check_access("user-1", "doc", "read", current_time=9) is False
        assert manager.check_access("user-1", "doc", "read", current_time=10) is True
        assert manager.check_access("user-1", "doc", "read", current_time=19) is True
        assert manager.check_access("user-1", "doc", "read", current_time=20) is False

    def test_multiple_grants_can_overlap_in_time(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.grant_access(
            "grant-1",
            "user-1",
            "root",
            "read",
            expires_at=5,
        )
        manager.grant_access(
            "grant-2",
            "user-1",
            "root",
            "read",
            starts_at=5,
        )

        assert manager.check_access("user-1", "root", "read", current_time=0) is True
        assert manager.check_access("user-1", "root", "read", current_time=4) is True
        assert manager.check_access("user-1", "root", "read", current_time=5) is True
        assert manager.check_access("user-1", "root", "read", current_time=100) is True

    def test_list_accessible_resources_returns_deduped_resources_in_creation_order(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.create_resource("project", parent_id="root")
        manager.create_resource("doc-a", parent_id="project")
        manager.create_resource("doc-b", parent_id="project")
        manager.create_resource("other-root")
        manager.grant_access("grant-1", "user-1", "root", "read", starts_at=5)
        manager.grant_access("grant-2", "user-1", "project", "read", starts_at=5)
        manager.grant_access("grant-3", "user-1", "other-root", "write", starts_at=5)

        assert manager.list_accessible_resources("user-1", "read", current_time=4) == []
        assert manager.list_accessible_resources("user-1", "read", current_time=5) == [
            {"resource_id": "root", "parent_id": None},
            {"resource_id": "project", "parent_id": "root"},
            {"resource_id": "doc-a", "parent_id": "project"},
            {"resource_id": "doc-b", "parent_id": "project"},
        ]

    def test_invalid_time_inputs_fail_without_state_change(self):
        manager = PermissionManager()
        manager.create_resource("root")

        with pytest.raises(ValueError):
            manager.grant_access("grant-1", "user-1", "root", "read", starts_at=-1)

        with pytest.raises(ValueError):
            manager.grant_access("grant-2", "user-1", "root", "read", expires_at=-1)

        with pytest.raises(ValueError):
            manager.grant_access(
                "grant-3",
                "user-1",
                "root",
                "read",
                starts_at=10,
                expires_at=10,
            )

        manager.grant_access("grant-4", "user-1", "root", "read", starts_at=1, expires_at=3)

        with pytest.raises(ValueError):
            manager.check_access("user-1", "root", "read", current_time=-1)

        with pytest.raises(ValueError):
            manager.list_accessible_resources("user-1", "read", current_time=-1)

        assert manager.get_grant("grant-1") is None
        assert manager.get_grant("grant-2") is None
        assert manager.get_grant("grant-3") is None
        assert manager.get_grant("grant-4") == {
            "grant_id": "grant-4",
            "user_id": "user-1",
            "resource_id": "root",
            "permission": "read",
            "status": "active",
        }

    def test_concurrent_unique_resource_creations_preserve_all_resources(self):
        manager = PermissionManager()

        sys.setswitchinterval(1e-6)
        start_barrier = threading.Barrier(10)
        errors: list[BaseException] = []
        results_lock = threading.Lock()

        def worker(index: int):
            try:
                start_barrier.wait()
                manager.create_resource(f"resource-{index}")
            except BaseException as exc:
                with results_lock:
                    errors.append(exc)

        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(worker, index) for index in range(40)]
            for future in futures:
                future.result()

        assert errors == []
        resources = [
            manager.get_resource(f"resource-{index}")
            for index in range(40)
        ]
        assert all(resource is not None for resource in resources)
        assert len({resource["resource_id"] for resource in resources if resource is not None}) == 40

    def test_concurrent_duplicate_grant_id_only_one_succeeds(self):
        manager = PermissionManager()
        manager.create_resource("root")

        sys.setswitchinterval(1e-6)
        start_barrier = threading.Barrier(6)
        successes = 0
        errors: list[BaseException] = []
        results_lock = threading.Lock()

        def worker(index: int):
            nonlocal successes
            try:
                start_barrier.wait()
                manager.grant_access("shared-grant", f"user-{index}", "root", "read")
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
        assert manager.list_grants() == [
            {
                "grant_id": "shared-grant",
                "user_id": manager.get_grant("shared-grant")["user_id"],
                "resource_id": "root",
                "permission": "read",
                "status": "active",
            }
        ]

    def test_concurrent_revoke_only_one_call_succeeds(self):
        manager = PermissionManager()
        manager.create_resource("root")
        manager.grant_access("grant-1", "user-1", "root", "read")

        barrier = threading.Barrier(5)

        def worker():
            barrier.wait()
            try:
                manager.revoke_access("grant-1")
                return "success"
            except ValueError:
                return "error"

        with ThreadPoolExecutor(max_workers=5) as executor:
            results = list(executor.map(lambda _: worker(), range(5)))

        assert results.count("success") == 1
        assert results.count("error") == 4
        assert manager.get_grant("grant-1") == {
            "grant_id": "grant-1",
            "user_id": "user-1",
            "resource_id": "root",
            "permission": "read",
            "status": "revoked",
        }

    def test_concurrent_move_and_check_access_return_valid_results_and_preserve_forest(self):
        manager = PermissionManager()
        manager.create_resource("root-a")
        manager.create_resource("root-b")
        manager.create_resource("project", parent_id="root-a")
        manager.create_resource("doc", parent_id="project")
        manager.grant_access("grant-a", "user-1", "root-a", "read")

        barrier = threading.Barrier(2)

        def mover():
            barrier.wait()
            manager.move_resource("project", "root-b")
            return "moved"

        def checker():
            barrier.wait()
            return manager.check_access("user-1", "doc", "read", current_time=0)

        with ThreadPoolExecutor(max_workers=2) as executor:
            move_future = executor.submit(mover)
            check_future = executor.submit(checker)
            assert move_future.result() == "moved"
            access_result = check_future.result()

        assert access_result in (True, False)
        assert manager.get_resource("project") == {
            "resource_id": "project",
            "parent_id": "root-b",
        }
        assert manager.get_resource("doc") == {
            "resource_id": "doc",
            "parent_id": "project",
        }
        assert manager.check_access("user-1", "doc", "read", current_time=0) is False
