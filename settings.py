APP_NAME = "Soccer Tactics Board"
WINDOW_SIZE = (1280, 720)
SCALE = 10
FPS = 60
WHITE = (255, 255, 255)
GREEN = (34, 139, 34)
LINE_WIDTH = 3
PLAYER_RADIUS = 15
MOVE_SPEED = 6         # how quickly players glide to a new spot (higher = faster)
PITCH_LENGTH = 105
PITCH_WIDTH = 68
YELLOW = (255, 215, 0)
LABEL_COLOR = (0, 0, 0)        # role and name text around each player
TEAM_COLORS = [
    (200, 30, 30),    # Red
    (30, 60, 200),    # Blue
    (25, 25, 25),     # Black
    (120, 40, 160),   # Purple
    (230, 110, 20),   # Orange
    (220, 60, 150),   # Pink
]
HOME_COLOR = TEAM_COLORS[1]
AWAY_COLOR = TEAM_COLORS[0]

# Annotation settings 
ANNOTATION_COLOR = YELLOW
ARROW_WIDTH = 3
ARROW_HEAD_SIZE = 12
DASH_LENGTH = 10
GAP_LENGTH = 6
ZONE_ALPHA = 60

# How far forward in m each phase moves the team from its orig formation
PHASE_SHIFTS = {
    "defensive": 0,
    "neutral": 20,
    "attacking": 38,
}
GK_PHASE_SHIFTS = {
    "defensive": 0,
    "neutral": 5,
    "attacking": 10,
}