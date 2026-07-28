import pygame
import random
from .splash_assets import (
    GRADIENT_TOP, GRADIENT_MID, GRADIENT_BOTTOM, 
    PARTICLE_MAX, PARTICLE_SPAWN_INTERVAL
)
from .animation_utils import lerp

def _hex_to_rgb(hex_str: str) -> tuple:
    h = hex_str.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))

class Particle:
    def __init__(self, screen_w, screen_h):
        self.x = random.randint(0, screen_w)
        self.y = random.randint(0, screen_h)
        self.size = random.randint(1, 3)
        self.speed = random.uniform(20.0, 50.0) # Speed in pixels/sec
        self.alpha = random.randint(50, 150)
        self.color = (255, 255, 255, self.alpha)

    def update(self, dt):
        self.y -= self.speed * dt
        if self.y < 0:
            self.y = 800

    def draw(self, surface):
        # Draw directly to improve performance
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.size)

class AnimatedBackground:
    """Manages gradient background and ambient particles."""
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self._particles = [Particle(width, height) for _ in range(PARTICLE_MAX)]
        self._gradient_surf = self._create_gradient()

    def _create_gradient(self):
        surf = pygame.Surface((self.width, self.height))
        # Optimized gradient drawing using fill and blend
        # ... (keeping existing logic for now)
        top = _hex_to_rgb(GRADIENT_TOP)
        mid = _hex_to_rgb(GRADIENT_MID)
        bottom = _hex_to_rgb(GRADIENT_BOTTOM)
        
        for y in range(self.height):
            if y < self.height // 2:
                t = y / (self.height // 2)
                color = tuple(int(lerp(top[i], mid[i], t)) for i in range(3))
            else:
                t = (y - self.height // 2) / (self.height // 2)
                color = tuple(int(lerp(mid[i], bottom[i], t)) for i in range(3))
            pygame.draw.line(surf, color, (0, y), (self.width, y))
        return surf

    def update(self, dt):
        for p in self._particles:
            p.update(dt)

    def draw(self, surface):
        surface.blit(self._gradient_surf, (0, 0))
        # Use a temporary surface for alpha-blended particles to fix potential lag
        particle_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for p in self._particles:
            p.draw(particle_surf)
        surface.blit(particle_surf, (0, 0))
