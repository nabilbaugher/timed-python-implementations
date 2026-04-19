# Level 2 tests for problem_1
# Run with: pytest test_level_2.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import WalletLedger


class TestLevel2:
    def setup_method(self) -> None:
        self.ledger = WalletLedger()
        self.ledger.create_wallet("alice")
        self.ledger.create_wallet("bob")
        self.ledger.deposit("alice", 200)

    def test_transfer_moves_money_and_returns_transaction_id(self) -> None:
        transaction_id = self.ledger.transfer("alice", "bob", 75)

        assert isinstance(transaction_id, str)
        assert transaction_id
        assert self.ledger.get_balance("alice") == 125
        assert self.ledger.get_balance("bob") == 75

    def test_transfer_failures_do_not_partially_apply(self) -> None:
        with pytest.raises(Exception):
            self.ledger.transfer("alice", "bob", 500)

        assert self.ledger.get_balance("alice") == 200
        assert self.ledger.get_balance("bob") == 0

        with pytest.raises(Exception):
            self.ledger.transfer("alice", "alice", 10)

        with pytest.raises(Exception):
            self.ledger.transfer("alice", "missing", 10)

        assert self.ledger.get_balance("alice") == 200
        assert self.ledger.get_balance("bob") == 0

    def test_get_transactions_includes_successful_operations_in_order(self) -> None:
        self.ledger.withdraw("alice", 25)
        transfer_id = self.ledger.transfer("alice", "bob", 50)

        transactions = self.ledger.get_transactions("alice")

        assert len(transactions) == 3
        assert [transaction["operation_type"] for transaction in transactions] == [
            "DEPOSIT",
            "WITHDRAWAL",
            "TRANSFER",
        ]
        assert transactions[0]["amount"] == 200
        assert transactions[1]["amount"] == 25
        assert str(transactions[2]["id"]) == transfer_id
        assert sorted(transactions[2]["wallet_ids"]) == ["alice", "bob"]
        assert abs(transactions[2]["amount"]) == 50

    def test_transfer_history_appears_for_both_wallets(self) -> None:
        transfer_id = self.ledger.transfer("alice", "bob", 60)

        alice_transactions = self.ledger.get_transactions("alice")
        bob_transactions = self.ledger.get_transactions("bob")

        alice_transfer = alice_transactions[-1]
        bob_transfer = bob_transactions[-1]

        assert str(alice_transfer["id"]) == transfer_id
        assert str(bob_transfer["id"]) == transfer_id
        assert alice_transfer["operation_type"] == "TRANSFER"
        assert bob_transfer["operation_type"] == "TRANSFER"
        assert sorted(alice_transfer["wallet_ids"]) == ["alice", "bob"]
        assert sorted(bob_transfer["wallet_ids"]) == ["alice", "bob"]
        assert abs(alice_transfer["amount"]) == 60
        assert abs(bob_transfer["amount"]) == 60

    def test_failed_transfers_do_not_appear_in_history(self) -> None:
        with pytest.raises(Exception):
            self.ledger.transfer("alice", "bob", 500)

        alice_transactions = self.ledger.get_transactions("alice")
        bob_transactions = self.ledger.get_transactions("bob")

        assert len(alice_transactions) == 1
        assert len(bob_transactions) == 0
