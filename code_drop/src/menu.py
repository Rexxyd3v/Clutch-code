
import os as os_mod
from typing import Optional
import pygame
from src.ui.theme import COLORS, RADIUS, SPACING
from src.ui.color_utils import hex_to_rgb
from src.animated_background import AnimatedBackground
from src.ui.components import Button, draw_bevel_rect, draw_banner_plate, draw_glossy_circle
from src.question_editor import QuestionEditor

IMAGES_DIR = os_mod.path.join(os_mod.path.dirname(os_mod.path.dirname(__file__)), "assets", "images")

_BG_RGB = hex_to_rgb(COLORS["bg_top"])
_BG_MID = hex_to_rgb(COLORS["bg_mid"])
_CARD_RGB = hex_to_rgb(COLORS["surface_card"])
_SURFACE_SECONDARY = hex_to_rgb(COLORS["surface_secondary"])
_BORDER_RGB = hex_to_rgb(COLORS["border_primary"])
_BORDER_SECONDARY = hex_to_rgb(COLORS["border_secondary"])
_TEXT_RGB = hex_to_rgb(COLORS["text_primary"])
_TEXT_SECONDARY = hex_to_rgb(COLORS["text_secondary"])
_MUTED_RGB = hex_to_rgb(COLORS["text_muted"])
_ACCENT_RGB = hex_to_rgb(COLORS["accent_primary"])
_ACCENT_SECONDARY = hex_to_rgb(COLORS["accent_secondary"])
_SUCCESS_RGB = hex_to_rgb(COLORS["success"])
_DANGER_RGB = hex_to_rgb(COLORS["danger"])
_WARNING_RGB = hex_to_rgb(COLORS["warning"])
_HOVER_GLOW = hex_to_rgb(COLORS["hover_glow"])

TOP_BAR_HEIGHT_RATIO = 0.11
PANEL_WIDTH_RATIO = 0.78
PANEL_TOP_MARGIN_RATIO = 0.15
BOTTOM_BAR_HEIGHT_RATIO = 0.10


