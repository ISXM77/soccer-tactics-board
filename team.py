from player import Player
from formations import FORMATIONS
from settings import PITCH_LENGTH, PITCH_WIDTH

class Team:
    def __init__(self, color, side, formation = "4-4-2"):
        self.color = color
        self.side = side
        self.players = []
        for i in range(11):
            self.players.append(Player(i + 1, color))
        self.apply_formation(formation)

    def apply_formation(self, name):
        self.formation = name
        positions = FORMATIONS[name]
        for i in range(11):
            x, y = positions[i]
            if self.side == "right":
                x = PITCH_LENGTH - x
                y = PITCH_WIDTH - y
            self.players[i].x = x
            self.players[i].y = y

    def draw(self, surface, pitch):
        for player in self.players:
            player.draw(surface, pitch)

    def player_at(self, px, py, pitch):
        for player in reversed(self.players):
            if player.contains(px, py, pitch):
                return player
        return None

    def set_color(self, color):
        self.color = color
        for player in self.players:
            player.color = color