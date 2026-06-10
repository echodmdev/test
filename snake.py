#!/usr/bin/env python3
"""Terminal-based ASCII Snake game using curses."""

import curses
import random
import time
from dataclasses import dataclass
from enum import Enum

# ── Constants ────────────────────────────────────────────

PLAY_WIDTH = 40
PLAY_HEIGHT = 20
TICK_INTERVAL = 0.15          # seconds between moves
MIN_TERMINAL_LINES = PLAY_HEIGHT + 4
MIN_TERMINAL_COLS = PLAY_WIDTH + 4

# ── Display characters ──────────────────────────────────

SNAKE_HEAD = "@"
SNAKE_BODY = "o"
FOOD_CHAR = "*"
EMPTY = " "
BORDER_V = "│"
BORDER_H = "─"
BORDER_TL = "┌"
BORDER_TR = "┐"
BORDER_BL = "└"
BORDER_BR = "┘"


# ── Direction ────────────────────────────────────────────

class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    def is_opposite(self, other: "Direction") -> bool:
        return (
            self.value[0] + other.value[0] == 0
            and self.value[1] + other.value[1] == 0
        )


# ── Point ────────────────────────────────────────────────

@dataclass(frozen=True)
class Point:
    x: int
    y: int

    def __add__(self, other: "Point") -> "Point":
        return Point(self.x + other.x, self.y + other.y)


# ── Snake ────────────────────────────────────────────────

class Snake:
    """Manages the snake's body, movement, and growth."""

    def __init__(self, start: Point, length: int = 3):
        self.body = [Point(start.x - i, start.y) for i in range(length)]
        self.direction = Direction.RIGHT
        self.pending_direction = Direction.RIGHT

    def head(self) -> Point:
        return self.body[0]

    def set_direction(self, new_dir: Direction) -> None:
        if not new_dir.is_opposite(self.direction):
            self.pending_direction = new_dir

    def move(self) -> None:
        self.direction = self.pending_direction
        dx, dy = self.direction.value
        new_head = Point(self.head().x + dx, self.head().y + dy)
        self.body.insert(0, new_head)
        if not getattr(self, "grow_flag", False):
            self.body.pop()
        else:
            self.grow_flag = False

    def grow(self) -> None:
        self.grow_flag = True

    def check_self_collision(self) -> bool:
        return self.head() in self.body[1:]

    def occupied_set(self) -> set[Point]:
        return set(self.body)


# ── Food ─────────────────────────────────────────────────

class Food:
    """Food item that spawns at a random unoccupied position."""

    def __init__(self, width: int, height: int, snake: Snake):
        self.width = width
        self.height = height
        self.position = Point(0, 0)
        self.spawn(snake)

    def spawn(self, snake: Snake) -> None:
        occupied = snake.occupied_set()
        free_cells = [
            Point(x, y)
            for x in range(self.width)
            for y in range(self.height)
            if Point(x, y) not in occupied
        ]
        if free_cells:
            self.position = random.choice(free_cells)

    def eaten_by(self, head: Point) -> bool:
        return head == self.position


# ── Game ─────────────────────────────────────────────────

