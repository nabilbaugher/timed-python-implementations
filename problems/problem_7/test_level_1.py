# Level 1 tests for problem_7
# Run with: pytest test_level_1.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import JobQueue


class TestLevel1:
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
        }
        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "welcome",
            "status": "in_progress",
        }
        assert queue.get_job("job-2") == {
            "job_id": "job-2",
            "queue_id": "emails",
            "payload": "receipt",
            "status": "pending",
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
        }
        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "queue_id": "emails",
            "payload": "welcome",
            "status": "pending",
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
        queue.enqueue("job-1", "emails", "")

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
        }
