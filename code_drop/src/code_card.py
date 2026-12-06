
import re
import pygame
from src.ui.theme import COLORS, RADIUS
from src.ui.color_utils import hex_to_rgb
from src.ui.components import draw_bevel_rect, draw_glossy_circle
from src.syntax import SYNTAX, COLORS as SYNTAX_COLORS
from config import (
    CARD_LINE_HEIGHT,
    CARD_GUTTER_WIDTH,
    CARD_PADDING_X,
    CARD_PADDING_Y,
    CARD_BORDER_RADIUS,
    CARD_TITLE_BAR_HEIGHT,
    DROP_BOX_WIDTH,
    DROP_BOX_HEIGHT,
    DROP_BOX_BORDER_WIDTH,
    SCROLLBAR_WIDTH,
    SCROLLBAR_TRACK_COLOR,
    SCROLLBAR_THUMB_COLOR,
    SCROLLBAR_HOVER_COLOR,
    FAKE_WINDOW_DOT_RADIUS,
    FAKE_WINDOW_DOT_SPACING,
    FAKE_WINDOW_DOT_Y,
    FAKE_WINDOW_DOTS_X,
    FONT_SIZE_GOAL,
    FONT_PATH,
    FONT_FALLBACK,
)

_CARD_RGB = hex_to_rgb(COLORS["surface_card"])
_SURFACE_SECONDARY_RGB = hex_to_rgb(COLORS["surface_secondary"])
_CARD_BORDER_RGB = hex_to_rgb(COLORS["border_primary"])
_TEXT_PRIMARY_RGB = hex_to_rgb(COLORS["text_primary"])
_TEXT_SECONDARY_RGB = hex_to_rgb(COLORS["text_secondary"])
_TEXT_MUTED_RGB = hex_to_rgb(COLORS["text_muted"])
_BG_RGB = hex_to_rgb(COLORS["bg_top"])
_SUCCESS_RGB = hex_to_rgb(COLORS["success"])
_DANGER_RGB = hex_to_rgb(COLORS["danger"])
_ACCENT_RGB = hex_to_rgb(COLORS["accent_primary"])
_ACCENT_SECONDARY = hex_to_rgb(COLORS["accent_secondary"])
_DROP_BOX_BORDER_RGB = hex_to_rgb(COLORS["accent_secondary"])
_SCROLLBAR_TRACK_RGB = hex_to_rgb(SCROLLBAR_TRACK_COLOR)
_SCROLLBAR_THUMB_RGB = hex_to_rgb(SCROLLBAR_THUMB_COLOR)
_SCROLLBAR_HOVER_RGB = hex_to_rgb(SCROLLBAR_HOVER_COLOR)
_DOT_COLORS = [hex_to_rgb(c) for c in ("#FF6B81", "#FFD166", "#6FE7A3")]

_LANG_EXTENSIONS = {
    "python": "py",
    "javascript": "js",
    "typescript": "ts",
    "java": "java",
    "cpp": "cpp",
    "c": "c",
    "csharp": "cs",
    "go": "go",
    "rust": "rs",
    "html": "html",
    "css": "css",
    "sql": "sql",
}

# ── Syntax Highlighting Colors ──
_SYNTAX_KEYWORD = SYNTAX_COLORS["keyword"]
_SYNTAX_STRING = SYNTAX_COLORS["string"]
_SYNTAX_COMMENT = SYNTAX_COLORS["comment"]
_SYNTAX_NUMBER = SYNTAX_COLORS["number"]
_SYNTAX_BUILTIN = SYNTAX_COLORS["builtin"]
_SYNTAX_OPERATOR = SYNTAX_COLORS["operator"]
_SYNTAX_DECORATOR = SYNTAX_COLORS["decorator"]
_SYNTAX_SELF = SYNTAX_COLORS["self"]
_SYNTAX_FUNCTION_NAME = SYNTAX_COLORS["function_name"]
_SYNTAX_DEFAULT = SYNTAX_COLORS["default"]


