
import pygame
from src.ui.theme import COLORS
from src.ui.color_utils import hex_to_rgb
from config import (
    FLASH_DURATION,
    FLOAT_TEXT_SPEED,
    FLOAT_TEXT_FADE_DURATION,
    TRANSITION_DURATION,
)


class FlashOverlay:
    """Briefly flashes the whole screen or a region with a color."""

    def __init__(self):
        self._color: tuple = (0, 0, 0)
        self._timer = 0.0

    def trigger(self, color: tuple):
        """Trigger a flash with an RGB tuple (pre-converted from theme)."""
        self._color = color
        self._timer = FLASH_DURATION

    def update(self, dt: float):
        if self._timer > 0:
            self._timer -= dt
            if self._timer <= 0:
                self._color = (0, 0, 0)

    @property
    def active(self) -> bool:
        return self._timer > 0

    @property
    def color(self) -> str:
        """Return hex string for the flash color (used by code_card border)."""
        if self._timer <= 0:
            return None
        return f"#{self._color[0]:02X}{self._color[1]:02X}{self._color[2]:02X}"

    def draw(self, surface: pygame.Surface):
        if self._timer <= 0:
            return
        frac = self._timer / FLASH_DURATION
        alpha = int(frac * 128)
        s = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        sr = pygame.Rect(0, 0, surface.get_width(), surface.get_height())
        pygame.draw.rect(s, self._color + (alpha,), sr)
        surface.blit(s, (0, 0))


class FloatingText:
    """A "+N" score label that rises and fades."""

    def __init__(self):
        self.text = ""
        self.x = 0
        self.y = 0
        self._timer = 0.0
        self._duration = FLOAT_TEXT_FADE_DURATION
        self._font: pygame.font.Font | None = None
        self.active = False

    def spawn(self, text: str, x: int, y: int, font: pygame.font.Font):
        self.text = text
        self.x = x
        self.y = y
        self._timer = self._duration
        self._font = font
        self.active = True

    def update(self, dt: float):
        if not self.active:
            return
        self._timer -= dt
        self.y -= FLOAT_TEXT_SPEED * dt
        if self._timer <= 0:
            self.active = False

    def draw(self, surface: pygame.Surface):
        if not self.active or not self._font:
            return
        alpha = int(max(0, self._timer / self._duration) * 255)
        txt = self._font.render(self.text, True, (255, 255, 255))
        alpha_surf = pygame.Surface(txt.get_size(), pygame.SRCALPHA)
        alpha_surf.blit(txt, (0, 0))
        alpha_surf.set_alpha(alpha)
        rect = alpha_surf.get_rect(center=(self.x, self.y))
        surface.blit(alpha_surf, rect)


class TransitionFade:
    """Snippet-to-snippet crossfade effect."""

    def __init__(self):
        self._timer = 0.0
        self._duration = TRANSITION_DURATION
        self.active = False
        self._bg_rgb = hex_to_rgb(COLORS["bg_top"])

    def start(self):
        self._timer = self._duration
        self.active = True

    def update(self, dt: float):
        if not self.active:
            return
        self._timer -= dt
        if self._timer <= 0:
            self.active = False

    def draw(self, surface: pygame.Surface):
        if not self.active:
            return
        alpha = int((self._timer / self._duration) * 255)
        s = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        s.fill(self._bg_rgb + (alpha,))
        surface.blit(s, (0, 0))
