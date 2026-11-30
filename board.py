import pygame
from pitch import Pitch
from team import Team
from settings import HOME_COLOR, AWAY_COLOR

class Board:
    def __init__(self, window_size):
        self.pitch = Pitch(window_size)
        self.home = Team(HOME_COLOR, "left", "4-4-2")
        self.away = Team(AWAY_COLOR, "right", "4-4-2")
        self.dragging = None

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.dragging = self.player_at(event.pos[0], event.pos[1])
        elif event.type == pygame.MOUSEMOTION and self.dragging is not None:
            self.dragging.x, self.dragging.y = self.pitch.to_meters(event.pos[0], event.pos[1])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = None

    def player_at(self, px, py):
        player = self.away.player_at(px, py, self.pitch)
        if player is None:
            player = self.home.player_at(px, py, self.pitch)
        return player

    def draw(self, surface):
        self.pitch.draw(surface)
        self.home.draw(surface, self.pitch)
        self.away.draw(surface, self.pitch)