"""The help screen: every control, listed over the board.

It opens with the ? button at the left end of the bottom bar, or the ? or F1 key.
Any click or key press closes it.
"""
import sys
import pygame
from settings import APP_NAME, WHITE, YELLOW, px
from ui import CORNER, BORDER

# Mac keyboards use Cmd where Windows uses Ctrl, and macOS keeps F11 for itself
ON_MAC = sys.platform == "darwin"
MOD = "Cmd" if ON_MAC else "Ctrl"
FULLSCREEN_KEYS = "Cmd+F" if ON_MAC else "F11  or  Ctrl+F"

# Each column is a list of sections: (heading, [(what to press, what it does), ...])
LEFT_COLUMN = [
    ("PLAYERS AND BALL", [
        ("Drag (Move tool)", "Move a player or the ball"),
        ("Formation buttons", "Put a team in that formation"),
        ("Attack / Neutral / Defend", "Move the whole team up or back"),
        ("Color squares", "Change a team's color"),
        ("Right-click a player", "Type a new number, then Enter"),
        ("Shift + right-click", "Type a player's name, then Enter"),
        ("Esc", "Cancel typing a number or name"),
        ("Role / Name", "Show or hide the labels"),
    ]),
    ("DRAWING", [
        ("Run / Pass", "Solid arrow / dashed arrow"),
        ("Line / Zone", "Straight line / shaded circle"),
        ("Drag on the pitch", "Draw with the selected tool"),
        ("Right-click a drawing", "Delete it"),
        ("Undo  or  " + MOD + "+Z", "Remove the last drawing"),
        ("Clear", "Remove every drawing in this frame"),
    ]),
]

RIGHT_COLUMN = [
    ("FRAMES", [
        ("Add", "Copy this frame (without drawings)"),
        ("", "and make it the next step"),
        ("Delete", "Remove this frame"),
        ("< >  or  Left / Right", "Go to the previous or next frame"),
        ("Play  or  Space", "Step through every frame"),
        ("Click anywhere", "Stop playing"),
    ]),
    ("FILES", [
        ("Save  or  " + MOD + "+S", "Save the plan with all its frames"),
        ("Open  or  " + MOD + "+O", "Open a saved plan"),
        ("Export PNG  or  " + MOD + "+E", "Save a picture of this frame"),
    ]),
    ("WINDOW", [
        (FULLSCREEN_KEYS, "Fullscreen on or off"),
        ("?  or  F1", "Show or hide this help"),
    ]),
]

TITLE = "How to use the " + APP_NAME
FOOTER = "Click anywhere or press any key to close"
MAC_NOTE = "On a Mac trackpad, right-click by clicking with two fingers."

TITLE_FONT_SIZE = px(30)
TEXT_FONT_SIZE = px(19)
LINE_STEP = px(22)          # one row of text plus the space below it
SECTION_GAP = px(12)        # extra space above each section heading
PADDING = px(26)            # space inside the panel's edge
COLUMN_GAP = px(40)         # space between the two columns
KEY_GAP = px(16)            # space between a key and what it does
DIM_ALPHA = 160             # how much the board behind the help is darkened (0-255)
PANEL_COLOR = (28, 28, 28)
ACTION_COLOR = (190, 190, 190)
NOTE_COLOR = (150, 150, 150)


class HelpOverlay:
    def __init__(self, canvas_size, center):
        self.visible = False
        self.title_font = pygame.font.Font(None, TITLE_FONT_SIZE)
        self.text_font = pygame.font.Font(None, TEXT_FONT_SIZE)
        self.heading_font = pygame.font.Font(None, TEXT_FONT_SIZE)
        self.heading_font.set_bold(True)

        # All the text is rendered once here. Each frame just copies it onto the screen.
        # self.pieces holds (text surface, x, y), with x and y measured from the panel's corner.
        self.pieces = []
        title = self.title_font.render(TITLE, True, WHITE)
        self.pieces.append((title, PADDING, PADDING))
        top = PADDING + title.get_height() + px(14)

        left_pieces, left_width, left_height = self.layout_column(LEFT_COLUMN)
        right_pieces, right_width, right_height = self.layout_column(RIGHT_COLUMN)
        right_x = PADDING + left_width + COLUMN_GAP
        for text, x, y in left_pieces:
            self.pieces.append((text, PADDING + x, top + y))
        for text, x, y in right_pieces:
            self.pieces.append((text, right_x + x, top + y))

        bottom = top + max(left_height, right_height) + px(10)
        notes = []
        if ON_MAC:
            notes.append(MAC_NOTE)
        notes.append(FOOTER)
        for note in notes:
            note_text = self.text_font.render(note, True, NOTE_COLOR)
            self.pieces.append((note_text, PADDING, bottom))
            bottom += LINE_STEP

        width = max(right_x + right_width, PADDING + title.get_width()) + PADDING
        height = bottom + PADDING - (LINE_STEP - self.text_font.get_height())
        self.rect = pygame.Rect(0, 0, width, height)
        self.rect.center = center

        # A see-through black layer that darkens the board behind the help.
        # It has no alpha channel of its own (same format as the canvas), which keeps it fast.
        self.dim = pygame.Surface(canvas_size, 0, 32, (0xFF0000, 0x00FF00, 0x0000FF, 0))
        self.dim.fill((0, 0, 0))
        self.dim.set_alpha(DIM_ALPHA)

    def layout_column(self, sections):
        """Renders one column of sections. Returns its pieces (text, x, y), its width, and its height."""
        # Every "what it does" lines up just right of the widest key in the column
        key_width = 0
        for heading, rows in sections:
            for key, action in rows:
                key_width = max(key_width, self.text_font.size(key)[0])

        pieces = []
        width = 0
        y = 0
        for i in range(len(sections)):
            heading, rows = sections[i]
            if i > 0:
                y += SECTION_GAP
            pieces.append((self.heading_font.render(heading, True, YELLOW), 0, y))
            y += LINE_STEP
            for key, action in rows:
                if key:
                    pieces.append((self.text_font.render(key, True, WHITE), 0, y))
                action_text = self.text_font.render(action, True, ACTION_COLOR)
                pieces.append((action_text, key_width + KEY_GAP, y))
                width = max(width, key_width + KEY_GAP + action_text.get_width())
                y += LINE_STEP
        return pieces, width, y

    def open(self):
        self.visible = True

    def handle_event(self, event):
        """While the help is showing it takes every event, so nothing reaches the board.
        A click or key press closes it. Returns True if the event was used up here."""
        if not self.visible:
            return False
        if event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.KEYDOWN:
            self.visible = False
        return True

    def draw(self, surface):
        if not self.visible:
            return
        surface.blit(self.dim, (0, 0))
        pygame.draw.rect(surface, PANEL_COLOR, self.rect, border_radius = CORNER * 2)
        pygame.draw.rect(surface, WHITE, self.rect, BORDER, border_radius = CORNER * 2)
        for text, x, y in self.pieces:
            surface.blit(text, (self.rect.x + x, self.rect.y + y))