# Level 1 tests for problem_2
# Run with: pytest test_level_1.py -v
# Depends on: solution.py in the same directory

import pytest

from solution import JobQueue


class TestLevel1:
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
        }

    def test_claim_returns_none_when_no_pending_jobs(self):
        queue = JobQueue()

        assert queue.claim() is None

    def test_claim_is_fifo(self):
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
        }
