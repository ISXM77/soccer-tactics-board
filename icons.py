import pygame 
from settings import PITCH_LENGTH, PITCH_WIDTH, WHITE

class Ball:
    def __init__(self):
        self.x = PITCH_LENGTH / 2
        self.y = PITCH_WIDTH / 2
        self.radius = 8
        self.color = WHITE

    def draw(self, surface, pitch):
        center = pitch.to_screen(self.x, self.y)

        pygame.draw.circle(surface, self.color, center, self.radius)
        pygame.draw.circle(surface, (0, 0, 0), center, self.radius, 1)

        pygame.draw.circle(surface, (0, 0, 0), center, 3)

    def contains(self, px, py, pitch):
        cx, cy = pitch.to_screen(self.x, self.y)
        return (px - cx) ** 2 + (py - cy) ** 2 <= self.radius ** 2
    
    def to_dict(self):
        return {
            "x": self.x,
            "y": self.y
        }

    def load_dict(self, data):
        self.x = data["x"]
        self.y = data["y"]