def _tokenize_line(line: str, syntax_config: dict) -> list[tuple[str, tuple[int, int, int]]]:
    """
    Tokenize a line of code into (text, color) segments.
    """
    if not line.strip():
        return [(line, _SYNTAX_DEFAULT)]

    comment_char = syntax_config.get("comment_char", "#")
    keywords = syntax_config.get("keywords", set())
    builtins = syntax_config.get("builtins", set())

    stripped = line.lstrip()
    if stripped.startswith(comment_char):
        return [(line, _SYNTAX_COMMENT)]

    segments = []
    # Simplified regex, need to refine per language
    token_pattern = re.compile(
        r'(""".*?"""|\'\'\'.*?\'\'\'|'
        r'"[^"\n]*"|\'[^\'\n]*\'|'
        r'(?:' + re.escape(comment_char) + r')[^\n]*|'
        r'\b\d+\.?\d*\b|'
        r'[()\[\]{},.:;=+\-*/<>&|^~!%@]|'
        r'\w+)'
    )

    pos = 0
    for match in re.finditer(token_pattern, line):
        if match.start() > pos:
            segments.append((line[pos:match.start()], _SYNTAX_DEFAULT))

        token = match.group(0)
        token_type = _SYNTAX_DEFAULT

        if token.startswith(('"""', "'''")) or token.startswith(('"', "'")):
            token_type = _SYNTAX_STRING
        elif token.startswith(comment_char):
            token_type = _SYNTAX_COMMENT
        elif token in keywords:
            token_type = _SYNTAX_KEYWORD
        elif token in builtins:
            token_type = _SYNTAX_BUILTIN
        elif re.match(r'^\d+\.?\d*$', token):
            token_type = _SYNTAX_NUMBER
        elif re.match(r'^[()\[\]{},.:;=+\-*/<>&|^~!%@]$', token):
            token_type = _SYNTAX_OPERATOR
        elif token == '___BLANK___':
            token_type = _SYNTAX_DEFAULT

        segments.append((token, token_type))
        pos = match.end()

    if pos < len(line):
        segments.append((line[pos:], _SYNTAX_DEFAULT))

    return segments



def _measure_text_width(font: pygame.font.Font, text: str) -> int:
    """Get the rendered width of a string in pixels."""
    return font.size(text)[0]


def _wrap_line(line: str, font: pygame.font.Font, max_width: int) -> list[str]:
    """
    Wrap a single line to fit within max_width.
    Handles character-level breaking for long tokens (e.g. function calls).
    """
    if _measure_text_width(font, line) <= max_width:
        return [line]

    # First try word-level split
    words = line.split(" ")
    result = []
    current = ""
    for word in words:
        test_line = (current + " " + word).strip()
        if _measure_text_width(font, test_line) <= max_width:
            current = test_line
        else:
            if current:
                result.append(current)
            # If the word itself is too long, break at character level
            if _measure_text_width(font, word) > max_width:
                # Character-level break
                chars = ""
                for ch in word:
                    if _measure_text_width(font, chars + ch) > max_width:
                        if chars:
                            result.append(chars)
                        chars = ch
                    else:
                        chars += ch
                if chars:
                    current = chars
                else:
                    current = ""
            else:
                current = word
    if current:
        result.append(current)
    return result if result else [line]


def _get_adaptive_drop_box_width(options: list[str], font: pygame.font.Font) -> int:
    """Calculate the optimal drop box width based on the longest option text."""
    max_text_w = max(_measure_text_width(font, opt) for opt in options) if options else 60
    # Add padding: 16px left + 16px right
    return max(max_text_w + 32, 80)


