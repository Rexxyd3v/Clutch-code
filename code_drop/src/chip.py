
import math
import pygame
from src.ui.theme import COLORS
from src.ui.color_utils import hex_to_rgb
from src.ui.components import draw_bevel_rect, draw_glossy_circle
from config import (
    CHIP_WIDTH,
    CHIP_HEIGHT,
    CHIP_BORDER_RADIUS,
    CHIP_SWAY_AMPLITUDE,
    CHIP_SWAY_SPEED,
    CHIP_HELD_SCALE,
    CHIP_RETURN_SPEED,
    CHIP_SHAKE_AMOUNT,
    CHIP_SHAKE_DURATION,
    CHIP_VERTICAL_SPACING,
)

# Pre-convert theme colors for pygame
_CARD_RGB = hex_to_rgb(COLORS["surface_card"])
_BORDER_RGB = hex_to_rgb(COLORS["border_primary"])
_ACCENT_RGB = hex_to_rgb(COLORS["accent_primary"])
_ACCENT_SECONDARY = hex_to_rgb(COLORS["accent_secondary"])
_SUCCESS_RGB = hex_to_rgb(COLORS["success"])
_DANGER_RGB = hex_to_rgb(COLORS["danger"])
_TEXT_RGB = hex_to_rgb(COLORS["text_primary"])
_TEXT_SECONDARY = hex_to_rgb(COLORS["text_secondary"])
_BG_RGB = hex_to_rgb(COLORS["bg_top"])


