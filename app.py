import random
import tkinter as tk

# Game constants
GRID_SIZE = 20
CELL_SIZE = 25
GAME_SPEED = 110  # Milliseconds between frames (lower = faster)
WIDTH = GRID_SIZE * CELL_SIZE
HEIGHT = GRID_SIZE * CELL_SIZE

BG_COLOR = "#121619"
GRID_COLOR = "#1c2227"
SNAKE_HEAD_COLOR = "#2ecc71"
SNAKE_BODY_COLOR = "#27ae60"
FOOD_COLOR = "#e74c3c"
TEXT_COLOR = "#ecf0f1"


class SnakeGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Snake Game")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(
            root,
            width=WIDTH,
            height=HEIGHT,
            bg=BG_COLOR,
            highlightthickness=0,
        )
        self.canvas.pack()

        self.root.bind("<Up>", lambda _: self.change_direction("Up"))
        self.root.bind("<Down>", lambda _: self.change_direction("Down"))
        self.root.bind("<Left>", lambda _: self.change_direction("Left"))
        self.root.bind("<Right>", lambda _: self.change_direction("Right"))
        self.root.bind("w", lambda _: self.change_direction("Up"))
        self.root.bind("s", lambda _: self.change_direction("Down"))
        self.root.bind("a", lambda _: self.change_direction("Left"))
        self.root.bind("d", lambda _: self.change_direction("Right"))
        self.root.bind("<space>", lambda _: self.restart_if_over())
        self.root.bind("r", lambda _: self.restart_if_over())

        self.reset_game()
        self.loop()

    def reset_game(self) -> None:
        start_x = GRID_SIZE // 2
        start_y = GRID_SIZE // 2
        self.snake = [
            (start_x, start_y),
            (start_x - 1, start_y),
            (start_x - 2, start_y),
        ]
        self.direction = "Right"
        self.pending_direction = "Right"
        self.score = 0
        self.game_over = False
        self.food = self.spawn_food()

    def spawn_food(self) -> tuple[int, int]:
        occupied = set(self.snake)
        available = [
            (x, y)
            for x in range(GRID_SIZE)
            for y in range(GRID_SIZE)
            if (x, y) not in occupied
        ]
        return random.choice(available) if available else self.snake[0]

    def change_direction(self, new_dir: str) -> None:
        opposites = {
            "Up": "Down",
            "Down": "Up",
            "Left": "Right",
            "Right": "Left",
        }
        # Prevent 180-degree reversals into the neck
        if opposites.get(new_dir) != self.direction:
            self.pending_direction = new_dir

    def restart_if_over(self) -> None:
        if self.game_over:
            self.reset_game()

    def step(self) -> None:
        if self.game_over:
            return

        self.direction = self.pending_direction
        head_x, head_y = self.snake[0]

        delta = {
            "Up": (0, -1),
            "Down": (0, 1),
            "Left": (-1, 0),
            "Right": (1, 0),
        }[self.direction]

        new_head = (head_x + delta[0], head_y + delta[1])
        out_of_bounds = not (0 <= new_head[0] < GRID_SIZE and 0 <= new_head[1] < GRID_SIZE)
        ate_food = new_head == self.food

        # Allow moving into the current tail cell unless eating food
        body_to_check = self.snake if ate_food else self.snake[:-1]
        hit_self = new_head in body_to_check

        if out_of_bounds or hit_self:
            self.game_over = True
            return

        self.snake.insert(0, new_head)
        if ate_food:
            self.score += 1
            self.food = self.spawn_food()
        else:
            self.snake.pop()

    def draw(self) -> None:
        self.canvas.delete("all")

        # Subtle background grid
        for x in range(0, WIDTH, CELL_SIZE):
            self.canvas.create_line(x, 0, x, HEIGHT, fill=GRID_COLOR)
        for y in range(0, HEIGHT, CELL_SIZE):
            self.canvas.create_line(0, y, WIDTH, y, fill=GRID_COLOR)

        # Draw food
        fx, fy = self.food
        self.canvas.create_oval(
            fx * CELL_SIZE + 3,
            fy * CELL_SIZE + 3,
            (fx + 1) * CELL_SIZE - 3,
            (fy + 1) * CELL_SIZE - 3,
            fill=FOOD_COLOR,
            outline="",
        )

        # Draw snake
        for index, (x, y) in enumerate(self.snake):
            color = SNAKE_HEAD_COLOR if index == 0 else SNAKE_BODY_COLOR
            self.canvas.create_rectangle(
                x * CELL_SIZE + 1,
                y * CELL_SIZE + 1,
                (x + 1) * CELL_SIZE - 1,
                (y + 1) * CELL_SIZE - 1,
                fill=color,
                outline="",
            )

        # Score display
        self.canvas.create_text(
            12,
            12,
            anchor="nw",
            text=f"Score: {self.score}",
            fill=TEXT_COLOR,
            font=("Consolas", 13, "bold"),
        )

        # Game over overlay
        if self.game_over:
            self.canvas.create_rectangle(
                0, 0, WIDTH, HEIGHT, fill="#000000", stipple="gray50"
            )
            self.canvas.create_text(
                WIDTH // 2,
                HEIGHT // 2 - 16,
                text="GAME OVER",
                fill="#ff5252",
                font=("Consolas", 24, "bold"),
            )
            self.canvas.create_text(
                WIDTH // 2,
                HEIGHT // 2 + 18,
                text=f"Final Score: {self.score}  |  Press Space or R to restart",
                fill=TEXT_COLOR,
                font=("Consolas", 11),
            )

    def loop(self) -> None:
        self.step()
        self.draw()
        self.root.after(GAME_SPEED, self.loop)


if __name__ == "__main__":
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()