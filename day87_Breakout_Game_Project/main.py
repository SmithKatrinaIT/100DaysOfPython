from turtle import Screen
import time
import random

from wall import Wall, COLORS
from paddle import Paddle
from ball import Ball
from service.scoreboard import Scoreboard
from service.game_controller import GameController

# --- 1. Screen Setup & Window Lock ---
screen = Screen()
screen.setup(width=800, height=600)
screen.bgcolor("black")
screen.title("Breakout")
screen.tracer(0)

canvas = screen.getcanvas()
root = canvas.winfo_toplevel()
root.resizable(False, False)

# --- 2. Initialize Game Objects & Controller ---
paddle = Paddle((0, -250))
ball = Ball()
scoreboard = Scoreboard(starting_lives=3)

row_colors = random.sample(COLORS, 5)
walls = [Wall(y_pos=210 - (i * 32), color=row_colors[i]) for i in range(5)]

game = GameController(screen, paddle, ball, walls, scoreboard)

# --- 3. Bind Paddle & Launch Controls ---
screen.listen()
root.focus_force()

screen.onkeypress(game.move_left, "Left")
screen.onkeypress(game.move_right, "Right")
screen.onkeypress(game.move_left, "a")
screen.onkeypress(game.move_right, "d")

canvas.bind("<Motion>", game.on_mouse_move)
canvas.bind("<Button-1>", game.launch_ball)

# --- 4. Start Initial State & Main Loop ---
game.park_ball_on_paddle()
canvas.config(cursor="none")
game.show_message("Click to Launch")

while game.state != "stopped":
    time.sleep(ball.move_speed)
    screen.update()
    game.update()

screen.mainloop()
