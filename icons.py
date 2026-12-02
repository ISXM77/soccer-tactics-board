import pygame
import math
from settings import PITCH_LENGTH, PITCH_WIDTH, WHITE, MOVE_SPEED, px

class Ball:
    def __init__(self):
        self.x = PITCH_LENGTH / 2
        self.y = PITCH_WIDTH / 2
        self.radius = px(10)
        self.color = WHITE
        # Where the ball is drawn. Like the players, it glides toward (x, y).
        self.draw_x = self.x
        self.draw_y = self.y

    def snap(self):
        """Jumps the drawn position straight to the real one, with no gliding."""
        self.draw_x = self.x
        self.draw_y = self.y

    def update(self, dt):
        """Moves the drawn position part of the way toward the real position."""
        step = min(1, MOVE_SPEED * dt)
        self.draw_x += (self.x - self.draw_x) * step
        self.draw_y += (self.y - self.draw_y) * step

    def draw(self, surface, pitch):
        center = pitch.to_screen(self.draw_x, self.draw_y)
        cx, cy = center
        black = (0, 0, 0)

        pygame.draw.circle(surface, self.color, center, self.radius)

        points = []

        for i in range(5):
            angle = math.radians(i * 72 - 90)
            x = cx + self.radius * 0.4 * math.cos(angle)
            y = cy + self.radius * 0.4 * math.sin(angle)
            points.append((int(x), int(y)))

            outer_x = cx + self.radius * 0.8 * math.cos(angle)
            outer_y = cy + self.radius * 0.8 * math.sin(angle)

            pygame.draw.line(surface, black,
                             (int(x), int(y)),
                             (int(outer_x), int(outer_y)), px(1))
            
            pygame.draw.circle(surface, black,
                               (int(outer_x), int(outer_y)), px(2))
            
        pygame.draw.polygon(surface, black, points)
        pygame.draw.circle(surface, black, center, self.radius, px(1))


    def contains(self, px, py, pitch):
        cx, cy = pitch.to_screen(self.draw_x, self.draw_y)
        return (px - cx) ** 2 + (py - cy) ** 2 <= self.radius ** 2