# Level 1 tests for problem_1
# Run with: pytest test_level_1.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import WalletLedger


class TestLevel1:
    def setup_method(self) -> None:
        self.ledger = WalletLedger()

    def test_create_wallet_starts_with_zero_balance(self) -> None:
        self.ledger.create_wallet("alice")

        assert self.ledger.get_balance("alice") == 0

    def test_duplicate_wallet_creation_fails(self) -> None:
        self.ledger.create_wallet("alice")

        with pytest.raises(Exception):
            self.ledger.create_wallet("alice")

    def test_deposit_and_withdraw_return_updated_balance(self) -> None:
        self.ledger.create_wallet("alice")

        assert self.ledger.deposit("alice", 125) == 125
        assert self.ledger.withdraw("alice", 40) == 85
        assert self.ledger.get_balance("alice") == 85

    def test_missing_wallet_operations_fail(self) -> None:
        with pytest.raises(Exception):
            self.ledger.deposit("missing", 10)

        with pytest.raises(Exception):
            self.ledger.withdraw("missing", 10)

        with pytest.raises(Exception):
            self.ledger.get_balance("missing")

    def test_non_positive_amounts_fail(self) -> None:
        self.ledger.create_wallet("alice")

        for amount in (0, -1):
            with pytest.raises(Exception):
                self.ledger.deposit("alice", amount)

            with pytest.raises(Exception):
                self.ledger.withdraw("alice", amount)

        assert self.ledger.get_balance("alice") == 0

    def test_withdraw_more_than_balance_fails_without_state_change(self) -> None:
        self.ledger.create_wallet("alice")
        self.ledger.deposit("alice", 50)

        with pytest.raises(Exception):
            self.ledger.withdraw("alice", 75)

        assert self.ledger.get_balance("alice") == 50
