import pygame
from formations import FORMATIONS
from settings import WHITE, TEAM_COLORS, px

BUTTON_COLOR = (40, 40, 40)

# Sizes (designed at 1280x720, scaled with px())
PANEL_WIDTH = px(80)
BUTTON_HEIGHT = px(26)
BUTTON_STEP = px(30)        # one button plus the gap below it
SWATCH_SIZE = px(24)
SWATCH_STEP = px(28)
GAP = px(4)                 # gap between side-by-side buttons
CORNER = px(4)              # rounded-corner radius
BORDER = px(2)              # outline width of a selected button
TITLE_HEIGHT = px(24)       # space for a panel's title above its buttons
FONT_SIZE = px(22)
SMALL_FONT_SIZE = px(18)

def draw_label(surface, font, label, color, rect):
    """Centers text in a button. Left/right uses the letters' actual pixels;
    up/down uses the capital letters, so a y or p hanging below the line
    doesn't push the whole word up."""
    text = font.render(label, True, color)
    ink = text.get_bounding_rect()
    caps = font.render("H", True, color).get_bounding_rect()
    surface.blit(text, (rect.centerx - ink.centerx, rect.centery - caps.centery))


class TeamPanel:
    def __init__(self, team, other_team, x, title):
        self.team = team
        self.other_team = other_team
        self.x = x
        self.title = title
        self.font = pygame.font.Font(None, FONT_SIZE)

        self.formation_buttons = []
        y = px(40)
        for name in FORMATIONS:
            self.formation_buttons.append((pygame.Rect(x, y, PANEL_WIDTH, BUTTON_HEIGHT), name))
            y += BUTTON_STEP

        self.color_buttons = []
        y += px(20)
        for i in range(len(TEAM_COLORS)):
            rect = pygame.Rect(x + (i % 3) * SWATCH_STEP, y + (i // 3) * SWATCH_STEP, SWATCH_SIZE, SWATCH_SIZE)
            self.color_buttons.append((rect, TEAM_COLORS[i]))

        # Attack / Neutral / Defend buttons below the color swatches
        self.phase_buttons = []
        color_rows = (len(TEAM_COLORS) + 2) // 3
        y += color_rows * SWATCH_STEP + px(10)
        for phase, label in [("attacking", "Attack"), ("neutral", "Neutral"), ("defensive", "Defend")]:
            self.phase_buttons.append((pygame.Rect(x, y, PANEL_WIDTH, BUTTON_HEIGHT), phase, label))
            y += BUTTON_STEP
        self.bottom = y

    def handle_click(self, pos):

        for rect, name in self.formation_buttons:
            if rect.collidepoint(pos):
                self.team.apply_formation(name)
                return True
        for rect, color in self.color_buttons:
            if rect.collidepoint(pos):
                if color != self.other_team.color:
                    self.team.set_color(color)
                return True
        for rect, phase, label in self.phase_buttons:
            if rect.collidepoint(pos):
                self.team.set_phase(phase)
                return True
        return False

    def draw(self, surface):
        title = self.font.render(self.title, True, WHITE)
        surface.blit(title, (self.x, px(16)))

        for rect, name in self.formation_buttons:
            self._draw_button(surface, rect, name, name == self.team.formation)

        for rect, phase, label in self.phase_buttons:
            self._draw_button(surface, rect, label, phase == self.team.phase)

        for rect, color in self.color_buttons:
            pygame.draw.rect(surface, color, rect, border_radius = CORNER)
            if color == self.team.color:
                pygame.draw.rect(surface, WHITE, rect, BORDER, border_radius = CORNER)
            elif color == self.other_team.color:
                inner = rect.inflate(-px(10), -px(10))
                pygame.draw.line(surface, WHITE, inner.topleft, inner.bottomright, BORDER)
                pygame.draw.line(surface, WHITE, inner.bottomleft, inner.topright, BORDER)

    def _draw_button(self, surface, rect, label, selected):
        if selected:
            pygame.draw.rect(surface, self.team.color, rect, border_radius = CORNER)
            pygame.draw.rect(surface, WHITE, rect, BORDER, border_radius = CORNER)
        else:
            pygame.draw.rect(surface, BUTTON_COLOR, rect, border_radius = CORNER)
        draw_label(surface, self.font, label, WHITE, rect)


TOOL_SELECTED_COLOR = (90, 90, 90)


DISABLED_TEXT = (110, 110, 110)


class ButtonBar:
    """A row of buttons and text, used for the bar along the bottom of the screen."""

    def __init__(self, x, y, items):
        # items is a list of (kind, name, label, width), left to right.
        # kind is "button" or "text". A button labeled "<" or ">" is drawn as an arrow
        # (a drawn triangle looks the same on every computer, unlike arrow characters).
        self.font = pygame.font.Font(None, FONT_SIZE)
        self.items = []
        for kind, name, label, width in items:
            self.items.append({"kind": kind, "name": name, "label": label,
                               "rect": pygame.Rect(x, y, width, BUTTON_HEIGHT)})
            x += width + GAP
        self.disabled = set()   # names of buttons that are grayed out

    @staticmethod
    def total_width(items):
        """How wide a bar with these items will be (handy for centering it)."""
        width = 0
        for kind, name, label, item_width in items:
            width += item_width
        return width + GAP * (len(items) - 1)

    def set_label(self, name, label):
        for item in self.items:
            if item["name"] == name:
                item["label"] = label

    def set_enabled(self, name, enabled):
        if enabled:
            self.disabled.discard(name)
        else:
            self.disabled.add(name)

    def handle_click(self, pos):
        """Returns the name of the button that was clicked, or None."""
        for item in self.items:
            if item["kind"] == "button" and item["rect"].collidepoint(pos):
                if item["name"] in self.disabled:
                    return None
                return item["name"]
        return None

    def draw(self, surface):
        for item in self.items:
            rect = item["rect"]
            color = WHITE
            if item["name"] in self.disabled:
                color = DISABLED_TEXT
            if item["kind"] == "button":
                pygame.draw.rect(surface, BUTTON_COLOR, rect, border_radius = CORNER)
            if item["label"] in ("<", ">"):
                size = BUTTON_HEIGHT // 4
                cx, cy = rect.center
                if item["label"] == "<":
                    points = [(cx - size, cy), (cx + size, cy - size), (cx + size, cy + size)]
                else:
                    points = [(cx + size, cy), (cx - size, cy - size), (cx - size, cy + size)]
                pygame.draw.polygon(surface, color, points)
            elif item["label"]:
                draw_label(surface, self.font, item["label"], color, rect)


class ToolPanel:
    def __init__(self, x, y, title, buttons, mode, columns = 1):
        # buttons is a list of (name, label) pairs, e.g. ("run", "Run")
        # mode is "select" (one button stays selected, like the drawing tools),
        # "action" (buttons just report the click), or "toggle" (each button turns on and off)
        self.x = x
        self.y = y
        self.title = title
        self.mode = mode
        self.font = pygame.font.Font(None, FONT_SIZE)
        self.button_font = self.font
        if columns > 1:
            self.button_font = pygame.font.Font(None, SMALL_FONT_SIZE)   # narrower buttons need smaller text

        self.selected = None
        if mode == "select":
            self.selected = buttons[0][0]
        self.active = set()        # toggle buttons that are currently on
        if mode == "toggle":
            for name, label in buttons:
                self.active.add(name)

        # Lay the buttons out in a grid, filling each row left to right
        width = (PANEL_WIDTH - GAP * (columns - 1)) // columns
        self.buttons = []
        for i in range(len(buttons)):
            name, label = buttons[i]
            column = i % columns
            row = i // columns
            rect = pygame.Rect(x + column * (width + GAP), y + TITLE_HEIGHT + row * BUTTON_STEP, width, BUTTON_HEIGHT)
            self.buttons.append((rect, name, label))
        rows = (len(buttons) + columns - 1) // columns
        self.bottom = y + TITLE_HEIGHT + rows * BUTTON_STEP

    def handle_click(self, pos):
        """Returns the name of the button that was clicked, or None."""
        for rect, name, label in self.buttons:
            if rect.collidepoint(pos):
                if self.mode == "select":
                    self.selected = name
                elif self.mode == "toggle":
                    if name in self.active:
                        self.active.remove(name)
                    else:
                        self.active.add(name)
                return name
        return None

    def is_on(self, name):
        return name in self.active

    def draw(self, surface):
        title = self.font.render(self.title, True, WHITE)
        surface.blit(title, (self.x, self.y))

        for rect, name, label in self.buttons:
            if name == self.selected or name in self.active:
                pygame.draw.rect(surface, TOOL_SELECTED_COLOR, rect, border_radius = CORNER)
                pygame.draw.rect(surface, WHITE, rect, BORDER, border_radius = CORNER)
            else:
                pygame.draw.rect(surface, BUTTON_COLOR, rect, border_radius = CORNER)
            draw_label(surface, self.button_font, label, WHITE, rect)