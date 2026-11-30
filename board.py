import pygame
from pitch import Pitch
from team import Team
from ui import TeamPanel, PANEL_WIDTH
from settings import HOME_COLOR, AWAY_COLOR

class Board:
    def __init__(self, window_size):
        self.pitch = Pitch(window_size)
        self.home = Team(HOME_COLOR, "left", "4-4-2")
        self.away = Team(AWAY_COLOR, "right", "4-4-2")
        self.home_panel = TeamPanel(self.home, self.away, 8, "HOME")
        self.away_panel = TeamPanel(self.away, self.home, window_size[0] - 8 - PANEL_WIDTH, "AWAY")
        self.dragging = None
        self.editing = None
        self.old_number = None
        self.edit_text = ""

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.stop_editing()
            if event.button == 1:
                if self.home_panel.handle_click(event.pos) or self.away_panel.handle_click(event.pos):
                    return
                self.dragging = self.player_at(event.pos[0], event.pos[1])
            elif event.button == 3:
                player = self.player_at(event.pos[0], event.pos[1])
                if player is not None:
                    self.start_editing(player)
        elif event.type == pygame.MOUSEMOTION and self.dragging is not None:
            self.dragging.x, self.dragging.y = self.pitch.to_meters(event.pos[0], event.pos[1])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = None
        elif event.type == pygame.KEYDOWN and self.editing is not None:
            self.edit_number(event)

    def player_at(self, px, py):
        player = self.away.player_at(px, py, self.pitch)
        if player is None:
            player = self.home.player_at(px, py, self.pitch)
        return player

    def draw(self, surface):
        self.pitch.draw(surface)
        self.home.draw(surface, self.pitch)
        self.away.draw(surface, self.pitch)
        self.home_panel.draw(surface)
        self.away_panel.draw(surface)

    def start_editing(self, player):
        self.editing = player
        self.old_number = player.number
        self.edit_text = ""
        player.highlighted = True

    def stop_editing(self):
        if self.editing is not None:
            self.editing.highlighted = False
            self.editing = None

    def edit_number(self, event):
        if event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
            self.stop_editing()
        elif event.key == pygame.K_ESCAPE:
            self.editing.number = self.old_number
            self.stop_editing()
        elif event.key == pygame.K_BACKSPACE:
            self.edit_text = self.edit_text[:-1]
            if self.edit_text == "":
                self.editing.number = self.old_number
            else:
                self.editing.number = int(self.edit_text)
        elif event.unicode.isdigit() and len(self.edit_text) < 2:
            self.edit_text += event.unicode
            self.editing.number = int(self.edit_text)