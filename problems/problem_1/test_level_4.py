# Level 4 tests for problem_1
# Run with: pytest test_level_4.py -v
# Depends on: solution.py in the same directory

import sys
import threading
from concurrent.futures import ThreadPoolExecutor

from solution import WalletLedger


class TestLevel4:
    def setup_method(self) -> None:
        self.ledger = WalletLedger()
        for wallet_id in ("alice", "bob", "charlie", "dana"):
            self.ledger.create_wallet(wallet_id)

    def test_concurrent_deposits_do_not_lose_updates(self) -> None:
        assert hasattr(
            self.ledger, "deposit"
        ), "WalletLedger is missing deposit required for Level 4"

        sys.setswitchinterval(1e-6)
        threads = 20
        deposits_per_thread = 200
        errors: list[BaseException] = []
        start_barrier = threading.Barrier(threads)

        def worker() -> None:
            try:
                start_barrier.wait()
                for _ in range(deposits_per_thread):
                    self.ledger.deposit("alice", 1)
            except BaseException as exc:
                errors.append(exc)

        with ThreadPoolExecutor(max_workers=threads) as executor:
            futures = [executor.submit(worker) for _ in range(threads)]
            for future in futures:
                future.result()

        assert errors == []
        assert self.ledger.get_balance("alice") == threads * deposits_per_thread

    def test_concurrent_transfers_preserve_total_balance(self) -> None:
        self.ledger.deposit("alice", 1000)
        self.ledger.deposit("bob", 1000)

        sys.setswitchinterval(1e-6)
        threads = 10
        transfers_per_thread = 100
        errors: list[BaseException] = []
        start_barrier = threading.Barrier(threads)

        def worker(index: int) -> None:
            try:
                start_barrier.wait()
                for step in range(transfers_per_thread):
                    if (index + step) % 2 == 0:
                        self.ledger.transfer("alice", "bob", 1)
                    else:
                        self.ledger.transfer("bob", "alice", 1)
            except BaseException as exc:
                errors.append(exc)

        with ThreadPoolExecutor(max_workers=threads) as executor:
            futures = [executor.submit(worker, i) for i in range(threads)]
            for future in futures:
                future.result()

        assert errors == []
        assert self.ledger.get_balance("alice") + self.ledger.get_balance("bob") == 2000

    def test_scheduled_payments_execute_at_most_once_under_concurrency(self) -> None:
        assert hasattr(
            self.ledger, "schedule_transfer"
        ), "WalletLedger is missing schedule_transfer required for Level 4"
        assert hasattr(
            self.ledger, "run_scheduled_payments"
        ), "WalletLedger is missing run_scheduled_payments required for Level 4"

        self.ledger.deposit("alice", 100)
        payment_ids = [
            self.ledger.schedule_transfer("alice", "bob", 10, execute_at=5),
            self.ledger.schedule_transfer("alice", "charlie", 15, execute_at=5),
            self.ledger.schedule_transfer("alice", "dana", 20, execute_at=5),
        ]

        sys.setswitchinterval(1e-6)
        threads = 8
        start_barrier = threading.Barrier(threads)
        errors: list[BaseException] = []
        executed_results: list[list[str]] = []
        result_lock = threading.Lock()

        def worker() -> None:
            try:
                start_barrier.wait()
                executed = self.ledger.run_scheduled_payments(5)
                with result_lock:
                    executed_results.append(executed)
            except BaseException as exc:
                errors.append(exc)

        with ThreadPoolExecutor(max_workers=threads) as executor:
            futures = [executor.submit(worker) for _ in range(threads)]
            for future in futures:
                future.result()

        assert errors == []

        flattened = [payment_id for batch in executed_results for payment_id in batch]
        assert sorted(flattened) == sorted(payment_ids)
        assert len(flattened) == len(payment_ids)
        assert self.ledger.get_balance("alice") == 55
        assert self.ledger.get_balance("bob") == 10
        assert self.ledger.get_balance("charlie") == 15
        assert self.ledger.get_balance("dana") == 20
