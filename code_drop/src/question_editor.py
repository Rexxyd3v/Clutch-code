"""
In-app Question Editor for creating, editing, and deleting code snippets.
Saves directly to snippets.json so changes persist even in EXE builds.
"""

import pygame
from typing import Optional
from src.ui.theme import COLORS, RADIUS, SPACING
from src.ui.color_utils import hex_to_rgb
from src.ui.components import draw_bevel_rect, draw_banner_plate, draw_glossy_circle

_SURFACE_PANEL = hex_to_rgb(COLORS["surface_panel"])
_SURFACE_CARD = hex_to_rgb(COLORS["surface_card"])
_SURFACE_SECONDARY = hex_to_rgb(COLORS["surface_secondary"])
_SURFACE_RECESSED = hex_to_rgb(COLORS["surface_recessed"])
_BORDER = hex_to_rgb(COLORS["border_primary"])
_TEXT = hex_to_rgb(COLORS["text_primary"])
_TEXT_SEC = hex_to_rgb(COLORS["text_secondary"])
_MUTED = hex_to_rgb(COLORS["text_muted"])
_AMBER = hex_to_rgb(COLORS["accent_primary"])
_GOLD = hex_to_rgb(COLORS["accent_secondary"])
_GREEN = hex_to_rgb(COLORS["success"])
_RED = hex_to_rgb(COLORS["danger"])
_PURPLE = hex_to_rgb(COLORS["accent_purple"])


