# Level 4 tests for problem_7
# Run with: pytest test_level_4.py -v
# Depends on: solution.py in the same directory

import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from solution import JobQueue


class TestLevel4:
    def test_enqueue_dequeue_and_get_job(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "welcome")
        queue.enqueue("job-2", "emails", "receipt")

        first = queue.dequeue("emails", current_time=0)

        assert first == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "welcome",
            "status": "in_progress",
            "priority": 0,
            "available_at": 0,
        }
        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "welcome",
            "status": "in_progress",
            "priority": 0,
            "available_at": 0,
        }
        assert queue.get_job("job-2") == {
            "job_id": "job-2",
            "queue_id": "emails",
            "payload": "receipt",
            "status": "pending",
            "priority": 0,
            "available_at": 0,
        }

    def test_queues_are_independent(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.create_queue("sms")
        queue.enqueue("job-1", "emails", "welcome")
        queue.enqueue("job-2", "sms", "otp")

        assert queue.dequeue("sms", current_time=0) == {
            "job_id": "job-2",
            "queue_id": "sms",
            "payload": "otp",
            "status": "in_progress",
            "priority": 0,
            "available_at": 0,
        }
        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "welcome",
            "status": "pending",
            "priority": 0,
            "available_at": 0,
        }

    def test_complete_marks_in_progress_job_completed(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "welcome")
        queue.dequeue("emails", current_time=0)

        queue.complete("job-1")

        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "welcome",
            "status": "completed",
            "priority": 0,
            "available_at": 0,
        }
        assert queue.dequeue("emails", current_time=0) is None

    def test_dequeue_returns_none_when_queue_has_no_pending_jobs(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "welcome")

        queue.dequeue("emails", current_time=0)

        assert queue.dequeue("emails", current_time=0) is None

        queue.complete("job-1")

        assert queue.dequeue("emails", current_time=0) is None

    def test_get_job_returns_none_for_missing_job(self):
        queue = JobQueue()
        queue.create_queue("emails")

        assert queue.get_job("missing") is None

    def test_create_queue_rejects_blank_and_duplicate_ids(self):
        queue = JobQueue()

        with pytest.raises(ValueError):
            queue.create_queue("")

        with pytest.raises(ValueError):
            queue.create_queue("   ")

        queue.create_queue("emails")

        with pytest.raises(ValueError):
            queue.create_queue("emails")

    def test_enqueue_requires_existing_queue_and_unique_job_id(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "", priority=0, available_at=0)

        with pytest.raises(ValueError):
            queue.enqueue("", "emails", "payload")

        with pytest.raises(ValueError):
            queue.enqueue("job-2", "   ", "payload")

        with pytest.raises(ValueError):
            queue.enqueue("job-2", "missing", "payload")

        with pytest.raises(ValueError):
            queue.enqueue("job-1", "emails", "duplicate")

        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "",
            "status": "pending",
            "priority": 0,
            "available_at": 0,
        }
        assert queue.get_job("job-2") is None

    def test_dequeue_requires_existing_queue(self):
        queue = JobQueue()
        queue.create_queue("emails")

        with pytest.raises(ValueError):
            queue.dequeue("", current_time=0)

        with pytest.raises(ValueError):
            queue.dequeue("missing", current_time=0)

    def test_complete_requires_existing_in_progress_job(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "welcome")

        with pytest.raises(ValueError):
            queue.complete("")

        with pytest.raises(ValueError):
            queue.complete("missing")

        with pytest.raises(ValueError):
            queue.complete("job-1")

        queue.dequeue("emails", current_time=0)
        queue.complete("job-1")

        with pytest.raises(ValueError):
            queue.complete("job-1")

    def test_returned_job_dictionaries_are_defensive_copies(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "welcome")

        job = queue.get_job("job-1")
        dequeued = queue.dequeue("emails", current_time=0)

        assert job is not None
        assert dequeued is not None

        job["status"] = "tampered"
        dequeued["payload"] = "tampered"

        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "welcome",
            "status": "in_progress",
            "priority": 0,
            "available_at": 0,
        }

    def test_dequeue_prefers_higher_priority_job(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "low", priority=1)
        queue.enqueue("job-2", "emails", "high", priority=5)
        queue.enqueue("job-3", "emails", "mid", priority=3)

        assert queue.dequeue("emails", current_time=0) == {
            "job_id": "job-2",
            "queue_id": "emails",
            "payload": "high",
            "status": "in_progress",
            "priority": 5,
            "available_at": 0,
        }

    def test_dequeue_breaks_priority_ties_by_original_enqueue_order(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "first", priority=2)
        queue.enqueue("job-2", "emails", "second", priority=2)

        assert queue.dequeue("emails", current_time=0)["job_id"] == "job-1"
        assert queue.dequeue("emails", current_time=0)["job_id"] == "job-2"

    def test_reprioritize_changes_future_selection_for_pending_job(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "a", priority=1)
        queue.enqueue("job-2", "emails", "b", priority=1)
        queue.enqueue("job-3", "emails", "c", priority=1)

        queue.reprioritize("job-3", 10)

        assert queue.dequeue("emails", current_time=0)["job_id"] == "job-3"
        assert queue.dequeue("emails", current_time=0)["job_id"] == "job-1"
        assert queue.dequeue("emails", current_time=0)["job_id"] == "job-2"

    def test_reprioritize_requires_pending_job(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "a", priority=1)

        with pytest.raises(ValueError):
            queue.reprioritize("", 1)

        with pytest.raises(ValueError):
            queue.reprioritize("missing", 1)

        with pytest.raises(ValueError):
            queue.reprioritize("job-1", -1)

        queue.dequeue("emails", current_time=0)

        with pytest.raises(ValueError):
            queue.reprioritize("job-1", 5)

        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "a",
            "status": "in_progress",
            "priority": 1,
            "available_at": 0,
        }

    def test_list_jobs_filters_without_changing_creation_order(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.create_queue("sms")
        queue.enqueue("job-1", "emails", "welcome", priority=2)
        queue.enqueue("job-2", "sms", "otp", priority=4)
        queue.enqueue("job-3", "emails", "receipt", priority=1)
        queue.dequeue("emails", current_time=0)
        queue.complete("job-1")

        assert queue.list_jobs() == [
            {
                "job_id": "job-1",
                "queue_id": "emails",
                "payload": "welcome",
                "status": "completed",
                "priority": 2,
                "available_at": 0,
            },
            {
                "job_id": "job-2",
                "queue_id": "sms",
                "payload": "otp",
                "status": "pending",
                "priority": 4,
                "available_at": 0,
            },
            {
                "job_id": "job-3",
                "queue_id": "emails",
                "payload": "receipt",
                "status": "pending",
                "priority": 1,
                "available_at": 0,
            },
        ]
        assert queue.list_jobs(queue_id="emails") == [
            {
                "job_id": "job-1",
                "queue_id": "emails",
                "payload": "welcome",
                "status": "completed",
                "priority": 2,
                "available_at": 0,
            },
            {
                "job_id": "job-3",
                "queue_id": "emails",
                "payload": "receipt",
                "status": "pending",
                "priority": 1,
                "available_at": 0,
            },
        ]
        assert queue.list_jobs(status="pending") == [
            {
                "job_id": "job-2",
                "queue_id": "sms",
                "payload": "otp",
                "status": "pending",
                "priority": 4,
                "available_at": 0,
            },
            {
                "job_id": "job-3",
                "queue_id": "emails",
                "payload": "receipt",
                "status": "pending",
                "priority": 1,
                "available_at": 0,
            },
        ]
        assert queue.list_jobs(queue_id="missing") == []

    def test_list_jobs_validates_filters_and_returns_defensive_copies(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "welcome", priority=2)

        with pytest.raises(ValueError):
            queue.list_jobs(queue_id="   ")

        with pytest.raises(ValueError):
            queue.list_jobs(status="revoked")

        jobs = queue.list_jobs()
        jobs[0]["status"] = "tampered"

        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "welcome",
            "status": "pending",
            "priority": 2,
            "available_at": 0,
        }

    def test_scheduled_jobs_are_not_ready_before_available_at(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "later", available_at=10)

        assert queue.dequeue("emails", current_time=9) is None
        assert queue.list_ready_jobs("emails", current_time=9) == []
        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "later",
            "status": "pending",
            "priority": 0,
            "available_at": 10,
        }

    def test_ready_jobs_follow_priority_rules_among_eligible_jobs(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "future-high", priority=10, available_at=20)
        queue.enqueue("job-2", "emails", "ready-low", priority=1, available_at=0)
        queue.enqueue("job-3", "emails", "ready-mid", priority=5, available_at=0)

        assert queue.dequeue("emails", current_time=5)["job_id"] == "job-3"
        assert queue.dequeue("emails", current_time=5)["job_id"] == "job-2"
        assert queue.dequeue("emails", current_time=5) is None
        assert queue.dequeue("emails", current_time=20)["job_id"] == "job-1"

    def test_list_ready_jobs_does_not_change_state(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "a", priority=1, available_at=0)
        queue.enqueue("job-2", "emails", "b", priority=3, available_at=0)
        queue.enqueue("job-3", "emails", "c", priority=2, available_at=10)

        assert queue.list_ready_jobs("emails", current_time=0) == [
            {
                "job_id": "job-2",
                "queue_id": "emails",
                "payload": "b",
                "status": "pending",
                "priority": 3,
                "available_at": 0,
            },
            {
                "job_id": "job-1",
                "queue_id": "emails",
                "payload": "a",
                "status": "pending",
                "priority": 1,
                "available_at": 0,
            },
        ]
        assert queue.get_job("job-2") == {
            "job_id": "job-2",
            "queue_id": "emails",
            "payload": "b",
            "status": "pending",
            "priority": 3,
            "available_at": 0,
        }

    def test_list_ready_jobs_excludes_non_pending_jobs(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "a", available_at=0)
        queue.enqueue("job-2", "emails", "b", available_at=0)
        queue.dequeue("emails", current_time=0)
        queue.dequeue("emails", current_time=0)
        queue.complete("job-1")

        assert queue.list_ready_jobs("emails", current_time=0) == []

    def test_time_values_are_validated(self):
        queue = JobQueue()
        queue.create_queue("emails")

        with pytest.raises(ValueError):
            queue.enqueue("job-1", "emails", "a", available_at=-1)

        queue.enqueue("job-1", "emails", "a", available_at=5)

        with pytest.raises(ValueError):
            queue.dequeue("emails", current_time=-1)

        with pytest.raises(ValueError):
            queue.list_ready_jobs("", current_time=0)

        with pytest.raises(ValueError):
            queue.list_ready_jobs("missing", current_time=0)

        with pytest.raises(ValueError):
            queue.list_ready_jobs("emails", current_time=-1)

        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "a",
            "status": "pending",
            "priority": 0,
            "available_at": 5,
        }

    def test_concurrent_create_queue_and_enqueue_preserve_uniqueness(self):
        queue = JobQueue()
        barrier = threading.Barrier(6)
        create_results = []
        create_lock = threading.Lock()

        def create_same_queue():
            barrier.wait()
            try:
                queue.create_queue("emails")
                outcome = "created"
            except ValueError:
                outcome = "error"
            with create_lock:
                create_results.append(outcome)

        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(create_same_queue) for _ in range(5)]
            barrier.wait()
            for future in futures:
                future.result()

        assert create_results.count("created") == 1
        assert create_results.count("error") == 4

        enqueue_results = []
        enqueue_lock = threading.Lock()
        barrier = threading.Barrier(6)

        def enqueue_same_job():
            barrier.wait()
            try:
                queue.enqueue("job-1", "emails", "payload")
                outcome = "created"
            except ValueError:
                outcome = "error"
            with enqueue_lock:
                enqueue_results.append(outcome)

        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(enqueue_same_job) for _ in range(5)]
            barrier.wait()
            for future in futures:
                future.result()

        assert enqueue_results.count("created") == 1
        assert enqueue_results.count("error") == 4
        assert queue.list_jobs() == [
            {
                "job_id": "job-1",
                "queue_id": "emails",
                "payload": "payload",
                "status": "pending",
                "priority": 0,
                "available_at": 0,
            }
        ]

    def test_concurrent_workers_do_not_process_same_job_twice(self):
        queue = JobQueue()
        queue.create_queue("emails")
        for index in range(30):
            queue.enqueue(f"job-{index}", "emails", f"payload-{index}")

        completed_ids = []
        completed_lock = threading.Lock()

        def worker():
            while True:
                job = queue.dequeue("emails", current_time=0)
                if job is None:
                    return
                queue.complete(job["job_id"])
                with completed_lock:
                    completed_ids.append(job["job_id"])

        with ThreadPoolExecutor(max_workers=6) as executor:
            futures = [executor.submit(worker) for _ in range(6)]
            for future in futures:
                future.result()

        assert len(completed_ids) == 30
        assert len(set(completed_ids)) == 30
        assert queue.list_jobs(status="completed") == [
            {
                "job_id": f"job-{index}",
                "queue_id": "emails",
                "payload": f"payload-{index}",
                "status": "completed",
                "priority": 0,
                "available_at": 0,
            }
            for index in range(30)
        ]
        assert queue.dequeue("emails", current_time=0) is None

    def test_concurrent_reads_and_writes_do_not_expose_partial_state(self):
        queue = JobQueue()
        queue.create_queue("emails")
        for index in range(10):
            queue.enqueue(
                f"job-{index}",
                "emails",
                f"payload-{index}",
                priority=index % 3,
                available_at=index,
            )

        errors = []
        errors_lock = threading.Lock()
        stop_event = threading.Event()

        def reader():
            try:
                while not stop_event.is_set():
                    jobs = queue.list_jobs()
                    ready = queue.list_ready_jobs("emails", current_time=20)
                    if jobs:
                        job = queue.get_job(jobs[0]["job_id"])
                        assert job is None or set(job) == {
                            "job_id",
                            "queue_id",
                            "payload",
                            "status",
                            "priority",
                            "available_at",
                        }
                    for record in jobs + ready:
                        assert set(record) == {
                            "job_id",
                            "queue_id",
                            "payload",
                            "status",
                            "priority",
                            "available_at",
                        }
            except Exception as exc:  # pragma: no cover - test assertion path
                with errors_lock:
                    errors.append(exc)

        def writer_complete():
            try:
                for _ in range(10):
                    job = queue.dequeue("emails", current_time=20)
                    if job is None:
                        return
                    queue.complete(job["job_id"])
            except Exception as exc:  # pragma: no cover - test assertion path
                with errors_lock:
                    errors.append(exc)

        def writer_enqueue():
            try:
                for index in range(10, 15):
                    queue.enqueue(
                        f"new-job-{index}",
                        "emails",
                        f"payload-{index}",
                        priority=index % 4,
                        available_at=0,
                    )
            except Exception as exc:  # pragma: no cover - test assertion path
                with errors_lock:
                    errors.append(exc)

        with ThreadPoolExecutor(max_workers=4) as executor:
            reader_futures = [executor.submit(reader) for _ in range(2)]
            writer_futures = [
                executor.submit(writer_complete),
                executor.submit(writer_enqueue),
            ]
            for future in writer_futures:
                future.result()
            stop_event.set()
            for future in reader_futures:
                future.result()

        assert errors == []
        for job in queue.list_jobs():
            assert job["queue_id"] == "emails"
            assert job["status"] in {"pending", "in_progress", "completed"}
