"""
HUD rendering: header bar (score, lives, level), cursor overlay, game-over panel.
Accepts dynamic window dimensions so it works with resizable windows.
Uses the splash screen's futuristic theme colors.
"""

import pygame
from src.ui.theme import COLORS
from src.ui.color_utils import hex_to_rgb
from config import (
    HEADER_HEIGHT_RATIO,
    LIVES_START,
    CURSOR_IDLE_RADIUS,
    CURSOR_GRAB_RADIUS,
)


# Pre-convert theme colors
_BG_RGB = hex_to_rgb(COLORS["bg_top"])
_CARD_RGB = hex_to_rgb(COLORS["surface_card"])
_BORDER_RGB = hex_to_rgb(COLORS["border_primary"])
_TEXT_RGB = hex_to_rgb(COLORS["text_primary"])
_TEXT_SECONDARY = hex_to_rgb(COLORS["text_secondary"])
_MUTED_RGB = hex_to_rgb(COLORS["text_muted"])
_ACCENT_RGB = hex_to_rgb(COLORS["accent_primary"])
_ACCENT_SECONDARY = hex_to_rgb(COLORS["accent_secondary"])
_DANGER_RGB = hex_to_rgb(COLORS["danger"])
_SUCCESS_RGB = hex_to_rgb(COLORS["success"])


