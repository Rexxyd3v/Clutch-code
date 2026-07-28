
import os
import pygame
from .splash_assets import (
    GRADIENT_TOP, FONT_ORBITRON, FONT_RAJDHANI, TITLE_TEXT, TITLE_FONT_SIZE,
    SUBTITLE_TEXT, SUBTITLE_FONT_SIZE, IMAGES_DIR
)
from .animated_background import AnimatedBackground
from .logo_animator import LogoAnimator
from .text_renderer import TextRenderer
from .hud_overlay import HUDOverlay
from .animation_utils import AnimationController
from .ui.components import Button

class SplashScreen:
    """Splash screen with logo and title, then fade-out transition to menu."""

    # Phases
    DISPLAY = "display"
    FADING = "fading"
    DONE = "done"

    def __init__(self, width=800, height=600):
        self.width = width
        self.height = height
        self.state = SplashScreen.DISPLAY
        self._timer = 0.0
        self._fade_duration = 1.0      
        
        self.animation_controller = AnimationController()
        self.text_renderer = TextRenderer()
        self.background = AnimatedBackground(width, height)
        self.hud = HUDOverlay(width, height, self.text_renderer)
        
        # Load and scale logo
        logo_path = os.path.join(IMAGES_DIR, "graybots.png")
        raw = pygame.image.load(logo_path).convert_alpha()
        # Scale to 70% of previous size for better balance
        new_w = int(raw.get_width() * 0.7)
        new_h = int(raw.get_height() * 0.7)
        self.logo_animator = LogoAnimator(pygame.transform.smoothscale(raw, (new_w, new_h)))
        
        # Start button
        self.button_rect = pygame.Rect(width // 2 - 100, height // 2 + 180, 200, 50)
        self.button_font = pygame.font.Font(FONT_RAJDHANI, 30)
        self.button = Button("START", self.button_font, self.button_rect, self.skip)

    @property
    def is_done(self) -> bool:
        return self.state == SplashScreen.DONE

    def check_click(self, pos):
        """Check if click or gesture is on start button."""
        if self.state == SplashScreen.DISPLAY:
            # Simulate event
            event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {'button': 1, 'pos': pos})
            self.button.handle_event(event)
            return True
        return False

    def skip(self):
        if self.state == SplashScreen.DISPLAY:
            self.state = SplashScreen.FADING
            self._timer = 0.0

    def update(self, dt: float):
        self.animation_controller.update(dt)
        self.background.update(dt)
        self.logo_animator.update(dt)

        if self.state == SplashScreen.FADING:
            self._timer += dt
            if self._timer >= self._fade_duration:
                self.state = SplashScreen.DONE

    def draw(self, surface: pygame.Surface, cursor_pos):
        self.background.draw(surface)
        
        center_x, center_y = self.width // 2, self.height // 2
        # Move logo up by 150 pixels instead of 50
        logo_pos, breathe = self.logo_animator.get_draw_info(center_x, center_y - 150)
        self.logo_animator.draw(surface, logo_pos, breathe)
        
        self.hud.draw(surface)
        
        # Draw Title (Font size reduced from 82 to 64)
        title_surf = self.text_renderer.render_text(TITLE_TEXT, FONT_ORBITRON, 64, (255, 255, 255), shadow=True)
        surface.blit(title_surf, title_surf.get_rect(center=(center_x, center_y + 100)))
        
        # Update and draw button
        self.button.update(cursor_pos)
        self.button.draw(surface)
