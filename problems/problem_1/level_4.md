# Problem 1, Level 4: Concurrent Safety

The wallet ledger will now be accessed by multiple threads at the same time.

New requirement:

- All operations from Levels 1 through 3 must be safe under concurrent access.

Behavioral constraints:

- The system must prevent lost updates and inconsistent balances.
- A transfer must remain atomic even when other threads are depositing, withdrawing, or transferring at the same time.
- Transaction history must not contain duplicate or partially written records.
- Running scheduled payments concurrently with other operations must not corrupt balances or execute the same scheduled payment more than once.

You may assume the program runs in a single process, but multiple Python threads can call the public interface simultaneously.

All Level 1 through Level 3 behavior must continue to work.