class UI:
    """Handles all HUD elements: header, cursor, game-over panel."""

    def __init__(self):
        pass

    def _draw_heart(self, filled: bool, size: int = 26) -> pygame.Surface:
        """Draw a simple heart shape. Size 26 by default for bigger hearts."""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        color = _DANGER_RGB if filled else _MUTED_RGB
        cx = size // 2
        cy = size // 3
        r = size // 4
        pygame.draw.circle(surf, color, (cx - r, cy + 1), r)
        pygame.draw.circle(surf, color, (cx + r, cy + 1), r)
        pts = [(cx - (r + 2), cy + 2), (cx, size - 2), (cx + r + 2, cy + 2)]
        pygame.draw.polygon(surf, color, pts)
        return surf

    def draw_header(self, surface, header_rect, score, lives, level, total, font_header, font_score, font_small,
                    language: str = "", language_icon=None):
        """Draw the header bar using a dynamically provided rect."""
        win_w = surface.get_width()
        header_bottom = header_rect.bottom
        header_centery = header_rect.centery

        pygame.draw.rect(surface, _CARD_RGB, header_rect)
        pygame.draw.line(surface, _BORDER_RGB, (0, header_bottom), (win_w, header_bottom))

        # Left side: language icon + title
        text_x = 20
        if language_icon:
            icon_rect = language_icon.get_rect(midleft=(20, header_centery))
            surface.blit(language_icon, icon_rect)
            text_x = icon_rect.right + 10
        else:
            icon = font_header.render("⧩", True, _ACCENT_RGB)
            icon_y = header_centery - icon.get_height() // 2
            surface.blit(icon, (20, icon_y))
            text_x = 48

        if language:
            title_text = f"{language}"
            sub_text = f"Level {level}/{total}"
        else:
            title_text = f"Level {level}/{total}"
            sub_text = ""

        title_surf = font_header.render(title_text, True, _TEXT_RGB)
        title_y = header_centery - title_surf.get_height() // 2
        surface.blit(title_surf, (text_x, title_y))

        if sub_text:
            diff_surf = font_small.render(sub_text, True, _MUTED_RGB)
            diff_y = header_centery - diff_surf.get_height() // 2
            surface.blit(diff_surf, (text_x + title_surf.get_width() + 12, diff_y))

        score_surf = font_score.render(f"{score:>5}", True, _TEXT_RGB)
        score_rect = score_surf.get_rect(right=win_w - 20, centery=header_centery)
        surface.blit(score_surf, score_rect)

        score_label = font_small.render("SCORE", True, _MUTED_RGB)
        score_label_rect = score_label.get_rect(right=score_rect.right, bottom=score_rect.top - 4)
        surface.blit(score_label, score_label_rect)

        heart_size = 26
        heart_gap = 30
        hearts_total_w = LIVES_START * heart_gap
        heart_start_x = score_rect.left - hearts_total_w - 24
        heart_y = header_centery - heart_size // 2
        for i in range(LIVES_START):
            heart = self._draw_heart(i < lives, heart_size)
            surface.blit(heart, (heart_start_x + i * heart_gap, heart_y))

    def draw_cursor(self, surface, x, y, is_grabbing, holding_chip=False, chip_center=None):
        """Draw the hand cursor overlay."""
        if is_grabbing:
            radius = CURSOR_GRAB_RADIUS
            pygame.draw.circle(surface, _ACCENT_RGB, (int(x), int(y)), radius)
            pygame.draw.circle(surface, (255, 255, 255), (int(x), int(y)), radius, width=1)
            if holding_chip and chip_center:
                pygame.draw.line(surface, _ACCENT_RGB, (int(x), int(y)), (int(chip_center[0]), int(chip_center[1])), width=2)
        else:
            radius = CURSOR_IDLE_RADIUS
            pygame.draw.circle(surface, _ACCENT_RGB, (int(x), int(y)), radius, width=2)

    def draw_game_over(self, surface, score, snippets_completed, total_snippets, font_large, font_small, font_score):
        """Draw game-over overlay with dynamic window size and clickable buttons."""
        win_w = surface.get_width()
        win_h = surface.get_height()

        overlay = pygame.Surface((win_w, win_h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        pw, ph = 400, 300
        px = (win_w - pw) // 2
        py = (win_h - ph) // 2
        panel_rect = pygame.Rect(px, py, pw, ph)
        pygame.draw.rect(surface, _CARD_RGB, panel_rect, border_radius=12)
        pygame.draw.rect(surface, _BORDER_RGB, panel_rect, width=2, border_radius=12)

        title = font_large.render("GAME OVER", True, _DANGER_RGB)
        title_rect = title.get_rect(center=(win_w // 2, py + 40))
        surface.blit(title, title_rect)

        score_text = font_score.render(f"{score}", True, _TEXT_RGB)
        score_label = font_small.render("Final Score", True, _MUTED_RGB)
        surface.blit(score_label, (win_w // 2 - score_label.get_width() // 2, py + 80))
        surface.blit(score_text, (win_w // 2 - score_text.get_width() // 2, py + 100))

        complete_text = font_small.render(f"Snippets: {snippets_completed} / {total_snippets}", True, _MUTED_RGB)
        surface.blit(complete_text, (win_w // 2 - complete_text.get_width() // 2, py + 140))

        # Restart button (clickable with mouse/touchpad)
        btn_w, btn_h = 180, 44
        restart_btn_x = win_w // 2 - btn_w // 2
        restart_btn_y = py + 185
        self._restart_btn_rect = pygame.Rect(restart_btn_x, restart_btn_y, btn_w, btn_h)
        pygame.draw.rect(surface, _ACCENT_RGB, self._restart_btn_rect, border_radius=8)
        pygame.draw.rect(surface, _ACCENT_SECONDARY, self._restart_btn_rect, width=2, border_radius=8)
        rs = font_small.render("RESTART (R)", True, _TEXT_RGB)
        surface.blit(rs, rs.get_rect(center=self._restart_btn_rect.center))

        # Quit button (clickable with mouse/touchpad)
        quit_btn_y = restart_btn_y + btn_h + 8
        self._quit_btn_rect = pygame.Rect(restart_btn_x, quit_btn_y, btn_w, btn_h)
        pygame.draw.rect(surface, _CARD_RGB, self._quit_btn_rect, border_radius=8)
        pygame.draw.rect(surface, _BORDER_RGB, self._quit_btn_rect, width=2, border_radius=8)
        qs = font_small.render("QUIT (ESC)", True, _TEXT_SECONDARY)
        surface.blit(qs, qs.get_rect(center=self._quit_btn_rect.center))

    def draw_victory(self, surface, score, font_large, font_small, font_score):
        """Draw victory overlay with clickable buttons."""
        win_w = surface.get_width()
        win_h = surface.get_height()

        overlay = pygame.Surface((win_w, win_h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        pw, ph = 400, 300
        px = (win_w - pw) // 2
        py = (win_h - ph) // 2
        panel_rect = pygame.Rect(px, py, pw, ph)
        pygame.draw.rect(surface, _CARD_RGB, panel_rect, border_radius=12)
        pygame.draw.rect(surface, _BORDER_RGB, panel_rect, width=2, border_radius=12)

        title = font_large.render("VICTORY!", True, _SUCCESS_RGB)
        title_rect = title.get_rect(center=(win_w // 2, py + 40))
        surface.blit(title, title_rect)

        score_text = font_score.render(f"{score}", True, _TEXT_RGB)
        score_label = font_small.render("Final Score", True, _MUTED_RGB)
        surface.blit(score_label, (win_w // 2 - score_label.get_width() // 2, py + 80))
        surface.blit(score_text, (win_w // 2 - score_text.get_width() // 2, py + 100))

        # Restart button (clickable)
        btn_w, btn_h = 180, 44
        restart_btn_x = win_w // 2 - btn_w // 2
        restart_btn_y = py + 185
        self._restart_btn_rect = pygame.Rect(restart_btn_x, restart_btn_y, btn_w, btn_h)
        pygame.draw.rect(surface, _ACCENT_RGB, self._restart_btn_rect, border_radius=8)
        pygame.draw.rect(surface, _ACCENT_SECONDARY, self._restart_btn_rect, width=2, border_radius=8)
        rs = font_small.render("RESTART (R)", True, _TEXT_RGB)
        surface.blit(rs, rs.get_rect(center=self._restart_btn_rect.center))

        # Quit button (clickable)
        quit_btn_y = restart_btn_y + btn_h + 8
        self._quit_btn_rect = pygame.Rect(restart_btn_x, quit_btn_y, btn_w, btn_h)
        pygame.draw.rect(surface, _CARD_RGB, self._quit_btn_rect, border_radius=8)
        pygame.draw.rect(surface, _BORDER_RGB, self._quit_btn_rect, width=2, border_radius=8)
        qs = font_small.render("QUIT (ESC)", True, _TEXT_SECONDARY)
        surface.blit(qs, qs.get_rect(center=self._quit_btn_rect.center))
