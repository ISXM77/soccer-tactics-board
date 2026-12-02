import math
import os
import pygame
from pitch import Pitch, clamp_to_pitch
from team import Team
from icons import Ball
from ui import TeamPanel, ToolPanel, ButtonBar, PANEL_WIDTH, BUTTON_HEIGHT
from annotations import Arrow, Line, Zone, annotation_from_dict
from save_load import ask_save_path, ask_open_path, save_board, load_board, ask_png_path, export_png
from settings import APP_NAME, HOME_COLOR, AWAY_COLOR, BAR_HEIGHT, px

MIN_ANNOTATION_LENGTH = 1   # meters; anything shorter is treated as a plain click
PICTURE_MARGIN = px(30)     # grass around the pitch in an exported picture

class Board:
    def __init__(self, window_size):
        # The pitch is centered in the space above the bottom bar
        bar_top = window_size[1] - BAR_HEIGHT
        self.pitch = Pitch((window_size[0], bar_top))
        self.home = Team(HOME_COLOR, "left", "4-4-2")
        self.away = Team(AWAY_COLOR, "right", "4-4-2")
        self.ball = Ball()
        right_x = window_size[0] - px(8) - PANEL_WIDTH
        self.home_panel = TeamPanel(self.home, self.away, px(8), "HOME")
        self.away_panel = TeamPanel(self.away, self.home, right_x, "AWAY")
        tools_y = self.home_panel.bottom + px(10)
        self.tool_panel = ToolPanel(px(8), tools_y, "TOOLS", [("move", "Move"), ("run", "Run"), ("pass", "Pass"), ("line", "Line"), ("zone", "Zone")], "select")
        self.action_panel = ToolPanel(right_x, tools_y, "EDIT", [("undo", "Undo"), ("clear", "Clear")], "action", 2)
        self.file_panel = ToolPanel(right_x, self.action_panel.bottom + px(10), "FILE", [("save", "Save"), ("open", "Open")], "action", 2)
        self.label_panel = ToolPanel(right_x, self.file_panel.bottom + px(10), "LABELS", [("roles", "Role"), ("names", "Name")], "toggle", 2)

        # Bottom bar: between the side panels, below the pitch
        bar_y = bar_top + (BAR_HEIGHT - BUTTON_HEIGHT) // 2
        export_width = px(110)
        self.bottom_bar = ButtonBar(right_x - px(10) - export_width, bar_y, [("export", "Export PNG", export_width)])

        self.file_path = None
        self.export_path = None
        self.dragging = None
        self.editing = None
        self.old_number = None
        self.edit_text = ""
        self.old_name = ""
        self.edit_mode = "number"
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
                    if pygame.key.get_mods() & pygame.KMOD_SHIFT:
                        self.start_editing(player, "name")
                    else:
                        self.start_editing(player, "number")
                else:
                        self.delete_annotation(event.pos)
        elif event.type == pygame.MOUSEMOTION:
            if self.dragging is not None:
                x, y = self.pitch.to_meters(event.pos[0], event.pos[1])
                self.dragging.x, self.dragging.y = clamp_to_pitch(x, y)
                if self.dragging is not self.ball:
                    self.dragging.snap()   # a dragged player follows the mouse exactly
            elif self.drawing is not None:
                self.drawing.end = self.pitch.to_meters(event.pos[0], event.pos[1])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = None
            self.finish_drawing()
        elif event.type == pygame.KEYDOWN:
            if self.editing is not None:
                if self.edit_mode == "name":
                    self.edit_name(event)
                else:
                    self.edit_number(event)
            elif event.mod & (pygame.KMOD_CTRL | pygame.KMOD_META):
                if event.key == pygame.K_z:
                    self.undo()
                elif event.key == pygame.K_s:
                    self.save_file()
                elif event.key == pygame.K_o:
                    self.open_file()
                elif event.key == pygame.K_e:
                    self.export_picture()

    def left_click(self, pos):
        if self.home_panel.handle_click(pos):
            self.bring_team_to_front(self.home)
            return
        if self.away_panel.handle_click(pos):
            self.bring_team_to_front(self.away)
            return
        if self.tool_panel.handle_click(pos) is not None:
            return
        if self.label_panel.handle_click(pos) is not None:
            return
        action = self.action_panel.handle_click(pos)
        if action == "undo":
            self.undo()
            return
        if action == "clear":
            self.annotations = []
            return
        file_action = self.file_panel.handle_click(pos)
        if file_action == "save":
            self.save_file()
            return
        if file_action == "open":
            self.open_file()
            return
        if self.bottom_bar.handle_click(pos) == "export":
            self.export_picture()
            return

        if self.tool_panel.selected == "move":
            if self.ball.contains(pos[0], pos[1], self.pitch):
                self.dragging = self.ball
            else:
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


    def delete_annotation(self, pos):
        for annotation in reversed(self.annotations):
            if annotation.contains(pos[0], pos[1], self.pitch):
                self.annotations.remove(annotation)
                return

    def save_file(self):
        path = ask_save_path(self.file_path)
        if path and save_board(self, path):
            self.set_file_path(path)

    def open_file(self):
        path = ask_open_path(self.file_path)
        if path and load_board(self, path):
            self.set_file_path(path)

    def export_picture(self):
        # Suggest the last picture's name, or the open plan's name with .png
        suggestion = self.export_path
        if suggestion is None and self.file_path is not None:
            suggestion = os.path.splitext(self.file_path)[0] + ".png"
        path = ask_png_path(suggestion)
        if path and export_png(self.render_picture(), path):
            self.export_path = path

    def render_picture(self):
        """Draws just the pitch, players, ball, and drawings (no buttons) for exporting."""
        for player in self.draw_order:
            player.snap()   # use final positions, even if players are still gliding
        size = (self.pitch.PITCH_W + 2 * PICTURE_MARGIN, self.pitch.PITCH_H + 2 * PICTURE_MARGIN)
        picture = pygame.Surface(size, 0, 24)
        self.draw_scene(picture, Pitch(size))
        return picture

    def set_file_path(self, path):
        self.file_path = path
        pygame.display.set_caption(APP_NAME + " - " + os.path.basename(path))

    def to_dict(self):
        annotations = []
        for annotation in self.annotations:
            annotations.append(annotation.to_dict())
        return {
            "version": 1,
            "home": self.home.to_dict(),
            "away": self.away.to_dict(),
            "ball": self.ball.to_dict(),
            "annotations": annotations
        }

    def load_dict(self, data):
        self.stop_editing()
        self.dragging = None
        self.drawing = None
        self.home.load_dict(data["home"])
        self.away.load_dict(data["away"])

        if "ball" in data:
            self.ball.load_dict(data["ball"])
        else:
            self.ball = Ball()

        annotations = []
        for annotation_data in data["annotations"]:
            annotations.append(annotation_from_dict(annotation_data))
        self.annotations = annotations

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

    def update(self, dt):
        for player in self.draw_order:
            player.update(dt)

    def draw(self, surface):
        self.draw_scene(surface, self.pitch)
        self.draw_ui(surface)

    def draw_scene(self, surface, pitch):
        """The pitch and everything on it. Also used for exported pictures."""
        pitch.draw(surface)
        for annotation in self.annotations:
            annotation.draw(surface, pitch)
        if self.drawing is not None:
            self.drawing.draw(surface, pitch)
        show_roles = self.label_panel.is_on("roles")
        show_names = self.label_panel.is_on("names")
        for player in self.draw_order:
            # Always show the name of the player whose name is being typed
            typing_name = player is self.editing and self.edit_mode == "name"
            player.draw(surface, pitch, show_roles, show_names or typing_name)
        self.ball.draw(surface, pitch)

    def draw_ui(self, surface):
        """All the buttons around the pitch."""
        self.home_panel.draw(surface)
        self.away_panel.draw(surface)
        self.tool_panel.draw(surface)
        self.action_panel.draw(surface)
        self.file_panel.draw(surface)
        self.label_panel.draw(surface)
        self.bottom_bar.draw(surface)

    def start_editing(self, player, mode):
        self.editing = player
        self.edit_mode = mode
        self.old_number = player.number
        self.old_name = player.name

        if mode == "name":
            self.edit_text = player.name
        else:
            self.edit_text = ""
        player.highlighted = True

    def stop_editing(self):
        if self.editing is not None:
            self.editing.highlighted = False
            self.editing = None
            self.edit_text = ""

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

    def edit_name(self, event):
        if event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
            self.editing.name = self.edit_text
            self.stop_editing()

        elif event.key == pygame.K_ESCAPE:
            self.editing.name = self.old_name
            self.stop_editing()
        
        elif event.key == pygame.K_BACKSPACE:
            self.edit_text = self.edit_text[:-1]
            self.editing.name = self.edit_text

        elif event.unicode.isprintable():
            if len(self.edit_text) < 20:
                self.edit_text += event.unicode
                self.editing.name = self.edit_text