class Paddle:
    def __init__(self, area_width, area_height):

        self.width = 130
        self.height = 14

        self.base_width = self.width

        self.x = (area_width - self.width) / 2
        self.y = area_height - self.height - 28

        self.speed = 520.0

    @property
    def center_x(self):
        return self.x + self.width / 2

    def move_to(self, center_x, area_width):
        # Nu permitem iesirea paletei in afara suprafetei de joc
        max_x = max(0, area_width - self.width)
        self.x = max(0, min(center_x - self.width / 2, max_x))

    def move_by(self, distance, area_width):
        self.move_to(self.center_x + distance, area_width)
        
    def set_width(self, width, area_width):
        # Schimbam latimea pastrand centrul paletei in acelasi loc
        center = self.center_x

        self.width = width
        self.move_to(center, area_width)


    def update_area(self, area_width, area_height):
        self.y = max(0, area_height - self.height - 28)
        self.move_to(self.center_x, area_width)
