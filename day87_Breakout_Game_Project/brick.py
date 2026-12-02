from turtle import Turtle

class Brick(Turtle):
    def __init__(self, x_pos, y_pos, width, height, color):
        super().__init__()
        self.shape("square")
        self.penup()
        self.color(color)

        # Store dimensions for collision detection later
        self.width = width
        self.height = height

        # Turtle's default square is 20x20px; stretch it to match exact pixel sizes
        self.shapesize(stretch_wid=height / 20, stretch_len=width / 20)
        self.goto(x_pos, y_pos)

    def destroy(self):
        self.hideturtle()