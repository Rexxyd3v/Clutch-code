
import math
import random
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


_CONFETTI_COLORS = [
    hex_to_rgb(COLORS["accent_secondary"]),  # Gold
    hex_to_rgb(COLORS["success"]),           # Green
    hex_to_rgb(COLORS["accent_purple"]),     # Purple
    hex_to_rgb(COLORS["accent_blue"]),       # Blue
    hex_to_rgb(COLORS["danger"]),            # Coral Red
    (255, 255, 255),                         # White
]


class ConfettiParticle:
    """Single fluttering, tumbling confetti piece."""

    def __init__(self, x: float, y: float, vx: float, vy: float, life: float):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.gravity = 420.0
        self.w = random.randint(7, 12)
        self.h = random.randint(5, 9)
        self.color = random.choice(_CONFETTI_COLORS)
        self.angle = random.uniform(0.0, math.tau)
        self.spin = random.uniform(-8.0, 8.0)
        self.flutter_phase = random.uniform(0.0, math.tau)
        self.life = life
        self.max_life = life

    def update(self, dt: float) -> bool:
        self.life -= dt
        if self.life <= 0:
            return False
        self.vy += self.gravity * dt
        # Air drag + gentle horizontal flutter
        self.vx *= max(0.0, 1.0 - 1.6 * dt)
        self.vy = min(self.vy, 340.0)
        self.flutter_phase += dt * 7.0
        self.x += (self.vx + math.sin(self.flutter_phase) * 35.0) * dt
        self.y += self.vy * dt
        self.angle += self.spin * dt
        return True

    def draw(self, surface: pygame.Surface):
        alpha = int(min(1.0, self.life / min(0.5, self.max_life)) * 255)
        # 3D paper-tumble illusion by scaling height with cos(angle)
        scale_y = max(0.2, abs(math.cos(self.angle)))
        cur_h = max(2, int(self.h * scale_y))
        piece = pygame.Surface((self.w, cur_h), pygame.SRCALPHA)
        piece.fill((*self.color, alpha))
        rotated = pygame.transform.rotate(piece, math.degrees(self.angle))
        surface.blit(rotated, rotated.get_rect(center=(int(self.x), int(self.y))))


class ConfettiSystem:
    """Manages bursts of celebratory confetti particles."""

    def __init__(self):
        self.particles: list[ConfettiParticle] = []

    def burst(self, x: int, y: int, count: int = 36, spread_speed: float = 340.0, life: float = 1.6):
        """Spawn a radial/upward burst of confetti from (x, y)."""
        for _ in range(count):
            angle = random.uniform(-math.pi * 0.9, -math.pi * 0.1)
            speed = random.uniform(spread_speed * 0.45, spread_speed)
            vx = math.cos(angle) * speed + random.uniform(-70.0, 70.0)
            vy = math.sin(angle) * speed - random.uniform(40.0, 140.0)
            self.particles.append(ConfettiParticle(float(x), float(y), vx, vy, random.uniform(life * 0.75, life * 1.15)))

    def celebrate(self, width: int, height: int, count: int = 110):
        """Spawn a full-screen celebration shower from top-left, top-center, and top-right."""
        origins = [
            (int(width * 0.2), int(height * 0.25)),
            (int(width * 0.5), int(height * 0.15)),
            (int(width * 0.8), int(height * 0.25)),
        ]
        per_origin = max(1, count // len(origins))
        for ox, oy in origins:
            self.burst(ox, oy, count=per_origin, spread_speed=420.0, life=2.8)

    def clear(self):
        self.particles.clear()

    def update(self, dt: float):
        if not self.particles:
            return
        self.particles = [p for p in self.particles if p.update(dt)]

    def draw(self, surface: pygame.Surface):
        for p in self.particles:
            p.draw(surface)
