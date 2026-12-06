import pygame
from src.ui.theme import COLORS
from src.ui.color_utils import hex_to_rgb
from .animation_utils import lerp


class AnimatedBackground:
    """Manages a clean deep-violet gradient canvas with soft ambient glow."""

    def __init__(self, width, height):
        self.width = max(1, width)
        self.height = max(1, height)
        self._bg_surf = self._create_background()

    def _create_background(self):
        surf = pygame.Surface((self.width, self.height))
        top = hex_to_rgb(COLORS["bg_top"])
        mid = hex_to_rgb(COLORS["bg_mid"])
        bottom = hex_to_rgb(COLORS["bg_bottom"])

        half = max(1, self.height // 2)
        for y in range(self.height):
            if y < half:
                t = y / half
                color = tuple(int(lerp(top[i], mid[i], t)) for i in range(3))
            else:
                t = (y - half) / max(1, self.height - half)
                color = tuple(int(lerp(mid[i], bottom[i], t)) for i in range(3))
            pygame.draw.line(surf, color, (0, y), (self.width, y))

        # Multi-layered soft ambient glow (static, smooth)
        glow = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        cx, cy = self.width // 2, int(self.height * 0.42)
        base_r = int(min(self.width, self.height) * 0.55)
        for step in range(5, 0, -1):
            r = int(base_r * (step / 5.0))
            pygame.draw.circle(glow, (124, 58, 237, 8), (cx, cy), r)
        surf.blit(glow, (0, 0))
        return surf

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.blit(self._bg_surf, (0, 0))
