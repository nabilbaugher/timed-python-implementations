# Overview

Keep all Level 1 behaviour and add priority-aware dequeueing plus filtered job listing.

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
    ) -> None
    def reprioritize(self, job_id: str, priority: int) -> None
    def dequeue(self, queue_id: str) -> dict | None
    def complete(self, job_id: str) -> None
    def get_job(self, job_id: str) -> dict | None
    def list_jobs(
        self,
        queue_id: str | None = None,
        status: str | None = None,
    ) -> list[dict]
```

## Behaviour specification

1. All Level 1 behaviour still applies.
2. Each job has a non-negative integer priority. The default priority is `0`.
3. `dequeue(queue_id)` must return the pending job with the highest priority in that queue.
4. When multiple pending jobs in the same queue have the same priority, `dequeue()` must break ties by original enqueue order.
5. `reprioritize(job_id, priority)` changes the priority of an existing pending job immediately.
6. Reprioritizing a job must affect future `dequeue()` results but must not change the job's original enqueue order for tie-breaking.
7. `list_jobs()` returns every job in original enqueue order across all queues.
8. `list_jobs(queue_id="...")` returns only jobs in that queue.
9. `list_jobs(status="...")` returns only jobs with that status.
10. If multiple filters are provided, `list_jobs()` returns only jobs matching all provided filters.
11. In Level 2, valid status filters are `"pending"`, `"in_progress"`, and `"completed"`.
12. The dictionaries returned by `dequeue()`, `get_job()`, and `list_jobs()` must contain exactly these keys: `job_id`, `queue_id`, `payload`, `status`, and `priority`.
13. A `queue_id` filter for an unknown queue returns an empty list.

## Error handling

- All Level 1 error handling still applies.
- `enqueue()` must raise `ValueError` if `priority < 0`.
- `reprioritize()` must raise `ValueError` if `job_id` is empty or contains only whitespace.
- `reprioritize()` must raise `ValueError` if `job_id` does not exist.
- `reprioritize()` must raise `ValueError` if the job is not currently `"pending"`.
- `reprioritize()` must raise `ValueError` if `priority < 0`.
- `list_jobs()` must raise `ValueError` if `queue_id` is not `None` and is empty or contains only whitespace.
- `list_jobs()` must raise `ValueError` for any `status` filter other than `None`, `"pending"`, `"in_progress"`, or `"completed"`.
- Failed operations must not change system state.

## Notes

Priority affects only dequeue selection. It does not change the order returned by `list_jobs()`.
