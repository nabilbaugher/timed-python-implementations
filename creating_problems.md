# Progressive system implementation problems

## What this problem type is

You are given a written specification and asked to implement a working system in Python from scratch. The specification is divided into four levels. Each level builds directly on the previous one by adding new requirements, new constraints, or increased complexity. You cannot move to the next level until your code passes all tests for the current level.

The problems are not algorithmic puzzles. There is no trick, no clever data structure to recognize, no dynamic programming pattern to recall. The challenge is software design: can you write clean, modular, extensible code under time pressure that survives requirements changing underneath it?

You have 90 minutes for all four levels combined.

---

## The core challenge

The most common failure mode is over-engineering Level 1 in isolation or writing code so tightly coupled to the first spec that adding Level 2 requirements forces a near-complete rewrite. Interviewers are not primarily evaluating whether you finish all four levels. They are evaluating:

- Whether your Level 1 design can absorb Level 2 without structural surgery
- Whether you write code that is readable and testable, not just correct
- Whether you make deliberate design decisions and can articulate the tradeoffs
- Whether you handle edge cases and error conditions without being prompted

A candidate who completes three levels with clean, extensible code scores higher than one who hacks through all four with spaghetti.

---

## Structure of a well-formed problem

### Level 1 — core entity and basic operations

Implement the fundamental data model and two to four operations on it. At this level the system has no persistence, no concurrency, no constraints beyond correctness. The goal is to establish a clean class or module boundary that can be extended.

A good Level 1 is simple enough to complete in fifteen to twenty minutes and exposes a clear interface (methods, return types, error conditions) that Levels 2–4 will build on.

### Level 2 — operational extension

Add one or two new operations or behaviors that require the Level 1 interface to expand, but should not require it to be restructured. If Level 2 forces you to rewrite Level 1, that is a signal that Level 1 was not designed with sufficient abstraction.

Typical Level 2 additions: filtering, sorting, querying across multiple entities, conditional logic, or basic validation.

### Level 3 — a new system concern

Introduce a concern that is orthogonal to the core business logic: persistence, time, resource limits, eviction, expiry, history, or rollback. This level tests whether the candidate can layer a new dimension onto an existing system without breaking what already works.

The key word is orthogonal — the new concern should feel like a policy applied to the existing system, not a reason to start over.

### Level 4 — scale, concurrency, or composition

Add the hardest constraint: concurrent access, fault tolerance, composability with another system, or a requirement that fundamentally changes the operational model. At this level interviewers are often evaluating judgment more than completion — knowing when to use a lock vs. a queue vs. an atomic operation, or knowing which consistency guarantees to sacrifice for throughput.

Many candidates do not finish Level 4. That is acceptable.

---

## Domains that generate good problems

A good domain has a clear primary entity, a small number of natural operations, and natural extensions at each level. The following domains consistently produce well-structured four-level problems:

**Storage systems** — key-value stores, caches, file systems, databases, object stores. The primary entity is a record or file. Natural extensions: TTL expiry, eviction policies, persistence, compression, access control.

**Financial systems** — accounts, wallets, payment processors, ledgers, billing engines. The primary entity is an account or transaction. Natural extensions: transfers, transaction history, rollback, scheduled payments, fraud detection rules.

**Task and scheduling systems** — job queues, schedulers, workflow engines, rate limiters, cron systems. The primary entity is a job or task. Natural extensions: priority queues, dependency ordering, retries, rate limiting, distributed coordination.

**Network and crawling systems** — web crawlers, URL processors, link graphs, DNS resolvers. The primary entity is a URL or resource. Natural extensions: domain scoping, deduplication, async/concurrent fetching, politeness delays.

**Access control systems** — permission managers, role systems, API key managers, audit logs. The primary entity is a user or resource. Natural extensions: role hierarchies, token expiry, delegation, audit trails.

**Event and messaging systems** — event buses, pub/sub brokers, message queues, notification systems. The primary entity is a message or event. Natural extensions: subscriptions, delivery guarantees, dead letter queues, replay.

**Inventory and catalog systems** — product catalogs, reservation systems, inventory managers, booking engines. The primary entity is an item or reservation. Natural extensions: stock limits, conflict detection, holds, expiry, waitlists.

---

## Properties of a good level transition

Each level transition should have the following properties:

**Additive, not destructive.** The new requirement adds to what exists, it does not invalidate it. A candidate's Level 1 code should still run correctly under Level 2's rules.

**Tests a different dimension.** Level 1 tests correctness. Level 2 tests extensibility. Level 3 tests system thinking. Level 4 tests judgment under constraints. Each level should feel like it is probing something new.

**Solvable in twenty to twenty-five minutes.** If a single level requires a complete architectural rethink to implement, the problem is poorly calibrated.

**Has clear acceptance criteria.** The spec should state exactly what the new behavior is, including what happens on error or edge cases. Ambiguity is acceptable only if surfacing it is part of what you are testing.

---

## What to evaluate at each level

| Level | Primary signal                       | Secondary signal               |
| ----- | ------------------------------------ | ------------------------------ |
| 1     | Correctness, clean interface         | Error handling, naming         |
| 2     | Extensibility of Level 1 design      | Test coverage of new paths     |
| 3     | Ability to layer orthogonal concerns | Not breaking existing behavior |
| 4     | Judgment under hard constraints      | Knowing what to sacrifice      |

---

## Notes for writing the spec

Write the spec as a product requirement, not a technical instruction. Tell the implementer what the system must do, not how to build it. Include:

- The name and purpose of the system in one sentence
- The operations that must be supported, with input/output types
- What should happen on invalid input or missing data
- Any performance or behavioral constraints that apply at that level