class Game:
    """Main game controller: loop, input, rendering."""

    def __init__(
        self,
        width: int = PLAY_WIDTH,
        height: int = PLAY_HEIGHT,
        tick_interval: float = TICK_INTERVAL,
    ):
        self.WIDTH = width
        self.HEIGHT = height
        self.tick_interval = tick_interval
        self.reset()

    def reset(self) -> None:
        center = Point(self.WIDTH // 2, self.HEIGHT // 2)
        self.snake = Snake(center, length=3)
        self.food = Food(self.WIDTH, self.HEIGHT, self.snake)
        self.score = 0
        self.paused = False
        self.game_over = False

    # ── Input ────────────────────────────────────────

    def process_input(self, stdscr) -> None:
        key = stdscr.getch()

        if key == ord("q") or key == ord("Q"):
            self.game_over = True
            return

        if key in (ord("p"), ord("P"), 27):  # 27 = Escape
            self.paused = not self.paused
            if self.paused:
                self.render(stdscr)
            return

        if self.paused:
            return

        # Arrow keys
        if key == curses.KEY_UP:
            self.snake.set_direction(Direction.UP)
        elif key == curses.KEY_DOWN:
            self.snake.set_direction(Direction.DOWN)
        elif key == curses.KEY_LEFT:
            self.snake.set_direction(Direction.LEFT)
        elif key == curses.KEY_RIGHT:
            self.snake.set_direction(Direction.RIGHT)
        # WASD
        elif key in (ord("w"), ord("W")):
            self.snake.set_direction(Direction.UP)
        elif key in (ord("s"), ord("S")):
            self.snake.set_direction(Direction.DOWN)
        elif key in (ord("a"), ord("A")):
            self.snake.set_direction(Direction.LEFT)
        elif key in (ord("d"), ord("D")):
            self.snake.set_direction(Direction.RIGHT)

    # ── Game logic ───────────────────────────────────

    def tick(self) -> None:
        self.snake.move()
        head = self.snake.head()

        # Wall collision
        if not (0 <= head.x < self.WIDTH and 0 <= head.y < self.HEIGHT):
            self.game_over = True
            return

        # Self collision
        if self.snake.check_self_collision():
            self.game_over = True
            return

        # Food
        if self.food.eaten_by(head):
            self.snake.grow()
            self.score += 1
            self.food.spawn(self.snake)

            # Speed up every 5 food eaten
            if self.score % 5 == 0:
                self.tick_interval = max(0.05, self.tick_interval - 0.01)

    # ── Rendering ────────────────────────────────────

    def render(self, stdscr) -> None:
        stdscr.clear()

        self._render_border(stdscr)
        self._render_snake(stdscr)
        self._render_food(stdscr)
        self._render_score(stdscr)

        if self.paused:
            self._render_paused(stdscr)
        if self.game_over:
            self._render_game_over(stdscr)

        stdscr.refresh()

    def _render_border(self, stdscr) -> None:
        w, h = self.WIDTH, self.HEIGHT
        # Top & bottom horizontal lines
        for x in range(w + 2):
            stdscr.addch(0, x, BORDER_H)
            stdscr.addch(h + 1, x, BORDER_H)
        # Left & right vertical lines
        for y in range(h + 2):
            stdscr.addch(y, 0, BORDER_V)
            stdscr.addch(y, w + 1, BORDER_V)
        # Corners
        stdscr.addch(0, 0, BORDER_TL)
        stdscr.addch(0, w + 1, BORDER_TR)
        stdscr.addch(h + 1, 0, BORDER_BL)
        stdscr.addch(h + 1, w + 1, BORDER_BR)

    def _render_snake(self, stdscr) -> None:
        for i, seg in enumerate(self.snake.body):
            char = SNAKE_HEAD if i == 0 else SNAKE_BODY
            stdscr.addch(seg.y + 1, seg.x + 1, char)

    def _render_food(self, stdscr) -> None:
        p = self.food.position
        stdscr.addch(p.y + 1, p.x + 1, FOOD_CHAR)

    def _render_score(self, stdscr) -> None:
        text = f" Score: {self.score} │ Speed: {self.tick_interval:.2f}s "
        stdscr.addstr(self.HEIGHT + 2, 0, BORDER_V + text)

    def _render_game_over(self, stdscr) -> None:
        msgs = [
            " GAME OVER ",
            f" Final Score: {self.score} ",
            " Press Q to exit ",
        ]
        center_y = self.HEIGHT // 2
        for i, msg in enumerate(msgs):
            y = center_y + i
            x = (self.WIDTH + 2 - len(msg)) // 2
            attr = curses.A_BOLD | curses.A_REVERSE if i == 0 else 0
            stdscr.addstr(y, x, msg, attr)

    def _render_paused(self, stdscr) -> None:
        msg = " PAUSED - Press P to resume "
        y = self.HEIGHT // 2 + 3
        x = (self.WIDTH + 2 - len(msg)) // 2
        stdscr.addstr(y, x, msg, curses.A_REVERSE)

    # ── Main loop ────────────────────────────────────

    def run(self, stdscr) -> None:
        # Terminal setup
        if curses.LINES < MIN_TERMINAL_LINES or curses.COLS < MIN_TERMINAL_COLS:
            stdscr.addstr(
                0,
                0,
                f"Terminal too small. Need {MIN_TERMINAL_COLS}x{MIN_TERMINAL_LINES}"
                f", have {curses.COLS}x{curses.LINES}.",
            )
            stdscr.addstr(1, 0, "Enlarge your terminal and restart.")
            stdscr.refresh()
            stdscr.getch()
            return

        curses.curs_set(0)
        stdscr.nodelay(True)
        stdscr.keypad(True)

        last_tick = time.time()

        while not self.game_over:
            now = time.time()
            self.process_input(stdscr)

            if now - last_tick >= self.tick_interval:
                self.tick()
                last_tick = now

            self.render(stdscr)
            time.sleep(0.01)


def main() -> None:
    curses.wrapper(Game().run)


if __name__ == "__main__":
    main()
