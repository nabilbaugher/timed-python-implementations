# Overview

Keep all Level 3 behaviour and make the job queue safe to use from multiple Python threads at the same time.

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

1. All Level 1 through Level 3 behaviour still applies.
2. All public methods must be safe to call concurrently from multiple threads in a single Python process.
3. Concurrent `create_queue()` calls must not create duplicate queues with the same `queue_id`.
4. Concurrent `enqueue()` calls must not create duplicate jobs with the same `job_id`.
5. Concurrent `dequeue()` calls on the same queue must not return the same pending job to more than one thread.
6. Concurrent `reprioritize()`, `dequeue()`, and `complete()` calls must leave every stored job in one valid status: `"pending"`, `"in_progress"`, or `"completed"`.
7. When writers overlap with `get_job()`, `list_jobs()`, or `list_ready_jobs()`, read operations must always return a dictionary, a list, or `None` as documented, and they must not observe partially written job records.
8. At every observable point, each stored job must continue to reference an existing queue.

## Error handling

- All Level 1 through Level 3 error handling still applies.
- A concurrency-safe implementation must preserve the same exceptions and return values described in earlier levels.

## Notes

You may assume a single Python process with shared memory. You do not need cross-process coordination or persistence.
