from turtle import Turtle


class Scoreboard(Turtle):
    def __init__(self, starting_lives=3):
        super().__init__()
        self.hideturtle()
        self.penup()
        self.color("white")
        self.score = 0
        self.lives = starting_lives
        self.update_display()

    def update_display(self):
        self.clear()
        self.goto(-370, 260)
        self.write(f"Score: {self.score}", align="left", font=("Courier", 18, "bold"))

        self.goto(370, 260)
        self.write(f"Lives: {self.lives}", align="right", font=("Courier", 18, "bold"))

    def add_points(self, points):
        self.score += points
        self.update_display()

    def lose_life(self):
        self.lives -= 1
        self.update_display()
        return self.lives > 0  # Returns False when out of lives
