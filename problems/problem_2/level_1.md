# Overview

Build a job queue that stores jobs, lets workers claim them one at a time, and tracks whether each job is pending, claimed, or completed.

## Class and method signatures

```python
class JobQueue:
    def __init__(self) -> None
    def submit(self, job_id: str, payload: str) -> None
    def claim(self) -> dict | None
    def complete(self, job_id: str) -> None
    def get_job(self, job_id: str) -> dict | None
```

## Behaviour specification

1. `submit(job_id, payload)` creates a new job with status `"pending"`.
2. `claim()` returns the oldest pending job and changes its status to `"claimed"`.
3. The dictionary returned by `claim()` must contain exactly these keys: `job_id`, `payload`, and `status`.
4. If there are no pending jobs, `claim()` returns `None`.
5. `complete(job_id)` changes a claimed job's status to `"completed"`.
6. `get_job(job_id)` returns `None` if the job does not exist.
7. If the job exists, `get_job(job_id)` returns a dictionary with exactly these keys: `job_id`, `payload`, and `status`.
8. Claim order is FIFO based on successful `submit()` calls.

## Error handling

- `submit()` must raise `ValueError` if `job_id` is empty or contains only whitespace.
- `submit()` must raise `ValueError` if `payload` is empty or contains only whitespace.
- `submit()` must raise `ValueError` if `job_id` already exists.
- `complete()` must raise `ValueError` if `job_id` does not exist.
- `complete()` must raise `ValueError` if the job is not currently `"claimed"`.
- Failed operations must not change queue state.

## Notes

Returned dictionaries should be safe for the caller to inspect without mutating queue state. You do not need persistence or concurrency at this level.
