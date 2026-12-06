"""
Configuration constants for Code Drop.
All tunable values live here so they can be adjusted without touching game logic.
"""

# ── Window ──
# Sized to comfortably fit on a 1280x800 / 1366x768 laptop display with the
# standard OS frame (minimize / maximize / close) showing. If the user's
# screen is smaller, Game.__init__ clamps these down before creating the SDL
# window so Windows doesn't auto-stretch it to fullscreen.
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 760
FPS = 60
WINDOW_TITLE = "Clutch Drop"

# ── Colors ──
COLOR_CARD = "#282A3A"
COLOR_CARD_BORDER = "#3A3D52"
COLOR_TEXT_PRIMARY = "#CDD6F4"
COLOR_TEXT_MUTED = "#7F849C"
COLOR_BG = "#1E1E2E"
COLOR_SUCCESS = "#A6E3A1"
COLOR_DANGER = "#F38BA8"
COLOR_WARNING = "#F9E2AF"
COLOR_ACCENT = "#89B4FA"

# ── Layout ratios (fraction of window) ──
HEADER_HEIGHT_RATIO = 0.10
CARD_WIDTH_RATIO = 0.67           # left column (~70%)
CHIPS_COLUMN_WIDTH_RATIO = 0.28   # right column (~30%)
CARD_WIDTH_OFFSET = 0.03          # left margin for the card column

# ── Timer ──
SNIPPET_TIME_SECONDS = 30
TIMER_BAR_HEIGHT = 4

# ── Hand Tracking ──
SMOOTHING_FRAMES = 12            # Moving average window (higher = smoother)
SMOOTHING_WEIGHT = 0.70          # Lower = more smoothing (0.3 = very smooth but laggy)
CAMERA_ID = 0                    # Default webcam device index
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
DETECTION_CONFIDENCE = 0.5       # Lower = detects hand from farther away
TRACKING_CONFIDENCE = 0.3        # Lower = keeps tracking at distance

# ── Chip ──
CHIP_WIDTH = 200
CHIP_HEIGHT = 54
CHIP_BORDER_RADIUS = 27
CHIP_SWAY_AMPLITUDE = 3          # pixels of idle horizontal sway
CHIP_SWAY_SPEED = 2.0            # radians per second
CHIP_HELD_SCALE = 1.08
CHIP_RETURN_SPEED = 8.0          # tween speed back to origin
CHIP_SHAKE_AMOUNT = 4            # pixels of shake on wrong drop
CHIP_SHAKE_DURATION = 0.3        # seconds
CHIP_VERTICAL_SPACING = 74       # px between chip centers in the column

# ── Card ──
CARD_LINE_HEIGHT = 52            # Increased from 38 — 24px font needs ~2.2x line height
CARD_GUTTER_WIDTH = 44           # Wider gutter for line numbers
CARD_PADDING_X = 28
CARD_PADDING_Y = 34              # More top padding for the title bar area
CARD_BORDER_RADIUS = 10
CARD_TITLE_BAR_HEIGHT = 56       # Height of the fake title bar area at top of card (includes goal text)

# ── Scrollbar ──
SCROLLBAR_WIDTH = 8
SCROLLBAR_TRACK_COLOR = "#2A2C3A"
SCROLLBAR_THUMB_COLOR = "#4A4D62"
SCROLLBAR_HOVER_COLOR = "#6A6D82"
SCROLL_GESTURE_SPEED = 2.0       # Pixels per frame of hand movement

# ── Drop Box ──
DROP_BOX_WIDTH = 120             # Wide enough for longest option text
DROP_BOX_HEIGHT = 44             # Matches 24px font with padding
DROP_BOX_BORDER_COLOR = "#89B4FA"  # accent blue border only
DROP_BOX_BORDER_WIDTH = 2

# ── Effects ──
FLASH_DURATION = 0.4             # seconds
FLOAT_TEXT_SPEED = 60            # pixels per second upward
FLOAT_TEXT_FADE_DURATION = 1.0   # seconds
TRANSITION_DURATION = 0.2        # snippet-to-snippet fade seconds

# ── Scoring ──
LIVES_START = 3
SCORE_CORRECT_BASE = 100

# ── Font ──
import os as _os
_BASE_DIR = _os.path.dirname(_os.path.abspath(__file__))
FONT_PATH = _os.path.join(_BASE_DIR, "assets", "fonts", "RobotoMono-Regular.ttf")
FONT_FALLBACK = "Consolas"
FONT_SIZE_GOAL = 17              # Snippet objective/instruction text in code card
FONT_SIZE_CODE = 24              # Larger for readability
FONT_SIZE_CHIP = 20
FONT_SIZE_HEADER = 30
FONT_SIZE_SCORE = 36
FONT_SIZE_FLOAT = 24
FONT_SIZE_TITLE = 82             # Large title for menu screen (CLUTCH CODE)

# ── Cursor ──
CURSOR_IDLE_RADIUS = 12
CURSOR_GRAB_RADIUS = 9

# ── Visual offsets for the "IDE" look ──
FAKE_WINDOW_DOT_RADIUS = 6
FAKE_WINDOW_DOT_SPACING = 18
FAKE_WINDOW_DOT_Y = 14
FAKE_WINDOW_DOTS_X = 16
