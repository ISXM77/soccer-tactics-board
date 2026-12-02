import pygame
from settings import WHITE, GREEN, SCALE, LINE_WIDTH, PITCH_LENGTH, PITCH_WIDTH, px

SPOT_RADIUS = px(5)
CORNER_LINE_WIDTH = px(2)

def clamp_to_pitch(x, y):
    """Keeps a position (in meters) on the pitch. It can sit on a line, but not go past it."""
    x = max(0, min(x, PITCH_LENGTH))
    y = max(0, min(y, PITCH_WIDTH))
    return x, y

class Pitch:
    def __init__(self, window_size, scale = SCALE):
        self.scale = scale
        self.PITCH_W = 105 * scale
        self.PITCH_H = 68 * scale
        self.LEFT = (window_size[0] - self.PITCH_W) // 2
        self.TOP = (window_size[1] - self.PITCH_H) // 2
        self.RIGHT = self.LEFT + self.PITCH_W
        self.BOTTOM = self.TOP + self.PITCH_H
        self.CENTER = (self.LEFT + self.PITCH_W // 2, self.TOP + self.PITCH_H // 2)
        self.CORNER_RADIUS = 1 * scale
        self.BOX_DEPTH = int(16.5 * scale)
        self.BOX_WIDTH = int(40.3 * scale)
        self.BOX_TOP = self.CENTER[1] - self.BOX_WIDTH // 2
        self.GOALBOX_DEPTH = int(5.5 * scale)
        self.GOALBOX_WIDTH = int(18.3 * scale)
        self.GOALBOX_TOP = self.CENTER[1] - self.GOALBOX_WIDTH // 2
        self.PEN_SPOT_DIST = 11 * scale
        self.LEFT_SPOT = (self.LEFT + self.PEN_SPOT_DIST, self.CENTER[1])
        self.RIGHT_SPOT = (self.RIGHT - self.PEN_SPOT_DIST, self.CENTER[1])
        self.PEN_ARC_RADIUS = int(9.15 * scale)
        self.GOAL_WIDTH = int(7.32 * scale)
        self.GOAL_DEPTH = int(2 * scale)
        self.GOAL_TOP = self.CENTER[1] - self.GOAL_WIDTH // 2

    def to_screen(self, x, y):
        return (round(self.LEFT + x * self.scale), round(self.TOP + y * self.scale))
    
    def to_meters(self, px, py):
        return ((px - self.LEFT) / self.scale, (py - self.TOP) / self.scale)

    def draw(self, surface):
        surface.fill(GREEN)
        self._draw_left_end(surface)
        self._draw_right_end(surface)
        self._draw_outline(surface)
        self._draw_center(surface)

    # pygame.draw.arc leaves gaps in thick curved lines, so the curves below are
    # drawn as full circles (which come out solid) and then trimmed:
    # the corner arcs are clipped to the pitch, and the part of each penalty
    # circle inside the box is covered with grass before the box is drawn.

    def _draw_outline(self, surface):
        pygame.draw.line(surface, WHITE, (self.LEFT, self.TOP), (self.RIGHT, self.TOP), LINE_WIDTH)
        pygame.draw.line(surface, WHITE, (self.LEFT, self.BOTTOM), (self.RIGHT, self.BOTTOM), LINE_WIDTH)
        pygame.draw.line(surface, WHITE, (self.LEFT, self.TOP), (self.LEFT, self.BOTTOM), LINE_WIDTH)
        pygame.draw.line(surface, WHITE, (self.RIGHT, self.TOP), (self.RIGHT, self.BOTTOM), LINE_WIDTH)

        surface.set_clip(pygame.Rect(self.LEFT, self.TOP, self.PITCH_W, self.PITCH_H))
        for corner in [(self.LEFT, self.TOP), (self.RIGHT, self.TOP), (self.LEFT, self.BOTTOM), (self.RIGHT, self.BOTTOM)]:
            pygame.draw.circle(surface, WHITE, corner, self.CORNER_RADIUS, CORNER_LINE_WIDTH)
        surface.set_clip(None)

    def _draw_center(self, surface):
        pygame.draw.line(surface, WHITE, (self.CENTER[0], self.TOP), (self.CENTER[0], self.BOTTOM), LINE_WIDTH)
        pygame.draw.circle(surface, WHITE, self.CENTER, self.PEN_ARC_RADIUS, LINE_WIDTH)
        pygame.draw.circle(surface, WHITE, self.CENTER, SPOT_RADIUS)

    def _draw_right_end(self, surface):
        half = LINE_WIDTH // 2   # lines are centered, so boxes shift by half a line to line up with them
        box = pygame.Rect(self.RIGHT + half + 1 - self.BOX_DEPTH, self.BOX_TOP, self.BOX_DEPTH, self.BOX_WIDTH)
        pygame.draw.circle(surface, WHITE, self.RIGHT_SPOT, self.PEN_ARC_RADIUS, LINE_WIDTH)
        pygame.draw.rect(surface, GREEN, box)
        pygame.draw.rect(surface, WHITE, box, LINE_WIDTH)
        pygame.draw.rect(surface, WHITE, (self.RIGHT + half + 1 - self.GOALBOX_DEPTH, self.GOALBOX_TOP, self.GOALBOX_DEPTH, self.GOALBOX_WIDTH), LINE_WIDTH)
        pygame.draw.rect(surface, WHITE, (self.RIGHT - half, self.GOAL_TOP, self.GOAL_DEPTH, self.GOAL_WIDTH), LINE_WIDTH)
        pygame.draw.circle(surface, WHITE, self.RIGHT_SPOT, SPOT_RADIUS)

    def _draw_left_end(self, surface):
        half = LINE_WIDTH // 2
        box = pygame.Rect(self.LEFT - half, self.BOX_TOP, self.BOX_DEPTH, self.BOX_WIDTH)
        pygame.draw.circle(surface, WHITE, self.LEFT_SPOT, self.PEN_ARC_RADIUS, LINE_WIDTH)
        pygame.draw.rect(surface, GREEN, box)
        pygame.draw.rect(surface, WHITE, box, LINE_WIDTH)
        pygame.draw.rect(surface, WHITE, (self.LEFT - half, self.GOALBOX_TOP, self.GOALBOX_DEPTH, self.GOALBOX_WIDTH), LINE_WIDTH)
        pygame.draw.rect(surface, WHITE, (self.LEFT + half + 1 - self.GOAL_DEPTH, self.GOAL_TOP, self.GOAL_DEPTH, self.GOAL_WIDTH), LINE_WIDTH)
        pygame.draw.circle(surface, WHITE, self.LEFT_SPOT, SPOT_RADIUS)