import math


class Ball:
    def __init__(self):
        self.radius = 9

        self.x = 0.0
        self.y = 0.0

        self.speed = 360.0

        self.velocity_x = 0.0
        self.velocity_y = 0.0

    def attach_to(self, paddle):
        self.x = paddle.center_x
        self.y = paddle.y - self.radius - 1

        self.velocity_x = 0.0
        self.velocity_y = 0.0

    def launch(self):
        if self.velocity_x == 0 and self.velocity_y == 0:

            angle = math.radians(30)

            self.velocity_x = self.speed * math.sin(angle)
            self.velocity_y = -self.speed * math.cos(angle)

    def move(self, delta_time):
        self.x += self.velocity_x * delta_time
        self.y += self.velocity_y * delta_time