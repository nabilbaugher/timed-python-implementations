# Timed Python Implementations

This repo is for practicing progressive implementation problems under time pressure.

Each problem lives in `problems/problem_x/` and includes:

- `spec.md` for the problem overview
- `level_1.md` through `level_4.md` for the staged requirements
- `test_level_1.py` through `test_level_4.py` for verification

## Workflow

For each problem:

1. Open `spec.md`.
2. Read only `level_1.md`.
3. Create a local `solution.py` in that problem directory.
4. Run the matching test file until Level 1 passes.
5. Record the completion time in a local `log.md`.
6. Copy your current solution into a level snapshot such as `solution_1.py`.
7. Move to the next level and repeat.

Recommended per-level loop:

1. Implement the current level in `solution.py`.
2. Run `uv run pytest test_level_N.py -v`.
3. When it passes, update `log.md` with the time completed.
4. Save a copy of that version of the code as `solution_N.py`.

Also keep `timing.csv` updated using `timing.example.csv` as the reference format, and open `timing.html` to review overall progress.

Example `log.md`:

```md
completed 1: 18 min
completed 2: 42 min
completed 3: 1h07
completed 4: 1h26
```

## Important Rules

- Do not read the next level until the current level is complete.
- Treat `solution.py`, `solution_N.py`, and `log.md` as local working files.
- Keep the public interface stable as levels build on each other.
- Prefer passing the current level cleanly over rushing ahead.

## Review Step

After you finish a problem:

1. Collect the problem files, your final `solution.py`, your `solution_N.py` snapshots, and `log.md`.
2. Paste them into Claude.
3. Ask for a review focused on design quality, correctness, extensibility, and likely interview feedback.

## Notes

- Local implementation files and logs are ignored by git so the shared repo stays clean.
- Keep `timing.csv` current so `timing.html` stays useful as a progress dashboard.
- Run commands from inside the specific problem directory unless you prefer passing the full path.
- If you want to add a new problem, ask a coding agent to create one using [creating_problems.md](/Users/nabilbaugher/development/interview-prep/timed-python-implementations/creating_problems.md) as the reference.
