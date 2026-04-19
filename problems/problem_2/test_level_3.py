# Level 3 tests for problem_2
# Run with: pytest test_level_3.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import JobQueue


class TestLevel3:
    def test_submit_and_claim_single_job(self):
        queue = JobQueue()
        queue.submit("job-1", "send-email")

        claimed = queue.claim()

        assert claimed is not None
        assert claimed["job_id"] == "job-1"
        assert claimed["payload"] == "send-email"
        assert claimed["status"] == "claimed"
        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "payload": "send-email",
            "status": "claimed",
            "priority": 0,
        }

    def test_claim_returns_none_when_no_pending_jobs(self):
        queue = JobQueue()

        assert queue.claim() is None

    def test_claim_is_fifo_when_priorities_match(self):
        queue = JobQueue()
        queue.submit("job-1", "first")
        queue.submit("job-2", "second")

        first = queue.claim()
        second = queue.claim()

        assert first is not None
        assert second is not None
        assert first["job_id"] == "job-1"
        assert second["job_id"] == "job-2"
        assert queue.claim() is None

    def test_complete_claimed_job(self):
        queue = JobQueue()
        queue.submit("job-1", "send-email")
        queue.claim()

        queue.complete("job-1")

        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "payload": "send-email",
            "status": "completed",
            "priority": 0,
        }

    def test_get_job_returns_none_for_missing_job(self):
        queue = JobQueue()

        assert queue.get_job("missing") is None

    def test_duplicate_job_id_fails_without_overwriting(self):
        queue = JobQueue()
        queue.submit("job-1", "first")

        with pytest.raises(ValueError):
            queue.submit("job-1", "second")

        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "payload": "first",
            "status": "pending",
            "priority": 0,
        }

    def test_blank_job_fields_fail(self):
        queue = JobQueue()

        with pytest.raises(ValueError):
            queue.submit("", "payload")

        with pytest.raises(ValueError):
            queue.submit("job-1", "")

        with pytest.raises(ValueError):
            queue.submit("   ", "payload")

        with pytest.raises(ValueError):
            queue.submit("job-2", "   ")

        assert queue.claim() is None

    def test_complete_missing_or_unclaimed_job_fails_without_state_change(self):
        queue = JobQueue()
        queue.submit("job-1", "send-email")

        with pytest.raises(ValueError):
            queue.complete("missing")

        with pytest.raises(ValueError):
            queue.complete("job-1")

        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "payload": "send-email",
            "status": "pending",
            "priority": 0,
        }

    def test_claim_prefers_higher_priority(self):
        queue = JobQueue()
        queue.submit("job-1", "low", priority=1)
        queue.submit("job-2", "high", priority=5)
        queue.submit("job-3", "mid", priority=3)

        assert queue.claim()["job_id"] == "job-2"
        assert queue.claim()["job_id"] == "job-3"
        assert queue.claim()["job_id"] == "job-1"

    def test_equal_priority_uses_submission_order(self):
        queue = JobQueue()
        queue.submit("job-1", "first", priority=2)
        queue.submit("job-2", "second", priority=2)
        queue.submit("job-3", "third", priority=2)

        assert queue.claim()["job_id"] == "job-1"
        assert queue.claim()["job_id"] == "job-2"
        assert queue.claim()["job_id"] == "job-3"

    def test_list_jobs_returns_all_in_submission_order(self):
        queue = JobQueue()
        queue.submit("job-1", "first", priority=2)
        queue.submit("job-2", "second", priority=5)
        queue.submit("job-3", "third", priority=1)
        queue.claim()
        queue.claim()
        queue.complete("job-2")

        assert queue.list_jobs() == [
            {
                "job_id": "job-1",
                "payload": "first",
                "status": "claimed",
                "priority": 2,
            },
            {
                "job_id": "job-2",
                "payload": "second",
                "status": "completed",
                "priority": 5,
            },
            {
                "job_id": "job-3",
                "payload": "third",
                "status": "pending",
                "priority": 1,
            },
        ]

    def test_list_jobs_can_filter_by_status(self):
        queue = JobQueue()
        queue.submit("job-1", "first", priority=2)
        queue.submit("job-2", "second", priority=5)
        queue.submit("job-3", "third", priority=1)
        queue.claim()
        queue.complete("job-2")

        assert queue.list_jobs("pending") == [
            {
                "job_id": "job-1",
                "payload": "first",
                "status": "pending",
                "priority": 2,
            },
            {
                "job_id": "job-3",
                "payload": "third",
                "status": "pending",
                "priority": 1,
            },
        ]
        assert queue.list_jobs("completed") == [
            {
                "job_id": "job-2",
                "payload": "second",
                "status": "completed",
                "priority": 5,
            }
        ]
        assert queue.list_jobs("claimed") == []

    def test_negative_priority_fails_without_creating_job(self):
        queue = JobQueue()

        with pytest.raises(ValueError):
            queue.submit("job-1", "payload", priority=-1)

        assert queue.get_job("job-1") is None

    def test_invalid_status_filter_fails_without_state_change(self):
        queue = JobQueue()
        queue.submit("job-1", "payload", priority=4)

        with pytest.raises(ValueError):
            queue.list_jobs("unknown")

        assert queue.list_jobs() == [
            {
                "job_id": "job-1",
                "payload": "payload",
                "status": "pending",
                "priority": 4,
            }
        ]

    def test_zero_lease_timeout_never_requeues_jobs(self):
        queue = JobQueue(lease_timeout=0)
        queue.submit("job-1", "payload", priority=4)
        queue.claim(current_time=5)

        assert queue.requeue_expired(current_time=100) == []
        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "payload": "payload",
            "status": "claimed",
            "priority": 4,
        }

    def test_requeue_expired_moves_only_due_jobs(self):
        queue = JobQueue(lease_timeout=10)
        queue.submit("job-1", "first", priority=1)
        queue.submit("job-2", "second", priority=3)
        queue.claim(current_time=0)
        queue.claim(current_time=5)

        assert queue.requeue_expired(current_time=9) == []
        assert queue.requeue_expired(current_time=10) == ["job-2"]
        assert queue.list_jobs("pending") == [
            {
                "job_id": "job-2",
                "payload": "second",
                "status": "pending",
                "priority": 3,
            }
        ]
        assert queue.list_jobs("claimed") == [
            {
                "job_id": "job-1",
                "payload": "first",
                "status": "claimed",
                "priority": 1,
            }
        ]

    def test_requeue_returns_jobs_in_original_claim_order(self):
        queue = JobQueue(lease_timeout=5)
        queue.submit("job-1", "first", priority=1)
        queue.submit("job-2", "second", priority=1)
        queue.submit("job-3", "third", priority=1)
        queue.claim(current_time=0)
        queue.claim(current_time=0)
        queue.claim(current_time=3)

        assert queue.requeue_expired(current_time=5) == ["job-1", "job-2"]
        assert queue.requeue_expired(current_time=8) == ["job-3"]

    def test_requeued_jobs_can_be_claimed_again_by_priority(self):
        queue = JobQueue(lease_timeout=5)
        queue.submit("job-1", "low", priority=1)
        queue.submit("job-2", "high", priority=5)
        queue.claim(current_time=0)

        assert queue.requeue_expired(current_time=5) == ["job-2"]
        assert queue.claim(current_time=6)["job_id"] == "job-2"
        queue.complete("job-2")
        assert queue.claim(current_time=6)["job_id"] == "job-1"

    def test_negative_lease_timeout_fails(self):
        with pytest.raises(ValueError):
            JobQueue(lease_timeout=-1)

    def test_negative_time_arguments_fail_without_state_change(self):
        queue = JobQueue(lease_timeout=5)
        queue.submit("job-1", "payload")

        with pytest.raises(ValueError):
            queue.claim(current_time=-1)

        queue.claim(current_time=0)

        with pytest.raises(ValueError):
            queue.requeue_expired(current_time=-1)

        assert queue.get_job("job-1") == {
            "job_id": "job-1",
            "payload": "payload",
            "status": "claimed",
            "priority": 0,
        }
