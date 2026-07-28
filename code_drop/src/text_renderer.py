import pygame
import os
from .splash_assets import FONT_FALLBACK

class TextRenderer:
    """Efficiently handles text rendering, caching fonts, and applying effects."""
    
    def __init__(self):
        self._font_cache = {}

    def get_font(self, font_path: str, size: int) -> pygame.font.Font:
        """Loads and caches fonts."""
        key = (font_path, size)
        if key not in self._font_cache:
            try:
                self._font_cache[key] = pygame.font.Font(font_path, size)
            except Exception:
                self._font_cache[key] = pygame.font.SysFont(FONT_FALLBACK, size)
        return self._font_cache[key]

    def render_text(self, text: str, font_path: str, size: int, color: tuple, 
                    antialias: bool = True, shadow: bool = False, shadow_offset=(2, 2), shadow_color=(0, 0, 0)) -> pygame.Surface:
        """Renders text with optional shadow."""
        font = self.get_font(font_path, size)
        
        if shadow:
            shadow_surf = font.render(text, antialias, shadow_color)
            text_surf = font.render(text, antialias, color)
            
            w, h = text_surf.get_size()
            combined = pygame.Surface((w + shadow_offset[0], h + shadow_offset[1]), pygame.SRCALPHA)
            combined.blit(shadow_surf, (shadow_offset[0], shadow_offset[1]))
            combined.blit(text_surf, (0, 0))
            return combined
            
        return font.render(text, antialias, color)
