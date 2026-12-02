"""Converting frames to and from saved files, and reading older (version 1) files.

A frame is a dict with everything that can change from one frame to the next:
    "home" / "away": {"formation": ..., "phase": ..., "players": [[x, y, role], ...]}
    "ball":          [x, y]
    "annotations":   the frame's arrows, lines, and zones
"""
from annotations import annotation_from_dict
from settings import PITCH_LENGTH, PITCH_WIDTH, PHASE_SHIFTS


def frame_to_dict(frame):
    annotations = []
    for annotation in frame["annotations"]:
        annotations.append(annotation.to_dict())
    return {
        "home": frame["home"],
        "away": frame["away"],
        "ball": frame["ball"],
        "annotations": annotations
    }


def _checked_team_state(state):
    """Returns a clean copy of one team's frame setup, or raises ValueError if it's broken."""
    if state["phase"] not in PHASE_SHIFTS:
        raise ValueError("unknown phase: " + str(state["phase"]))
    if len(state["players"]) != 11:
        raise ValueError("a team needs 11 players")
    players = []
    for x, y, role in state["players"]:
        players.append([float(x), float(y), str(role)])
    return {"formation": str(state["formation"]), "phase": state["phase"], "players": players}


def frame_from_dict(data):
    annotations = []
    for annotation_data in data["annotations"]:
        annotations.append(annotation_from_dict(annotation_data))
    ball_x, ball_y = data["ball"]
    return {
        "home": _checked_team_state(data["home"]),
        "away": _checked_team_state(data["away"]),
        "ball": [float(ball_x), float(ball_y)],
        "annotations": annotations
    }


def _split_v1_team(team_data):
    """Splits a version 1 team into what's shared by all frames and what belongs to the frame."""
    shared = {"color": team_data["color"], "players": []}
    state = {"formation": team_data["formation"], "phase": team_data["phase"], "players": []}
    for player in team_data["players"]:
        shared["players"].append({"number": player["number"], "name": player.get("name", "")})
        state["players"].append([player["x"], player["y"], player.get("role", "")])
    return shared, state


def upgrade_v1(data):
    """Turns a version 1 file (one setup, no frames) into the version 2 layout with one frame."""
    home_shared, home_state = _split_v1_team(data["home"])
    away_shared, away_state = _split_v1_team(data["away"])
    ball = [PITCH_LENGTH / 2, PITCH_WIDTH / 2]
    if "ball" in data:
        ball = [data["ball"]["x"], data["ball"]["y"]]
    frame = {"home": home_state, "away": away_state, "ball": ball, "annotations": data["annotations"]}
    return {"version": 2, "home": home_shared, "away": away_shared, "frames": [frame], "current_frame": 0}