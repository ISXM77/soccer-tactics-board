import pygame
import pygame.gfxdraw
from settings import WHITE, PLAYER_RADIUS, YELLOW, LABEL_COLOR, MOVE_SPEED, px

OUTLINE_WIDTH = px(2)
LABEL_GAP = px(6)       # space between the circle and the role/name text
class Player:
    def __init__(self, number, color, name = ""):
        self.x = 0
        self.y = 0
        # Where the player is drawn. It glides toward (x, y) a little every frame,
        # so formation and phase changes slide into place instead of jumping.
        self.draw_x = 0
        self.draw_y = 0
        self.number = number
        self.name = name
        self.color = color
        self.font = pygame.font.Font(None, px(24))
        self.highlighted = False
        self.role = ""
        self.role_font = pygame.font.Font(None, px(18))
        self.name_font = pygame.font.Font(None, px(18))

    def snap(self):
        """Jumps the drawn position straight to the real one, with no gliding."""
        self.draw_x = self.x
        self.draw_y = self.y

    def update(self, dt):
        """Moves the drawn position part of the way toward the real position."""
        step = min(1, MOVE_SPEED * dt)
        self.draw_x += (self.x - self.draw_x) * step
        self.draw_y += (self.y - self.draw_y) * step

    def draw(self, surface, pitch, show_role = True, show_name = True):
        center = pitch.to_screen(self.draw_x, self.draw_y)

        # A white circle with a smaller team-colored circle on top makes the outline.
        # gfxdraw's aacircle smooths (anti-aliases) each edge so it isn't jagged.
        cx, cy = center
        inner = PLAYER_RADIUS - OUTLINE_WIDTH
        pygame.gfxdraw.filled_circle(surface, cx, cy, PLAYER_RADIUS, WHITE)
        pygame.gfxdraw.aacircle(surface, cx, cy, PLAYER_RADIUS, WHITE)
        pygame.gfxdraw.filled_circle(surface, cx, cy, inner, self.color)
        pygame.gfxdraw.aacircle(surface, cx, cy, inner, self.color)
        if self.highlighted:
            pygame.draw.circle(surface, YELLOW, center, PLAYER_RADIUS + px(4), px(3))

        text = self.font.render(str(self.number), True, WHITE)
        ink = text.get_bounding_rect()
        surface.blit(text, (center[0] - ink.centerx, center[1] - ink.centery))

        if show_role and self.role:
            role_text = self.role_font.render(self.role, True, LABEL_COLOR)
            role_rect = role_text.get_rect()
            role_rect.midtop = (center[0], center[1] + PLAYER_RADIUS + LABEL_GAP)
            surface.blit(role_text, role_rect)

        if show_name and self.name:
            name_text = self.name_font.render(self.name, True, LABEL_COLOR)
            name_rect = name_text.get_rect()
            name_rect.midbottom = (center[0], center[1] - PLAYER_RADIUS - LABEL_GAP)
            surface.blit(name_text, name_rect)

    def to_dict(self):
        return {
            "x": self.x,
            "y": self.y,
            "number": self.number,
            "name": self.name,
            "role": self.role
        }

    def load_dict(self, data):
        """Updates this player from a saved dict (keeps the same Player object)."""
        self.x = data["x"]
        self.y = data["y"]
        self.number = data["number"]
        self.name = data.get("name", "")
        self.role = data.get("role", "")

    def contains(self, px, py, pitch):
        cx, cy = pitch.to_screen(self.draw_x, self.draw_y)
        return (px - cx) ** 2 + (py - cy) ** 2 <= PLAYER_RADIUS ** 2