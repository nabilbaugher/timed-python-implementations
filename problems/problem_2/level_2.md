# Overview

Keep all Level 1 behaviour and add job priorities plus the ability to inspect jobs by status.

## Class and method signatures

```python
class JobQueue:
    def __init__(self) -> None
    def submit(self, job_id: str, payload: str, priority: int = 0) -> None
    def claim(self) -> dict | None
    def complete(self, job_id: str) -> None
    def get_job(self, job_id: str) -> dict | None
    def list_jobs(self, status: str | None = None) -> list[dict]
```

## Behaviour specification

1. All Level 1 behaviour still applies.
2. Each job has a non-negative integer priority. Higher numbers mean higher priority.
3. `submit()` stores the job's priority. If no priority is provided, it defaults to `0`.
4. `claim()` must return the highest-priority pending job.
5. If multiple pending jobs have the same priority, `claim()` must return them in FIFO order by submission time.
6. The dictionaries returned by `claim()`, `get_job()`, and `list_jobs()` must contain exactly these keys: `job_id`, `payload`, `status`, and `priority`.
7. `list_jobs()` returns all jobs when `status is None`.
8. `list_jobs(status)` returns only jobs with that status when `status` is one of `"pending"`, `"claimed"`, or `"completed"`.
9. `list_jobs()` must preserve original submission order, regardless of priority or current status.

## Error handling

- All Level 1 error handling still applies.
- `submit()` must raise `ValueError` if `priority < 0`.
- `list_jobs()` must raise `ValueError` for any status filter other than `None`, `"pending"`, `"claimed"`, or `"completed"`.
- Failed operations must not change queue state.

## Notes

Priority affects only claim order. It does not change the order used by `list_jobs()`.
