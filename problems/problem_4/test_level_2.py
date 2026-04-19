# Level 2 tests for problem_4
# Run with: pytest test_level_2.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import ApiKeyManager


class TestLevel2:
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
            manager.list_keys(status="expired")

        assert manager.list_keys() == [
            {
                "key_id": "key-1",
                "owner_id": "owner-a",
                "scopes": ["read"],
                "status": "revoked",
            }
        ]
