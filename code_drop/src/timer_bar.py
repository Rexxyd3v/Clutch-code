
import pygame
from src.ui.theme import COLORS
from src.ui.color_utils import hex_to_rgb
from config import (
    SNIPPET_TIME_SECONDS,
    TIMER_BAR_HEIGHT,
)


_BORDER_RGB = hex_to_rgb(COLORS["border_primary"])
_ACCENT_RGB = hex_to_rgb(COLORS["accent_secondary"])  # Cyan for full time
_WARNING_RGB = hex_to_rgb(COLORS["warning"])            # Amber for mid
_DANGER_RGB = hex_to_rgb(COLORS["danger"])              # Red for low


class TimerBar:
    """A thin horizontal bar that depletes over the snippet time limit."""

    def __init__(self, rect: pygame.Rect):
        self.rect = rect
        self.total_time = SNIPPET_TIME_SECONDS
        self.time_left = self.total_time
        self.running = False

    def start(self):
        """Begin the countdown."""
        self.time_left = self.total_time
        self.running = True

    def reset(self):
        """Reset to full and stop."""
        self.time_left = self.total_time
        self.running = False

    def stop(self):
        """Pause the timer (used on answer or game over)."""
        self.running = False

    def update(self, dt: float):
        """Decrement timer. Returns True if time ran out this frame."""
        if not self.running:
            return False
        self.time_left -= dt
        if self.time_left <= 0:
            self.time_left = 0
            self.running = False
            return True  # timeout
        return False

    @property
    def fraction(self) -> float:
        """0.0 (empty) to 1.0 (full)."""
        return max(0.0, self.time_left / self.total_time)

    @property
    def color(self):
        """Return RGB color based on remaining time."""
        frac = self.fraction
        if frac > 0.53:      # 15s-8s
            return _ACCENT_RGB   # cyan
        elif frac > 0.26:    # 8s-4s
            return _WARNING_RGB  # amber
        else:                # 4s-0s
            return _DANGER_RGB   # red

    def draw(self, surface: pygame.Surface):
        """Render the timer bar."""
        bg_rect = self.rect.copy()
        bg_rect.height = TIMER_BAR_HEIGHT
        bg_rect.y = self.rect.y

        # Background track
        pygame.draw.rect(surface, _BORDER_RGB, bg_rect, border_radius=TIMER_BAR_HEIGHT // 2)

        # Fill
        if self.fraction > 0:
            fill_w = int(bg_rect.width * self.fraction)
            fill_rect = pygame.Rect(bg_rect.x, bg_rect.y, fill_w, TIMER_BAR_HEIGHT)
            pygame.draw.rect(surface, self.color, fill_rect, border_radius=TIMER_BAR_HEIGHT // 2)
