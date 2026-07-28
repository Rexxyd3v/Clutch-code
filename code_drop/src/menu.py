
import os as os_mod
import pygame
from src.ui.theme import COLORS, RADIUS, SPACING
from src.ui.color_utils import hex_to_rgb
from src.animated_background import AnimatedBackground
from src.ui.components import Button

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

TOP_BAR_HEIGHT_RATIO = 0.14
PANEL_WIDTH_RATIO = 0.75
PANEL_TOP_MARGIN_RATIO = 0.16
BOTTOM_BAR_HEIGHT_RATIO = 0.10


class TopBar:
    def __init__(self, rect):
        self.rect = rect
    def draw(self, surface, logo_text, step_text, page_title, fl, fs, ft):
        pygame.draw.rect(surface, _SURFACE_SECONDARY, self.rect)
        pygame.draw.line(surface, _ACCENT_RGB, (0, self.rect.bottom), (self.rect.width, self.rect.bottom), 2)
        p = SPACING["medium"]
        surf = fl.render(logo_text, True, _ACCENT_SECONDARY)
        surface.blit(surf, (p, self.rect.centery - surf.get_height() // 2))
        if step_text:
            s = fs.render(step_text, True, _MUTED_RGB)
            r = s.get_rect(center=(self.rect.centerx, self.rect.centery - 8))
            surface.blit(s, r)
        if page_title:
            s = ft.render(page_title, True, _TEXT_RGB)
            r = s.get_rect(center=(self.rect.centerx, self.rect.centery + 14))
            surface.blit(s, r)


class ActionBar:
    def __init__(self, rect):
        self.rect = rect
    def draw(self, surface, pl, sl, fp, fs, pr=None, sr=None, ph=False, sh=False):
        pygame.draw.line(surface, _BORDER_RGB, (0, self.rect.top), (self.rect.width, self.rect.top), 1)
        # Using Button component here is difficult because it expects to be updated and drawn in a loop.
        # Keeping manual drawing for action bar for now or refactoring later.
        if pr and pl:
            self._btn(surface, pr, pl, fp, True, ph)
        if sr and sl:
            self._btn(surface, sr, sl, fs, False, sh)
    def _btn(self, surface, rect, label, font, primary=True, hovered=False):
        br = RADIUS["button_radius"]
        if hovered:
            gr = rect.inflate(8, 8)
            gs = pygame.Surface((gr.width, gr.height), pygame.SRCALPHA)
            pygame.draw.rect(gs, (*_HOVER_GLOW, 60), gs.get_rect(), border_radius=br + 4)
            surface.blit(gs, gr)
        c = _ACCENT_RGB if primary else _CARD_RGB
        b = _ACCENT_SECONDARY if primary else _BORDER_RGB
        tc = _TEXT_RGB if primary else _TEXT_SECONDARY
        pygame.draw.rect(surface, c, rect, border_radius=br)
        pygame.draw.rect(surface, b, rect, width=2, border_radius=br)
        s = font.render(label, True, tc)
        surface.blit(s, s.get_rect(center=rect.center))


class GlassPanel:
    def __init__(self, rect):
        self.rect = rect
    def draw(self, surface):
        pr = RADIUS["panel_radius"]
        pygame.draw.rect(surface, hex_to_rgb(COLORS["surface_panel"]), self.rect, border_radius=pr)
        pygame.draw.rect(surface, _BORDER_RGB, self.rect, width=2, border_radius=pr)


class LanguageCard:
    def __init__(self, rect, key, label, snippet_count):
        self.rect = rect
        self.key = key
        self.label = label
        self.snippet_count = snippet_count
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
                sc = min(56 / rw, 56 / rh)
                self.icon = pygame.transform.smoothscale(raw, (int(rw * sc), int(rh * sc)))
            except Exception:
                self.icon = None
    def update_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)
    def draw(self, surface, fn, fc):
        br = RADIUS["card_radius"]
        if self.selected:
            bg = _SURFACE_SECONDARY
            bc = _ACCENT_SECONDARY
            bw = 2
            pulse = (pygame.time.get_ticks() % 2000) / 2000.0
            ga = int(40 + 30 * (0.5 + 0.5 * (1 - abs(2 * pulse - 1))))
            gr = self.rect.inflate(6, 6)
            gs = pygame.Surface((gr.width, gr.height), pygame.SRCALPHA)
            pygame.draw.rect(gs, (*_ACCENT_SECONDARY, ga), gs.get_rect(), border_radius=br + 3)
            surface.blit(gs, gr)
        elif self.hovered:
            bg = _CARD_RGB
            bc = _ACCENT_RGB
            bw = 2
            gr = self.rect.inflate(8, 8)
            gs = pygame.Surface((gr.width, gr.height), pygame.SRCALPHA)
            pygame.draw.rect(gs, (*_HOVER_GLOW, 50), gs.get_rect(), border_radius=br + 4)
            surface.blit(gs, gr)
        else:
            bg = _CARD_RGB
            bc = _BORDER_RGB
            bw = 1
        pygame.draw.rect(surface, bg, self.rect, border_radius=br)
        pygame.draw.rect(surface, bc, self.rect, width=bw, border_radius=br)
        pad = SPACING["medium"]
        iy = 0
        if self.icon:
            ir = self.icon.get_rect(center=(self.rect.centerx, self.rect.y + pad + 28))
            surface.blit(self.icon, ir)
            iy = 56
        ny = self.rect.y + pad + iy + 28
        ns = fn.render(self.label, True, _TEXT_RGB)
        surface.blit(ns, ns.get_rect(center=(self.rect.centerx, ny)))
        by = ny + 28
        bs = fc.render(f"{self.snippet_count} snippets", True, _MUTED_RGB)
        surface.blit(bs, bs.get_rect(center=(self.rect.centerx, by)))


class Menu:
    """
    Main menu state machine: TITLE -> LANGUAGE -> INSTRUCTIONS -> (hands off to Game).

    Orchestrates the existing sub-components (TopBar, ActionBar, GlassPanel, LanguageCard)
    across three screens with a professional dashboard layout.
    """

    TITLE = "title"
    LANGUAGE = "language"
    INSTRUCTIONS = "instructions"

    def __init__(self, snippet_manager, fonts):
        self.snippet_manager = snippet_manager
        self.fonts = fonts
        self.state = Menu.TITLE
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

        # Language cards
        self.cards: list[LanguageCard] = []

        # Keyboard navigation state
        self._focused_card_index = -1  # -1 means no card focused
        self._active_button_index = 0  # For TITLE / INSTRUCTIONS button cycling
        self._card_grid_cols = 4

        # Background
        self._bg = AnimatedBackground(100, 100)

    def _start_callback(self):
        self.state = Menu.LANGUAGE
    def _back_callback(self):
        self.state = Menu.LANGUAGE
    def _next_callback(self):
        if self.state == Menu.INSTRUCTIONS and self.chosen_language:
            self.start_requested = True

    def _calc_layout(self, w, h):
        """Calculate all layout rects for the given window dimensions."""
        # Top navigation bar
        top_h = int(h * TOP_BAR_HEIGHT_RATIO)
        self._top_bar_rect = pygame.Rect(0, 0, w, top_h)

        # Glass panel in the center
        panel_w = int(w * PANEL_WIDTH_RATIO)
        panel_h = int(h * 0.65)
        panel_x = (w - panel_w) // 2
        panel_y = int(h * PANEL_TOP_MARGIN_RATIO)
        self._panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

        # Action bar at the bottom
        bottom_h = int(h * BOTTOM_BAR_HEIGHT_RATIO)
        self._action_bar_rect = pygame.Rect(0, h - bottom_h, w, bottom_h)

        # Re-create sub-components
        self.top_bar = TopBar(self._top_bar_rect)
        self.panel = GlassPanel(self._panel_rect)
        self.action_bar = ActionBar(self._action_bar_rect)

        # Start button centered on title screen
        btn_w, btn_h = 220, 54
        cx, cy = w // 2, h // 2 + 60
        self.start_btn.rect = pygame.Rect(cx - btn_w // 2, cy - btn_h // 2, btn_w, btn_h)

        # Back / Next buttons on instruction screen — wider for "START GAME"
        self.back_btn.rect = pygame.Rect(panel_x + 20, self._action_bar_rect.top - 80, 120, 48)
        self.next_btn.rect = pygame.Rect(panel_x + panel_w - 200, self._action_bar_rect.top - 80, 180, 48)

        # Language cards grid inside the panel
        self._layout_cards()

        # Animated background
        self._bg = AnimatedBackground(w, h)

    def _layout_cards(self):
        """Position language cards inside the panel area."""
        self.cards.clear()
        categories = self.snippet_manager.get_categories()
        if not categories:
            return

        p = self._panel_rect
        pad = SPACING["large"]
        available_w = p.width - 2 * pad
        available_h = p.height - 2 * pad

        # Determine grid dimensions: up to 4 per row, min 2
        n = len(categories)
        cols = min(4, n)
        rows = (n + cols - 1) // cols

        gap = SPACING["medium"]
        card_w = (available_w - (cols - 1) * gap) // cols
        card_h = min(170, (available_h - (rows - 1) * gap) // rows)

        for idx, (key, label) in enumerate(categories):
            col = idx % cols
            row = idx // cols
            cx = p.x + pad + col * (card_w + gap)
            cy = p.y + pad + row * (card_h + gap)
            rect = pygame.Rect(cx, cy, card_w, card_h)
            count = self.snippet_manager.get_snippet_count(key)
            card = LanguageCard(rect, key, label, count)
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

    def draw(self, surface, w, h):
        """Draw the current menu screen."""
        # Calculate layout if needed
        if self._top_bar_rect.w != w or self._top_bar_rect.h != int(h * TOP_BAR_HEIGHT_RATIO):
            self._calc_layout(w, h)

        # Animated background
        self._bg.draw(surface)

        if self.state == Menu.TITLE:
            self._draw_title(surface, w, h)
        elif self.state == Menu.LANGUAGE:
            self._draw_language(surface, w, h)
        elif self.state == Menu.INSTRUCTIONS:
            self._draw_instructions(surface, w, h)

    def update_hover(self, pos, w, h):
        """Update hover states for the given mouse position."""
        if self._top_bar_rect.w != w or self._top_bar_rect.h != int(h * TOP_BAR_HEIGHT_RATIO):
            self._calc_layout(w, h)

        if self.state == Menu.TITLE:
            self.start_btn.update(pos)
        elif self.state == Menu.LANGUAGE:
            for card in self.cards:
                card.update_hover(pos)
        elif self.state == Menu.INSTRUCTIONS:
            self.back_btn.update(pos)
            self.next_btn.update(pos)

    def handle_event(self, event, w, h):
        """Handle mouse click events."""
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return

        if self._top_bar_rect.w != w or self._top_bar_rect.h != int(h * TOP_BAR_HEIGHT_RATIO):
            self._calc_layout(w, h)

        pos = event.pos

        if self.state == Menu.TITLE:
            self.start_btn.handle_event(event)

        elif self.state == Menu.LANGUAGE:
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

        if self.state == Menu.TITLE:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._start_callback()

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
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                btn = buttons[self._active_button_index] if buttons else None
                if btn:
                    btn.callback()

    # ── Internal draw helpers ──

    def _draw_title(self, surface, w, h):
        """Draw the title screen with logo, title text, and start button."""
        cx, cy = w // 2, h // 2

        # Title text "CLUTCH CODE" — use BruceForeverRegular at 74px
        title_font = self.fonts.get("bruce_title", self.fonts.get("extra_large", self.fonts.get("large")))
        title_surf = title_font.render("CLUTCH CODE", True, _TEXT_RGB)
        title_rect = title_surf.get_rect(center=(cx, cy - 120))
        # Glow effect
        for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
            glow_surf = title_font.render("CLUTCH CODE", True, (*_ACCENT_RGB, 60))
            surface.blit(glow_surf, (title_rect.x + dx, title_rect.y + dy))
        surface.blit(title_surf, title_rect)

        # Subtitle
        small_font = self.fonts.get("small")
        sub_surf = small_font.render("Master Code Snippets. Beat the Clock.", True, _TEXT_SECONDARY)
        surface.blit(sub_surf, sub_surf.get_rect(center=(cx, cy - 30)))

        # Start button — moved down to avoid overlap with larger title
        self.start_btn.draw(surface)

        # Version text at bottom
        mt = small_font.render("v1.0", True, _MUTED_RGB)
        surface.blit(mt, (10, h - 30))

    def _draw_language(self, surface, w, h):
        """Draw the language picker screen."""
        # Top bar — logo uses BruceForever font
        logo_font = self.fonts.get("bruce_logo", self.fonts.get("header"))
        self.top_bar.draw(
            surface,
            "CLUTCH CODE",
            "STEP 1 OF 2",
            "CHOOSE LANGUAGE",
            logo_font,
            self.fonts.get("small"),
            self.fonts.get("score"),
        )

        # Glass panel
        self.panel.draw(surface)

        # Language cards
        fn = self.fonts.get("header")
        fc = self.fonts.get("small")
        for card in self.cards:
            card.draw(surface, fn, fc)

        # Action bar
        self.action_bar.draw(
            surface, None, None,
            self.fonts.get("header"), self.fonts.get("small"),
            pr=None, sr=None,
        )

    def _draw_instructions(self, surface, w, h):
        """Draw the instructions screen."""
        # Top bar — logo uses BruceForever font
        logo_font = self.fonts.get("bruce_logo", self.fonts.get("header"))
        self.top_bar.draw(
            surface,
            "CLUTCH CODE",
            "STEP 2 OF 2",
            "HOW TO PLAY",
            logo_font,
            self.fonts.get("small"),
            self.fonts.get("score"),
        )

        # Glass panel
        self.panel.draw(surface)

        # Instructions content
        cx = self._panel_rect.centerx
        y = self._panel_rect.y + 40
        left_x = self._panel_rect.x + 50

        lines = [
            ("HOW TO PLAY", self.fonts.get("header"), _ACCENT_RGB),
            ("", None, None),
            ("Each round presents a code snippet with a missing line.", self.fonts.get("small"), _TEXT_RGB),
            ("Select the correct code chip and drop it into the", self.fonts.get("small"), _TEXT_RGB),
            ("highlighted blank area to complete the snippet.", self.fonts.get("small"), _TEXT_RGB),
            ("", None, None),
            ("SCORING", self.fonts.get("header"), _ACCENT_RGB),
            ("", None, None),
            ("• Correct answer: earn points based on speed", self.fonts.get("small"), _TEXT_RGB),
            ("• Wrong answer: lose a life (you have 3)", self.fonts.get("small"), _TEXT_RGB),
            ("• Timer runs out: counts as wrong answer", self.fonts.get("small"), _TEXT_RGB),
            ("", None, None),
            ("CONTROLS", self.fonts.get("header"), _ACCENT_RGB),
            ("", None, None),
            ("⌨ Keyboard: 1-4 select chip, Enter to grab/drop", self.fonts.get("small"), _TEXT_RGB),
            ("⌨ Arrow keys scroll code, Tab cycle buttons", self.fonts.get("small"), _TEXT_RGB),
            ("🖱 Mouse: Click & drag chips, scroll to navigate", self.fonts.get("small"), _TEXT_RGB),
            ("✋ Gesture: Open hand = cursor, Fist = grab/drag", self.fonts.get("small"), _TEXT_RGB),
        ]

        for text, font, color in lines:
            if not text:
                y += 10
                continue
            c = color if color else _TEXT_RGB
            s = font.render(text, True, c)
            r = s.get_rect(midleft=(left_x, y))
            surface.blit(s, r)
            y += font.get_linesize() + 4

        # Selected language badge
        lang_label = self.chosen_language.capitalize()
        badge_surf = self.fonts.get("small").render(f"Selected: {lang_label}", True, _ACCENT_SECONDARY)
        surface.blit(badge_surf, (self._panel_rect.right - 200, self._panel_rect.y + 20))

        # Buttons
        self.next_btn.text = "START GAME" if self.chosen_language else "SELECT LANGUAGE"
        self.back_btn.draw(surface)
        self.next_btn.draw(surface)
