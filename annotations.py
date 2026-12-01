import pygame
import math
from settings import ANNOTATION_COLOR, ARROW_WIDTH, ARROW_HEAD_SIZE, DASH_LENGTH, GAP_LENGTH, ZONE_ALPHA


class Arrow:
    def __init__(self, start, end, style = "run"):
        self.start = start
        self.end = end
        self.style = style
