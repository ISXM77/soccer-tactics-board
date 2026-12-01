import pygame
import math
from settings import ANNOTATION_COLOR, ARROW_WIDTH, ARROW_HEAD_SIZE, DASH_LENGTH, GAP_LENGTH, ZONE_ALPHA


class Arrow:
    def __init__(self, start, end, style = "run"):
        self.start = start
        self.end = end
        self.style = style

    def draw(self, surface, pitch):
        start = pitch.to_screen(self.start[0], self.start[1])
        end = pitch.to_screen(self.end[0], self.end[1])

        pygame.draw.line(surface, ANNOTATION_COLOR, start, end, ARROW_WIDTH)

    def _draw_arrowhead(surface, color, start, end):
        if start == end:
            return
        
        angle = math.atan2(end[1] - start[1], end[0] - start[0])

        left = (
            end[0] - ARROW_HEAD_SIZE * math.cos(angle - math.pi / 6),
            end[1] - ARROW_HEAD_SIZE * math.sin(angle - math.pi / 6)
        )

        right = (
            end[0] - ARROW_HEAD_SIZE * math.cos(angle + math.pi / 6),
            end[1] - ARROW_HEAD_SIZE * math.sin(angle + math.pi / 6)
        )

        pygame.draw.polygon(surface, color, [end, left, right])
