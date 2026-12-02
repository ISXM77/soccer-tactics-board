from player import Player
from formations import FORMATIONS
from pitch import clamp_to_pitch
from settings import PITCH_LENGTH, PITCH_WIDTH, PHASE_SHIFTS, GK_PHASE_SHIFTS

class Team:
    def __init__(self, color, side, formation = "4-4-2"):
        self.color = color
        self.side = side
        self.phase = "defensive"
        self.players = []
        for i in range(11):
            self.players.append(Player(i + 1, color))
        self.apply_formation(formation)
        for player in self.players:
            player.snap()   # start in position instead of gliding in from the corner

    def apply_formation(self, name):
        self.formation = name
        positions = FORMATIONS[name]
        for i in range(11):
            if len(positions[i]) == 3:
                x, y, role = positions[i]
            else:
                x, y = positions[i]
                role = ""
            x = x + self.shift_for(role, self.phase)
            if self.side == "right":
                x = PITCH_LENGTH - x
                y = PITCH_WIDTH - y
            self.players[i].x = x
            self.players[i].y = y
            self.players[i].role = role

    def set_phase(self, phase):
        direction = 1
        if self.side == "right":
            direction = -1
        for player in self.players:
            change = self.shift_for(player.role, phase) - self.shift_for(player.role, self.phase)
            player.x, player.y = clamp_to_pitch(player.x + change * direction, player.y)
        self.phase = phase

    def shift_for(self, role, phase):
        """How far forward (in meters) a player sits in the given phase."""
        if role == "GK":
            return GK_PHASE_SHIFTS[phase]
        return PHASE_SHIFTS[phase]

    def to_dict(self):
        players = []
        for player in self.players:
            players.append(player.to_dict())
        return {
            "color": list(self.color),
            "formation": self.formation,
            "phase": self.phase,
            "players": players
        }

    def load_dict(self, data):
        """Updates this team from a saved dict (keeps the same Player objects)."""
        if data["phase"] not in PHASE_SHIFTS:
            raise ValueError("unknown phase: " + str(data["phase"]))
        if len(data["players"]) != 11:
            raise ValueError("a team needs 11 players")
        self.set_color(tuple(data["color"]))
        self.formation = data["formation"]
        self.phase = data["phase"]
        for i in range(11):
            self.players[i].load_dict(data["players"][i])

    def set_color(self, color):
        self.color = color
        for player in self.players:
            player.color = color