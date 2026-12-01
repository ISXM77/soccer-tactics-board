import math
import pygame
from pitch import Pitch
from team import Team
from ui import TeamPanel, ToolPanel, PANEL_WIDTH
from annotations import Arrow, Line, Zone
from settings import HOME_COLOR, AWAY_COLOR

MIN_ANNOTATION_LENGTH = 1   # meters; anything shorter is treated as a plain click

class Board:
    def __init__(self, window_size):
        self.pitch = Pitch(window_size)
        self.home = Team(HOME_COLOR, "left", "4-4-2")
        self.away = Team(AWAY_COLOR, "right", "4-4-2")
        right_x = window_size[0] - 8 - PANEL_WIDTH
        self.home_panel = TeamPanel(self.home, self.away, 8, "HOME")
        self.away_panel = TeamPanel(self.away, self.home, right_x, "AWAY")
        tools_y = self.home_panel.bottom + 10
        self.tool_panel = ToolPanel(8, tools_y, "TOOLS", [("move", "Move"), ("run", "Run"), ("pass", "Pass"), ("line", "Line"), ("zone", "Zone")], True)
        self.action_panel = ToolPanel(right_x, tools_y, "EDIT", [("undo", "Undo"), ("clear", "Clear")], False)
        self.dragging = None
        self.editing = None
        self.old_number = None
        self.edit_text = ""
        self.annotations = []
        self.drawing = None
        # Every player from both teams, in the order they're drawn (last = on top)
        self.draw_order = self.home.players + self.away.players

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.stop_editing()
            if event.button == 1:
                self.left_click(event.pos)
            elif event.button == 3:
                player = self.player_at(event.pos[0], event.pos[1])
                if player is not None:
                    self.bring_to_front(player)
                    self.start_editing(player)
        elif event.type == pygame.MOUSEMOTION:
            if self.dragging is not None:
                self.dragging.x, self.dragging.y = self.pitch.to_meters(event.pos[0], event.pos[1])
            elif self.drawing is not None:
                self.drawing.end = self.pitch.to_meters(event.pos[0], event.pos[1])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = None
            self.finish_drawing()
        elif event.type == pygame.KEYDOWN:
            if self.editing is not None:
                self.edit_number(event)
            elif event.key == pygame.K_z and event.mod & pygame.KMOD_CTRL:
                self.undo()

    def left_click(self, pos):
        if self.home_panel.handle_click(pos):
            self.bring_team_to_front(self.home)
            return
        if self.away_panel.handle_click(pos):
            self.bring_team_to_front(self.away)
            return
        if self.tool_panel.handle_click(pos) is not None:
            return
        action = self.action_panel.handle_click(pos)
        if action == "undo":
            self.undo()
            return
        if action == "clear":
            self.annotations = []
            return

        if self.tool_panel.selected == "move":
            self.dragging = self.player_at(pos[0], pos[1])
            if self.dragging is not None:
                self.bring_to_front(self.dragging)
        else:
            start = self.pitch.to_meters(pos[0], pos[1])
            self.drawing = self.new_annotation(self.tool_panel.selected, start)

    def new_annotation(self, tool, start):
        if tool == "run":
            return Arrow(start, start, "run")
        if tool == "pass":
            return Arrow(start, start, "pass")
        if tool == "line":
            return Line(start, start)
        return Zone(start, start)

    def finish_drawing(self):
        if self.drawing is not None:
            if math.dist(self.drawing.start, self.drawing.end) >= MIN_ANNOTATION_LENGTH:
                self.annotations.append(self.drawing)
            self.drawing = None

    def undo(self):
        if len(self.annotations) > 0:
            self.annotations.pop()

    def bring_to_front(self, player):
        self.draw_order.remove(player)
        self.draw_order.append(player)

    def bring_team_to_front(self, team):
        for player in team.players:
            self.bring_to_front(player)

    def player_at(self, px, py):
        for player in reversed(self.draw_order):
            if player.contains(px, py, self.pitch):
                return player
        return None

    def draw(self, surface):
        self.pitch.draw(surface)
        for annotation in self.annotations:
            annotation.draw(surface, self.pitch)
        if self.drawing is not None:
            self.drawing.draw(surface, self.pitch)
        for player in self.draw_order:
            player.draw(surface, self.pitch)
        self.home_panel.draw(surface)
        self.away_panel.draw(surface)
        self.tool_panel.draw(surface)
        self.action_panel.draw(surface)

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