class CodeCard:
    """Editor-style card with code lines and a transparent drop box."""

    def __init__(self, rect: pygame.Rect, font_code: pygame.font.Font, font_small: pygame.font.Font):
        self.rect = rect
        self.font_code = font_code
        self.font_small = font_small
        self.language = "python"
        self.syntax_config = SYNTAX.get(self.language, SYNTAX["python"])

        try:
            self.font_goal = pygame.font.Font(FONT_PATH, FONT_SIZE_GOAL)
        except FileNotFoundError:
            self.font_goal = pygame.font.SysFont(FONT_FALLBACK, FONT_SIZE_GOAL)

        self._blank_line_index = 0
        self._blank_col = 0
        self._blank_y_unscrolled = 0
        self._blank_x = 0
        self._lines: list[str] = []
        self._wrapped_lines: list[str] = []
        self._line_mapping: list[int] = []
        self._filename = "snippet_00.py"
        self._col_width = font_code.size("A")[0]

        self._scroll_offset_y = 0
        self._max_scroll_offset = 0
        self._scrollbar_hovered = False
        self._scrollbar_dragging = False
        self._goal = ""
        self._drop_box_width = DROP_BOX_WIDTH
        self._is_trivia = False

    def get_drop_zone(self) -> pygame.Rect:
        """Calculate the current drop zone rect, accounting for scroll offset."""
        # Calculate Y position based on current scroll offset
        # Note: drop_zone.y is based on _blank_y_unscrolled which is absolute screen coord
        return pygame.Rect(self._blank_x, self._blank_y_unscrolled - self._scroll_offset_y, self._drop_box_width, DROP_BOX_HEIGHT)

    def _get_scrollable_content_height(self) -> int:
        return len(self._wrapped_lines) * CARD_LINE_HEIGHT

    def _get_viewport_height(self) -> int:
        return self.rect.height - CARD_PADDING_Y - CARD_TITLE_BAR_HEIGHT - 10

    def _get_scrollbar_rect(self) -> pygame.Rect:
        scroll_x = self.rect.right - CARD_PADDING_X - SCROLLBAR_WIDTH
        scroll_y = self.rect.y + CARD_PADDING_Y + CARD_TITLE_BAR_HEIGHT + 4
        scroll_h = self._get_viewport_height() - 8
        return pygame.Rect(scroll_x, scroll_y, SCROLLBAR_WIDTH, scroll_h)

    def _get_scrollbar_thumb_rect(self) -> pygame.Rect:
        track = self._get_scrollbar_rect()
        content_h = self._get_scrollable_content_height()
        view_h = self._get_viewport_height()

        if content_h <= view_h:
            return track.copy()

        thumb_ratio = view_h / content_h
        thumb_h = max(20, int(track.height * thumb_ratio))

        scroll_range = content_h - view_h
        if scroll_range <= 0:
            thumb_y = track.y
        else:
            thumb_y = track.y + (self._scroll_offset_y / scroll_range) * (track.height - thumb_h)

        return pygame.Rect(track.x, thumb_y, track.width, thumb_h)

    def scroll_by(self, delta: int):
        content_h = self._get_scrollable_content_height()
        view_h = self._get_viewport_height()
        self._max_scroll_offset = max(0, content_h - view_h)
        self._scroll_offset_y += delta
        self._scroll_offset_y = max(0, min(self._scroll_offset_y, self._max_scroll_offset))

    def scroll_to_top(self):
        self._scroll_offset_y = 0

    def scroll_to_bottom(self):
        self._max_scroll_offset = max(0, self._get_scrollable_content_height() - self._get_viewport_height())
        self._scroll_offset_y = self._max_scroll_offset

    def is_scrollbar_hit(self, mx: int, my: int) -> bool:
        track = self._get_scrollbar_rect()
        return track.collidepoint(mx, my)

    def handle_scrollbar_drag(self, mx: int, my: int):
        track = self._get_scrollbar_rect()
        content_h = self._get_scrollable_content_height()
        view_h = self._get_viewport_height()

        if content_h <= view_h:
            return

        self._scrollbar_dragging = True
        rel_y = my - track.y
        ratio = rel_y / track.height
        self._max_scroll_offset = content_h - view_h
        self._scroll_offset_y = int(ratio * self._max_scroll_offset)
        self._scroll_offset_y = max(0, min(self._scroll_offset_y, self._max_scroll_offset))

    def stop_scrollbar_drag(self):
        self._scrollbar_dragging = False

    def set_snippet(self, snippet: dict, snippet_index: int, language: str = "python", is_trivia: bool = False):
        """Configure card for a new snippet or trivia question."""
        self._is_trivia = is_trivia
        self.syntax_config = SYNTAX.get(language, SYNTAX["python"])
        self._goal = snippet.get("goal", "")
        self._lines = snippet["code_lines"]

        self._drop_box_width = _get_adaptive_drop_box_width(snippet.get("options", []), self.font_code)

        self._wrapped_lines = []
        self._line_mapping = []
        max_width = self.rect.width - CARD_PADDING_X * 2 - CARD_GUTTER_WIDTH - 20 - SCROLLBAR_WIDTH - 8

        for orig_idx, line in enumerate(self._lines):
            wrapped = _wrap_line(line, self.font_code, max_width)
            self._wrapped_lines.extend(wrapped)
            self._line_mapping.extend([orig_idx] * len(wrapped))

        self._blank_line_index = snippet["blank_line_index"]

        # Find the exact wrapped line index that contains ___BLANK___
        wrapped_blank_index = None
        for i, orig_idx in enumerate(self._line_mapping):
            if orig_idx == self._blank_line_index and "___BLANK___" in self._wrapped_lines[i]:
                wrapped_blank_index = i
                break

        # Fallback: if not found by text, use first matching line index
        if wrapped_blank_index is None:
            for i, orig_idx in enumerate(self._line_mapping):
                if orig_idx == self._blank_line_index:
                    wrapped_blank_index = i
                    break

        if wrapped_blank_index is None:
            wrapped_blank_index = min(max(0, self._blank_line_index), len(self._wrapped_lines) - 1)

        if self._is_trivia:
            self._filename = f"question_{snippet_index + 1:02d}"
        else:
            ext = _LANG_EXTENSIONS.get(language.lower(), "py")
            self._filename = f"snippet_{snippet_index + 1:02d}.{ext}"

        blank_line = self._wrapped_lines[wrapped_blank_index]
        if "___BLANK___" in blank_line:
            self._blank_col = blank_line.index("___BLANK___")
        else:
            self._blank_col = 0

        card_inner_x = self.rect.x + CARD_PADDING_X
        card_inner_y = self.rect.y + CARD_PADDING_Y + CARD_TITLE_BAR_HEIGHT

        code_x = card_inner_x + CARD_GUTTER_WIDTH + 10
        before_blank = blank_line[:blank_line.index("___BLANK___")] if "___BLANK___" in blank_line else ""
        text_w = self.font_code.size(before_blank)[0]
        blank_x = code_x + text_w

        line_top = card_inner_y + wrapped_blank_index * CARD_LINE_HEIGHT
        ascent, descent = self.font_code.get_ascent(), self.font_code.get_descent()
        glyph_center_y = line_top + (ascent - descent) // 2
        blank_y = glyph_center_y - DROP_BOX_HEIGHT // 2

        self._blank_y_unscrolled = blank_y
        self._blank_x = blank_x

        self.scroll_to_top()

    def _render_highlighted_line(self, line: str, pos_x: int, pos_y: int, surface: pygame.Surface) -> int:
        """Render a line with syntax highlighting (or plain primary text for trivia)."""
        if self._is_trivia:
            surf = self.font_code.render(line, True, _TEXT_PRIMARY_RGB)
            surface.blit(surf, (pos_x, pos_y))
            return pos_x + surf.get_width()
        x = pos_x
        for segment_text, color in _tokenize_line(line, self.syntax_config):
            if segment_text:
                surf = self.font_code.render(segment_text, True, color)
                surface.blit(surf, (x, pos_y))
                x += surf.get_width()
        return x

    def draw(self, surface: pygame.Surface, flash_color: str | None = None):
        """Render the full card with scrollable viewport."""
        r = self.rect

        # 3D-beveled card body (or flash border on answer)
        flash_rgb = hex_to_rgb(flash_color) if flash_color else None
        draw_bevel_rect(
            surface,
            r,
            hex_to_rgb(COLORS["surface_recessed"]),
            radius=CARD_BORDER_RADIUS,
            lip=6,
            border_color=flash_rgb,
            gloss=False,
        )

        # Title bar header band
        header_band_h = CARD_PADDING_Y + CARD_TITLE_BAR_HEIGHT - 16
        header_band = pygame.Rect(r.x + 2, r.y + 2, r.width - 4, header_band_h)
        pygame.draw.rect(
            surface,
            _SURFACE_SECONDARY_RGB,
            header_band,
            border_top_left_radius=CARD_BORDER_RADIUS - 2,
            border_top_right_radius=CARD_BORDER_RADIUS - 2,
        )
        title_bar_bottom = header_band.bottom
        pygame.draw.line(surface, _CARD_BORDER_RGB, (r.x + 2, title_bar_bottom), (r.right - 2, title_bar_bottom), width=2)

        # Glossy window dots
        for i, c in enumerate(_DOT_COLORS):
            dx = r.x + FAKE_WINDOW_DOTS_X + i * FAKE_WINDOW_DOT_SPACING
            dy = r.y + FAKE_WINDOW_DOT_Y + 4
            draw_glossy_circle(surface, (dx, dy), FAKE_WINDOW_DOT_RADIUS - 1, c)

        # Filename (clean muted monospace, no extra pill box)
        fname_surf = self.font_small.render(self._filename, True, _TEXT_MUTED_RGB)
        surface.blit(fname_surf, fname_surf.get_rect(midright=(r.right - 18, r.y + FAKE_WINDOW_DOT_Y + 4)))

        # Goal text inside header band
        if self._goal:
            goal_surf = self.font_goal.render(self._goal, True, _TEXT_SECONDARY_RGB)
            max_goal_w = r.width - CARD_PADDING_X * 2 - 16
            if goal_surf.get_width() > max_goal_w:
                goal_text = self._goal
                while goal_surf.get_width() > max_goal_w and len(goal_text) > 3:
                    goal_text = goal_text[:-1]
                    goal_surf = self.font_goal.render(goal_text + "\u2026", True, _TEXT_SECONDARY_RGB)
            goal_x = r.x + CARD_PADDING_X
            goal_y = r.y + FAKE_WINDOW_DOT_Y + FAKE_WINDOW_DOT_RADIUS + 16
            surface.blit(goal_surf, (goal_x, goal_y))

        # --- Viewport clipping ---
        clip_x = r.x + CARD_PADDING_X
        clip_y = r.y + CARD_PADDING_Y + CARD_TITLE_BAR_HEIGHT - DROP_BOX_HEIGHT // 2
        clip_w = r.width - CARD_PADDING_X * 2
        clip_h = self._get_viewport_height() + DROP_BOX_HEIGHT // 2
        clip_rect = pygame.Rect(clip_x, clip_y, clip_w, clip_h)

        # Gutter separator line cleanly below header divider (hidden in trivia mode)
        gutter_x = r.x + CARD_PADDING_X + CARD_GUTTER_WIDTH + 4
        if not self._is_trivia:
            pygame.draw.line(surface, _CARD_BORDER_RGB, (gutter_x, title_bar_bottom + 6), (gutter_x, r.bottom - 12), width=1)

        original_clip = surface.get_clip()
        surface.set_clip(clip_rect)

        content_h = self._get_scrollable_content_height()
        view_h = self._get_viewport_height()
        self._max_scroll_offset = max(0, content_h - view_h)
        self._scroll_offset_y = max(0, min(self._scroll_offset_y, self._max_scroll_offset))

        card_inner_x = r.x + CARD_PADDING_X
        card_inner_y = r.y + CARD_PADDING_Y + CARD_TITLE_BAR_HEIGHT

        # Draw visible code lines
        first_visible_line = self._scroll_offset_y // CARD_LINE_HEIGHT
        last_visible_line = min(len(self._wrapped_lines) - 1, first_visible_line + (view_h // CARD_LINE_HEIGHT) + 1)

        for i in range(first_visible_line, last_visible_line + 1):
            if i >= len(self._wrapped_lines):
                break

            line = self._wrapped_lines[i]
            line_y = card_inner_y + i * CARD_LINE_HEIGHT - self._scroll_offset_y

            if line_y + CARD_LINE_HEIGHT < clip_rect.y or line_y > clip_rect.bottom:
                continue

            # Line number (hidden in trivia mode)
            if not self._is_trivia:
                orig_line_num = self._line_mapping[i] + 1 if i < len(self._line_mapping) else i + 1
                line_num_str = str(orig_line_num)
                if i < len(self._line_mapping):
                    orig_idx = self._line_mapping[i]
                    segment_count = self._line_mapping[:i].count(orig_idx)
                    if segment_count > 0:
                        line_num_str = str(orig_line_num) + chr(ord('a') + segment_count)

                line_num = self.font_code.render(line_num_str, True, _TEXT_MUTED_RGB)
                num_x = card_inner_x + CARD_GUTTER_WIDTH - line_num.get_width() - 6
                surface.blit(line_num, (num_x, line_y))

            # Code text with syntax highlighting
            code_x = card_inner_x + CARD_GUTTER_WIDTH + 10

            if "___BLANK___" in line:
                # Subtle IDE active-line highlight
                row_rect = pygame.Rect(gutter_x + 2, line_y - 6, clip_rect.right - gutter_x - 10, CARD_LINE_HEIGHT - 8)
                pygame.draw.rect(surface, (36, 42, 58), row_rect, border_radius=6)

                parts = line.split("___BLANK___")
                before, after = parts[0], parts[1] if len(parts) > 1 else ""

                if before:
                    code_x = self._render_highlighted_line(before, code_x, line_y, surface)

                # Clean inline blank slot
                ascent, descent = self.font_code.get_ascent(), self.font_code.get_descent()
                glyph_center_y = line_y + (ascent - descent) // 2
                box_y = glyph_center_y - DROP_BOX_HEIGHT // 2
                box_rect = pygame.Rect(code_x, box_y, self._drop_box_width, DROP_BOX_HEIGHT)
                fill_surf = pygame.Surface((box_rect.width, box_rect.height), pygame.SRCALPHA)
                pygame.draw.rect(fill_surf, (*_ACCENT_RGB, 28), fill_surf.get_rect(), border_radius=6)
                surface.blit(fill_surf, box_rect.topleft)
                pygame.draw.rect(surface, _ACCENT_RGB, box_rect, width=1, border_radius=6)
                hint_s = self.font_small.render("___", True, _ACCENT_SECONDARY)
                surface.blit(hint_s, hint_s.get_rect(center=box_rect.center))
                code_x += self._drop_box_width + 8

                if after:
                    self._render_highlighted_line(after, code_x, line_y, surface)
            else:
                self._render_highlighted_line(line, code_x, line_y, surface)

        surface.set_clip(original_clip)

        self._draw_scroll_indicators(surface, clip_rect)
        self._draw_scrollbar(surface)

    def _draw_scroll_indicators(self, surface: pygame.Surface, viewport_rect: pygame.Rect):
        content_h = self._get_scrollable_content_height()
        view_h = self._get_viewport_height()

        if content_h <= view_h:
            return

        arrow_color = _ACCENT_RGB
        center_x = viewport_rect.x + CARD_GUTTER_WIDTH // 2

        if self._scroll_offset_y > 0:
            up_y = viewport_rect.y + 4
            pygame.draw.polygon(surface, arrow_color, [
                (center_x, up_y + 2),
                (center_x - 6, up_y + 12),
                (center_x + 6, up_y + 12),
            ])

        max_offset = max(0, content_h - view_h)
        if self._scroll_offset_y < max_offset:
            down_y = viewport_rect.bottom - 14
            pygame.draw.polygon(surface, arrow_color, [
                (center_x, down_y + 12),
                (center_x - 6, down_y + 2),
                (center_x + 6, down_y + 2),
            ])

    def _draw_scrollbar(self, surface: pygame.Surface):
        content_h = self._get_scrollable_content_height()
        view_h = self._get_viewport_height()

        if content_h <= view_h:
            return

        track = self._get_scrollbar_rect()
        thumb = self._get_scrollbar_thumb_rect()

        # Draw scrollbar track
        pygame.draw.rect(surface, _SCROLLBAR_TRACK_RGB, track, border_radius=track.width // 2)

        # Draw scrollbar thumb
        thumb_color = _SCROLLBAR_HOVER_RGB if self._scrollbar_hovered else _SCROLLBAR_THUMB_RGB
        pygame.draw.rect(surface, thumb_color, thumb, border_radius=thumb.width // 2)



