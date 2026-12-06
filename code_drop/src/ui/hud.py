"""
HUD rendering: header bar (score, lives, level), cursor overlay, game-over panel.
Accepts dynamic window dimensions so it works with resizable windows.
Uses the splash screen's futuristic theme colors.
"""

import pygame
from src.ui.theme import COLORS
from src.ui.color_utils import hex_to_rgb
from src.ui.components import draw_bevel_rect, draw_glossy_circle
from config import (
    HEADER_HEIGHT_RATIO,
    LIVES_START,
    CURSOR_IDLE_RADIUS,
    CURSOR_GRAB_RADIUS,
)


# Pre-convert theme colors
_BG_RGB = hex_to_rgb(COLORS["bg_top"])
_BG_MID = hex_to_rgb(COLORS["bg_mid"])
_SURFACE_SECONDARY = hex_to_rgb(COLORS["surface_secondary"])
_SURFACE_RECESSED = hex_to_rgb(COLORS["surface_recessed"])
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
    """Handles all HUD elements: header, cursor, game-over/victory panels."""

    def __init__(self):
        pass

    def _draw_heart(self, filled: bool, size: int = 24) -> pygame.Surface:
        """Draw a crisp heart shape."""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        color = _DANGER_RGB if filled else (*_MUTED_RGB, 90)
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
        """Draw a tactile 2D game HUD header with coin-style score & heart pills."""
        win_w = surface.get_width()
        header_cy = header_rect.centery

        pygame.draw.rect(surface, _SURFACE_SECONDARY, header_rect)
        pygame.draw.line(surface, _BORDER_RGB, (0, header_rect.bottom), (win_w, header_rect.bottom), 2)

        # Left side: language icon + name + amber level badge
        text_x = 24
        if language_icon:
            icon_rect = language_icon.get_rect(midleft=(text_x, header_cy))
            surface.blit(language_icon, icon_rect)
            text_x = icon_rect.right + 12
        else:
            draw_glossy_circle(surface, (text_x + 8, header_cy), 8, _ACCENT_RGB)
            text_x += 26

        title_text = language if language else f"Level {level}/{total}"
        title_surf = font_header.render(title_text, True, _TEXT_RGB)
        surface.blit(title_surf, title_surf.get_rect(midleft=(text_x, header_cy)))

        if language:
            lvl_txt = f"{level} / {total}"
            lvl_s = font_small.render(lvl_txt, True, _TEXT_RGB)
            pill_w = lvl_s.get_width() + 24
            pill_h = 30
            pill_rect = pygame.Rect(text_x + title_surf.get_width() + 16, header_cy - pill_h // 2, pill_w, pill_h)
            draw_bevel_rect(surface, pill_rect, _ACCENT_RGB, radius=10, lip=3, gloss=True)
            surface.blit(lvl_s, lvl_s.get_rect(center=(pill_rect.centerx, pill_rect.centery - 1)))

        # Right side: Coin-style Score Counter (like the reference 203894 pill)
        score_val = font_score.render(f"{score}", True, _TEXT_RGB)
        pill_h = 42
        score_pill_w = max(136, score_val.get_width() + 56)
        score_pill = pygame.Rect(win_w - 24 - score_pill_w, header_cy - pill_h // 2, score_pill_w, pill_h)
        pygame.draw.rect(surface, _SURFACE_RECESSED, score_pill, border_radius=12)
        pygame.draw.rect(surface, _BORDER_RGB, score_pill, width=2, border_radius=12)
        draw_glossy_circle(surface, (score_pill.x + 8, header_cy), 18, _ACCENT_RGB)
        star_s = font_small.render("$", True, (255, 255, 255))
        surface.blit(star_s, star_s.get_rect(center=(score_pill.x + 8, header_cy - 1)))
        surface.blit(score_val, score_val.get_rect(midright=(score_pill.right - 16, header_cy)))

        # Lives pill to the left of Score pill
        heart_size = 22
        heart_gap = 28
        hearts_w = LIVES_START * heart_gap - (heart_gap - heart_size)
        lives_pill_w = hearts_w + 28
        lives_pill = pygame.Rect(score_pill.left - 18 - lives_pill_w, header_cy - pill_h // 2, lives_pill_w, pill_h)
        pygame.draw.rect(surface, _SURFACE_RECESSED, lives_pill, border_radius=12)
        pygame.draw.rect(surface, _BORDER_RGB, lives_pill, width=2, border_radius=12)

        heart_start_x = lives_pill.x + 14
        heart_y = lives_pill.centery - heart_size // 2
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
                pygame.draw.line(surface, _ACCENT_SECONDARY, (int(x), int(y)), (int(chip_center[0]), int(chip_center[1])), width=2)
        else:
            radius = CURSOR_IDLE_RADIUS
            pygame.draw.circle(surface, _ACCENT_SECONDARY, (int(x), int(y)), radius, width=2)

    def _draw_end_modal(self, surface, title_text, title_color, score, snippets_completed, total_snippets,
                        font_large, font_small, font_score, is_new_high_score=False, best_score=0):
        """Shared modal renderer for Game Over and Victory screens."""
        win_w = surface.get_width()
        win_h = surface.get_height()

        overlay = pygame.Surface((win_w, win_h), pygame.SRCALPHA)
        overlay.fill((10, 12, 18, 200))
        surface.blit(overlay, (0, 0))

        pw, ph = 440, 384
        px = (win_w - pw) // 2
        py = (win_h - ph) // 2
        panel_rect = pygame.Rect(px, py, pw, ph)
        draw_bevel_rect(surface, panel_rect, _SURFACE_SECONDARY, radius=18, lip=6, gloss=False)

        title = font_large.render(title_text, True, title_color)
        surface.blit(title, title.get_rect(center=(win_w // 2, py + 44)))

        # Optional NEW HIGH SCORE! gold badge
        if is_new_high_score:
            badge_s = font_small.render("NEW HIGH SCORE!", True, (255, 255, 255))
            bw = badge_s.get_width() + 28
            bh = 28
            badge_rect = pygame.Rect(win_w // 2 - bw // 2, py + 72, bw, bh)
            draw_bevel_rect(surface, badge_rect, _ACCENT_RGB, radius=10, lip=3, gloss=True)
            surface.blit(badge_s, badge_s.get_rect(center=(badge_rect.centerx, badge_rect.centery - 1)))

        # Recessed stats container
        stats_y = py + (110 if is_new_high_score else 88)
        stats_rect = pygame.Rect(px + 28, stats_y, pw - 56, 118)
        pygame.draw.rect(surface, _SURFACE_RECESSED, stats_rect, border_radius=12)
        pygame.draw.rect(surface, _BORDER_RGB, stats_rect, width=2, border_radius=12)

        score_label = font_small.render("FINAL SCORE", True, _MUTED_RGB)
        score_text = font_score.render(f"{score}", True, _ACCENT_SECONDARY)
        surface.blit(score_label, score_label.get_rect(center=(stats_rect.centerx, stats_rect.y + 20)))
        surface.blit(score_text, score_text.get_rect(center=(stats_rect.centerx, stats_rect.y + 52)))

        if total_snippets is not None:
            info_txt = f"{snippets_completed} / {total_snippets} completed  ·  BEST: {best_score}"
        else:
            info_txt = f"BEST: {best_score}"
        complete_text = font_small.render(info_txt, True, _TEXT_SECONDARY)
        surface.blit(complete_text, complete_text.get_rect(center=(stats_rect.centerx, stats_rect.bottom - 20)))

        # Side-by-side Play Again & Main Menu buttons
        btn_w, btn_h = 184, 46
        btn_gap = 16
        total_btn_w = btn_w * 2 + btn_gap
        start_x = win_w // 2 - total_btn_w // 2
        btn_y = py + ph - 122

        mouse_pos = pygame.mouse.get_pos()
        self._restart_btn_rect = pygame.Rect(start_x, btn_y, btn_w, btn_h)
        self._menu_btn_rect = pygame.Rect(start_x + btn_w + btn_gap, btn_y, btn_w, btn_h)
        self._quit_btn_rect = pygame.Rect(win_w // 2 - 80, btn_y + btn_h + 12, 160, 40)

        r_hover = self._restart_btn_rect.collidepoint(mouse_pos)
        m_hover = self._menu_btn_rect.collidepoint(mouse_pos)
        q_hover = self._quit_btn_rect.collidepoint(mouse_pos)

        r_bg = tuple(min(255, c + 18) for c in _SUCCESS_RGB) if r_hover else _SUCCESS_RGB
        draw_bevel_rect(surface, self._restart_btn_rect, r_bg, radius=12, lip=5, gloss=True)
        rs = font_small.render("PLAY AGAIN (R)", True, _TEXT_RGB)
        surface.blit(rs, rs.get_rect(center=(self._restart_btn_rect.centerx, self._restart_btn_rect.centery - 2)))

        m_bg = tuple(min(255, c + 18) for c in _ACCENT_RGB) if m_hover else _ACCENT_RGB
        draw_bevel_rect(surface, self._menu_btn_rect, m_bg, radius=12, lip=5, gloss=True)
        ms = font_small.render("MAIN MENU (M)", True, _TEXT_RGB)
        surface.blit(ms, ms.get_rect(center=(self._menu_btn_rect.centerx, self._menu_btn_rect.centery - 2)))

        q_bg = (242, 246, 252) if q_hover else (226, 232, 240)
        draw_bevel_rect(surface, self._quit_btn_rect, q_bg, radius=10, lip=4, gloss=True)
        qs = font_small.render("QUIT (ESC)", True, (30, 34, 58))
        surface.blit(qs, qs.get_rect(center=(self._quit_btn_rect.centerx, self._quit_btn_rect.centery - 2)))

    def draw_game_over(self, surface, score, snippets_completed, total_snippets, font_large, font_small, font_score,
                       is_new_high_score=False, best_score=0):
        """Draw game-over overlay with dynamic window size and clickable buttons."""
        self._draw_end_modal(
            surface, "GAME OVER", _DANGER_RGB,
            score, snippets_completed, total_snippets,
            font_large, font_small, font_score,
            is_new_high_score=is_new_high_score,
            best_score=best_score,
        )

    def draw_victory(self, surface, score, font_large, font_small, font_score,
                     snippets_completed=None, total_snippets=None,
                     is_new_high_score=False, best_score=0):
        """Draw victory overlay with clickable buttons."""
        self._draw_end_modal(
            surface, "VICTORY!", _SUCCESS_RGB,
            score, snippets_completed, total_snippets,
            font_large, font_small, font_score,
            is_new_high_score=is_new_high_score,
            best_score=best_score,
        )
        pygame.draw.rect(surface, _CARD_RGB, self._quit_btn_rect, border_radius=8)
        pygame.draw.rect(surface, _BORDER_RGB, self._quit_btn_rect, width=2, border_radius=8)
        qs = font_small.render("QUIT (ESC)", True, _TEXT_SECONDARY)
        surface.blit(qs, qs.get_rect(center=self._quit_btn_rect.center))
