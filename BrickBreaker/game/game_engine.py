import math
import random

from game.ball import Ball
from game.paddle import Paddle
from game.brick import Brick
from game.levels import LEVELS
from game.powerup import PowerUp, POWERUP_TYPES

POWERUP_DROP_CHANCE = 1

WIDE_PADDLE_FACTOR = 1.5
SLOW_FACTOR = 0.75
FAST_FACTOR = 1.3

EXTRA_BALLS = 1
MAX_BALLS = 5

MAX_SPAWN_ANGLE = 60

BRICK_FLASH_TIME = 0.12

PADDLE_ACTIVE_STATES = ("ready", "playing")


class GameEngine:
    def __init__(self, width=800, height=545):
        self.width = width
        self.height = height

        self.score = 0
        self.lives = 3
        self.level = 1

        self.score_saved = False

        self.powerups = []
        self.effects = {}
        self.time_scale = 1.0

        self.events = []

        self.state = "ready"

        self.paddle = Paddle(width, height)

        self.balls = []

        self.load_level()

    @property
    def ball(self):
        return self.balls[0]

    @property
    def total_levels(self):
        return len(LEVELS)

    @property
    def level_name(self):
        return LEVELS[self.level - 1]["name"]

    def emit(self, name):
        self.events.append(name)

    def drain_events(self):
        events = self.events
        self.events = []

        return events

    def load_level(self):
        config = LEVELS[self.level - 1]

        self.bricks = self.create_bricks()
        self.balls = [self.create_ball()]

        self.reset_powerups()

        self.state = "ready"

    def create_ball(self):
        ball = Ball()
        ball.speed = float(LEVELS[self.level - 1]["ball_speed"])
        ball.attach_to(self.paddle)

        return ball

    def spawn_extra_balls(self):
        source = self.balls[0]

        free_slots = MAX_BALLS - len(self.balls)
        count = min(EXTRA_BALLS, free_slots)

        if count <= 0:
            return

        source_angle = math.degrees(math.atan2(source.velocity_x, abs(source.velocity_y)))
        going_down = source.velocity_y > 0

        candidates = [source_angle - 25, source_angle + 25,
                      source_angle - 50, source_angle + 50]

        angles = [a for a in candidates
                  if abs(a) <= MAX_SPAWN_ANGLE and abs(a - source_angle) >= 15]

        for angle in angles[:count]:
            radians = math.radians(angle)

            ball = Ball()
            ball.speed = source.speed
            ball.x = source.x
            ball.y = source.y

            ball.velocity_x = ball.speed * math.sin(radians)
            ball.velocity_y = ball.speed * math.cos(radians) * (1 if going_down else -1)

            self.balls.append(ball)

    def create_bricks(self):
        bricks = []

        layout = LEVELS[self.level - 1]["layout"]

        columns = max(len(row) for row in layout)
        brick_width = 82
        brick_height = 24
        gap = 8

        total_width = (columns * brick_width + (columns - 1) * gap)

        start_x = (self.width - total_width) / 2

        for row_index, row in enumerate(layout):
            for col_index, symbol in enumerate(row):
                if not symbol.isdigit() or int(symbol) <= 0:
                    continue

                x = start_x + col_index * (brick_width + gap)
                y = 35 + row_index * 32

                bricks.append(Brick(x, y, brick_width, brick_height, int(symbol)))

        return bricks

    def next_level(self):
        self.level += 1
        self.load_level()

    def skip_level(self):
        if self.level < self.total_levels:
            self.next_level()

    def update_flashes(self, delta_time):
        for brick in self.bricks:
            if brick.flash > 0:
                brick.flash = max(0.0, brick.flash - delta_time)

    def reset_powerups(self):
        self.powerups = []
        self.effects = {}

        self.apply_effects()

    def maybe_drop_powerup(self, brick):
        if random.random() < POWERUP_DROP_CHANCE:
            kind = random.choice(list(POWERUP_TYPES))

            x = brick.x + brick.width / 2
            y = brick.y + brick.height / 2

            self.powerups.append(PowerUp(kind, x, y))

    def activate_powerup(self, kind):
        self.emit("powerup")

        duration = POWERUP_TYPES[kind]["duration"]

        if kind == "multi":
            self.spawn_extra_balls()

        if duration is None:
            return

        if kind == "slow":
            self.effects.pop("fast", None)
        elif kind == "fast":
            self.effects.pop("slow", None)

        self.effects[kind] = duration
        self.apply_effects()

    def apply_effects(self):
        width = self.paddle.base_width

        if "wide" in self.effects:
            width = width * WIDE_PADDLE_FACTOR

        self.paddle.set_width(width, self.width)

        if "slow" in self.effects:
            self.time_scale = SLOW_FACTOR
        elif "fast" in self.effects:
            self.time_scale = FAST_FACTOR
        else:
            self.time_scale = 1.0

    def update_powerups(self, delta_time):
        paddle_rect = self.get_paddle_rect()

        for powerup in self.powerups:
            powerup.move(delta_time)

            r = powerup.radius
            powerup_rect = (powerup.x - r, powerup.y - r, r * 2, r * 2)

            if self.intersects(powerup_rect, paddle_rect):
                self.activate_powerup(powerup.kind)
                powerup.active = False

            elif powerup.y - r > self.height:
                powerup.active = False

        self.powerups = [p for p in self.powerups if p.active]

        expired = []

        for kind in self.effects:
            self.effects[kind] -= delta_time

            if self.effects[kind] <= 0:
                expired.append(kind)

        for kind in expired:
            del self.effects[kind]

        if expired:
            self.apply_effects()

    def resize(self, width, height):
        self.width = max(1, width)
        self.height = max(1, height)

        self.paddle.update_area(self.width, self.height)

        if self.state == "ready":
            self.ball.attach_to(self.paddle)

    def move_paddle(self, distance):
        if self.state not in PADDLE_ACTIVE_STATES:
            return

        self.paddle.move_by(distance, self.width)

        if self.state == "ready":
            self.ball.attach_to(self.paddle)

    def move_paddle_to(self, center_x):
        if self.state not in PADDLE_ACTIVE_STATES:
            return

        self.paddle.move_to(center_x, self.width)

        if self.state == "ready":
            self.ball.attach_to(self.paddle)

    def launch(self):
        if self.state == "ready":
            self.ball.launch()
            self.state = "playing"

        elif self.state == "level_complete":
            self.next_level()

    def toggle_pause(self):
        if self.state == "playing":
            self.state = "paused"
        elif self.state == "paused":
            self.state = "playing"

    def reset(self):
        self.score = 0
        self.lives = 3
        self.level = 1
        self.score_saved = False

        self.events = []

        self.paddle = Paddle(self.width, self.height)

        self.load_level()

    @staticmethod
    def intersects(rect_a, rect_b):
        ax, ay, aw, ah = rect_a
        bx, by, bw, bh = rect_b

        return (ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by)

    def get_ball_rect(self, ball):
        radius = ball.radius

        return (ball.x - radius, ball.y - radius, radius * 2, radius * 2)

    def get_paddle_rect(self):
        return (self.paddle.x, self.paddle.y, self.paddle.width, self.paddle.height)

    def check_wall_collision(self, ball):
        radius = ball.radius

        if ball.x - radius <= 0:
            ball.x = radius
            ball.velocity_x = abs(ball.velocity_x)
            self.emit("wall")

        elif ball.x + radius >= self.width:
            ball.x = self.width - radius
            ball.velocity_x = -abs(ball.velocity_x)
            self.emit("wall")

        if ball.y - radius <= 0:
            ball.y = radius
            ball.velocity_y = abs(ball.velocity_y)
            self.emit("wall")

    def check_paddle_collision(self, ball):
        paddle = self.paddle

        if ball.velocity_y <= 0:
            return

        if not self.intersects(self.get_ball_rect(ball), self.get_paddle_rect()):
            return

        ball.y = paddle.y - ball.radius

        self.emit("paddle")

        impact = (ball.x - paddle.center_x) / (paddle.width / 2)
        impact = max(-1.0, min(1.0, impact))

        max_angle = math.radians(65)
        angle = impact * max_angle

        ball.velocity_x = ball.speed * math.sin(angle)
        ball.velocity_y = -ball.speed * math.cos(angle)

    def check_brick_collision(self, ball, old_x, old_y):
        radius = ball.radius

        for brick in self.bricks:
            if not brick.active:
                continue

            brick_rect = (brick.x, brick.y, brick.width, brick.height)

            if not self.intersects(self.get_ball_rect(ball), brick_rect):
                continue

            destroyed = brick.damage()
            self.score += 10

            if destroyed:
                self.emit("brick")
                self.maybe_drop_powerup(brick)
            else:
                self.emit("brick_hit")
                brick.flash = BRICK_FLASH_TIME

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

            break

    def check_life_loss(self):
        self.balls = [ball for ball in self.balls
                      if ball.y - ball.radius <= self.height]

        if self.balls:
            return

        self.lives -= 1

        self.emit("life_lost")

        self.reset_powerups()

        self.balls = [self.create_ball()]

        if self.lives <= 0:
            self.state = "game_over"
            self.emit("game_over")
        else:
            self.state = "ready"

    def update(self, delta_time):
        if self.state != "paused":
            self.update_flashes(delta_time)

        if self.state != "playing":
            return

        for ball in list(self.balls):
            old_x = ball.x
            old_y = ball.y

            ball.move(delta_time * self.time_scale)

            self.check_wall_collision(ball)
            self.check_paddle_collision(ball)

            self.check_brick_collision(ball, old_x, old_y)

        self.update_powerups(delta_time)

        self.check_life_loss()

        if self.state == "playing":
            if not any(brick.active for brick in self.bricks):
                self.reset_powerups()

                if self.level < self.total_levels:
                    self.state = "level_complete"
                    self.balls = [self.create_ball()]
                    self.emit("level_complete")
                else:
                    self.state = "won"
                    self.emit("win")