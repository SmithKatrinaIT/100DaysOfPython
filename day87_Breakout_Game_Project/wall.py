from turtle import Turtle, Screen
from brick import Brick
import random

COLORS = ["red", "deep pink", "orange", "green", "blue", "teal", "purple"]

class Wall:
    def __init__(self, y_pos, color=None, brick_height=25, gap=5):
        self.y_pos = y_pos
        self.color = color if color else random.choice(COLORS)
        self.brick_height = brick_height
        self.gap = gap
        self.bricks = []  # Holds all active Brick objects in this row

        self.build_row()

    def build_row(self):
        screen_width = Screen().window_width()
        half_width = screen_width / 2
        current_x = -half_width
        end_x = half_width

        while current_x < end_x:
            remaining_space = end_x - current_x
            brick_width = random.randint(40, 120)

            # Trim final brick to stay flush with the right edge
            if brick_width > remaining_space:
                brick_width = remaining_space

            # Stop if remaining sliver is too tiny to be a real brick
            if brick_width < 15:
                break

            # shapesize centers the brick at its coordinates, so shift by half the width
            center_x = current_x + (brick_width / 2)
            brick = Brick(
                x_pos=center_x,
                y_pos=self.y_pos,
                width=brick_width,
                height=self.brick_height,
                color=self.color
            )
            self.bricks.append(brick)

            current_x += brick_width + self.gap
        