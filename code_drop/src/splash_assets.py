
import os

# ── Font Paths ──
FONTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "fonts")
FONT_ORBITRON = os.path.join(FONTS_DIR, "Orbitron-ExtraBold.ttf")
FONT_RAJDHANI = os.path.join(FONTS_DIR, "Rajdhani-Medium.ttf")
FONT_EXO2 = os.path.join(FONTS_DIR, "Exo2-ExtraBold.ttf")
FONT_ROBOTO_MONO = os.path.join(FONTS_DIR, "RobotoMono-Regular.ttf")
FONT_FALLBACK = "Consolas"

# ── Images ──
IMAGES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "images")

# ── Color Palette ──
DEEP_NAVY = "#081421"
MIDNIGHT_BLUE = "#10263F"
ROYAL_BLUE = "#2979FF"
ELECTRIC_CYAN = "#33E1FF"
NEON_CYAN = "#00F0FF"
SOFT_GRAY = "#8899AA"
WHITE = "#FFFFFF"

# Gradient stops for background (top→middle→bottom)
GRADIENT_TOP = "#07111F"
GRADIENT_MID = "#10263F"
GRADIENT_BOTTOM = "#193A5C"

# ── Timing ──
SPLASH_DISPLAY_DURATION = 6.0       # seconds to show splash before auto-fade
SPLASH_FADE_DURATION = 1.0          # seconds for exit transition
SUBTITLE_FADE_SPEED = 0.6           # seconds for one full fade cycle
LOGO_FLOAT_AMPLITUDE = 0.0             # pixels up/down
LOGO_FLOAT_SPEED = 0.8              # radians per second
LOGO_GLOW_BREATHE_SPEED = 0.6       # radians per second
TITLE_SHINE_INTERVAL = 4.0          # seconds between shine sweeps
PARTICLE_SPAWN_INTERVAL = 0.2       # seconds between particle spawns
PARTICLE_MAX = 40                   # max particles on screen
HEX_GRID_OPACITY = 20               # 0-255
SCANLINE_OPACITY = 12               # 0-255
VIGNETTE_STRENGTH = 150             # alpha at edges

# ── Logo ──
LOGO_TARGET_WIDTH = 380             # max pixels wide (~30% larger than before)
LOGO_GLOW_COLOR = (0, 200, 255)     # cyan glow behind logo
LOGO_GLOW_BASE_ALPHA = 80           # alpha for glow ring
LOGO_PULSE_ALPHA_RANGE = 30         # +/- alpha fluctuation

# ── Title ──
TITLE_TEXT = "CLUTCH DROP"
TITLE_FONT_SIZE = 82
TITLE_LETTER_SPACING = 8            # extra pixels between letters
TITLE_GLOW_COLOR = (0, 180, 255)
TITLE_GLOW_ALPHA = 60
TITLE_DROP_SHADOW_OFFSET = (3, 4)
TITLE_DROP_SHADOW_COLOR = (0, 0, 0)

# ── Subtitle ──
SUBTITLE_TEXT = "PRESS ANY KEY TO BEGIN"
SUBTITLE_FONT_SIZE = 22
SUBTITLE_COLOR = "#8899AA"
SUBTITLE_EASE_SPEED = 1.5           # seconds for full visibility cycle (smooth)

# ── HUD ──
HUD_FONT_SIZE = 11
HUD_COLOR = "#33E1FF"
HUD_OPACITY = 100                   # 0-255
HUD_LABELS = [
    ("SYSTEM", "ONLINE"),
    ("AI CORE", "ACTIVE"),
    ("MEMORY", "CHECK"),
    ("ROBOTICS", "DIVISION"),
]
CORNER_BRACKET_LENGTH = 30           # pixels for bracket arms
CORNER_BRACKET_THICKNESS = 2

# ── Bottom Info ──
VERSION_TEXT = "VERSION 1.0"
CREDITS_TEXT = "DEVELOPED BY GRAYBOTS TEAM"
BOTTOM_FONT_SIZE = 12
BOTTOM_OPACITY = 80                  # 0-255

