import math
import random

from game.ball import Ball
from game.paddle import Paddle
from game.brick import Brick
from game.levels import LEVELS
from game.powerup import PowerUp, POWERUP_TYPES

# Sansa ca o caramida sparta sa lase un power-up (0.25 = 25%)
# Pentru teste poate fi pusa temporar pe 1.0
POWERUP_DROP_CHANCE = 1

# Cu cat se mareste paleta si cum se schimba viteza mingii
WIDE_PADDLE_FACTOR = 1.5
SLOW_FACTOR = 0.75
FAST_FACTOR = 1.3

# Power-up-ul "mingi extra": cate mingi apar si cate pot exista in total
EXTRA_BALLS = 1
MAX_BALLS = 5

# Unghiul maxim fata de verticala al unei mingi nou aparute (grade)
# Il limitam ca mingea sa nu mearga aproape orizontal
MAX_SPAWN_ANGLE = 60


class GameEngine:
    def __init__(self, width=800, height=545):
        self.width = width
        self.height = height

        self.score = 0
        self.lives = 3
        self.level = 1

        # Scorul se salveaza in clasament o singura data, la sfarsitul jocului
        self.score_saved = False

        # Power-up-uri care cad si efecte active (tip -> secunde ramase)
        self.powerups = []
        self.effects = {}
        self.time_scale = 1.0

        # Stari posibile: ready, playing, paused, level_complete, game_over, won
        self.state = "ready"

        self.paddle = Paddle(width, height)

        # Lista de mingi aflate in joc (la inceput exista una singura)
        self.balls = []

        self.load_level()

    @property
    def ball(self):
        # Mingea principala: cea care sta pe paleta inainte de lansare
        return self.balls[0]

    @property
    def total_levels(self):
        return len(LEVELS)

    @property
    def level_name(self):
        return LEVELS[self.level - 1]["name"]

    def load_level(self):
        # Pregatim nivelul curent: caramizi, viteza mingii si pozitia de start
        config = LEVELS[self.level - 1]

        self.bricks = self.create_bricks()
        self.balls = [self.create_ball()]

        self.reset_powerups()

        self.state = "ready"

    def create_ball(self):
        # Minge noua, cu viteza nivelului curent, asezata pe paleta
        ball = Ball()
        ball.speed = float(LEVELS[self.level - 1]["ball_speed"])
        ball.attach_to(self.paddle)

        return ball

    def spawn_extra_balls(self):
        # Mingile noi pornesc din pozitia unei mingi aflate deja in joc
        source = self.balls[0]

        free_slots = MAX_BALLS - len(self.balls)
        count = min(EXTRA_BALLS, free_slots)

        if count <= 0:
            return

        # Unghiul mingii sursa fata de verticala (in grade, intre -90 si 90)
        source_angle = math.degrees(math.atan2(source.velocity_x, abs(source.velocity_y)))
        going_down = source.velocity_y > 0

        # Unghiuri candidate, in ordinea preferintei. Le pastram doar pe cele
        # care nu sunt prea orizontale si difera suficient de mingea sursa.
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
                # Spatiile goale nu genereaza caramizi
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
        # Doar pentru testare: sare direct la nivelul urmator
        if self.level < self.total_levels:
            self.next_level()

    def reset_powerups(self):
        # Sterge power-up-urile care cad si opreste toate efectele
        self.powerups = []
        self.effects = {}

        self.apply_effects()

    def maybe_drop_powerup(self, brick):
        if random.random() < POWERUP_DROP_CHANCE:
            kind = random.choice(list(POWERUP_TYPES))

            # Power-up-ul apare in centrul caramizii sparte
            x = brick.x + brick.width / 2
            y = brick.y + brick.height / 2

            self.powerups.append(PowerUp(kind, x, y))

    def activate_powerup(self, kind):
        duration = POWERUP_TYPES[kind]["duration"]

        # Power-up-ul M adauga imediat o minge noua in joc
        if kind == "multi":
            self.spawn_extra_balls()

        # Efectele instante (fara durata) nu apar in lista de efecte active
        if duration is None:
            return

        # Slow motion si viteza mare se anuleaza intre ele
        if kind == "slow":
            self.effects.pop("fast", None)
        elif kind == "fast":
            self.effects.pop("slow", None)

        # Daca efectul e deja activ, doar ii resetam timpul
        self.effects[kind] = duration
        self.apply_effects()

    def apply_effects(self):
        # Setam paleta si viteza jocului in functie de efectele active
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
                # Prins cu paleta
                self.activate_powerup(powerup.kind)
                powerup.active = False

            elif powerup.y - r > self.height:
                # A cazut in afara ecranului
                powerup.active = False

        self.powerups = [p for p in self.powerups if p.active]

        # Scadem timpul efectelor active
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
        self.paddle.move_by(distance, self.width)

        # Mingea ramane deasupra paletei inainte de lansare
        if self.state in ("ready", "level_complete"):
            self.ball.attach_to(self.paddle)

    def move_paddle_to(self, center_x):
        self.paddle.move_to(center_x, self.width)

        if self.state in ("ready", "level_complete"):
            self.ball.attach_to(self.paddle)

    def launch(self):
        if self.state == "ready":
            self.ball.launch()
            self.state = "playing"

        # Dupa terminarea unui nivel, lansarea trece la nivelul urmator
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

    def check_paddle_collision(self, ball):
        paddle = self.paddle

        # Verificam daca mingea se duce in jos
        if ball.velocity_y <= 0:
            return

        if not self.intersects(self.get_ball_rect(ball), self.get_paddle_rect()):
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

    def check_brick_collision(self, ball, old_x, old_y):
        radius = ball.radius

        for brick in self.bricks:
            if not brick.active:
                continue

            brick_rect = (brick.x, brick.y, brick.width, brick.height)

            if not self.intersects(self.get_ball_rect(ball), brick_rect):
                continue

            # Aplicam damage si actualizam scorul
            destroyed = brick.damage()
            self.score += 10

            # O caramida complet distrusa poate lasa un power-up
            if destroyed:
                self.maybe_drop_powerup(brick)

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
        # Mingile cazute sub ecran dispar; o viata se pierde abia cand
        # nu mai ramane nicio minge in joc
        self.balls = [ball for ball in self.balls
                      if ball.y - ball.radius <= self.height]

        if self.balls:
            return

        self.lives -= 1

        # La pierderea unei vieti se pierd si power-up-urile
        self.reset_powerups()

        # Pregatim o minge noua, asezata pe paleta
        self.balls = [self.create_ball()]

        if self.lives <= 0:
            self.state = "game_over"
        else:
            self.state = "ready"

    def update(self, delta_time):
        if self.state != "playing":
            return

        # Procesam fiecare minge aflata in joc
        for ball in list(self.balls):
            old_x = ball.x
            old_y = ball.y

            # Actualizam pozitia mingii (mai lent daca slow motion e activ)
            ball.move(delta_time * self.time_scale)

            # Verificam coliziunile
            self.check_wall_collision(ball)
            self.check_paddle_collision(ball)

            self.check_brick_collision(ball, old_x, old_y)

        # Miscam power-up-urile si actualizam efectele active
        self.update_powerups(delta_time)

        # Verificam pierderea unei vieti
        self.check_life_loss()

        # Verificam daca toate caramizile au fost distruse
        if self.state == "playing":
            if not any(brick.active for brick in self.bricks):
                self.reset_powerups()

                if self.level < self.total_levels:
                    # Mai exista niveluri: mingea revine pe paleta si asteptam lansarea
                    self.state = "level_complete"
                    self.balls = [self.create_ball()]
                else:
                    self.state = "won"