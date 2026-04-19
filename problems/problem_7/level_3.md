# Overview

Keep all Level 2 behaviour and add scheduled job availability using explicit time values supplied by the caller.

## Class and method signatures

```python
class JobQueue:
    def __init__(self) -> None
    def create_queue(self, queue_id: str) -> None
    def enqueue(
        self,
        job_id: str,
        queue_id: str,
        payload: str,
        priority: int = 0,
        available_at: int = 0,
    ) -> None
    def reprioritize(self, job_id: str, priority: int) -> None
    def dequeue(self, queue_id: str, current_time: int = 0) -> dict | None
    def complete(self, job_id: str) -> None
    def get_job(self, job_id: str) -> dict | None
    def list_jobs(
        self,
        queue_id: str | None = None,
        status: str | None = None,
    ) -> list[dict]
    def list_ready_jobs(self, queue_id: str, current_time: int) -> list[dict]
```

## Behaviour specification

1. All Level 1 and Level 2 behaviour still applies.
2. `available_at` is a non-negative integer time value. A job is eligible to run only when `current_time >= available_at`.
3. `dequeue(queue_id, current_time)` must consider only pending jobs in that queue whose `available_at` value is less than or equal to `current_time`.
4. `dequeue()` returns `None` when the queue exists but has no eligible pending jobs at that `current_time`, even if it contains pending jobs scheduled for the future.
5. Among eligible pending jobs, `dequeue()` must still use Level 2 priority rules.
6. `list_ready_jobs(queue_id, current_time)` returns every eligible pending job in the exact order successive `dequeue(queue_id, current_time)` calls would select them, but it must not change any job statuses.
7. `list_ready_jobs()` must exclude jobs whose status is `"in_progress"` or `"completed"`.
8. The dictionaries returned by `dequeue()`, `get_job()`, `list_jobs()`, and `list_ready_jobs()` must contain exactly these keys: `job_id`, `queue_id`, `payload`, `status`, `priority`, and `available_at`.
9. `list_jobs()` still returns all jobs regardless of whether they are ready yet.

## Error handling

- All Level 1 and Level 2 error handling still applies.
- `enqueue()` must raise `ValueError` if `available_at < 0`.
- `dequeue()` must raise `ValueError` if `current_time < 0`.
- `list_ready_jobs()` must raise `ValueError` if `queue_id` is empty or contains only whitespace.
- `list_ready_jobs()` must raise `ValueError` if `queue_id` does not exist.
- `list_ready_jobs()` must raise `ValueError` if `current_time < 0`.
- Failed operations must not change system state.

## Notes

Use the explicit time parameters in tests instead of sleeping. Scheduled jobs keep their original enqueue order for tie-breaking even when they become ready later.
