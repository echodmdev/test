"""Unit tests for the snake game core logic."""

from snake import Direction, Point, Snake, Food


def test_point_addition():
    a = Point(1, 2)
    b = Point(3, 4)
    assert a + b == Point(4, 6)


def test_direction_opposite():
    assert Direction.UP.is_opposite(Direction.DOWN)
    assert Direction.LEFT.is_opposite(Direction.RIGHT)
    assert not Direction.UP.is_opposite(Direction.LEFT)


def test_snake_initial_body_length():
    snake = Snake(Point(10, 10), length=3)
    assert len(snake.body) == 3
    assert snake.head() == Point(10, 10)


def test_snake_moves_forward():
    snake = Snake(Point(5, 5), length=3)
    assert snake.direction == Direction.RIGHT
    snake.move()
    assert snake.head() == Point(6, 5)


def test_snake_grows():
    snake = Snake(Point(5, 5), length=3)
    snake.grow()
    snake.move()
    assert len(snake.body) == 4  # was 3, moved + grew


def test_snake_moves_normally_after_grow():
    snake = Snake(Point(5, 5), length=3)
    snake.grow()
    snake.move()
    prev_len = len(snake.body)
    snake.move()
    assert len(snake.body) == prev_len  # back to normal


def test_no_instant_reversal():
    snake = Snake(Point(10, 10), length=3)
    snake.set_direction(Direction.LEFT)
    snake.move()
    # Still moving right because left is opposite of current direction
    assert snake.direction == Direction.RIGHT


def test_no_instant_reversal_up_down():
    snake = Snake(Point(10, 10), length=3)
    snake.direction = Direction.UP
    snake.pending_direction = Direction.UP
    snake.set_direction(Direction.DOWN)
    snake.move()
    assert snake.direction == Direction.UP


def test_direction_change_allowed():
    snake = Snake(Point(10, 10), length=3)
    snake.set_direction(Direction.UP)
    snake.move()
    assert snake.direction == Direction.UP


def test_pending_direction_buffered():
    """Multiple direction changes between ticks: only last valid one applies."""
    snake = Snake(Point(10, 10), length=3)
    snake.set_direction(Direction.UP)
    snake.set_direction(Direction.RIGHT)
    snake.move()
    assert snake.direction == Direction.RIGHT


def test_self_collision():
    """Snake runs into its own body after a U-turn."""
    snake = Snake(Point(5, 5), length=3)
    # Manually create a U-shaped body so the head hits a middle segment.
    # Snake runs: (5,5) up → (5,4) → (5,3) → right → (6,3) → down → (6,4) → (6,5)
    # When head at (5,5) moves UP to (5,4), (5,4) is in the body — collision.
    snake.body = [
        Point(5, 5), Point(5, 4), Point(5, 3),
        Point(6, 3), Point(6, 4), Point(6, 5),
    ]
    snake.direction = Direction.UP
    snake.pending_direction = Direction.UP
    snake.move()  # head (5,5) → (5,4), which is body[1]
    assert snake.check_self_collision()


def test_food_not_on_snake():
    snake = Snake(Point(5, 5), length=3)
    food = Food(20, 20, snake)
    assert food.position not in snake.occupied_set()


def test_food_eaten():
    snake = Snake(Point(5, 5), length=3)
    food = Food(20, 20, snake)
    assert not food.eaten_by(Point(0, 0))
    assert food.eaten_by(food.position)