class QuestionEditor:
    """Interactive in-app editor for snippets.json."""

    FIELD_GOAL = "goal"
    FIELD_CODE = "code"
    FIELD_OPT_PREFIX = "opt_"
    FIELD_NEW_CAT = "new_cat"

    def __init__(self, snippet_manager, fonts: dict, on_back=None):
        self.snippet_manager = snippet_manager
        self.fonts = fonts
        self.on_back = on_back

        cats = self.snippet_manager.get_categories()
        self.categories = cats
        self.active_category = cats[0][0] if cats else "python"
        self.selected_index: Optional[int] = None
        self.list_scroll = 0

        # Form state
        self.goal_text = ""
        self.code_text = ""
        self.option_texts = ["", "", "", ""]
        self.correct_idx = 0
        self.active_field: Optional[str] = self.FIELD_GOAL

        # Feedback toast & delete cooldown
        self.status_msg = ""
        self.status_color = _GREEN
        self.status_timer = 0.0
        self._last_delete_ms = 0

        # New category inline state
        self.adding_category = False
        self.new_cat_text = ""
        self._add_cat_btn_rect = pygame.Rect(0, 0, 130, 32)
        self._del_cat_btn_rect = pygame.Rect(0, 0, 108, 32)
        self._cat_input_rect = pygame.Rect(0, 0, 200, 32)
        self._cat_create_rect = pygame.Rect(0, 0, 90, 32)
        self._cat_cancel_rect = pygame.Rect(0, 0, 80, 32)

        # Layout rects (updated on draw/event)
        self._last_size = (0, 0)
        self._panel_rect = pygame.Rect(0, 0, 100, 100)
        self._tab_rects: list[tuple[str, str, pygame.Rect]] = []
        self._list_rect = pygame.Rect(0, 0, 100, 100)
        self._list_item_rects: list[tuple[int, pygame.Rect]] = []
        self._new_btn_rect = pygame.Rect(0, 0, 100, 40)
        self._del_btn_rect = pygame.Rect(0, 0, 100, 40)
        self._goal_rect = pygame.Rect(0, 0, 100, 36)
        self._code_rect = pygame.Rect(0, 0, 100, 140)
        self._insert_blank_rect = pygame.Rect(0, 0, 140, 26)
        self._opt_rects: list[pygame.Rect] = []
        self._radio_rects: list[pygame.Rect] = []
        self._save_btn_rect = pygame.Rect(0, 0, 150, 44)
        self._back_btn_rect = pygame.Rect(0, 0, 130, 44)
        self._mouse_pos = (0, 0)

        self._load_first_snippet()

    def refresh_categories(self):
        self.categories = self.snippet_manager.get_categories()
        if self.categories and self.active_category not in dict(self.categories):
            self.active_category = self.categories[0][0]
        self.adding_category = False
        self._last_size = (0, 0)
        self._load_first_snippet()

    def _load_first_snippet(self):
        snips = self.snippet_manager.get_snippets(self.active_category)
        self.list_scroll = 0
        if snips:
            self._select_snippet(0)
        else:
            self._start_new_snippet()

    def _select_snippet(self, idx: int):
        snips = self.snippet_manager.get_snippets(self.active_category)
        if not (0 <= idx < len(snips)):
            return
        s = snips[idx]
        self.selected_index = idx
        self.goal_text = s.get("goal", "")
        self.code_text = "\n".join(s.get("code_lines", []))
        opts = list(s.get("options", ["", "", "", ""]))
        while len(opts) < 4:
            opts.append("")
        self.option_texts = opts[:4]
        correct = s.get("correct_option", "")
        self.correct_idx = self.option_texts.index(correct) if correct in self.option_texts else 0
        self.status_msg = ""

    def _start_new_snippet(self):
        self.selected_index = None
        self.goal_text = ""
        self.code_text = "def example():\n    return ___BLANK___"
        self.option_texts = ["True", "False", "None", "0"]
        self.correct_idx = 0
        self.active_field = self.FIELD_GOAL
        self.status_msg = "Editing new question"
        self.status_color = _GOLD
        self.status_timer = 2.0

    def _set_status(self, msg: str, color: tuple, duration: float = 3.0):
        self.status_msg = msg
        self.status_color = color
        self.status_timer = duration

    def _save_current(self):
        goal = self.goal_text.strip()
        lines = self.code_text.split("\n")
        options = [o.strip() for o in self.option_texts]

        if not goal:
            self._set_status("Goal cannot be empty.", _RED)
            return
        blank_idx = None
        for i, line in enumerate(lines):
            if "___BLANK___" in line:
                blank_idx = i
                break
        if blank_idx is None:
            self._set_status("Code must include ___BLANK___", _RED)
            return
        if any(not o for o in options):
            self._set_status("All 4 options are required.", _RED)
            return

        snips = self.snippet_manager.get_snippets(self.active_category)
        if self.selected_index is not None and 0 <= self.selected_index < len(snips):
            existing = snips[self.selected_index]
            snip_id = existing.get("id", f"{self.active_category}_{self.selected_index + 1}")
        else:
            snip_id = f"{self.active_category}_{len(snips) + 101}"

        snippet_data = {
            "id": snip_id,
            "difficulty": 1,
            "goal": goal,
            "code_lines": lines,
            "blank_line_index": blank_idx,
            "options": options,
            "correct_option": options[self.correct_idx],
            "explanation": "",
        }
        new_idx = self.snippet_manager.upsert_snippet(self.active_category, snippet_data, self.selected_index)
        self.selected_index = new_idx
        self._ensure_selected_visible()
        total = len(self.snippet_manager.get_snippets(self.active_category))
        self._set_status(f"Saved! ({total} total)", _GREEN)

    def _ensure_selected_visible(self):
        """Scroll the left list so self.selected_index is always visible."""
        if self.selected_index is None:
            return
        visible_count = max(1, (self._list_rect.height - 12) // 38)
        if self.selected_index < self.list_scroll:
            self.list_scroll = self.selected_index
        elif self.selected_index >= self.list_scroll + visible_count:
            self.list_scroll = self.selected_index - visible_count + 1

    def _delete_current(self):
        now = pygame.time.get_ticks()
        if now - self._last_delete_ms < 250:
            return
        self._last_delete_ms = now
        if self.selected_index is None:
            self._set_status("Select a saved question to delete.", _RED)
            return
        if self.snippet_manager.delete_snippet(self.active_category, self.selected_index):
            snips = self.snippet_manager.get_snippets(self.active_category)
            if snips:
                self._select_snippet(min(self.selected_index, len(snips) - 1))
            else:
                self._start_new_snippet()
            self._set_status("Question deleted.", _AMBER)

    def _create_new_category(self):
        name = self.new_cat_text.strip()
        if not name:
            self._set_status("Enter a category name.", _RED)
            return
        new_key = self.snippet_manager.add_category(name)
        self.categories = self.snippet_manager.get_categories()
        self.active_category = new_key
        self.adding_category = False
        self.new_cat_text = ""
        self._last_size = (0, 0)  # force layout refresh for new tab
        self._load_first_snippet()
        self._set_status(f"Added category '{name}'!", _GREEN)

    def _delete_active_category(self):
        now = pygame.time.get_ticks()
        if now - self._last_delete_ms < 250:
            return
        self._last_delete_ms = now
        if len(self.categories) <= 1:
            self._set_status("Keep at least 1 category.", _RED)
            return
        if self.snippet_manager.delete_category(self.active_category):
            self.categories = self.snippet_manager.get_categories()
            self.active_category = self.categories[0][0]
            self._last_size = (0, 0)
            self._load_first_snippet()
            self._set_status("Category deleted.", _AMBER)

    def _calc_layout(self, w: int, h: int):
        self._last_size = (w, h)
        top_h = int(h * 0.12)
        panel_w = int(w * 0.88)
        panel_h = int(h * 0.80)
        px = (w - panel_w) // 2
        py = top_h + 10
        self._panel_rect = pygame.Rect(px, py, panel_w, panel_h)

        # Language/category tabs at top of panel (wrap if needed)
        pad = 20
        self._tab_rects = []
        tx = px + pad
        ty = py + 14
        max_tx = self._panel_rect.right - pad
        font_s = self.fonts.get("small")
        for key, label in self.categories:
            tw = max(86, font_s.size(label)[0] + 24)
            if tx + tw > max_tx - 150 and tx > px + pad:
                tx = px + pad
                ty += 38
            self._tab_rects.append((key, label, pygame.Rect(tx, ty, tw, 32)))
            tx += tw + 8

        # + Category button (or inline input)
        if self.adding_category:
            if tx + 380 > max_tx and tx > px + pad:
                tx = px + pad
                ty += 38
            self._cat_input_rect = pygame.Rect(tx, ty, 190, 32)
            self._cat_create_rect = pygame.Rect(self._cat_input_rect.right + 8, ty, 84, 32)
            self._cat_cancel_rect = pygame.Rect(self._cat_create_rect.right + 8, ty, 80, 32)
        else:
            if tx + 252 > max_tx and tx > px + pad:
                tx = px + pad
                ty += 38
            self._add_cat_btn_rect = pygame.Rect(tx, ty, 136, 32)
            self._del_cat_btn_rect = pygame.Rect(self._add_cat_btn_rect.right + 8, ty, 108, 32)

        body_top = ty + 46
        body_h = self._panel_rect.bottom - pad - body_top
        left_w = int((panel_w - pad * 3) * 0.34)
        right_w = (panel_w - pad * 3) - left_w

        # Left column: list + New/Delete buttons
        btn_h = 40
        self._list_rect = pygame.Rect(px + pad, body_top + 22, left_w, body_h - btn_h - 34)
        half_w = (left_w - 10) // 2
        self._new_btn_rect = pygame.Rect(px + pad, self._list_rect.bottom + 12, half_w, btn_h)
        self._del_btn_rect = pygame.Rect(px + pad + half_w + 10, self._list_rect.bottom + 12, half_w, btn_h)

        # Right column: form fields
        rx = px + pad * 2 + left_w
        self._goal_rect = pygame.Rect(rx, body_top + 22, right_w, 36)

        code_top = self._goal_rect.bottom + 30
        code_h = max(120, body_h - 270)
        self._code_rect = pygame.Rect(rx, code_top, right_w, code_h)
        self._insert_blank_rect = pygame.Rect(rx + right_w - 154, code_top - 26, 154, 24)

        opts_top = self._code_rect.bottom + 30
        opt_col_w = (right_w - 16) // 2
        self._opt_rects = []
        self._radio_rects = []
        for i in range(4):
            col = i % 2
            row = i // 2
            ox = rx + col * (opt_col_w + 16)
            oy = opts_top + row * 46
            self._radio_rects.append(pygame.Rect(ox, oy + 4, 28, 28))
            self._opt_rects.append(pygame.Rect(ox + 36, oy, opt_col_w - 36, 36))

        # Bottom Save / Back buttons
        footer_y = self._panel_rect.bottom - pad - 44
        self._back_btn_rect = pygame.Rect(rx, footer_y, 130, 44)
        self._save_btn_rect = pygame.Rect(rx + right_w - 170, footer_y, 170, 44)

    def update(self, dt: float):
        if self.status_timer > 0:
            self.status_timer -= dt
            if self.status_timer <= 0:
                self.status_msg = ""

    def update_hover(self, pos):
        self._mouse_pos = pos

    def handle_event(self, event, w: int, h: int):
        if self._last_size != (w, h):
            self._calc_layout(w, h)

        if event.type == pygame.MOUSEMOTION:
            self._mouse_pos = event.pos

        elif event.type == pygame.MOUSEWHEEL:
            if self._list_rect.collidepoint(self._mouse_pos):
                snips = self.snippet_manager.get_snippets(self.active_category)
                max_scroll = max(0, len(snips) - max(1, self._list_rect.height // 38))
                self.list_scroll = max(0, min(max_scroll, self.list_scroll - event.y))

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            # Language tabs
            for key, _, rect in self._tab_rects:
                if rect.collidepoint(pos):
                    self.active_category = key
                    self._load_first_snippet()
                    return

            if self.adding_category:
                if self._cat_create_rect.collidepoint(pos):
                    self._create_new_category()
                    return
                if self._cat_cancel_rect.collidepoint(pos):
                    self.adding_category = False
                    self.new_cat_text = ""
                    self.active_field = self.FIELD_GOAL
                    self._last_size = (0, 0)
                    return
                if self._cat_input_rect.collidepoint(pos):
                    self.active_field = self.FIELD_NEW_CAT
                    return
            else:
                if self._add_cat_btn_rect.collidepoint(pos):
                    self.adding_category = True
                    self.new_cat_text = ""
                    self.active_field = self.FIELD_NEW_CAT
                    self._last_size = (0, 0)
                    return
                if self._del_cat_btn_rect.collidepoint(pos):
                    self._delete_active_category()
                    return

            # List items
            for idx, rect in self._list_item_rects:
                if rect.collidepoint(pos):
                    self._select_snippet(idx)
                    return

            if self._new_btn_rect.collidepoint(pos):
                self._start_new_snippet()
                return
            if self._del_btn_rect.collidepoint(pos):
                self._delete_current()
                return
            if self._insert_blank_rect.collidepoint(pos):
                if "___BLANK___" not in self.code_text:
                    self.code_text += "___BLANK___"
                self.active_field = self.FIELD_CODE
                return
            if self._save_btn_rect.collidepoint(pos):
                self._save_current()
                return
            if self._back_btn_rect.collidepoint(pos):
                if self.on_back:
                    self.on_back()
                return

            # Form fields
            if self._goal_rect.collidepoint(pos):
                self.active_field = self.FIELD_GOAL
                return
            if self._code_rect.collidepoint(pos):
                self.active_field = self.FIELD_CODE
                return
            for i, rr in enumerate(self._radio_rects):
                if rr.collidepoint(pos):
                    self.correct_idx = i
                    return
            for i, ore in enumerate(self._opt_rects):
                if ore.collidepoint(pos):
                    self.active_field = f"{self.FIELD_OPT_PREFIX}{i}"
                    return

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.on_back:
                    self.on_back()
                return
            self._handle_text_key(event)

    def _handle_text_key(self, event):
        fields = [self.FIELD_GOAL, self.FIELD_CODE] + [f"{self.FIELD_OPT_PREFIX}{i}" for i in range(4)]
        if event.key == pygame.K_TAB:
            if self.active_field in fields:
                idx = (fields.index(self.active_field) + 1) % len(fields)
                self.active_field = fields[idx]
            else:
                self.active_field = self.FIELD_GOAL
            return

        if not self.active_field:
            return

        if self.active_field == self.FIELD_NEW_CAT:
            if event.key == pygame.K_BACKSPACE:
                self.new_cat_text = self.new_cat_text[:-1]
            elif event.key == pygame.K_RETURN:
                self._create_new_category()
            elif event.unicode and event.unicode.isprintable():
                self.new_cat_text += event.unicode
        elif self.active_field == self.FIELD_GOAL:
            if event.key == pygame.K_BACKSPACE:
                self.goal_text = self.goal_text[:-1]
            elif event.key == pygame.K_RETURN:
                self.active_field = self.FIELD_CODE
            elif event.unicode and event.unicode.isprintable():
                self.goal_text += event.unicode
        elif self.active_field == self.FIELD_CODE:
            if event.key == pygame.K_BACKSPACE:
                self.code_text = self.code_text[:-1]
            elif event.key == pygame.K_RETURN:
                self.code_text += "\n"
            elif event.unicode and event.unicode.isprintable():
                self.code_text += event.unicode
        elif self.active_field.startswith(self.FIELD_OPT_PREFIX):
            idx = int(self.active_field.split("_")[1])
            if event.key == pygame.K_BACKSPACE:
                self.option_texts[idx] = self.option_texts[idx][:-1]
            elif event.key == pygame.K_RETURN:
                next_idx = (idx + 1) % 4
                self.active_field = f"{self.FIELD_OPT_PREFIX}{next_idx}"
            elif event.unicode and event.unicode.isprintable():
                self.option_texts[idx] += event.unicode

    def draw(self, surface: pygame.Surface, w: int, h: int):
        if self._last_size != (w, h):
            self._calc_layout(w, h)

        font_h = self.fonts.get("header")
        font_s = self.fonts.get("small")
        top_h = int(h * 0.12)

        # Header banner (cleanly below top window edge)
        bw = 340
        bh = min(48, top_h - 14)
        banner_rect = pygame.Rect(w // 2 - bw // 2, max(8, top_h // 2 - bh // 2 + 2), bw, bh)
        draw_banner_plate(surface, banner_rect, "Question Editor", font_h)

        # Main panel
        draw_bevel_rect(surface, self._panel_rect, _SURFACE_PANEL, radius=RADIUS["panel_radius"], lip=6, gloss=False)

        # Language / category tabs
        for key, label, rect in self._tab_rects:
            active = (key == self.active_category)
            col = _AMBER if active else _SURFACE_CARD
            draw_bevel_rect(surface, rect, col, radius=8, lip=3, gloss=active)
            ls = font_s.render(label, True, _TEXT if active else _TEXT_SEC)
            surface.blit(ls, ls.get_rect(center=(rect.centerx, rect.centery - 1)))

        # + Category button or inline input
        if self.adding_category:
            self._draw_text_box(surface, self._cat_input_rect, self.new_cat_text, self.active_field == self.FIELD_NEW_CAT, font_s)
            draw_bevel_rect(surface, self._cat_create_rect, _GREEN, radius=8, lip=3, gloss=True)
            cs = font_s.render("ADD", True, _TEXT)
            surface.blit(cs, cs.get_rect(center=(self._cat_create_rect.centerx, self._cat_create_rect.centery - 1)))
            draw_bevel_rect(surface, self._cat_cancel_rect, _RED, radius=8, lip=3, gloss=True)
            xs = font_s.render("CANCEL", True, _TEXT)
            surface.blit(xs, xs.get_rect(center=(self._cat_cancel_rect.centerx, self._cat_cancel_rect.centery - 1)))
        else:
            draw_bevel_rect(surface, self._add_cat_btn_rect, _PURPLE, radius=8, lip=3, gloss=True)
            acs = font_s.render("+ CATEGORY", True, _TEXT)
            surface.blit(acs, acs.get_rect(center=(self._add_cat_btn_rect.centerx, self._add_cat_btn_rect.centery - 1)))

            draw_bevel_rect(surface, self._del_cat_btn_rect, _RED, radius=8, lip=3, gloss=True)
            dcs = font_s.render("- DEL CAT", True, _TEXT)
            surface.blit(dcs, dcs.get_rect(center=(self._del_cat_btn_rect.centerx, self._del_cat_btn_rect.centery - 1)))

        # Left column: Question list + count header + scrollbar
        snips = self.snippet_manager.get_snippets(self.active_category)
        surface.blit(font_s.render(f"QUESTIONS ({len(snips)})", True, _GOLD), (self._list_rect.x, self._list_rect.y - 20))
        pygame.draw.rect(surface, _SURFACE_RECESSED, self._list_rect, border_radius=10)
        pygame.draw.rect(surface, _BORDER, self._list_rect, width=2, border_radius=10)

        item_h = 38
        visible_count = max(1, (self._list_rect.height - 12) // item_h)
        has_scroll = len(snips) > visible_count
        list_inner_w = self._list_rect.width - (24 if has_scroll else 16)
        self._list_item_rects = []
        for row_i in range(visible_count):
            idx = self.list_scroll + row_i
            if idx >= len(snips):
                break
            ir = pygame.Rect(self._list_rect.x + 8, self._list_rect.y + 8 + row_i * item_h, list_inner_w, item_h - 4)
            self._list_item_rects.append((idx, ir))
            selected = (idx == self.selected_index)
            hovered = ir.collidepoint(self._mouse_pos)
            bg = _SURFACE_SECONDARY if selected else (_SURFACE_CARD if hovered else _SURFACE_RECESSED)
            pygame.draw.rect(surface, bg, ir, border_radius=8)
            if selected:
                pygame.draw.rect(surface, _GOLD, ir, width=1, border_radius=8)
            lines = snips[idx].get("code_lines", [])
            first_line = lines[0].strip() if lines else ""
            goal = snips[idx].get("goal", f"Question {idx + 1}")
            preview = first_line if (first_line and ("Trivia" in goal or goal == dict(self.categories).get(self.active_category, ""))) else goal
            label = f"{idx + 1}. {preview}"
            while font_s.size(label)[0] > ir.width - 16 and len(label) > 6:
                label = label[:-2] + "…"
            ts = font_s.render(label, True, _TEXT if selected else _TEXT_SEC)
            surface.blit(ts, ts.get_rect(midleft=(ir.x + 10, ir.centery)))

        if has_scroll:
            track = pygame.Rect(self._list_rect.right - 12, self._list_rect.y + 10, 6, self._list_rect.height - 20)
            pygame.draw.rect(surface, _SURFACE_CARD, track, border_radius=3)
            thumb_h = max(20, int(track.height * (visible_count / len(snips))))
            max_scroll = max(1, len(snips) - visible_count)
            thumb_y = track.y + int((self.list_scroll / max_scroll) * (track.height - thumb_h))
            pygame.draw.rect(surface, _AMBER, (track.x, thumb_y, track.width, thumb_h), border_radius=3)

        # + New & Delete buttons
        draw_bevel_rect(surface, self._new_btn_rect, _GREEN, radius=10, lip=4, gloss=True)
        ns = font_s.render("+ NEW", True, _TEXT)
        surface.blit(ns, ns.get_rect(center=(self._new_btn_rect.centerx, self._new_btn_rect.centery - 1)))

        draw_bevel_rect(surface, self._del_btn_rect, _RED, radius=10, lip=4, gloss=True)
        ds = font_s.render("DELETE", True, _TEXT)
        surface.blit(ds, ds.get_rect(center=(self._del_btn_rect.centerx, self._del_btn_rect.centery - 1)))

        # Right column: Goal input
        surface.blit(font_s.render("GOAL / PROMPT", True, _GOLD), (self._goal_rect.x, self._goal_rect.y - 20))
        self._draw_text_box(surface, self._goal_rect, self.goal_text, self.active_field == self.FIELD_GOAL, font_s)

        # Code lines input + Insert ___BLANK___ button
        surface.blit(font_s.render("CODE SNIPPET (use ___BLANK___)", True, _GOLD), (self._code_rect.x, self._code_rect.y - 20))
        draw_bevel_rect(surface, self._insert_blank_rect, _PURPLE, radius=6, lip=2, gloss=True)
        ibs = font_s.render("+ ___BLANK___", True, _TEXT)
        surface.blit(ibs, ibs.get_rect(center=(self._insert_blank_rect.centerx, self._insert_blank_rect.centery - 1)))
        self._draw_multiline_box(surface, self._code_rect, self.code_text, self.active_field == self.FIELD_CODE, font_s)

        # 4 Options + Correct Radio
        surface.blit(font_s.render("OPTIONS (click circle to mark correct answer)", True, _GOLD), (self._code_rect.x, self._code_rect.bottom + 8))
        for i in range(4):
            rr = self._radio_rects[i]
            is_corr = (i == self.correct_idx)
            draw_glossy_circle(surface, rr.center, 12, _GREEN if is_corr else _SURFACE_CARD)
            if is_corr:
                chk = font_s.render("✓", True, _TEXT)
                surface.blit(chk, chk.get_rect(center=(rr.centerx, rr.centery - 1)))
            self._draw_text_box(
                surface,
                self._opt_rects[i],
                self.option_texts[i],
                self.active_field == f"{self.FIELD_OPT_PREFIX}{i}",
                font_s,
            )

        # Status toast
        if self.status_msg:
            st = font_s.render(self.status_msg, True, self.status_color)
            surface.blit(st, st.get_rect(midleft=(self._back_btn_rect.right + 18, self._back_btn_rect.centery)))

        # Back & Save buttons
        draw_bevel_rect(surface, self._back_btn_rect, (226, 232, 240), radius=10, lip=4, gloss=True)
        bs = font_s.render("BACK", True, (30, 34, 58))
        surface.blit(bs, bs.get_rect(center=(self._back_btn_rect.centerx, self._back_btn_rect.centery - 1)))

        draw_bevel_rect(surface, self._save_btn_rect, _GREEN, radius=10, lip=4, gloss=True)
        save_label = "ADD QUESTION" if self.selected_index is None else "SAVE CHANGES"
        ss = font_s.render(save_label, True, _TEXT)
        surface.blit(ss, ss.get_rect(center=(self._save_btn_rect.centerx, self._save_btn_rect.centery - 1)))

    def _draw_text_box(self, surface, rect: pygame.Rect, text: str, active: bool, font):
        pygame.draw.rect(surface, _SURFACE_RECESSED, rect, border_radius=8)
        pygame.draw.rect(surface, _GOLD if active else _BORDER, rect, width=2 if active else 1, border_radius=8)
        disp = text + ("|" if active and (pygame.time.get_ticks() // 450) % 2 == 0 else "")
        while font.size(disp)[0] > rect.width - 18 and len(disp) > 1:
            disp = disp[1:]
        ts = font.render(disp, True, _TEXT)
        surface.blit(ts, ts.get_rect(midleft=(rect.x + 10, rect.centery)))

    def _draw_multiline_box(self, surface, rect: pygame.Rect, text: str, active: bool, font):
        pygame.draw.rect(surface, _SURFACE_RECESSED, rect, border_radius=8)
        pygame.draw.rect(surface, _GOLD if active else _BORDER, rect, width=2 if active else 1, border_radius=8)
        lines = text.split("\n")
        if active and (pygame.time.get_ticks() // 450) % 2 == 0:
            lines[-1] = lines[-1] + "|"
        line_h = font.get_linesize() + 2
        y = rect.y + 8
        for line in lines:
            if y + line_h > rect.bottom - 6:
                break
            ts = font.render(line, True, _TEXT)
            surface.blit(ts, (rect.x + 10, y))
            y += line_h
