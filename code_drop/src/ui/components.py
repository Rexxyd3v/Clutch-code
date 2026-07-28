import pygame
from .theme import COLORS, RADIUS
from .color_utils import hex_to_rgb

class Button:
    def __init__(self, text, font, rect, callback, style="primary"):
        self.text = text
        self.font = font
        self.rect = rect
        self.callback = callback
        self.style = style
        self.hovered = False
        
    def draw(self, surface):
        raw_color = COLORS["accent_primary"] if self.style == "primary" else COLORS["surface_card"]
        color = hex_to_rgb(raw_color)
        
        if self.hovered:
            # Simple hover effect: lighten the color
            c = pygame.Color(*color)
            color = c.lerp((255, 255, 255), 0.2)
        
        # Fill button
        pygame.draw.rect(surface, color, self.rect, border_radius=RADIUS["button_radius"])
        # Border
        border_color = hex_to_rgb(COLORS["accent_secondary"] if self.style == "primary" else COLORS["border_primary"])
        pygame.draw.rect(surface, border_color, self.rect, width=2, border_radius=RADIUS["button_radius"])
        
        text_surf = self.font.render(self.text, True, hex_to_rgb(COLORS["text_primary"]))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        
    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and self.hovered:
            self.callback()
