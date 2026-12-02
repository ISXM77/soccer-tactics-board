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

    def frame_state(self):
        """Everything about this team that can change from one frame to the next."""
        players = []
        for player in self.players:
            players.append([player.x, player.y, player.role])
        return {"formation": self.formation, "phase": self.phase, "players": players}

    def load_frame_state(self, state):
        """Moves the team to a frame's setup. Players glide there instead of jumping."""
        self.formation = state["formation"]
        self.phase = state["phase"]
        for i in range(11):
            x, y, role = state["players"][i]
            self.players[i].x = x
            self.players[i].y = y
            self.players[i].role = role

    def to_dict(self):
        """What stays the same in every frame: the color and each player's number and name."""
        players = []
        for player in self.players:
            players.append({"number": player.number, "name": player.name})
        return {"color": list(self.color), "players": players}

    def load_dict(self, data):
        """Updates the color, numbers, and names from a saved file (keeps the same Player objects)."""
        if len(data["players"]) != 11:
            raise ValueError("a team needs 11 players")
        self.set_color(tuple(data["color"]))
        for i in range(11):
            self.players[i].number = int(data["players"][i]["number"])
            self.players[i].name = str(data["players"][i].get("name", ""))

    def set_color(self, color):
        self.color = color
        for player in self.players:
            player.color = color