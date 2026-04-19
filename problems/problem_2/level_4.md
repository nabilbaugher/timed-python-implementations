# Overview

Keep all Level 3 behaviour and make the queue safe to use from multiple Python threads at the same time.

## Class and method signatures

```python
class JobQueue:
    def __init__(self, lease_timeout: int = 0) -> None
    def submit(self, job_id: str, payload: str, priority: int = 0) -> None
    def claim(self, current_time: int = 0) -> dict | None
    def complete(self, job_id: str) -> None
    def get_job(self, job_id: str) -> dict | None
    def list_jobs(self, status: str | None = None) -> list[dict]
    def requeue_expired(self, current_time: int) -> list[str]
```

## Behaviour specification

1. All Level 1 through Level 3 behaviour still applies.
2. All public methods must be safe to call concurrently from multiple threads in a single process.
3. Concurrent `submit()` calls must not corrupt internal state or create duplicate jobs with the same `job_id`.
4. Concurrent `claim()` calls must never return the same pending job more than once before it is requeued.
5. Concurrent `complete()` calls must not move jobs into an invalid intermediate state.
6. Concurrent `requeue_expired()` calls must not requeue the same expired job more than once.
7. When `claim()`, `complete()`, and `requeue_expired()` overlap, jobs must end in a valid state: pending, claimed, or completed, with no duplicate jobs and no lost jobs.

## Error handling

- All Level 1 through Level 3 error handling still applies.
- A concurrency-safe implementation must preserve the same exceptions and return values described in earlier levels.

## Notes

You may assume a single Python process with shared memory. You do not need cross-process coordination or persistence.
