import pygame
from settings import WHITE, PLAYER_RADIUS, YELLOW
class Player:
    def __init__(self, number, color, name = ""):
        self.x = 0
        self.y = 0
        self.number = number
        self.name = name
        self.color = color
        self.font = pygame.font.Font(None, 24)
        self.highlighted = False

    def draw(self, surface, pitch):
        center = pitch.to_screen(self.x, self.y)

        pygame.draw.circle(surface, self.color, center, PLAYER_RADIUS)
        pygame.draw.circle(surface, WHITE, center, PLAYER_RADIUS, 2)
        if self.highlighted:
            pygame.draw.circle(surface, YELLOW, center, PLAYER_RADIUS + 4, 3)

        text = self.font.render(str(self.number), True, WHITE)
        ink = text.get_bounding_rect()
        surface.blit(text, (center[0] - ink.centerx, center[1] - ink.centery))

    def contains(self, px, py, pitch):
        cx, cy = pitch.to_screen(self.x, self.y)
        return (px - cx) ** 2 + (py - cy) ** 2 <= PLAYER_RADIUS ** 2