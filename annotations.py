import pygame
import math
from settings import ANNOTATION_COLOR, ARROW_WIDTH, ARROW_HEAD_SIZE, DASH_LENGTH, GAP_LENGTH, ZONE_ALPHA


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

        def _draw_dashed_line(surface, color, start, end):
            dx = end[0] - start[0]
            dy = end[1] - start[1]

            distance = math.sqrt(dx * dx + dy * dy)

            if distance == 0:
                return
            
            dx = dx / distance
            dy = dy / distance

            current = 0

            while current < distance:
                dash_end = min(current + DASH_LENGTH, distance)
                
                p1 = (
                    start[0] + dx * current,
                    start[1] + dy * current
                )

                p2 = (
                    start[0] + dx * dash_end,
                    start[1] + dy * dash_end
                )

                pygame.draw.line(surface, color, p1, p2, ARROW_WIDTH)

                current += DASH_LENGTH + GAP_LENGTH


        class Arrow:
            def __init__(self, start, end, style = "run"):
             self.start = start
             self.end = end
             self.style = style

        def draw(self, surface, pitch):
         start = pitch.to_screen(self.start[0], self.start[1])
         end = pitch.to_screen(self.end[0], self.end[1])

         if self.style == "pass":
             _draw_dashed_line(surface, ANNOTATION_COLOR, start, end)
         else:
             pygame.draw.line(surface, ANNOTATION_COLOR, start, end, ARROW_WIDTH)
             _draw_arrowhead(surface, ANNOTATION_COLOR, start, end)

        def to_dict(self):
            return {
                "type": "arrow",
                "style": self.style,
                "start": self.start,
                "end": self.end
            }
        
        @classmethod
        def from_dict(cls, data):
            return cls(data["start"], data["end"], data.get("style"))


        class Line: 
            def __init__(self, start, end):
                self.start = start
                self.end = end

            def draw(self, surface, pitch):
                start = pitch.to_screen(self.start[0], self.start[1])
                end = pitch.to_screen(self.end[0], self.end[1])

                pygame.draw.line(surface, ANNOTATION_COLOR, start, end, ARROW_WIDTH)

            def to_dict(self):
                return {
                    "type": "line",
                    "start": self.start,
                    "end": self.end
                }

            @classmethod
            def from_dict(cls, data):
                return cls(data["start"], data["end"])

        class Zone:
            def __init__(self, center, radius):
                self.center = center
                self.radius = radius

            def draw(self, surface, pitch):
                center = pitch.to_screen(self.center[0], self.center[1])
                end = pitch.to_screen(self.end[0], self.end[1])

                dx = end[0] - center[0]
                dy = end[1] - center[1]

                radius = int(math.sqrt(dx * dx + dy * dy))

                if radius == 0:
                    return
                
                zone_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)

                pygame.draw.circle(zone_surface, (*ANNOTATION_COLOR, ZONE_ALPHA), (radius, radius), radius)

                surface.blit(zone_surface, (center[0] - radius, center[1] - radius))

                pygame.draw.circle(surface, ANNOTATION_COLOR, center, radius, ARROW_WIDTH)

            def to_dict(self):
                return {
                    "type": "zone",
                    "start": self.start,
                    "end": self.end
                }

            @classmethod
            def from_dict(cls, data):
                return cls(data["start"], data["end"])