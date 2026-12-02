from turtle import Turtle
import tkinter as tk


class GameController:
    def __init__(self, screen, paddle, ball, walls, scoreboard):
        self.screen = screen
        self.canvas = screen.getcanvas()
        self.root = self.canvas.winfo_toplevel()
        self.paddle = paddle
        self.ball = ball
        self.walls = walls
        self.scoreboard = scoreboard

        # States: "ready", "playing", "paused", "stopped"
        self.state = "ready"

        self.banner = Turtle()
        self.banner.hideturtle()
        self.banner.penup()
        self.banner.color("white")

        self.pause_btn = None
        self.stop_btn = None
        self.create_action_bar()

    def create_action_bar(self):
        # Create a top control bar above the Turtle game canvas
        control_bar = tk.Frame(self.root, bg="#1a1a1a", pady=6)
        control_bar.pack(side="top", fill="x", before=self.canvas)

        btn_style = {
            "font": ("Courier", 14, "bold"),
            "fg": "blue",
            "bg": "#333333",
            "activebackground": "#555555",
            "activeforeground": "teal",
            "bd": 0,
            "padx": 16,
            "pady": 4,
            "takefocus": 0  # Prevents buttons from stealing arrow-key focus
        }

        self.pause_btn = tk.Button(
            control_bar, text="Pause", command=self.toggle_pause, **btn_style
        )
        self.pause_btn.pack(side="left", padx=(20, 10))

        self.stop_btn = tk.Button(
            control_bar, text="Stop", command=self.stop_game, **btn_style
        )
        self.stop_btn.pack(side="left")

    def show_message(self, text):
        self.banner.clear()
        self.banner.goto(0, -40)
        self.banner.write(text, align="center", font=("Courier", 20, "bold"))

    def park_ball_on_paddle(self):
        self.ball.goto(self.paddle.xcor(), self.paddle.ycor() + 20)
        self.ball.y_move = abs(self.ball.y_move)

    def launch_ball(self, event=None):
        if self.state == "ready":
            self.state = "playing"
            self.banner.clear()
            self.canvas.config(cursor="none")

    def toggle_pause(self):
        if self.state == "playing":
            self.state = "paused"
            self.pause_btn.config(text="Resume")
            self.canvas.config(cursor="")
            self.show_message("PAUSED")
        elif self.state == "paused":
            self.state = "playing"
            self.pause_btn.config(text="Pause")
            self.canvas.config(cursor="none")
            self.banner.clear()

    def stop_game(self):
        self.state = "stopped"
        self.pause_btn.config(state="disabled")
        self.stop_btn.config(state="disabled")
        self.canvas.config(cursor="")
        self.show_message(f"GAME STOPPED\nFinal Score: {self.scoreboard.score}")
        self.screen.update()

    def move_left(self):
        if self.state in ("ready", "playing"):
            self.paddle.left()

    def move_right(self):
        if self.state in ("ready", "playing"):
            self.paddle.right()

    def on_mouse_move(self, event):
        if self.state in ("ready", "playing"):
            turtle_x = event.x - (self.screen.window_width() / 2)
            self.paddle.move_to_x(turtle_x)

    def check_wall_collisions(self):
        if self.ball.xcor() > 380 or self.ball.xcor() < -380:
            self.ball.bounce_x()

        if self.ball.ycor() > 280:
            self.ball.bounce_y()

    def check_paddle_collision(self):
        if (self.ball.y_move < 0 and
                abs(self.ball.xcor() - self.paddle.xcor()) < (self.paddle.width / 2) + 10 and
                abs(self.ball.ycor() - self.paddle.ycor()) < 20):
            self.ball.bounce_y()

    def check_brick_collisions(self):
        bounced_x = False
        bounced_y = False
        total_rows = len(self.walls)

        for row_index, wall in enumerate(self.walls):
            row_points = (total_rows - row_index) * 10

            for brick in wall.bricks[:]:
                half_w = (brick.width / 2) + 10
                half_h = (brick.height / 2) + 10
                dx = abs(self.ball.xcor() - brick.xcor())
                dy = abs(self.ball.ycor() - brick.ycor())

                if dx < half_w and dy < half_h:
                    brick.destroy()
                    wall.bricks.remove(brick)
                    self.scoreboard.add_points(row_points)

                    if (half_w - dx) < (half_h - dy):
                        if not bounced_x:
                            self.ball.bounce_x()
                            bounced_x = True
                    else:
                        if not bounced_y:
                            self.ball.bounce_y()
                            bounced_y = True

    def check_game_status(self):
        # Win Condition
        if all(len(wall.bricks) == 0 for wall in self.walls):
            self.state = "stopped"
            self.pause_btn.config(state="disabled")
            self.stop_btn.config(state="disabled")
            self.canvas.config(cursor="")
            self.show_message(f"YOU WIN!\nFinal Score: {self.scoreboard.score}")
            self.screen.update()
            return

        # Bottom Edge Miss
        if self.ball.ycor() < -290:
            has_lives_left = self.scoreboard.lose_life()

            if has_lives_left:
                self.ball.move_speed = 0.05
                self.state = "ready"
                self.park_ball_on_paddle()
                self.show_message("Click to Launch")
            else:
                self.state = "stopped"
                self.pause_btn.config(state="disabled")
                self.stop_btn.config(state="disabled")
                self.canvas.config(cursor="")
                self.show_message(f"GAME OVER\nFinal Score: {self.scoreboard.score}")
                self.screen.update()

    def update(self):
        if self.state == "ready":
            self.park_ball_on_paddle()
            return

        if self.state != "playing":
            return

        self.ball.move()
        self.check_wall_collisions()
        self.check_paddle_collision()
        self.check_brick_collisions()
        self.check_game_status()
