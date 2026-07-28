import pygame
import math
from .splash_assets import (
    LOGO_FLOAT_AMPLITUDE, LOGO_FLOAT_SPEED, 
    LOGO_GLOW_BREATHE_SPEED
)

class LogoAnimator:
    """Handles floating and breathing glow animations for the logo."""
    def __init__(self, logo_surf):
        self._logo_surf = logo_surf
        self._time = 0.0

    def update(self, dt):
        self._time += dt

    def get_draw_info(self, center_x, center_y):
        """Returns offset and animation states."""
        # Floating
        y_offset = math.sin(self._time * LOGO_FLOAT_SPEED) * LOGO_FLOAT_AMPLITUDE
        
        # Breathing (for glow)
        breathe = (math.sin(self._time * LOGO_GLOW_BREATHE_SPEED) + 1) / 2
        
        return (center_x, center_y + y_offset), breathe

    def draw(self, surface, pos, breathe):
        # Draw logo
        rect = self._logo_surf.get_rect(center=pos)
        surface.blit(self._logo_surf, rect)
        
        # Draw breathing glow around logo (simple implementation)
        glow_radius = 50 + breathe * 20
        glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (0, 200, 255, int(50 + breathe * 50)), (glow_radius, glow_radius), glow_radius)
        
        glow_rect = glow_surf.get_rect(center=pos)
        surface.blit(glow_surf, glow_rect, special_flags=pygame.BLEND_RGBA_ADD)
