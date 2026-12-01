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
        return False

    def draw(self, surface):
        title = self.font.render(self.title, True, WHITE)
        surface.blit(title, (self.x, 16))

        for rect, name in self.formation_buttons:
            if name == self.team.formation:
                pygame.draw.rect(surface, self.team.color, rect, border_radius = 4)
                pygame.draw.rect(surface, WHITE, rect, 2, border_radius = 4)
            else:
                pygame.draw.rect(surface, BUTTON_COLOR, rect, border_radius = 4)
            text = self.font.render(name, True, WHITE)
            ink = text.get_bounding_rect()
            surface.blit(text, (rect.centerx - ink.centerx, rect.centery - ink.centery))

        for rect, color in self.color_buttons:
            pygame.draw.rect(surface, color, rect, border_radius = 4)
            if color == self.team.color:
                pygame.draw.rect(surface, WHITE, rect, 2, border_radius = 4)
            elif color == self.other_team.color:

                inner = rect.inflate(-10, -10)
                pygame.draw.line(surface, WHITE, inner.topleft, inner.bottomright, 2)
                pygame.draw.line(surface, WHITE, inner.bottomleft, inner.topright, 2)

TOOL_SELECTED_COLOR = (90, 90, 90)


class ToolPanel:
    def __init__(self, x, y, title, buttons, selectable):
        # buttons is a list of (name, label) pairs, e.g. ("run", "Run")
        self.x = x
        self.y = y
        self.title = title
        self.selectable = selectable
        self.font = pygame.font.Font(None, 22)
        self.selected = None
        if selectable:
            self.selected = buttons[0][0]

        self.buttons = []
        button_y = y + 24
        for name, label in buttons:
            self.buttons.append((pygame.Rect(x, button_y, PANEL_WIDTH, 26), name, label))
            button_y += 30

    def handle_click(self, pos):
        """Returns the name of the button that was clicked, or None."""
        for rect, name, label in self.buttons:
            if rect.collidepoint(pos):
                if self.selectable:
                    self.selected = name
                return name
        return None

    def draw(self, surface):
        title = self.font.render(self.title, True, WHITE)
        surface.blit(title, (self.x, self.y))

        for rect, name, label in self.buttons:
            if name == self.selected:
                pygame.draw.rect(surface, TOOL_SELECTED_COLOR, rect, border_radius = 4)
                pygame.draw.rect(surface, WHITE, rect, 2, border_radius = 4)
            else:
                pygame.draw.rect(surface, BUTTON_COLOR, rect, border_radius = 4)
            text = self.font.render(label, True, WHITE)
            ink = text.get_bounding_rect()
            surface.blit(text, (rect.centerx - ink.centerx, rect.centery - ink.centery))