# AGENTS.md — test

Minimal terminal ASCII snake game (Python + curses).

## Commands

| Action | Command |
|--------|---------|
| Run game | `python3 snake.py` |
| Run tests | `.venv/bin/python3 -m pytest test_snake.py` |
| Run single test | `.venv/bin/python3 -m pytest test_snake.py::test_name -v` |

## Structure

- `snake.py` — game core + curses UI (single file)
- `test_snake.py` — pytest unit tests for Snake, Direction, Food classes (no Game class tests, no curses mocking)

## Quirks

- Tests live in `.venv/bin/python3` — no global pytest, no pyproject.toml or setup.cfg
- No lint/typecheck config — run tests as the sole verification
- `grow_flag` is not initialized in `Snake.__init__` (uses `getattr` fallback) — intentional but fragile
- `Food.spawn` crashes on full board (`random.choice([])`) — edge case, not handled
