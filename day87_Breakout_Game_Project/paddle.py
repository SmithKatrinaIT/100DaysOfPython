from turtle import Turtle


class Paddle(Turtle):
    def __init__(self, position):
        super().__init__()
        self.shape("square")
        self.color("white")
        
        # by default a turle object size is 20 x 20
        # in order for the "paddle" to by 100px x 20px, we use the shapesize method to set stretch_wid to 5 x 20 = 100
        self.shapesize(stretch_wid=1, stretch_len=5)
        self.width = 100
        self.penup()
        self.goto(position)
        
    
    def left(self):
        boundry = -(self.getscreen().window_width() / 2) + (self.width / 2)
        new_x = max(boundry, self.xcor() - 30)
        self.goto(new_x, self.ycor())

    def right(self):
        boundry = -(self.getscreen().window_width() / 2) - (self.width / 2)
        new_x = min(boundry, self.xcor() + 30)
        self.goto(new_x, self.ycor())
        
    def move_to_x(self, x):
        # Clamp X so the paddle never slides off the left or right edge
        half_screen = self.getscreen().window_width() / 2
        half_paddle = self.width / 2
        clamped_x = max(-half_screen + half_paddle, min(half_screen - half_paddle, x))
        self.goto(clamped_x, self.ycor())

            
        

