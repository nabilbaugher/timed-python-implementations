# Overview

Keep all Level 2 behaviour and add lease expiry so claimed jobs can become pending again if workers do not finish them in time.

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

1. All Level 1 and Level 2 behaviour still applies.
2. `lease_timeout` is a non-negative integer number of time units.
3. When `claim(current_time)` succeeds, the queue records that claim time for the job.
4. A claimed job is expired when `claim_time + lease_timeout <= current_time`.
5. Expiry is checked only when `requeue_expired(current_time)` is called. Jobs do not automatically expire during `claim()`, `complete()`, `get_job()`, or `list_jobs()`.
6. `requeue_expired(current_time)` changes every expired claimed job back to `"pending"` and returns their `job_id` values.
7. The list returned by `requeue_expired()` must be ordered by original claim time, with FIFO order as the tie-breaker.
8. Requeued jobs keep their original payload, priority, and submission order.
9. After a job has been requeued, it can be claimed again and later completed normally.
10. If `lease_timeout == 0`, `requeue_expired()` must always return an empty list and must not change any job status.

## Error handling

- All Level 1 and Level 2 error handling still applies.
- `__init__()` must raise `ValueError` if `lease_timeout < 0`.
- `claim()` must raise `ValueError` if `current_time < 0`.
- `requeue_expired()` must raise `ValueError` if `current_time < 0`.
- Failed operations must not change queue state.

## Notes

Use the explicit time parameters in tests instead of sleeping. A job that has expired but has not yet been requeued is still considered `"claimed"` until `requeue_expired()` runs.
