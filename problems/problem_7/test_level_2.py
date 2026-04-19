# Level 2 tests for problem_7
# Run with: pytest test_level_2.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import JobQueue


class TestLevel2:
    def test_enqueue_dequeue_and_get_job(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "welcome")
        queue.enqueue("job-2", "emails", "receipt")

        first = queue.dequeue("emails")

        assert first == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "welcome",
            "status": "in_progress",
            "priority": 0,
        }
        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "welcome",
            "status": "in_progress",
            "priority": 0,
        }
        assert queue.get_job("job-2") == {
            "job_id": "job-2",
            "queue_id": "emails",
            "payload": "receipt",
            "status": "pending",
            "priority": 0,
        }

    def test_queues_are_independent(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.create_queue("sms")
        queue.enqueue("job-1", "emails", "welcome")
        queue.enqueue("job-2", "sms", "otp")

        assert queue.dequeue("sms") == {
            "job_id": "job-2",
            "queue_id": "sms",
            "payload": "otp",
            "status": "in_progress",
            "priority": 0,
        }
        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "welcome",
            "status": "pending",
            "priority": 0,
        }

    def test_complete_marks_in_progress_job_completed(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "welcome")
        queue.dequeue("emails")

        queue.complete("job-1")

        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "welcome",
            "status": "completed",
            "priority": 0,
        }
        assert queue.dequeue("emails") is None

    def test_dequeue_returns_none_when_queue_has_no_pending_jobs(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "welcome")

        queue.dequeue("emails")

        assert queue.dequeue("emails") is None

        queue.complete("job-1")

        assert queue.dequeue("emails") is None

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
        queue.enqueue("job-1", "emails", "", priority=0)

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
        }
        assert queue.get_job("job-2") is None

    def test_dequeue_requires_existing_queue(self):
        queue = JobQueue()
        queue.create_queue("emails")

        with pytest.raises(ValueError):
            queue.dequeue("")

        with pytest.raises(ValueError):
            queue.dequeue("missing")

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

        queue.dequeue("emails")
        queue.complete("job-1")

        with pytest.raises(ValueError):
            queue.complete("job-1")

    def test_returned_job_dictionaries_are_defensive_copies(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "welcome")

        job = queue.get_job("job-1")
        dequeued = queue.dequeue("emails")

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
        }

    def test_dequeue_prefers_higher_priority_job(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "low", priority=1)
        queue.enqueue("job-2", "emails", "high", priority=5)
        queue.enqueue("job-3", "emails", "mid", priority=3)

        assert queue.dequeue("emails") == {
            "job_id": "job-2",
            "queue_id": "emails",
            "payload": "high",
            "status": "in_progress",
            "priority": 5,
        }

    def test_dequeue_breaks_priority_ties_by_original_enqueue_order(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "first", priority=2)
        queue.enqueue("job-2", "emails", "second", priority=2)

        assert queue.dequeue("emails")["job_id"] == "job-1"
        assert queue.dequeue("emails")["job_id"] == "job-2"

    def test_reprioritize_changes_future_selection_for_pending_job(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.enqueue("job-1", "emails", "a", priority=1)
        queue.enqueue("job-2", "emails", "b", priority=1)
        queue.enqueue("job-3", "emails", "c", priority=1)

        queue.reprioritize("job-3", 10)

        assert queue.dequeue("emails")["job_id"] == "job-3"
        assert queue.dequeue("emails")["job_id"] == "job-1"
        assert queue.dequeue("emails")["job_id"] == "job-2"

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

        queue.dequeue("emails")

        with pytest.raises(ValueError):
            queue.reprioritize("job-1", 5)

        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "a",
            "status": "in_progress",
            "priority": 1,
        }

    def test_list_jobs_filters_without_changing_creation_order(self):
        queue = JobQueue()
        queue.create_queue("emails")
        queue.create_queue("sms")
        queue.enqueue("job-1", "emails", "welcome", priority=2)
        queue.enqueue("job-2", "sms", "otp", priority=4)
        queue.enqueue("job-3", "emails", "receipt", priority=1)
        queue.dequeue("emails")
        queue.complete("job-1")

        assert queue.list_jobs() == [
            {
                "job_id": "job-1",
                "queue_id": "emails",
                "payload": "welcome",
                "status": "completed",
                "priority": 2,
            },
            {
                "job_id": "job-2",
                "queue_id": "sms",
                "payload": "otp",
                "status": "pending",
                "priority": 4,
            },
            {
                "job_id": "job-3",
                "queue_id": "emails",
                "payload": "receipt",
                "status": "pending",
                "priority": 1,
            },
        ]
        assert queue.list_jobs(queue_id="emails") == [
            {
                "job_id": "job-1",
                "queue_id": "emails",
                "payload": "welcome",
                "status": "completed",
                "priority": 2,
            },
            {
                "job_id": "job-3",
                "queue_id": "emails",
                "payload": "receipt",
                "status": "pending",
                "priority": 1,
            },
        ]
        assert queue.list_jobs(status="pending") == [
            {
                "job_id": "job-2",
                "queue_id": "sms",
                "payload": "otp",
                "status": "pending",
                "priority": 4,
            },
            {
                "job_id": "job-3",
                "queue_id": "emails",
                "payload": "receipt",
                "status": "pending",
                "priority": 1,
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
        }
