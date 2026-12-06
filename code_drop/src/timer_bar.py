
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
        """Render a chunky segmented arcade timer bar (matching the reference style)."""
        bar_h = max(16, self.rect.height)
        bg_rect = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, bar_h)
        radius = bar_h // 2

        # Outer dark pill frame
        recessed = hex_to_rgb(COLORS["surface_recessed"])
        pygame.draw.rect(surface, recessed, bg_rect, border_radius=radius)
        pygame.draw.rect(surface, _BORDER_RGB, bg_rect, width=2, border_radius=radius)

        # Segmented glowing pills inside
        segments = 24
        pad_x = 6
        pad_y = 4
        gap = 4
        inner_w = bg_rect.width - pad_x * 2
        seg_w = max(4, (inner_w - (segments - 1) * gap) // segments)
        seg_h = max(4, bar_h - pad_y * 2)
        active_count = int(round(self.fraction * segments))
        fill_col = self.color

        for i in range(segments):
            sx = bg_rect.x + pad_x + i * (seg_w + gap)
            sy = bg_rect.y + pad_y
            seg_rect = pygame.Rect(sx, sy, seg_w, seg_h)
            if i < active_count:
                pygame.draw.rect(surface, fill_col, seg_rect, border_radius=seg_h // 2)
            else:
                pygame.draw.rect(surface, (36, 40, 62), seg_rect, border_radius=seg_h // 2)
