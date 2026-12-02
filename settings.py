APP_NAME = "Soccer Tactics Board"

# Everything is drawn onto a 1920x1080 canvas, which is then scaled to fit the window.
# The sizes below were first designed at 1280x720, so px() scales them up to match.
CANVAS_SIZE = (1920, 1080)
UI_SCALE = CANVAS_SIZE[1] / 720


def px(size):
    """Converts a size designed for 1280x720 to the canvas size."""
    return round(size * UI_SCALE)


SCALE = px(9.35)                        # pixels per meter (14), leaving room for the bottom bar
BAR_HEIGHT = px(60)                     # strip along the bottom for frame and export buttons
FPS = 60
WHITE = (255, 255, 255)
GREEN = (34, 139, 34)
LINE_WIDTH = px(3) // 2 * 2 + 1        # kept odd so each line is centered exactly on its spot
PLAYER_RADIUS = px(15)
MOVE_SPEED = 6         # how quickly players glide to a new spot (higher = faster)
FADE_TIME = 0.6        # seconds for drawings to fade out and in when changing frames
FRAME_HOLD = 1.5       # seconds Play stays on each frame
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
ARROW_WIDTH = px(3)
ARROW_HEAD_SIZE = px(12)
DASH_LENGTH = px(10)
GAP_LENGTH = px(6)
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