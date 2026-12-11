class Brick:
    def __init__(self, x, y, width, height, hits=1):
        self.x = x
        self.y = y

        self.width = width
        self.height = height

        self.hits = hits
        self.active = True

        self.flash = 0.0

    @property
    def color(self):
        if self.hits >= 3:
            return "#c0392b"
        elif self.hits == 2:
            return "#e67e22"

        return "#2980b9"

    def damage(self):
        if not self.active:
            return False

        self.hits -= 1

        if self.hits <= 0:
            self.active = False
            return True

        return False