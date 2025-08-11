#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pong (turtle) — an Object-Oriented demo.

This module implements a basic two-player Pong game using Python's `turtle`
graphics library. It aims to demonstrate core OOP concepts in a clean,
Google-style codebase:

- Encapsulation: `Paddle`, `Ball`, and `Scoreboard` manage their own data/logic.
- Abstraction: `Game` composes entities and orchestrates interactions.
- Inheritance: Game entities subclass `turtle.Turtle` for drawing/movement.

Run:
  $ python pong_oop_turtle_google.py
"""

from __future__ import annotations

import time
from typing import Final

import turtle as turtle_mod


# =========================
# Constants / Configuration
# =========================

SCREEN_WIDTH: Final[int] = 800
SCREEN_HEIGHT: Final[int] = 600
MARGIN: Final[int] = 20

PADDLE_STEP_PX: Final[int] = 30
PADDLE_HEIGHT_PX: Final[int] = 100
PADDLE_WIDTH_PX: Final[int] = 20  # visual thickness (x dimension)

BALL_BASE_SPEED: Final[float] = 0.35
BALL_SPEEDUP_ON_HIT: Final[float] = 1.05

# Derived bounds for convenience.
MAX_Y: Final[int] = (SCREEN_HEIGHT // 2) - MARGIN
MAX_X: Final[int] = (SCREEN_WIDTH // 2) - MARGIN

# Collision tolerances.
PADDLE_HALF_HEIGHT: Final[float] = PADDLE_HEIGHT_PX / 2.0
PADDLE_TOUCH_X_OFFSET: Final[int] = 20  # approx. paddle half-width + ball radius


# =========
# Utilities
# =========

def clamp(value: float, lo: float, hi: float) -> float:
    """Clamps a numeric value to [lo, hi].

    Args:
      value: The value to clamp.
      lo: Lower bound.
      hi: Upper bound.

    Returns:
      The clamped value within [lo, hi].
    """
    return max(lo, min(hi, value))


# ========
# Entities
# ========

class Paddle(turtle_mod.Turtle):
    """A vertical paddle controlled by the player.

    Inherits from `turtle.Turtle` for drawing and movement.

    Attributes:
      (Inherited): All turtle drawing/movement attributes.
    """

    def __init__(self, x_pos: int) -> None:
        """Initializes a paddle at a fixed x-position.

        Args:
          x_pos: The x-coordinate for the paddle's center position.
        """
        super().__init__(visible=False)
        self.speed(0)
        self.shape("square")
        self.color("white")
        self.penup()
        # Default turtle square is 20x20 px. Shapesize scales in 20px units.
        self.shapesize(
            stretch_wid=PADDLE_HEIGHT_PX / 20.0,
            stretch_len=PADDLE_WIDTH_PX / 20.0,
        )
        self.goto(x_pos, 0)
        self.showturtle()

    def move_up(self) -> None:
        """Moves the paddle up by a fixed step within vertical bounds."""
        new_y = clamp(
            self.ycor() + PADDLE_STEP_PX,
            -MAX_Y + PADDLE_HALF_HEIGHT,
            MAX_Y - PADDLE_HALF_HEIGHT,
        )
        self.sety(new_y)

    def move_down(self) -> None:
        """Moves the paddle down by a fixed step within vertical bounds."""
        new_y = clamp(
            self.ycor() - PADDLE_STEP_PX,
            -MAX_Y + PADDLE_HALF_HEIGHT,
            MAX_Y - PADDLE_HALF_HEIGHT,
        )
        self.sety(new_y)


class Ball(turtle_mod.Turtle):
    """A ball that bounces off walls and paddles."""

    def __init__(self) -> None:
        """Initializes the ball at the center with base velocity."""
        super().__init__(visible=False)
        self.speed(0)
        self.shape("circle")
        self.color("white")
        self.penup()
        self.dx = BALL_BASE_SPEED
        self.dy = BALL_BASE_SPEED
        self.reset_ball(direction=1)
        self.showturtle()

    def move(self) -> None:
        """Advances the ball by its current velocity."""
        self.goto(self.xcor() + self.dx, self.ycor() + self.dy)

    def bounce_y(self) -> None:
        """Inverts vertical direction."""
        self.dy *= -1

    def bounce_x(self) -> None:
        """Inverts horizontal direction and slightly increases speed."""
        self.dx *= -1
        self.dx *= BALL_SPEEDUP_ON_HIT
        self.dy *= BALL_SPEEDUP_ON_HIT

    def reset_ball(self, direction: int = 1) -> None:
        """Centers the ball and launches it horizontally.

        Args:
          direction: +1 to launch toward the right, -1 toward the left.
        """
        self.goto(0, 0)
        # Preserve speed magnitude but set direction along x.
        speed = (abs(self.dx) + abs(self.dy)) / 2.0 or BALL_BASE_SPEED
        self.dx = speed * direction
        self.dy = speed
        # Keep vertical offset simple/deterministic for classroom demos.
        self.sety(0.0)


class Scoreboard(turtle_mod.Turtle):
    """Displays and updates the score."""

    def __init__(self) -> None:
        """Initializes the scoreboard at the top center."""
        super().__init__(visible=False)
        self.speed(0)
        self.color("white")
        self.penup()
        self.goto(0, (SCREEN_HEIGHT // 2) - 60)
        self.left_score = 0
        self.right_score = 0
        self._draw()

    def add_point_left(self) -> None:
        """Increments the left player's score and redraws."""
        self.left_score += 1
        self._draw()

    def add_point_right(self) -> None:
        """Increments the right player's score and redraws."""
        self.right_score += 1
        self._draw()

    def _draw(self) -> None:
        """Renders the current score."""
        self.clear()
        self.write(
            f"{self.left_score}    |    {self.right_score}",
            align="center",
            font=("Courier", 28, "bold"),
        )


