import pygame
from formations import FORMATIONS
from settings import WHITE, TEAM_COLORS

PANEL_WIDTH = 80
BUTTON_COLOR = (40, 40, 40)

class TeamPanel:
    def __init__(self, team, other_team, x, title):
        self.team = team
        self.other_team = other_team
        self.x = x
        self.title = title
        self.font = pygame.font.Font(None, 22)


        self.formation_buttons = []
        y = 40
        for name in FORMATIONS:
            self.formation_buttons.append((pygame.Rect(x, y, PANEL_WIDTH, 26), name))
            y += 30

        self.color_buttons = []
        y += 20
        for i in range(len(TEAM_COLORS)):
            rect = pygame.Rect(x + (i % 3) * 28, y + (i // 3) * 28, 24, 24)
            self.color_buttons.append((rect, TEAM_COLORS[i]))

        # Attack / Neutral / Defend buttons below the color swatches
        self.phase_buttons = []
        color_rows = (len(TEAM_COLORS) + 2) // 3
        y += color_rows * 28 + 10
        for phase, label in [("attacking", "Attack"), ("neutral", "Neutral"), ("defensive", "Defend")]:
            self.phase_buttons.append((pygame.Rect(x, y, PANEL_WIDTH, 26), phase, label))
            y += 30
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
        surface.blit(title, (self.x, 16))

        for rect, name in self.formation_buttons:
            self._draw_button(surface, rect, name, name == self.team.formation)

        for rect, phase, label in self.phase_buttons:
            self._draw_button(surface, rect, label, phase == self.team.phase)

        for rect, color in self.color_buttons:
            pygame.draw.rect(surface, color, rect, border_radius = 4)
            if color == self.team.color:
                pygame.draw.rect(surface, WHITE, rect, 2, border_radius = 4)
            elif color == self.other_team.color:

                inner = rect.inflate(-10, -10)
                pygame.draw.line(surface, WHITE, inner.topleft, inner.bottomright, 2)
                pygame.draw.line(surface, WHITE, inner.bottomleft, inner.topright, 2)

    def _draw_button(self, surface, rect, label, selected):
        if selected:
            pygame.draw.rect(surface, self.team.color, rect, border_radius = 4)
            pygame.draw.rect(surface, WHITE, rect, 2, border_radius = 4)
        else:
            pygame.draw.rect(surface, BUTTON_COLOR, rect, border_radius = 4)
        text = self.font.render(label, True, WHITE)
        ink = text.get_bounding_rect()
        surface.blit(text, (rect.centerx - ink.centerx, rect.centery - ink.centery))


TOOL_SELECTED_COLOR = (90, 90, 90)


class ToolPanel:
    def __init__(self, x, y, title, buttons, mode, columns = 1):
        # buttons is a list of (name, label) pairs, e.g. ("run", "Run")
        # mode is "select" (one button stays selected, like the drawing tools),
        # "action" (buttons just report the click), or "toggle" (each button turns on and off)
        self.x = x
        self.y = y
        self.title = title
        self.mode = mode
        self.font = pygame.font.Font(None, 22)
        self.button_font = self.font
        if columns > 1:
            self.button_font = pygame.font.Font(None, 18)   # narrower buttons need smaller text

        self.selected = None
        if mode == "select":
            self.selected = buttons[0][0]
        self.active = set()        # toggle buttons that are currently on
        if mode == "toggle":
            for name, label in buttons:
                self.active.add(name)

        # Lay the buttons out in a grid, filling each row left to right
        width = (PANEL_WIDTH - 4 * (columns - 1)) // columns
        self.buttons = []
        for i in range(len(buttons)):
            name, label = buttons[i]
            column = i % columns
            row = i // columns
            rect = pygame.Rect(x + column * (width + 4), y + 24 + row * 30, width, 26)
            self.buttons.append((rect, name, label))
        rows = (len(buttons) + columns - 1) // columns
        self.bottom = y + 24 + rows * 30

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
                pygame.draw.rect(surface, TOOL_SELECTED_COLOR, rect, border_radius = 4)
                pygame.draw.rect(surface, WHITE, rect, 2, border_radius = 4)
            else:
                pygame.draw.rect(surface, BUTTON_COLOR, rect, border_radius = 4)
            text = self.button_font.render(label, True, WHITE)
            ink = text.get_bounding_rect()
            surface.blit(text, (rect.centerx - ink.centerx, rect.centery - ink.centery))