import pygame
from .splash_assets import (
    HUD_COLOR, HUD_LABELS, CORNER_BRACKET_LENGTH, CORNER_BRACKET_THICKNESS
)
from .text_renderer import TextRenderer

class HUDOverlay:
    """Manages technical UI elements."""
    def __init__(self, width, height, text_renderer: TextRenderer):
        self.width = width
        self.height = height
        self.text_renderer = text_renderer
        self.color = pygame.Color(HUD_COLOR)

    def draw(self, surface):
        # Draw corner brackets
        margin = 20
        self._draw_brackets(surface, margin)
        
        # Draw status labels
        self._draw_labels(surface)

    def _draw_brackets(self, surface, margin):
        # Top Left
        pygame.draw.line(surface, self.color, (margin, margin), (margin + CORNER_BRACKET_LENGTH, margin), CORNER_BRACKET_THICKNESS)
        pygame.draw.line(surface, self.color, (margin, margin), (margin, margin + CORNER_BRACKET_LENGTH), CORNER_BRACKET_THICKNESS)
        
        # ... Other corners would go here
        
    def _draw_labels(self, surface):
        # Simple implementation
        y = 50
        for label, status in HUD_LABELS:
            surf = self.text_renderer.render_text(f"{label}: {status}", "assets/fonts/RobotoMono-Regular.ttf", 12, self.color)
            surface.blit(surf, (50, y))
            y += 20
