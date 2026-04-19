# Overview

Build a multi-queue job system that stores named queues, accepts jobs into those queues, and lets callers dequeue and complete work.

## Class and method signatures

```python
class JobQueue:
    def __init__(self) -> None
    def create_queue(self, queue_id: str) -> None
    def enqueue(self, job_id: str, queue_id: str, payload: str) -> None
    def dequeue(self, queue_id: str) -> dict | None
    def complete(self, job_id: str) -> None
    def get_job(self, job_id: str) -> dict | None
```

## Behaviour specification

1. `create_queue(queue_id)` creates a new empty queue.
2. `enqueue(job_id, queue_id, payload)` adds a new job to the end of an existing queue with status `"pending"`.
3. `dequeue(queue_id)` returns the oldest pending job in that queue and immediately changes that job's status to `"in_progress"`.
4. The dictionary returned by `dequeue()` must contain exactly these keys: `job_id`, `queue_id`, `payload`, and `status`.
5. `dequeue()` returns `None` when the queue exists but has no pending jobs.
6. `complete(job_id)` changes an `"in_progress"` job to `"completed"`.
7. Completed jobs stay stored and are still visible through `get_job()`.
8. Jobs with status `"in_progress"` or `"completed"` must not be returned by later `dequeue()` calls.
9. Queues are independent. Dequeuing from one queue must not affect jobs in another queue.
10. `get_job(job_id)` returns `None` if the job does not exist.
11. If the job exists, `get_job(job_id)` returns a dictionary with exactly these keys: `job_id`, `queue_id`, `payload`, and `status`.

## Error handling

- `create_queue()` must raise `ValueError` if `queue_id` is empty or contains only whitespace.
- `create_queue()` must raise `ValueError` if `queue_id` already exists.
- `enqueue()` must raise `ValueError` if `job_id` is empty or contains only whitespace.
- `enqueue()` must raise `ValueError` if `queue_id` is empty or contains only whitespace.
- `enqueue()` must raise `ValueError` if `job_id` already exists.
- `enqueue()` must raise `ValueError` if `queue_id` does not exist.
- `dequeue()` must raise `ValueError` if `queue_id` is empty or contains only whitespace.
- `dequeue()` must raise `ValueError` if `queue_id` does not exist.
- `complete()` must raise `ValueError` if `job_id` is empty or contains only whitespace.
- `complete()` must raise `ValueError` if `job_id` does not exist.
- `complete()` must raise `ValueError` if the job is not currently `"in_progress"`.
- Failed operations must not change system state.

## Notes

`payload` is an opaque string and may be empty. Returned dictionaries should be defensive copies rather than references to internal state.
