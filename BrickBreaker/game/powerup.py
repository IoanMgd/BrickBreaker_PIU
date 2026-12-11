
POWERUP_TYPES = {
    "wide": {"label": "W", "color": "#2ecc71", "name": "PALETA MARE", "duration": 15.0},
    "slow": {"label": "S", "color": "#9b59b6", "name": "SLOW MOTION", "duration": 8.0},
    "multi": {"label": "M", "color": "#f1c40f", "name": "MINGI EXTRA", "duration": None},
    "fast": {"label": "F", "color": "#e74c3c", "name": "MINGE RAPIDA", "duration": 8.0},
}


class PowerUp:
    def __init__(self, kind, x, y):
        self.kind = kind

        self.x = x
        self.y = y

        self.radius = 13
        self.speed = 150.0

        self.active = True

    @property
    def color(self):
        return POWERUP_TYPES[self.kind]["color"]

    @property
    def label(self):
        return POWERUP_TYPES[self.kind]["label"]

    def move(self, delta_time):
        self.y += self.speed * delta_time