# ===================
# Game Orchestration
# ===================

class Game:
    """Top-level game controller.

    Manages the screen, entities, input, collisions, and scoring.
    """

    def __init__(self) -> None:
        """Constructs the game screen and entities, and binds controls."""
        self.screen = turtle_mod.Screen()
        self.screen.title("Pong (OOP + turtle) — Google Style")
        self.screen.bgcolor("black")
        self.screen.setup(width=SCREEN_WIDTH, height=SCREEN_HEIGHT)
        self.screen.tracer(0)  # manual drawing control for smooth updates

        self._draw_center_line()

        self.left_paddle = Paddle(x_pos=-(SCREEN_WIDTH // 2) + 40)
        self.right_paddle = Paddle(x_pos=(SCREEN_WIDTH // 2) - 40)
        self.ball = Ball()
        self.score = Scoreboard()

        # Input bindings.
        self.screen.listen()
        self.screen.onkeypress(self.left_paddle.move_up, "w")
        self.screen.onkeypress(self.left_paddle.move_down, "s")
        self.screen.onkeypress(self.right_paddle.move_up, "Up")
        self.screen.onkeypress(self.right_paddle.move_down, "Down")

    def run(self) -> None:
        """Runs the main loop until the window closes."""
        try:
            while True:
                self.screen.update()
                self.ball.move()
                self._handle_wall_collisions()
                self._handle_paddle_collisions()
                self._handle_scoring()
                time.sleep(0.001)  # smooth CPU usage
        except turtle_mod.Terminator:
            # Window closed by user; exit gracefully.
            pass

    def _draw_center_line(self) -> None:
        """Draws a dashed center divider line."""
        pen = turtle_mod.Turtle(visible=False)
        pen.speed(0)
        pen.color("white")
        pen.penup()
        pen.goto(0, -MAX_Y)
        pen.setheading(90)
        pen.pensize(3)

        while pen.ycor() < MAX_Y:
            pen.pendown()
            pen.forward(20)
            pen.penup()
            pen.forward(20)

    def _handle_wall_collisions(self) -> None:
        """Bounces the ball off the top and bottom walls."""
        if self.ball.ycor() > MAX_Y:
            self.ball.sety(MAX_Y)
            self.ball.bounce_y()
        if self.ball.ycor() < -MAX_Y:
            self.ball.sety(-MAX_Y)
            self.ball.bounce_y()

    def _handle_paddle_collisions(self) -> None:
        """Checks and resolves collisions between the ball and paddles."""
        # Right paddle collision (ball moving to the right).
        if self.ball.dx > 0 and self.ball.xcor() > self.right_paddle.xcor() - PADDLE_TOUCH_X_OFFSET:
            if abs(self.ball.ycor() - self.right_paddle.ycor()) <= PADDLE_HALF_HEIGHT:
                self.ball.setx(self.right_paddle.xcor() - PADDLE_TOUCH_X_OFFSET)
                self.ball.bounce_x()

        # Left paddle collision (ball moving to the left).
        if self.ball.dx < 0 and self.ball.xcor() < self.left_paddle.xcor() + PADDLE_TOUCH_X_OFFSET:
            if abs(self.ball.ycor() - self.left_paddle.ycor()) <= PADDLE_HALF_HEIGHT:
                self.ball.setx(self.left_paddle.xcor() + PADDLE_TOUCH_X_OFFSET)
                self.ball.bounce_x()

    def _handle_scoring(self) -> None:
        """Awards points if the ball passes a paddle and resets the rally."""
        # Right wall crossed: point to left player.
        if self.ball.xcor() > MAX_X:
            self.score.add_point_left()
            self.ball.reset_ball(direction=-1)
            time.sleep(0.6)

        # Left wall crossed: point to right player.
        if self.ball.xcor() < -MAX_X:
            self.score.add_point_right()
            self.ball.reset_ball(direction=1)
            time.sleep(0.6)


def main() -> None:
    """Program entry point."""
    Game().run()


if __name__ == "__main__":
    main()
