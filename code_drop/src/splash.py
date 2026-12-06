
import math
import os
import pygame
from .splash_assets import FONTS_DIR, FONT_EXO2, FONT_ROBOTO_MONO
from .animated_background import AnimatedBackground
from .ui.components import Button, draw_bevel_rect, draw_glossy_circle
from .ui.theme import COLORS
from .ui.color_utils import hex_to_rgb

_BRUCE_FONT = os.path.join(FONTS_DIR, "BruceForeverRegular-X3jd2.ttf")
_TEXT_PRIMARY = hex_to_rgb(COLORS["text_primary"])
_TEXT_SECONDARY = hex_to_rgb(COLORS["text_secondary"])
_TEXT_MUTED = hex_to_rgb(COLORS["text_muted"])
_SURFACE_CARD = hex_to_rgb(COLORS["surface_card"])
_SURFACE_RECESSED = hex_to_rgb(COLORS["surface_recessed"])
_BORDER = hex_to_rgb(COLORS["border_primary"])
_ACCENT = hex_to_rgb(COLORS["accent_primary"])
_ACCENT_LIGHT = hex_to_rgb(COLORS["accent_secondary"])
_PURPLE = hex_to_rgb(COLORS["accent_purple"])
_GREEN = hex_to_rgb(COLORS["success"])
_RED = hex_to_rgb(COLORS["danger"])


class SplashScreen:
    """Clean CLUTCH CODE title screen with snappy fade transition into the game menu."""

    DISPLAY = "display"
    FADING = "fading"
    DONE = "done"

    def __init__(self, width=800, height=600):
        self.width = width
        self.height = height
        self.state = SplashScreen.DISPLAY
        self._timer = 0.0
        self._elapsed = 0.0
        self._fade_duration = 0.35

        self.background = AnimatedBackground(width, height)

        try:
            self._title_font = pygame.font.Font(_BRUCE_FONT, 76)
        except (FileNotFoundError, OSError):
            self._title_font = pygame.font.SysFont("Consolas", 76, bold=True)

        try:
            self._sub_font = pygame.font.Font(FONT_ROBOTO_MONO, 17)
            self._hint_font = pygame.font.Font(FONT_ROBOTO_MONO, 13)
            self._btn_font = pygame.font.Font(FONT_EXO2, 24)
        except (FileNotFoundError, OSError):
            self._sub_font = pygame.font.SysFont("Consolas", 17)
            self._hint_font = pygame.font.SysFont("Consolas", 13)
            self._btn_font = pygame.font.SysFont("Consolas", 24, bold=True)

        btn_w, btn_h = 240, 58
        self.button_rect = pygame.Rect(width // 2 - btn_w // 2, height // 2 + 52, btn_w, btn_h)
        self.button = Button("PLAY", self._btn_font, self.button_rect, self.skip)

    @property
    def is_done(self) -> bool:
        return self.state == SplashScreen.DONE

    def check_click(self, pos):
        """Check if click or gesture is on the play button."""
        if self.state == SplashScreen.DISPLAY:
            event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"button": 1, "pos": pos})
            self.button.handle_event(event)
            return True
        return False

    def skip(self):
        if self.state == SplashScreen.DISPLAY:
            self.state = SplashScreen.FADING
            self._timer = 0.0

    def update(self, dt: float):
        self._elapsed += dt
        self.background.update(dt)
        if self.state == SplashScreen.FADING:
            self._timer += dt
            if self._timer >= self._fade_duration:
                self.state = SplashScreen.DONE

    def draw(self, surface: pygame.Surface, cursor_pos):
        self.background.draw(surface)

        cx, cy = self.width // 2, self.height // 2

        # Static decorative arcade badges flanking the title
        left_badges = [
            (cx - 330, cy - 115, "</>", _PURPLE),
            (cx - 290, cy + 45, "{ }", _ACCENT),
        ]
        right_badges = [
            (cx + 330, cy - 115, "?", _GREEN),
            (cx + 290, cy + 45, "+", _RED),
        ]
        for bx, by, sym, col in left_badges + right_badges:
            if 40 < bx < self.width - 40:
                draw_glossy_circle(surface, (bx, by), 22, col)
                ss = self._sub_font.render(sym, True, _TEXT_PRIMARY)
                surface.blit(ss, ss.get_rect(center=(bx, by - 1)))

        # Two-tone game title ("CLUTCH" white + "DROP" warm gold) with crisp 3D drop shadow
        clutch_s = self._title_font.render("CLUTCH ", True, _TEXT_PRIMARY)
        code_s = self._title_font.render("DROP", True, _ACCENT_LIGHT)
        clutch_sh = self._title_font.render("CLUTCH ", True, (14, 10, 34))
        code_sh = self._title_font.render("DROP", True, (14, 10, 34))

        total_w = clutch_s.get_width() + code_s.get_width()
        start_x = cx - total_w // 2
        title_y = cy - 96 - clutch_s.get_height() // 2

        surface.blit(clutch_sh, (start_x, title_y + 6))
        surface.blit(code_sh, (start_x + clutch_s.get_width(), title_y + 6))
        surface.blit(clutch_s, (start_x, title_y))
        surface.blit(code_s, (start_x + clutch_s.get_width(), title_y))

        # Decorative 3D accent bar under title
        bar_w = 140
        bar_rect = pygame.Rect(cx - bar_w // 2, cy - 38, bar_w, 6)
        pygame.draw.rect(surface, (14, 10, 34), bar_rect.move(0, 2), border_radius=3)
        pygame.draw.rect(surface, _ACCENT, bar_rect, border_radius=3)

        # Tagline
        sub_surf = self._sub_font.render("Code Completion & Trivia — Beat the Clock!", True, _TEXT_SECONDARY)
        surface.blit(sub_surf, sub_surf.get_rect(center=(cx, cy + 4)))

        # Play button
        self.button.update(cursor_pos)
        self.button.draw(surface)

        # Keyboard hint
        hint_surf = self._hint_font.render("Press Enter or Space to start", True, _TEXT_MUTED)
        surface.blit(hint_surf, hint_surf.get_rect(center=(cx, self.button_rect.bottom + 24)))

        # Tactile mode pills at bottom
        modes = [
            ("Mouse", _PURPLE),
            ("Keyboard", _ACCENT),
            ("Hand Tracking", _GREEN),
        ]
        pill_h = 30
        pill_gap = 12
        pill_widths = [self._hint_font.size(m)[0] + 34 for m, _ in modes]
        total_pills_w = sum(pill_widths) + pill_gap * (len(modes) - 1)
        px = cx - total_pills_w // 2
        py = self.height - 54
        for (label, dot_col), pw in zip(modes, pill_widths):
            p_rect = pygame.Rect(px, py, pw, pill_h)
            draw_bevel_rect(surface, p_rect, _SURFACE_CARD, radius=10, lip=3, gloss=False)
            draw_glossy_circle(surface, (p_rect.x + 14, p_rect.centery - 1), 4, dot_col)
            ls = self._hint_font.render(label, True, _TEXT_SECONDARY)
            surface.blit(ls, ls.get_rect(midleft=(p_rect.x + 24, p_rect.centery - 1)))
            px += pw + pill_gap

        # Smooth fade-out overlay
        if self.state == SplashScreen.FADING:
            alpha = int(min(255, (self._timer / self._fade_duration) * 255))
            fade = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            fade.fill((23, 14, 58, alpha))
            surface.blit(fade, (0, 0))