class TopBar:
    def __init__(self, rect):
        self.rect = rect

    def draw(self, surface, logo_text, step_text, page_title, fl, fs, ft):
        p = SPACING["large"]
        # Wordmark on left
        surf = fl.render(logo_text, True, _ACCENT_SECONDARY)
        surface.blit(surf, (p, self.rect.centery - surf.get_height() // 2))

        # 'Character Select'-style banner plate in center
        if page_title:
            bw = max(280, ft.size(page_title)[0] + 90)
            bh = min(54, self.rect.height - 14)
            banner_rect = pygame.Rect(self.rect.centerx - bw // 2, self.rect.centery - bh // 2, bw, bh)
            draw_banner_plate(surface, banner_rect, page_title, ft)

        if step_text:
            ss = fs.render(step_text, True, _TEXT_SECONDARY)
            surface.blit(ss, ss.get_rect(midright=(self.rect.right - p, self.rect.centery)))


class ActionBar:
    def __init__(self, rect):
        self.rect = rect

    def draw(self, surface, pl, sl, fp, fs, pr=None, sr=None, ph=False, sh=False, hint_text=None):
        if pr and pl:
            self._btn(surface, pr, pl, fp, True, ph)
        if sr and sl:
            self._btn(surface, sr, sl, fs, False, sh)
        if hint_text and fs:
            hs = fs.render(hint_text, True, _TEXT_SECONDARY)
            surface.blit(hs, hs.get_rect(center=self.rect.center))

    def _btn(self, surface, rect, label, font, primary=True, hovered=False):
        face = _SUCCESS_RGB if primary else (226, 232, 240)
        if hovered:
            face = tuple(min(255, c + 18) for c in face)
        tc = _TEXT_RGB if primary else (30, 34, 58)
        draw_bevel_rect(surface, rect, face, radius=RADIUS["button_radius"], lip=5, gloss=True)
        s = font.render(label, True, tc)
        surface.blit(s, s.get_rect(center=(rect.centerx, rect.centery - 2)))


class GlassPanel:
    def __init__(self, rect):
        self.rect = rect

    def draw(self, surface):
        pr = RADIUS["panel_radius"]
        bg = hex_to_rgb(COLORS["surface_panel"])
        draw_bevel_rect(surface, self.rect, bg, radius=pr, lip=6, gloss=False)


_CARD_ACCENTS = [
    hex_to_rgb(COLORS["accent_primary"]),   # Amber/Gold
    hex_to_rgb(COLORS["accent_purple"]),    # Purple
    hex_to_rgb(COLORS["success"]),          # Green
    hex_to_rgb(COLORS["accent_blue"]),      # Blue
]


_CARD_BADGE_LABELS = {
    "math": "MATH",
    "coding": "CODE",
    "tup": "TUP",
    "science": "SCIENCE",
    "english": "ENGLISH",
}


class LanguageCard:
    def __init__(self, rect, key, label, snippet_count, color_idx=0, best_score=0):
        self.rect = rect
        self.key = key
        self.label = label
        self.snippet_count = snippet_count
        self.best_score = best_score
        self.accent = _CARD_ACCENTS[color_idx % len(_CARD_ACCENTS)]
        self.hovered = False
        self.selected = False
        self._load_icon()

    def _load_icon(self):
        self.icon = None
        p = os_mod.path.join(IMAGES_DIR, f"{self.key}.png")
        if os_mod.path.exists(p):
            try:
                raw = pygame.image.load(p)
                rw, rh = raw.get_size()
                sc = min(50 / rw, 50 / rh)
                self.icon = pygame.transform.smoothscale(raw, (int(rw * sc), int(rh * sc)))
            except Exception:
                self.icon = None

    def update_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)

    def draw(self, surface, fn, fc):
        r = self.rect
        br = RADIUS["card_radius"]
        face = tuple(min(255, c + 12) for c in _CARD_RGB) if (self.hovered or self.selected) else _CARD_RGB
        border_col = _ACCENT_SECONDARY if self.selected else (self.accent if self.hovered else (20, 22, 38))

        draw_bevel_rect(surface, r, face, radius=br, lip=6, border_color=border_col, gloss=True)

        # Recessed dark inner frame (like the character portrait box in the reference)
        inner_pad = 12
        plate_h = 38
        screen_rect = pygame.Rect(r.x + inner_pad, r.y + inner_pad, r.width - 2 * inner_pad, r.height - inner_pad * 2 - plate_h - 14)
        recessed = hex_to_rgb(COLORS["surface_recessed"])
        pygame.draw.rect(surface, recessed, screen_rect, border_radius=10)
        pygame.draw.rect(surface, _BORDER_RGB, screen_rect, width=1, border_radius=10)

        # Colored diagonal corner ribbon on top-right
        rib_pts = [
            (r.right - 34, r.y + 2),
            (r.right - 14, r.y + 2),
            (r.right - 2, r.y + 14),
            (r.right - 2, r.y + 34),
        ]
        pygame.draw.polygon(surface, self.accent, rib_pts)

        # Icon inside recessed screen, or colored monogram badge when no image exists
        if self.icon:
            surface.blit(self.icon, self.icon.get_rect(center=(screen_rect.centerx, screen_rect.centery - 18)))
        else:
            badge_txt = _CARD_BADGE_LABELS.get(self.key, self.label[:8].upper())
            badge_s = fn.render(badge_txt, True, _TEXT_RGB)
            bw = min(screen_rect.width - 24, max(88, badge_s.get_width() + 26))
            bh = min(46, badge_s.get_height() + 14)
            badge_rect = pygame.Rect(0, 0, bw, bh)
            badge_rect.center = (screen_rect.centerx, screen_rect.centery - 18)
            tinted = tuple(max(20, int(c * 0.45)) for c in self.accent)
            draw_bevel_rect(surface, badge_rect, tinted, radius=10, lip=3, border_color=self.accent, gloss=True)
            if badge_s.get_width() > bw - 12:
                badge_s = fc.render(badge_txt, True, _TEXT_RGB)
            surface.blit(badge_s, badge_s.get_rect(center=(badge_rect.centerx, badge_rect.centery - 1)))

        # Best score + snippet count at bottom of recessed screen
        best_txt = f"BEST: {self.best_score}" if self.best_score > 0 else "BEST: --"
        best_col = _ACCENT_SECONDARY if self.best_score > 0 else _MUTED_RGB
        bs = fc.render(best_txt, True, best_col)
        cs = fc.render(f"{self.snippet_count} snippets", True, _TEXT_SECONDARY)
        surface.blit(bs, bs.get_rect(midbottom=(screen_rect.centerx, screen_rect.bottom - cs.get_height() - 8)))
        surface.blit(cs, cs.get_rect(midbottom=(screen_rect.centerx, screen_rect.bottom - 5)))

        # Chunky colored bottom label plate (like Lorem / Ipsum / Dolor)
        plate_rect = pygame.Rect(r.x + inner_pad, r.bottom - plate_h - 12, r.width - 2 * inner_pad, plate_h)
        draw_bevel_rect(surface, plate_rect, self.accent, radius=10, lip=4, gloss=True)
        ns = fc.render(self.label, True, _TEXT_RGB)
        surface.blit(ns, ns.get_rect(center=(plate_rect.centerx, plate_rect.centery - 2)))


class Menu:
    """
    Main menu state machine: TITLE -> LANGUAGE -> INSTRUCTIONS -> (hands off to Game).

    Orchestrates the existing sub-components (TopBar, ActionBar, GlassPanel, LanguageCard)
    across three screens with a professional dashboard layout.
    """

    TITLE = "title"
    MODE = "mode"
    LANGUAGE = "language"
    INSTRUCTIONS = "instructions"
    EDITOR = "editor"

    def __init__(self, snippet_manager, fonts, highscores=None):
        self.snippet_manager = snippet_manager
        self.fonts = fonts
        self.highscores = highscores
        self.state = Menu.MODE
        self.chosen_mode = snippet_manager.mode if hasattr(snippet_manager, "mode") else "code"
        self.start_requested = False
        self.chosen_language = ""
        self._selected_key = None

        # Animation / timing
        self._timer = 0.0
        self._bg_alpha = 0

        # Layout rects (set in _calc_layout)
        self.top_bar = None
        self.panel = None
        self.action_bar = None
        self._top_bar_rect = pygame.Rect(0, 0, 100, 50)
        self._panel_rect = pygame.Rect(0, 0, 100, 100)
        self._action_bar_rect = pygame.Rect(0, 0, 100, 50)

        # Button rects and components
        self._start_btn_rect = pygame.Rect(0, 0, 200, 50)
        self.start_btn = Button("START", fonts.get("header"), self._start_btn_rect, self._start_callback)
        self._back_btn_rect = pygame.Rect(0, 0, 120, 48)
        self.back_btn = Button("BACK", fonts.get("header"), self._back_btn_rect, self._back_callback, style="secondary")
        self._next_btn_rect = pygame.Rect(0, 0, 180, 48)
        self.next_btn = Button("SELECT LANGUAGE", fonts.get("header"), self._next_btn_rect, self._next_callback)
        self._edit_btn_rect = pygame.Rect(0, 0, 190, 44)
        self.edit_btn = Button("EDIT QUESTIONS", fonts.get("small"), self._edit_btn_rect, self._open_editor, style="amber")
        self._modes_btn_rect = pygame.Rect(0, 0, 130, 44)
        self.modes_btn = Button("MODES", fonts.get("small"), self._modes_btn_rect, self._back_to_modes, style="secondary")
        self._mode_card_rects: list[tuple[str, str, str, str, tuple, pygame.Rect]] = []
        self._hovered_mode: Optional[str] = None
        self.editor = QuestionEditor(snippet_manager, fonts, on_back=self._close_editor)

        # Language cards
        self.cards: list[LanguageCard] = []

        # Keyboard navigation state
        self._focused_card_index = -1  # -1 means no card focused
        self._active_button_index = 0  # For TITLE / INSTRUCTIONS button cycling
        self._card_grid_cols = 4

        # Background
        self._bg = AnimatedBackground(100, 100)

    def _start_callback(self):
        self.state = Menu.MODE
    def _back_to_modes(self):
        self.state = Menu.MODE
    def _select_mode(self, mode: str):
        self.chosen_mode = mode
        if hasattr(self.snippet_manager, "load_mode"):
            self.snippet_manager.load_mode(mode)
        self._selected_key = None
        self.chosen_language = ""
        self._focused_card_index = -1
        self.editor.refresh_categories()
        self._layout_cards()
        self.state = Menu.LANGUAGE
    def _back_callback(self):
        self.state = Menu.LANGUAGE
    def _next_callback(self):
        if self.state == Menu.INSTRUCTIONS and self.chosen_language:
            self.start_requested = True
    def _open_editor(self):
        self.editor.refresh_categories()
        self.state = Menu.EDITOR
    def _close_editor(self):
        self.state = Menu.LANGUAGE
        self._layout_cards()

    def get_score_key(self, category_key: str) -> str:
        """Namespace trivia high scores separately from code completion."""
        if self.chosen_mode == "trivia":
            return f"trivia_{category_key}"
        return category_key

    def _calc_layout(self, w, h):
        """Calculate all layout rects for the given window dimensions."""
        # Top navigation bar
        top_h = int(h * TOP_BAR_HEIGHT_RATIO)
        self._top_bar_rect = pygame.Rect(0, 0, w, top_h)

        # Action bar at the bottom
        bottom_h = int(h * BOTTOM_BAR_HEIGHT_RATIO)
        self._action_bar_rect = pygame.Rect(0, h - bottom_h, w, bottom_h)

        # Glass panel centered vertically between TopBar and ActionBar
        margin_v = max(20, int(h * 0.035))
        panel_w = int(w * PANEL_WIDTH_RATIO)
        panel_h = max(320, self._action_bar_rect.top - top_h - 2 * margin_v)
        panel_x = (w - panel_w) // 2
        panel_y = top_h + margin_v
        self._panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

        # Re-create sub-components
        self.top_bar = TopBar(self._top_bar_rect)
        self.panel = GlassPanel(self._panel_rect)
        self.action_bar = ActionBar(self._action_bar_rect)

        # Start button centered on title screen
        btn_w, btn_h = 240, 56
        cx, cy = w // 2, h // 2 + 65
        self.start_btn.rect = pygame.Rect(cx - btn_w // 2, cy - btn_h // 2, btn_w, btn_h)

        # Back / Next / Edit buttons cleanly centered inside the bottom ActionBar
        ab_cy = self._action_bar_rect.centery
        back_w, back_h = 140, 48
        next_w, next_h = 220, 48
        self.back_btn.rect = pygame.Rect(panel_x, ab_cy - back_h // 2, back_w, back_h)
        self.next_btn.rect = pygame.Rect(panel_x + panel_w - next_w, ab_cy - next_h // 2, next_w, next_h)
        self.modes_btn.rect = pygame.Rect(panel_x, ab_cy - 22, 130, 44)
        self.edit_btn.rect = pygame.Rect(panel_x + panel_w - 196, ab_cy - 22, 196, 44)

        # Two big mode cards inside panel
        p = self._panel_rect
        m_pad = 36
        m_gap = 28
        m_w = (p.width - 2 * m_pad - m_gap) // 2
        m_h = min(280, p.height - 2 * m_pad)
        m_y = p.centery - m_h // 2
        self._mode_card_rects = [
            (
                "code",
                "CODE COMPLETION",
                "Fill in the missing code line",
                "Python  ·  JS  ·  Java  ·  C++",
                hex_to_rgb(COLORS["accent_blue"]),
                pygame.Rect(p.x + m_pad, m_y, m_w, m_h),
            ),
            (
                "trivia",
                "TRIVIA GAME",
                "Pick the right answer fast",
                "Math · Science · TUP · Coding · English",
                hex_to_rgb(COLORS["accent_purple"]),
                pygame.Rect(p.x + m_pad + m_w + m_gap, m_y, m_w, m_h),
            ),
        ]

        # Language cards grid inside the panel
        self._layout_cards()

        # Animated background
        self._bg = AnimatedBackground(w, h)

    def _layout_cards(self):
        """Position language cards centered inside the panel area."""
        self.cards.clear()
        categories = self.snippet_manager.get_categories()
        if not categories:
            return

        p = self._panel_rect
        pad = SPACING["large"]
        available_w = p.width - 2 * pad
        available_h = p.height - 2 * pad

        # Determine grid dimensions: up to 4 per row
        n = len(categories)
        cols = min(4, n)
        rows = (n + cols - 1) // cols

        gap = SPACING["large"]
        card_w = min(220, (available_w - (cols - 1) * gap) // cols)
        card_h = min(190, (available_h - (rows - 1) * gap) // rows)

        grid_w = cols * card_w + (cols - 1) * gap
        grid_h = rows * card_h + (rows - 1) * gap
        start_x = p.centerx - grid_w // 2
        start_y = p.centery - grid_h // 2

        for idx, (key, label) in enumerate(categories):
            col = idx % cols
            row = idx // cols
            cx = start_x + col * (card_w + gap)
            cy = start_y + row * (card_h + gap)
            rect = pygame.Rect(cx, cy, card_w, card_h)
            count = self.snippet_manager.get_snippet_count(key)
            best = self.highscores.get_best(self.get_score_key(key)) if self.highscores else 0
            card = LanguageCard(rect, key, label, count, color_idx=idx, best_score=best)
            if key == self._selected_key:
                card.selected = True
            self.cards.append(card)

    # ── Public API used by game.py ──

    def notify_resize(self):
        """Recalculate layout on window resize."""
        # Force recalculation on next draw by invalidating current dimensions
        if self._top_bar_rect:
            self._top_bar_rect.width = 0  # triggers _calc_layout in draw()

    def update(self, dt: float):
        """Update animations and background."""
        self._timer += dt
        self._bg.update(dt)
        if self.state == Menu.EDITOR:
            self.editor.update(dt)

    def draw(self, surface, w, h):
        """Draw the current menu screen."""
        # Calculate layout if needed
        if self._top_bar_rect.w != w or self._top_bar_rect.h != int(h * TOP_BAR_HEIGHT_RATIO):
            self._calc_layout(w, h)

        # Animated background
        self._bg.draw(surface)

        if self.state == Menu.TITLE:
            self._draw_title(surface, w, h)
        elif self.state == Menu.MODE:
            self._draw_mode(surface, w, h)
        elif self.state == Menu.LANGUAGE:
            self._draw_language(surface, w, h)
        elif self.state == Menu.INSTRUCTIONS:
            self._draw_instructions(surface, w, h)
        elif self.state == Menu.EDITOR:
            self.editor.draw(surface, w, h)

    def update_hover(self, pos, w, h):
        """Update hover states for the given mouse position."""
        if self._top_bar_rect.w != w or self._top_bar_rect.h != int(h * TOP_BAR_HEIGHT_RATIO):
            self._calc_layout(w, h)

        if self.state == Menu.TITLE:
            self.start_btn.update(pos)
        elif self.state == Menu.MODE:
            self._hovered_mode = None
            for mode_key, _, _, _, _, rect in self._mode_card_rects:
                if rect.collidepoint(pos):
                    self._hovered_mode = mode_key
                    break
        elif self.state == Menu.LANGUAGE:
            for card in self.cards:
                card.update_hover(pos)
            self.modes_btn.update(pos)
            self.edit_btn.update(pos)
        elif self.state == Menu.INSTRUCTIONS:
            self.back_btn.update(pos)
            self.next_btn.update(pos)
        elif self.state == Menu.EDITOR:
            self.editor.update_hover(pos)

    def handle_event(self, event, w, h):
        """Handle mouse click events."""
        if self._top_bar_rect.w != w or self._top_bar_rect.h != int(h * TOP_BAR_HEIGHT_RATIO):
            self._calc_layout(w, h)

        if self.state == Menu.EDITOR:
            self.editor.handle_event(event, w, h)
            return

        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return

        pos = event.pos

        if self.state == Menu.TITLE:
            self.start_btn.handle_event(event)

        elif self.state == Menu.MODE:
            for mode_key, _, _, _, _, rect in self._mode_card_rects:
                if rect.collidepoint(pos):
                    self._select_mode(mode_key)
                    return

        elif self.state == Menu.LANGUAGE:
            if self.modes_btn.rect.collidepoint(pos):
                self.modes_btn.handle_event(event)
                return
            if self.edit_btn.rect.collidepoint(pos):
                self.edit_btn.handle_event(event)
                return
            for card in self.cards:
                if card.rect.collidepoint(pos):
                    # Deselect previous
                    for c in self.cards:
                        c.selected = False
                    card.selected = True
                    self._selected_key = card.key
                    self.chosen_language = card.key
                    # Auto-advance to instructions
                    self.state = Menu.INSTRUCTIONS

        elif self.state == Menu.INSTRUCTIONS:
            self.next_btn.handle_event(event)
            self.back_btn.handle_event(event)

    def handle_gesture(self, cursor_x, cursor_y, is_grabbing, w, h):
        """Handle grab/click gesture equivalent for camera users."""
        if is_grabbing:
            # Simulate a click at cursor position
            fake_event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {
                "button": 1,
                "pos": (int(cursor_x), int(cursor_y)),
            })
            self.handle_event(fake_event, w, h)

    def handle_key_event(self, event, w, h):
        """Handle keyboard navigation events for menu screens."""
        if self._top_bar_rect.w != w or self._top_bar_rect.h != int(h * TOP_BAR_HEIGHT_RATIO):
            self._calc_layout(w, h)

        if self.state == Menu.EDITOR:
            self.editor.handle_event(event, w, h)
            return

        if self.state == Menu.TITLE:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._start_callback()

        elif self.state == Menu.MODE:
            if event.key == pygame.K_1:
                self._select_mode("code")
            elif event.key == pygame.K_2:
                self._select_mode("trivia")

        elif self.state == Menu.LANGUAGE:
            if not self.cards:
                return
            n = len(self.cards)
            cols = min(4, n)
            if event.key == pygame.K_RIGHT:
                new_idx = self._focused_card_index + 1
                # Don't wrap to next row, just clamp
                if new_idx < n and (new_idx % cols) > (self._focused_card_index % cols):
                    self._focused_card_index = new_idx
                elif self._focused_card_index == -1:
                    self._focused_card_index = 0
            elif event.key == pygame.K_LEFT:
                if self._focused_card_index > 0:
                    self._focused_card_index -= 1
                elif self._focused_card_index == -1:
                    self._focused_card_index = 0
            elif event.key == pygame.K_DOWN:
                if self._focused_card_index >= 0:
                    new_idx = self._focused_card_index + cols
                    if new_idx < n:
                        self._focused_card_index = new_idx
                elif self._focused_card_index == -1:
                    self._focused_card_index = 0
            elif event.key == pygame.K_UP:
                if self._focused_card_index >= cols:
                    self._focused_card_index -= cols
                elif self._focused_card_index == -1:
                    self._focused_card_index = 0
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                if 0 <= self._focused_card_index < n:
                    card = self.cards[self._focused_card_index]
                    for c in self.cards:
                        c.selected = False
                    card.selected = True
                    self._selected_key = card.key
                    self.chosen_language = card.key
                    self.state = Menu.INSTRUCTIONS
                elif self._focused_card_index == -1 and n > 0:
                    # Focus first card if nothing focused
                    self._focused_card_index = 0
            elif event.key == pygame.K_TAB:
                # Tab cycles through cards
                modifiers = pygame.key.get_mods()
                if modifiers & pygame.KMOD_SHIFT:
                    self._focused_card_index = (self._focused_card_index - 1) % n if self._focused_card_index >= 0 else n - 1
                else:
                    self._focused_card_index = (self._focused_card_index + 1) % n if self._focused_card_index >= 0 else 0

            # Update hover state visually for focused card
            for i, card in enumerate(self.cards):
                card.hovered = (i == self._focused_card_index)

        elif self.state == Menu.INSTRUCTIONS:
            buttons = [self.back_btn, self.next_btn]
            if event.key == pygame.K_TAB:
                modifiers = pygame.key.get_mods()
                if modifiers & pygame.KMOD_SHIFT:
                    self._active_button_index = (self._active_button_index - 1) % len(buttons)
                else:
                    self._active_button_index = (self._active_button_index + 1) % len(buttons)
                for i, btn in enumerate(buttons):
                    btn.hovered = (i == self._active_button_index)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                btn = buttons[self._active_button_index] if buttons else None
                if btn:
                    btn.callback()

    # ── Internal draw helpers ──

    def _draw_pill(self, surface, rect, text, font, text_color, bg_color, border_color):
        pygame.draw.rect(surface, bg_color, rect, border_radius=8)
        pygame.draw.rect(surface, border_color, rect, width=1, border_radius=8)
        surf = font.render(text, True, text_color)
        surface.blit(surf, surf.get_rect(center=rect.center))

    def _draw_title(self, surface, w, h):
        """Draw a clean, restrained title screen."""
        cx, cy = w // 2, h // 2
        small_font = self.fonts.get("small")
        title_font = self.fonts.get("bruce_title", self.fonts.get("extra_large", self.fonts.get("large")))

        # Crisp wordmark (no neon glow spam)
        title_surf = title_font.render("CLUTCH CODE", True, _TEXT_RGB)
        title_rect = title_surf.get_rect(center=(cx, cy - 90))
        surface.blit(title_surf, title_rect)

        # Clean subtitle
        sub_surf = small_font.render("Complete the snippet before time runs out.", True, _TEXT_SECONDARY)
        surface.blit(sub_surf, sub_surf.get_rect(center=(cx, cy - 22)))

        # Start button
        self.start_btn.text = "PLAY"
        self.start_btn.draw(surface)

        # Subtle keyboard hint
        hint_surf = small_font.render("Press Enter to start", True, _MUTED_RGB)
        surface.blit(hint_surf, hint_surf.get_rect(center=(cx, self.start_btn.rect.bottom + 22)))

        # Footer
        mt = small_font.render("v1.0  ·  Mouse, Keyboard & Hand Tracking", True, _MUTED_RGB)
        surface.blit(mt, mt.get_rect(midbottom=(cx, h - 24)))

    def _draw_mode(self, surface, w, h):
        """Draw the 2-option game mode selector (Code Completion vs Trivia Game)."""
        logo_font = self.fonts.get("bruce_logo", self.fonts.get("header"))
        self.top_bar.draw(
            surface,
            "CLUTCH DROP",
            "",
            "Select Game Mode",
            logo_font,
            self.fonts.get("small"),
            self.fonts.get("header"),
        )
        self.panel.draw(surface)

        fh = self.fonts.get("header")
        fs = self.fonts.get("small")
        recessed = hex_to_rgb(COLORS["surface_recessed"])

        for idx, (mode_key, title, desc, sub, accent, rect) in enumerate(self._mode_card_rects):
            hovered = (self._hovered_mode == mode_key)
            face = tuple(min(255, c + 12) for c in _CARD_RGB) if hovered else _CARD_RGB
            border = accent if hovered else (20, 22, 38)
            draw_bevel_rect(surface, rect, face, radius=16, lip=6, border_color=border, gloss=True)

            # Recessed inner box
            inner = pygame.Rect(rect.x + 16, rect.y + 16, rect.width - 32, rect.height - 86)
            pygame.draw.rect(surface, recessed, inner, border_radius=12)
            pygame.draw.rect(surface, _BORDER_RGB, inner, width=1, border_radius=12)

            # Keycap [1] / [2] badge
            draw_glossy_circle(surface, (inner.x + 26, inner.y + 26), 14, accent)
            ks = fs.render(str(idx + 1), True, _TEXT_RGB)
            surface.blit(ks, ks.get_rect(center=(inner.x + 26, inner.y + 25)))

            ts = fh.render(title, True, _TEXT_RGB)
            ds = fs.render(desc, True, _TEXT_SECONDARY)
            ss = fs.render(sub, True, _ACCENT_SECONDARY)
            surface.blit(ts, ts.get_rect(center=(inner.centerx, inner.centery - 18)))
            surface.blit(ds, ds.get_rect(center=(inner.centerx, inner.centery + 16)))
            surface.blit(ss, ss.get_rect(center=(inner.centerx, inner.bottom - 24)))

            # Bottom 3D play plate
            plate = pygame.Rect(rect.x + 16, rect.bottom - 56, rect.width - 32, 42)
            draw_bevel_rect(surface, plate, accent, radius=10, lip=4, gloss=True)
            ps = fs.render(f"PLAY {title}", True, _TEXT_RGB)
            surface.blit(ps, ps.get_rect(center=(plate.centerx, plate.centery - 1)))

        self.action_bar.draw(
            surface, None, None,
            fh, fs,
            pr=None, sr=None,
            hint_text="Click a mode or press 1 / 2",
        )

    def _draw_language(self, surface, w, h):
        """Draw the language / trivia category picker screen."""
        logo_font = self.fonts.get("bruce_logo", self.fonts.get("header"))
        page_title = "Choose a Category" if self.chosen_mode == "trivia" else "Choose a Language"
        self.top_bar.draw(
            surface,
            "CLUTCH DROP",
            "1 / 2",
            page_title,
            logo_font,
            self.fonts.get("small"),
            self.fonts.get("header"),
        )

        # Panel
        self.panel.draw(surface)

        # Language / category cards
        fn = self.fonts.get("header")
        fc = self.fonts.get("small")
        for card in self.cards:
            card.draw(surface, fn, fc)

        # Action bar + Modes back button + Edit Questions button
        self.action_bar.draw(
            surface, None, None,
            self.fonts.get("header"), self.fonts.get("small"),
            pr=None, sr=None,
            hint_text="Select a card to continue",
        )
        self.modes_btn.draw(surface)
        self.edit_btn.draw(surface)

    def _draw_instructions(self, surface, w, h):
        """Draw a clean 2-column instructions screen."""
        logo_font = self.fonts.get("bruce_logo", self.fonts.get("header"))
        self.top_bar.draw(
            surface,
            "CLUTCH DROP",
            "2 / 2",
            "How to play",
            logo_font,
            self.fonts.get("small"),
            self.fonts.get("header"),
        )

        # Panel
        self.panel.draw(surface)

        p = self._panel_rect
        pad = SPACING["large"]
        font_h = self.fonts.get("header")
        font_s = self.fonts.get("small")

        # Selected language tag in top-right of panel
        lang_label = self.chosen_language.capitalize() if self.chosen_language else "None"
        badge_txt = lang_label
        badge_tw = font_s.size(badge_txt)[0]
        badge_rect = pygame.Rect(p.right - pad - badge_tw - 24, p.y + pad, badge_tw + 24, 28)
        self._draw_pill(surface, badge_rect, badge_txt, font_s, _ACCENT_SECONDARY, _SURFACE_SECONDARY, _BORDER_RGB)

        # Two-column layout
        content_top = p.y + pad + 42
        content_h = p.bottom - pad - content_top
        col_gap = SPACING["large"]
        col_w = (p.width - 2 * pad - col_gap) // 2
        left_rect = pygame.Rect(p.x + pad, content_top, col_w, content_h)
        right_rect = pygame.Rect(left_rect.right + col_gap, content_top, col_w, content_h)

        for col_rect in (left_rect, right_rect):
            draw_bevel_rect(surface, col_rect, _CARD_RGB, radius=RADIUS["card_radius"], lip=5, gloss=False)

        # Left column: Rules & Scoring
        lx = left_rect.x + 22
        ly = left_rect.y + 20
        sec1 = font_h.render("Rules", True, _ACCENT_SECONDARY)
        surface.blit(sec1, (lx, ly))
        ly += sec1.get_height() + 12

        rules = [
            ("Each round shows a snippet or trivia question.", _ACCENT_RGB),
            ("Drop the matching chip into the blank slot.", _SUCCESS_RGB),
            ("Faster answers earn more points.", hex_to_rgb(COLORS["accent_purple"])),
            ("Wrong drops or timeouts cost 1 life (3 total).", _DANGER_RGB),
        ]
        for line, dot_col in rules:
            draw_glossy_circle(surface, (lx + 6, ly + 9), 5, dot_col)
            ls = font_s.render(line, True, _TEXT_SECONDARY)
            surface.blit(ls, (lx + 20, ly))
            ly += ls.get_height() + 12

        # Right column: Controls
        rx = right_rect.x + 22
        ry = right_rect.y + 20
        sec2 = font_h.render("Controls", True, _ACCENT_SECONDARY)
        surface.blit(sec2, (rx, ry))
        ry += sec2.get_height() + 12

        controls = [
            ("1 - 4", "Select an option", hex_to_rgb(COLORS["accent_purple"])),
            ("Enter", "Grab or drop chip", _SUCCESS_RGB),
            ("Arrows", "Scroll code", hex_to_rgb(COLORS["accent_blue"])),
            ("Mouse", "Drag & drop, wheel scroll", _ACCENT_RGB),
            ("Hand", "Open = move, Fist = grab", _DANGER_RGB),
        ]
        badge_w = 82
        for key_label, desc, badge_col in controls:
            key_rect = pygame.Rect(rx, ry, badge_w, 28)
            draw_bevel_rect(surface, key_rect, badge_col, radius=8, lip=3, gloss=True)
            ks = font_s.render(key_label, True, _TEXT_RGB)
            surface.blit(ks, ks.get_rect(center=(key_rect.centerx, key_rect.centery - 1)))

            ds = font_s.render(desc, True, _TEXT_RGB)
            surface.blit(ds, ds.get_rect(midleft=(key_rect.right + 14, key_rect.centery)))
            ry += 42

        # Bottom Action Bar + Buttons
        self.action_bar.draw(
            surface, None, None,
            self.fonts.get("header"), self.fonts.get("small"),
            pr=None, sr=None,
        )
        self.next_btn.text = "START GAME" if self.chosen_language else "SELECT LANGUAGE"
        self.back_btn.draw(surface)
        self.next_btn.draw(surface)
