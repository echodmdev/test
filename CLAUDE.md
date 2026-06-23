# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

| Action | Command |
|--------|---------|
| Run game | `python3 snake.py` |
| Run all tests | `.venv/bin/python3 -m pytest test_snake.py` |
| Run single test | `.venv/bin/python3 -m pytest test_snake.py::test_name -v` |

No build step, no lint/typecheck configuration, no `pyproject.toml`. The venv at `.venv/` provides pytest; no global install is assumed.

## Architecture

`snake.py` is a single-file terminal Snake game using `curses`. The class hierarchy:

- **`Direction`** (enum) — UP/DOWN/LEFT/RIGHT with `(dx, dy)` values. `is_opposite()` prevents instant 180° reversals.
- **`Point`** (frozen dataclass) — `(x, y)` coordinate with `__add__` for vector math.
- **`Snake`** — body as `list[Point]` (head at index 0). Direction input is buffered: `set_direction()` writes to `pending_direction`, and `move()` commits it. This allows multiple keypresses between ticks without losing the last valid one. Growth is handled by a `grow_flag` that suppresses `body.pop()` for one tick.
- **`Food`** — spawns at a random unoccupied cell via rejection sampling (`random.choice` over free cells). Respawns each time eaten.
- **`Game`** — owns the game loop, input handling, tick logic, and curses rendering. `run(stdscr)` is the entry point, wrapped by `curses.wrapper(main)`.
  - `process_input()` handles arrow keys, WASD, Q (quit), P/Esc (pause).
  - `tick()` moves the snake, checks wall/self collision, handles food consumption and score-based speedup.
  - `render()` clears and redraws the full screen each frame: border, snake, food, score line, and overlays (pause/game over).
  - Speedup: every 5 food eaten, `tick_interval` decreases by 0.01s (floor 0.05s).

Rendering uses Unicode box-drawing characters (`│─┌┐└┘`) for the border. The play area is 40×20 cells by default.

## Quirks

- **`grow_flag` not initialized in `__init__`** — `Snake.move()` uses `getattr(self, "grow_flag", False)` as a fallback. This is intentional but fragile; if you add logic that reads `grow_flag` before the first `move()`, it will fail.
- **`Food.spawn` crashes on a full board** — `random.choice([])` raises `IndexError`. In normal play the snake can't fill the entire 40×20 board, but this is an unhandled edge case.
- **Tests use `.venv/bin/python3`** — there is no global pytest, no `pyproject.toml`, no `setup.cfg`.
- **Tests cover only the model layer** — `Point`, `Direction`, `Snake`, `Food`. The `Game` class and curses rendering are not tested.
- **`time.time()` is used for the game clock** — not `time.monotonic()`, so system clock adjustments could affect gameplay.
