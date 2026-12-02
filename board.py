import math
import os
import pygame
from pitch import Pitch, clamp_to_pitch
from team import Team
from icons import Ball
from ui import TeamPanel, ToolPanel, ButtonBar, PANEL_WIDTH, BUTTON_HEIGHT
from annotations import Arrow, Line, Zone
from frames import frame_to_dict, frame_from_dict, upgrade_v1
from help_screen import HelpOverlay
from save_load import ask_save_path, ask_open_path, save_board, load_board, ask_png_path, export_png
from settings import APP_NAME, HOME_COLOR, AWAY_COLOR, BAR_HEIGHT, FADE_TIME, FRAME_HOLD, LINE_WIDTH, px

MIN_ANNOTATION_LENGTH = 1   # meters; anything shorter is treated as a plain click
PICTURE_MARGIN = px(30)     # grass around the pitch in an exported picture
FADE_PADDING = px(30)       # extra room around drawings while they fade (arrowheads, line width)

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

        # Bottom bar, below the pitch: frame controls in the middle, Export PNG on the right
        bar_y = bar_top + (BAR_HEIGHT - BUTTON_HEIGHT) // 2
        frame_items = [
            ("button", "prev", "<", px(30)),
            ("text", "counter", "", px(96)),
            ("button", "next", ">", px(30)),
            ("text", "spacer", "", px(8)),
            ("button", "add", "Add", px(46)),
            ("button", "delete", "Delete", px(60)),
            ("button", "play", "Play", px(46)),
        ]
        frame_bar_x = self.pitch.CENTER[0] - ButtonBar.total_width(frame_items) // 2
        self.frame_bar = ButtonBar(frame_bar_x, bar_y, frame_items)
        # ? under the pitch's left corner and Export PNG under its right corner
        # (lined up with the outside edge of the white lines)
        edge = LINE_WIDTH // 2
        self.help_bar = ButtonBar(self.pitch.LEFT - edge, bar_y, [("button", "help", "?", BUTTON_HEIGHT)])
        export_width = px(110)
        self.export_bar = ButtonBar(self.pitch.RIGHT + edge + 1 - export_width, bar_y, [("button", "export", "Export PNG", export_width)])
        self.help = HelpOverlay(window_size, self.pitch.CENTER)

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

        # Frames. Each one stores its own player spots, ball, formations, phases, and drawings
        # (see frames.py). The frame on screen lives in the normal objects (the teams, the ball,
        # and self.annotations), and is copied back into self.frames when we leave it or save.
        self.frames = [self.capture_frame()]
        self.current = 0             # index of the frame on screen
        self.playing = False
        self.play_timer = 0          # seconds spent on the current frame while playing
        self.fading_out = []         # the previous frame's drawings, fading away
        self.fade = 1                # 0 to 1 while drawings swap (1 = no fade happening)
        self.fade_layer = None       # see-through surface used to draw fading drawings

    def handle_event(self, event):
        if self.help.handle_event(event):
            return   # the help screen is showing, and it takes every click and key
        if event.type == pygame.MOUSEBUTTONDOWN:
            was_playing = self.playing
            self.playing = False     # any click stops playback (the Play button can restart it)
            self.stop_editing()
            if event.button == 1:
                self.left_click(event.pos, was_playing)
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
                self.dragging.snap()   # whatever is dragged follows the mouse exactly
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
            elif event.key == pygame.K_F1 or event.unicode == "?":
                self.open_help()
            elif event.key == pygame.K_LEFT:
                self.playing = False
                self.go_to_frame(self.current - 1)
            elif event.key == pygame.K_RIGHT:
                self.playing = False
                self.go_to_frame(self.current + 1)
            elif event.key == pygame.K_SPACE:
                self.toggle_play(self.playing)

    def left_click(self, pos, was_playing = False):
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
        self.update_frame_bar()   # make sure grayed-out buttons match the current frame
        frame_action = self.frame_bar.handle_click(pos)
        if frame_action == "prev":
            self.go_to_frame(self.current - 1)
            return
        if frame_action == "next":
            self.go_to_frame(self.current + 1)
            return
        if frame_action == "add":
            self.add_frame()
            return
        if frame_action == "delete":
            self.delete_frame()
            return
        if frame_action == "play":
            self.toggle_play(was_playing)
            return
        if self.export_bar.handle_click(pos) == "export":
            self.export_picture()
            return
        if self.help_bar.handle_click(pos) == "help":
            self.open_help()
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

    def open_help(self):
        """Stops anything in progress and shows the help screen."""
        self.playing = False
        self.stop_editing()
        self.dragging = None
        self.drawing = None
        self.help.open()

    # ---------- Frames ----------

    def capture_frame(self):
        """A snapshot of everything on the board that can differ between frames."""
        return {
            "home": self.home.frame_state(),
            "away": self.away.frame_state(),
            "ball": [self.ball.x, self.ball.y],
            "annotations": list(self.annotations),
        }

    def restore_frame(self, frame):
        """Puts a frame on the board. Players and the ball glide to their new spots."""
        self.home.load_frame_state(frame["home"])
        self.away.load_frame_state(frame["away"])
        self.ball.x, self.ball.y = frame["ball"]
        self.annotations = list(frame["annotations"])

    def start_frame_change(self):
        """Stops anything in progress and starts the current drawings fading out."""
        self.stop_editing()
        self.dragging = None
        self.drawing = None
        self.fading_out = self.annotations
        self.fade = 0

    def go_to_frame(self, index):
        if index < 0 or index >= len(self.frames) or index == self.current:
            return
        self.frames[self.current] = self.capture_frame()
        self.start_frame_change()
        self.current = index
        self.restore_frame(self.frames[index])

    def add_frame(self):
        """Copies the current frame (without its drawings), inserts it next, and moves to it."""
        self.frames[self.current] = self.capture_frame()
        new_frame = self.capture_frame()
        new_frame["annotations"] = []
        self.frames.insert(self.current + 1, new_frame)
        self.start_frame_change()
        self.current += 1
        self.restore_frame(new_frame)

    def delete_frame(self):
        """Removes the current frame and shows the one before it. The last frame can't be deleted."""
        if len(self.frames) == 1:
            return
        self.start_frame_change()
        self.frames.pop(self.current)
        self.current = max(0, self.current - 1)
        self.restore_frame(self.frames[self.current])

    def toggle_play(self, was_playing):
        """Play steps forward through the frames; starts from the first frame if on the last one."""
        if was_playing or len(self.frames) == 1:
            self.playing = False
            return
        if self.current == len(self.frames) - 1:
            self.go_to_frame(0)
        else:
            self.go_to_frame(self.current + 1)
        self.playing = self.current < len(self.frames) - 1
        self.play_timer = 0

    def update_frame_bar(self):
        last = len(self.frames) - 1
        self.frame_bar.set_label("counter", "Frame " + str(self.current + 1) + " / " + str(last + 1))
        self.frame_bar.set_enabled("prev", self.current > 0)
        self.frame_bar.set_enabled("next", self.current < last)
        self.frame_bar.set_enabled("delete", last > 0)
        self.frame_bar.set_enabled("play", last > 0)
        if self.playing:
            self.frame_bar.set_label("play", "Stop")
        else:
            self.frame_bar.set_label("play", "Play")

    # ---------- Files ----------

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
        self.ball.snap()
        self.fade = 1       # and the frame's own drawings, fully faded in
        size = (self.pitch.PITCH_W + 2 * PICTURE_MARGIN, self.pitch.PITCH_H + 2 * PICTURE_MARGIN)
        picture = pygame.Surface(size, 0, 24)   # 24-bit = no transparency, so text can't punch holes in the PNG
        self.draw_scene(picture, Pitch(size))
        return picture

    def set_file_path(self, path):
        self.file_path = path
        pygame.display.set_caption(APP_NAME + " - " + os.path.basename(path))

    def to_dict(self):
        self.frames[self.current] = self.capture_frame()   # include changes to the frame on screen
        frames = []
        for frame in self.frames:
            frames.append(frame_to_dict(frame))
        return {
            "version": 2,
            "home": self.home.to_dict(),
            "away": self.away.to_dict(),
            "frames": frames,
            "current_frame": self.current
        }

    def load_dict(self, data):
        if data.get("version", 1) < 2:
            data = upgrade_v1(data)   # older files have one setup and no frames
        frames = []
        for frame_data in data["frames"]:
            frames.append(frame_from_dict(frame_data))   # raises an error if a frame is broken
        if len(frames) == 0:
            raise ValueError("a game plan needs at least one frame")
        self.home.load_dict(data["home"])
        self.away.load_dict(data["away"])
        self.start_frame_change()
        self.playing = False
        self.frames = frames
        self.current = min(max(int(data.get("current_frame", 0)), 0), len(frames) - 1)
        self.restore_frame(self.frames[self.current])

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
        self.ball.update(dt)
        if self.fade < 1:
            self.fade = min(1, self.fade + dt / FADE_TIME)
        if self.playing:
            self.play_timer += dt
            if self.play_timer >= FRAME_HOLD:
                self.play_timer = 0
                self.go_to_frame(self.current + 1)
                if self.current == len(self.frames) - 1:
                    self.playing = False   # stop once the last frame is showing

    def draw(self, surface):
        self.draw_scene(surface, self.pitch)
        self.draw_ui(surface)
        self.help.draw(surface)   # on top of everything (only while it's open)

    def draw_scene(self, surface, pitch):
        """The pitch and everything on it. Also used for exported pictures."""
        pitch.draw(surface)
        # While changing frames, the old drawings fade out, then the new ones fade in.
        # (One after the other, so only one see-through layer is drawn at a time.)
        if self.fade < 0.5:
            self.draw_faded(surface, pitch, self.fading_out, 1 - self.fade * 2)
        elif self.fade < 1:
            self.draw_faded(surface, pitch, self.annotations, (self.fade - 0.5) * 2)
        else:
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

    def draw_faded(self, surface, pitch, annotations, opacity):
        """Draws annotations partly see-through (opacity 0 = invisible, 1 = solid)."""
        if self.fade_layer is None or self.fade_layer.get_size() != surface.get_size():
            self.fade_layer = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        self.fade_layer.fill((0, 0, 0, 0))
        for annotation in annotations:
            annotation.draw(self.fade_layer, pitch)
        self.fade_layer.set_alpha(round(255 * opacity))
        # Blending a see-through layer is slow (about 6 ms for the whole canvas),
        # so only blend the part that actually has drawings on it.
        area = self.drawn_area(annotations, pitch, surface).clip(surface.get_rect())
        surface.blit(self.fade_layer, area.topleft, area)

    def drawn_area(self, annotations, pitch, surface):
        """A box around all the annotations. Every drawing goes from start to end
        (a zone is a circle around start), so a circle around start that reaches
        end covers it, with some padding for arrowheads and line width."""
        area = None
        for annotation in annotations:
            if not hasattr(annotation, "start") or not hasattr(annotation, "end"):
                return surface.get_rect()      # unknown drawing type: play it safe
            sx, sy = pitch.to_screen(annotation.start[0], annotation.start[1])
            ex, ey = pitch.to_screen(annotation.end[0], annotation.end[1])
            reach = int(math.dist((sx, sy), (ex, ey))) + FADE_PADDING
            box = pygame.Rect(int(sx) - reach, int(sy) - reach, reach * 2, reach * 2)
            area = box if area is None else area.union(box)
        if area is None:
            return pygame.Rect(0, 0, 0, 0)
        return area

    def draw_ui(self, surface):
        """All the buttons around the pitch."""
        self.home_panel.draw(surface)
        self.away_panel.draw(surface)
        self.tool_panel.draw(surface)
        self.action_panel.draw(surface)
        self.file_panel.draw(surface)
        self.label_panel.draw(surface)
        self.update_frame_bar()
        self.frame_bar.draw(surface)
        self.export_bar.draw(surface)
        self.help_bar.draw(surface)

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