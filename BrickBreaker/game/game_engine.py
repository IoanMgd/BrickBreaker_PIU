import math

from game.ball import Ball
from game.paddle import Paddle
from game.brick import Brick


class GameEngine:
    def __init__(self, width=800, height=545):
        self.width = width
        self.height = height

        self.score = 0
        self.lives = 3
        self.level = 1

        # Stari posibile: ready, playing, paused, game_over, won
        self.state = "ready"

        self.paddle = Paddle(width, height)
        self.ball = Ball()

        self.bricks = self.create_bricks()
        self.ball.attach_to(self.paddle)

    def create_bricks(self):
        bricks = []

        rows = 4
        columns = 8
        brick_width = 82
        brick_height = 24
        gap = 8

        total_width = (columns * brick_width + (columns - 1) * gap)

        start_x = (self.width - total_width) / 2

        # Rezistenta initiala pt fiecare rand
        row_hits = [3, 2, 2, 1]

        for row in range(rows):
            for col in range(columns):
                x = start_x + col * (brick_width + gap)
                y = 35 + row * 32

                brick = Brick(x, y, brick_width, brick_height, row_hits[row])
                bricks.append(brick)

        return bricks

    def resize(self, width, height):
        self.width = max(1, width)
        self.height = max(1, height)

        self.paddle.update_area(self.width, self.height)

        if self.state == "ready":
            self.ball.attach_to(self.paddle)

    def move_paddle(self, distance):
        self.paddle.move_by(distance, self.width)

        # Mingea ramane deasupra paletei inainte de lansare
        if self.state == "ready":
            self.ball.attach_to(self.paddle)

    def move_paddle_to(self, center_x):
        self.paddle.move_to(center_x, self.width)

        if self.state == "ready":
            self.ball.attach_to(self.paddle)

    def launch(self):
        if self.state == "ready":
            self.ball.launch()
            self.state = "playing"

    def toggle_pause(self):
        if self.state == "playing":
            self.state = "paused"
        elif self.state == "paused":
            self.state = "playing"

    def reset(self):
        self.score = 0
        self.lives = 3
        self.level = 1

        self.state = "ready"

        self.paddle = Paddle(self.width, self.height)
        self.ball = Ball()

        self.bricks = self.create_bricks()
        self.ball.attach_to(self.paddle)

    @staticmethod
    def intersects(rect_a, rect_b):
        ax, ay, aw, ah = rect_a
        bx, by, bw, bh = rect_b

        return (ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by)

    def get_ball_rect(self):
        radius = self.ball.radius

        return (self.ball.x - radius, self.ball.y - radius, radius * 2, radius * 2)

    def get_paddle_rect(self):
        return (self.paddle.x, self.paddle.y, self.paddle.width, self.paddle.height)

    def check_wall_collision(self):
        ball = self.ball
        radius = ball.radius

        # Peretele din stg
        if ball.x - radius <= 0:
            ball.x = radius
            ball.velocity_x = abs(ball.velocity_x)

        # Peretele din drt
        elif ball.x + radius >= self.width:
            ball.x = self.width - radius
            ball.velocity_x = -abs(ball.velocity_x)

        # Peretele de sus
        if ball.y - radius <= 0:
            ball.y = radius
            ball.velocity_y = abs(ball.velocity_y)

    def check_paddle_collision(self):
        ball = self.ball
        paddle = self.paddle

        # Verificam daca mingea se duce in jos
        if ball.velocity_y <= 0:
            return

        if not self.intersects(self.get_ball_rect(), self.get_paddle_rect()):
            return

        # Pune mingea deasupra paletei
        ball.y = paddle.y - ball.radius

        # Calculam punctul de impact raportat la centrul paletei
        impact = (ball.x - paddle.center_x) / (paddle.width / 2)
        impact = max(-1.0, min(1.0, impact))

        # Calculam unghiul de ricoseu
        max_angle = math.radians(65)
        angle = impact * max_angle

        ball.velocity_x = ball.speed * math.sin(angle)
        ball.velocity_y = -ball.speed * math.cos(angle)

    def check_brick_collision(self, old_x, old_y):
        ball = self.ball
        radius = ball.radius

        for brick in self.bricks:
            if not brick.active:
                continue

            brick_rect = (brick.x, brick.y, brick.width, brick.height)

            if not self.intersects(self.get_ball_rect(), brick_rect):
                continue

            # Aplicam damage si actualizam scorul
            brick.damage()
            self.score += 10

            # Stabilim directia din care a venit mingea
            if old_y + radius <= brick.y:
                ball.y = brick.y - radius
                ball.velocity_y = -abs(ball.velocity_y)

            elif old_y - radius >= brick.y + brick.height:
                ball.y = brick.y + brick.height + radius
                ball.velocity_y = abs(ball.velocity_y)

            elif old_x + radius <= brick.x:
                ball.x = brick.x - radius
                ball.velocity_x = -abs(ball.velocity_x)

            elif old_x - radius >= brick.x + brick.width:
                ball.x = brick.x + brick.width + radius
                ball.velocity_x = abs(ball.velocity_x)

            else:
                ball.velocity_y = -ball.velocity_y

            # O singura caramida este procesata pe cadru
            break

    def check_life_loss(self):
        if self.ball.y - self.ball.radius > self.height:
            self.lives -= 1

            if self.lives <= 0:
                self.state = "game_over"
            else:
                self.state = "ready"
                self.ball.attach_to(self.paddle)

    def update(self, delta_time):
        if self.state != "playing":
            return

        ball = self.ball

        old_x = ball.x
        old_y = ball.y

        # Actualizam pozitia mingii
        ball.move(delta_time)

        # Verificam coliziunile
        self.check_wall_collision()
        self.check_paddle_collision()

        self.check_brick_collision(old_x, old_y)

        # Verificam pierderea unei vieti
        self.check_life_loss()

        # Verificam daca toate caramizile au fost distruse
        if self.state == "playing":
            if not any(brick.active for brick in self.bricks):
                self.state = "won"
