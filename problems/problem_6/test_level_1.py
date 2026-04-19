# Level 1 tests for problem_6
# Run with: pytest test_level_1.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import PermissionManager


class TestLevel1:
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