class Chip:
    """A draggable answer pill."""

    # States
    IDLE = "idle"
    FOCUSED = "focused"
    HELD = "held"
    RETURNING = "returning"
    CORRECT = "correct"
    WRONG = "wrong"

    def __init__(self, text: str, slot_index: int, slot_x: int, slot_y_start: int, width: int = CHIP_WIDTH):
        self.text = text
        self.slot_index = slot_index

        # Slot position (home position)
        self.slot_x = slot_x
        self.slot_y = slot_y_start + slot_index * CHIP_VERTICAL_SPACING

        # Current visual position (may differ from slot during animation)
        self.x = self.slot_x
        self.y = self.slot_y

        self.width = width
        self.height = CHIP_HEIGHT

        self.state = Chip.IDLE
        self._elapsed = 0.0  # used for sway animation
        self._shake_timer = 0.0
        self._shake_offset_x = 0.0
        self._return_progress = 0.0  # 0..1 for returning tween
        self._start_return_x: float = 0
        self._start_return_y: float = 0
        self.focused: bool = False  # keyboard focus flag

    @property
    def rect(self) -> pygame.Rect:
        cx = self.x + self.width / 2
        cy = self.y + self.height / 2
        if self.state == Chip.HELD:
            w = self.width * CHIP_HELD_SCALE
            h = self.height * CHIP_HELD_SCALE
            return pygame.Rect(cx - w / 2, cy - h / 2, w, h)
        return pygame.Rect(self.x, self.y, self.width, self.height)

    @property
    def center(self) -> tuple:
        r = self.rect
        return (r.centerx, r.centery)

    def update(self, dt: float, cursor_x: float, cursor_y: float, is_pinching: bool):
        """Update chip state each frame."""
        self._elapsed += dt

        if self.state == Chip.HELD:
            # Follow cursor
            cx = cursor_x - self.width * CHIP_HELD_SCALE / 2
            cy = cursor_y - self.height * CHIP_HELD_SCALE / 2
            self.x = cx
            self.y = cy

        elif self.state == Chip.RETURNING:
            self._return_progress += dt * CHIP_RETURN_SPEED
            if self._return_progress >= 1.0:
                self._return_progress = 0.0
                self.x = self.slot_x
                self.y = self.slot_y
                self.state = Chip.IDLE
            else:
                t = self._ease_out_quad(self._return_progress)
                self.x = self._start_return_x + (self.slot_x - self._start_return_x) * t
                self.y = self._start_return_y + (self.slot_y - self._start_return_y) * t

        elif self.state == Chip.WRONG:
            self._shake_timer += dt
            if self._shake_timer >= CHIP_SHAKE_DURATION:
                self._shake_timer = 0.0
                self._shake_offset_x = 0.0
                # Start returning
                self._start_return()
            else:
                # Oscillate side to side
                self._shake_offset_x = math.sin(self._shake_timer * 60) * CHIP_SHAKE_AMOUNT

    def _start_return(self):
        self.state = Chip.RETURNING
        self._return_progress = 0.0
        self._start_return_x = self.x
        self._start_return_y = self.y

    def grab(self, cursor_x: float, cursor_y: float):
        """Called when pinch starts on this chip."""
        self.state = Chip.HELD
        self.x = cursor_x - self.width * CHIP_HELD_SCALE / 2
        self.y = cursor_y - self.height * CHIP_HELD_SCALE / 2

    def drop(self, on_blank: bool, is_correct: bool) -> bool:
        """
        Called when pinch releases while this chip is held.
        Returns True if correct answer, False otherwise.
        """
        if on_blank and is_correct:
            self.state = Chip.CORRECT
            return True
        else:
            self.state = Chip.WRONG
            self._shake_timer = 0.0
            return False

    def reset_position(self):
        """Snap back to home (used on timeout / game reset)."""
        self.x = self.slot_x
        self.y = self.slot_y
        self.state = Chip.IDLE
        self._shake_timer = 0.0
        self._shake_offset_x = 0.0
        self._return_progress = 0.0

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        """Render the chip pill with current state styling."""
        r = self.rect

        # Idle sway: subtle horizontal bob (calculate BEFORE drawing so everything moves together)
        sway_offset = 0
        if self.state == Chip.IDLE:
            sway_offset = math.sin(self._elapsed * CHIP_SWAY_SPEED) * CHIP_SWAY_AMPLITUDE

        draw_x = r.x + self._shake_offset_x + sway_offset
        draw_y = r.y

        # Background color based on state
        if self.state == Chip.CORRECT:
            bg = _SUCCESS_RGB
        elif self.state == Chip.WRONG:
            bg = _DANGER_RGB
        elif self.state == Chip.HELD:
            bg = _ACCENT_RGB
        else:
            bg = _CARD_RGB

        # Border
        border_color = _BORDER_RGB
        if self.state == Chip.HELD:
            border_color = _ACCENT_RGB
        elif self.state == Chip.CORRECT:
            border_color = _SUCCESS_RGB
        elif self.state == Chip.WRONG:
            border_color = _DANGER_RGB

        pill_rect = pygame.Rect(draw_x, draw_y, r.width, r.height)
        chip_radius = 12

        # 3D-beveled chip body
        border_col = _ACCENT_SECONDARY if (self.focused and self.state in (Chip.IDLE, Chip.FOCUSED)) else (20, 22, 38)
        draw_bevel_rect(surface, pill_rect, bg, radius=chip_radius, lip=5, border_color=border_col, gloss=True)

        # Glossy A/B/C/D-style circular 1/2/3/4 badge (purple, green, red, amber)
        badge_colors = [
            hex_to_rgb(COLORS["accent_purple"]),
            _SUCCESS_RGB,
            _DANGER_RGB,
            _ACCENT_RGB,
        ]
        badge_col = badge_colors[self.slot_index % len(badge_colors)]
        badge_cx = int(draw_x + 26)
        badge_cy = int(draw_y + (r.height - 4) / 2)
        draw_glossy_circle(surface, (badge_cx, badge_cy), 14, badge_col)

        idx_surf = font.render(str(self.slot_index + 1), True, (255, 255, 255))
        if idx_surf.get_height() > 18:
            scale = 16 / idx_surf.get_height()
            idx_surf = pygame.transform.smoothscale(idx_surf, (max(1, int(idx_surf.get_width() * scale)), max(1, int(idx_surf.get_height() * scale))))
        surface.blit(idx_surf, idx_surf.get_rect(center=(badge_cx, badge_cy - 1)))

        # Text (centered in remaining area to the right of badge)
        text_color = _TEXT_RGB if self.state != Chip.CORRECT else _BG_RGB
        text_surf = font.render(self.text, True, text_color)
        text_cx = draw_x + 42 + (r.width - 42) / 2
        text_rect = text_surf.get_rect(center=(text_cx, draw_y + (r.height - 4) / 2))
        surface.blit(text_surf, text_rect)

    @staticmethod
    def _ease_out_quad(t: float) -> float:
        return t * (2 - t)