Do not include hints about data structures, class hierarchies, or implementation approach. The candidate should make those decisions.

Each level spec should be readable in under two minutes. If it takes longer to read, it is too complex.

---

## Generating a new problem

When asked to generate a new problem, create a folder called `problem_x` where `x` is the next available integer in the repo (i.e. if `problem_3` already exists, create `problem_4`). Inside that folder, create exactly eight files: four spec files and four test files, one pair per level.

```
problem_x/
    level_1.md
    level_2.md
    level_3.md
    level_4.md
    test_level_1.py
    test_level_2.py
    test_level_3.py
    test_level_4.py
```

---

## Spec file format (level_N.md)

Each spec file is self-contained. A candidate should be able to read only `level_1.md` to complete Level 1, then read only `level_2.md` to understand what changes for Level 2, and so on. Do not repeat previous level specs in full — summarise what carries over in one sentence, then describe only the new requirements.

Each spec file must contain exactly these sections in order:

**Overview** — one or two sentences describing what the system does at this level. For Level 2 and above, mention what is being added to the previous level.

**Class and method signatures** — the exact Python class name(s) and method signatures the tests will call. Use type hints. Include the constructor signature. This section is the contract: the tests import and call exactly what is listed here, nothing else. Do not describe implementation; only describe the interface.

Example format:

```
class RateLimiter:
    def __init__(self, capacity: int, refill_rate: float) -> None
    def allow(self, client_id: str, timestamp: float) -> bool
    def get_usage(self, client_id: str) -> int
```

**Behaviour specification** — a numbered list of exact behaviours. Each item covers one case: the normal path, an error condition, or an edge case. Be unambiguous. If a method should raise an exception, name the exception type. If it should return `None`, say so explicitly. If order matters in a return value, say so.

**Error handling** — a dedicated subsection listing every invalid input case and the exact exception or return value expected. This section exists so the tests can assert on error paths without the candidate having to guess.

**Notes** — optional. Two to four sentences of context that help the candidate understand the intent without revealing the implementation. For example: "TTL is checked at read time, not write time" or "Concurrent writes to the same key are serialised by the caller; you do not need to handle locking at this level."

---

## Test file format (test_level_N.py)

Each test file is a standalone pytest file. It imports only from a file called `solution.py` in the same `problem_x` directory. The candidate writes their implementation in `solution.py` and runs `pytest test_level_1.py` to check Level 1, then `pytest test_level_2.py` for Level 2, and so on.

**Import convention** — always import from `solution` using the exact class names listed in the spec:

```python
from solution import RateLimiter
```

**Structure** — organise tests into classes named `TestLevelN` (e.g. `TestLevel1`). Each class contains methods named `test_<what_is_being_tested>`. Use plain `assert` statements, not unittest-style assertions.

**Coverage requirements per level:**

- Level 1: happy path for every method, plus at least one error/edge case per method.
- Level 2: all Level 1 coverage still passes (do not remove Level 1 tests from Level 2's file — copy them forward), plus happy path and error cases for every new method or behaviour.
- Level 3: same carry-forward rule, plus tests that specifically verify the new orthogonal concern (e.g. TTL expiry actually causes a miss, eviction actually removes the correct entry).
- Level 4: carry forward all previous tests, plus tests that verify correctness under the new constraint (e.g. concurrent writes produce a consistent result, a crashed-and-restarted instance recovers state correctly).

**Time injection** — if the problem involves time (TTL, expiry, scheduling), do not use `time.sleep` in tests. Instead, design the class interface so that the current time can be injected as a parameter to the relevant methods (e.g. `get(key, now=0.0)`). The spec should reflect this in its method signatures. Tests then control time by passing explicit values.

**No mocking of internal state** — tests interact only through the public interface defined in the spec. Do not patch internals or access private attributes.

**Test file header** — begin every test file with a comment block:

```python
# Level N tests for problem_x
# Run with: pytest test_level_N.py -v
# Depends on: solution.py in the same directory
```

**Example test structure:**

```python
# Level 1 tests for problem_3
# Run with: pytest test_level_1.py -v
# Depends on: solution.py in the same directory

import pytest
from solution import RateLimiter


class TestLevel1:
    def test_allow_within_capacity(self):
        limiter = RateLimiter(capacity=3, refill_rate=1.0)
        assert limiter.allow("client_a", timestamp=0.0) is True
        assert limiter.allow("client_a", timestamp=0.0) is True
        assert limiter.allow("client_a", timestamp=0.0) is True

    def test_deny_when_capacity_exceeded(self):
        limiter = RateLimiter(capacity=2, refill_rate=1.0)
        limiter.allow("client_a", timestamp=0.0)
        limiter.allow("client_a", timestamp=0.0)
        assert limiter.allow("client_a", timestamp=0.0) is False

    def test_different_clients_are_independent(self):
        limiter = RateLimiter(capacity=1, refill_rate=1.0)
        assert limiter.allow("client_a", timestamp=0.0) is True
        assert limiter.allow("client_b", timestamp=0.0) is True

    def test_get_usage_reflects_allowed_requests(self):
        limiter = RateLimiter(capacity=5, refill_rate=1.0)
        limiter.allow("client_a", timestamp=0.0)
        limiter.allow("client_a", timestamp=0.0)
        assert limiter.get_usage("client_a") == 2

    def test_get_usage_unknown_client_returns_zero(self):
        limiter = RateLimiter(capacity=5, refill_rate=1.0)
        assert limiter.get_usage("unknown") == 0

    def test_invalid_capacity_raises(self):
        with pytest.raises(ValueError):
            RateLimiter(capacity=0, refill_rate=1.0)
```

## Other notes

Err on the side of too many rather than too few tests and ensure testing of things like boundary cases and tiebreaking.
