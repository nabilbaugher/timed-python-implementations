# Level 1 tests for problem_4
# Run with: pytest test_level_1.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import ApiKeyManager


class TestLevel1:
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
