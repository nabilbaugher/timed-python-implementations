# Level 3 tests for problem_1
# Run with: pytest test_level_3.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import WalletLedger


class TestLevel3:
    def setup_method(self) -> None:
        self.ledger = WalletLedger()
        self.ledger.create_wallet("alice")
        self.ledger.create_wallet("bob")
        self.ledger.create_wallet("charlie")
        self.ledger.deposit("alice", 100)

    def test_schedule_api_exists(self) -> None:
        assert hasattr(
            self.ledger, "schedule_transfer"
        ), "WalletLedger is missing schedule_transfer for Level 3"
        assert hasattr(
            self.ledger, "run_scheduled_payments"
        ), "WalletLedger is missing run_scheduled_payments for Level 3"

    def test_due_payments_execute_in_timestamp_then_creation_order(self) -> None:
        payment_1 = self.ledger.schedule_transfer("alice", "bob", 10, execute_at=10)
        payment_2 = self.ledger.schedule_transfer(
            "alice", "charlie", 15, execute_at=5
        )
        payment_3 = self.ledger.schedule_transfer("alice", "bob", 20, execute_at=10)

        executed = self.ledger.run_scheduled_payments(10)

        assert executed == [payment_2, payment_1, payment_3]
        assert self.ledger.get_balance("alice") == 55
        assert self.ledger.get_balance("bob") == 30
        assert self.ledger.get_balance("charlie") == 15

    def test_failed_due_payment_is_marked_failed_and_not_retried(self) -> None:
        payment_id = self.ledger.schedule_transfer("alice", "bob", 150, execute_at=5)

        first_run = self.ledger.run_scheduled_payments(5)
        assert first_run == []
        assert self.ledger.get_balance("alice") == 100
        assert self.ledger.get_balance("bob") == 0

        self.ledger.deposit("alice", 100)
        second_run = self.ledger.run_scheduled_payments(10)
        assert second_run == []
        assert self.ledger.get_balance("alice") == 200
        assert self.ledger.get_balance("bob") == 0

        alice_transactions = self.ledger.get_transactions("alice")
        assert all(str(transaction["id"]) != payment_id for transaction in alice_transactions)

    def test_invalid_scheduled_transfers_fail(self) -> None:
        with pytest.raises(Exception):
            self.ledger.schedule_transfer("alice", "alice", 10, execute_at=5)

        with pytest.raises(Exception):
            self.ledger.schedule_transfer("alice", "missing", 10, execute_at=5)

        with pytest.raises(Exception):
            self.ledger.schedule_transfer("alice", "bob", 0, execute_at=5)

        with pytest.raises(Exception):
            self.ledger.schedule_transfer("alice", "bob", -10, execute_at=5)
