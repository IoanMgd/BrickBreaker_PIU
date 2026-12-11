BRICK_FLASH_TIME = 0.12

BRICK_FADE_TIME = 0.4


class FadingBrick:
    def __init__(self, brick):
        self.x = brick.x
        self.y = brick.y
        self.width = brick.width
        self.height = brick.height

        self.color = brick.original_color

        self.life = BRICK_FADE_TIME

    @property
    def opacity(self):
        return min(1.0, max(0.0, self.life / BRICK_FADE_TIME))

    @property
    def alive(self):
        return self.life > 0

    def update(self, delta_time):
        self.life -= delta_time