
import os
import ctypes
import pygame
from typing import Optional

from config import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    FPS,
    WINDOW_TITLE,
    CARD_LINE_HEIGHT,
    LIVES_START,
    SCORE_CORRECT_BASE,
    CHIP_WIDTH,
    CHIP_VERTICAL_SPACING,
    SNIPPET_TIME_SECONDS,
    FONT_SIZE_CODE,
    FONT_SIZE_CHIP,
    FONT_SIZE_HEADER,
    FONT_SIZE_SCORE,
    FONT_SIZE_FLOAT,
    FONT_PATH,
    FONT_FALLBACK,
    SCROLL_GESTURE_SPEED,
    HEADER_HEIGHT_RATIO,
    CARD_WIDTH_RATIO,
    CHIPS_COLUMN_WIDTH_RATIO,
    CARD_WIDTH_OFFSET,
)
from src.ui.theme import COLORS, RADIUS
from src.ui.color_utils import hex_to_rgb
from src.ui.components import draw_bevel_rect

from src.hand_tracker import HandTracker
from src.snippet_manager import SnippetManager
from src.highscore_manager import HighScoreManager
from src.chip import Chip
from src.code_card import CodeCard
from src.timer_bar import TimerBar
from src.effects import FlashOverlay, FloatingText, TransitionFade, ConfettiSystem
from src.ui import UI
from src.audio import Audio
from src.splash import SplashScreen
from src.animated_background import AnimatedBackground


IMAGES_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "images")


class Game:
    SPLASH = "splash"
    MENU = "menu"
    PLAYING = "playing"
    GAME_OVER = "game_over"
    VICTORY = "victory"

    def __init__(self):
        pygame.init()

        try:
            user32 = ctypes.windll.user32
            screen_w = user32.GetSystemMetrics(0)
            screen_h = user32.GetSystemMetrics(1)
        except Exception:
            screen_w, screen_h = 1280, 800

        self._window_w = screen_w
        self._window_h = screen_h

        flags = pygame.RESIZABLE
        self.screen = pygame.display.set_mode((self._window_w, self._window_h), flags)
        pygame.display.set_caption(WINDOW_TITLE)
        icon_path = os.path.join(IMAGES_DIR, "app_icon.png")
        if os.path.exists(icon_path):
            try:
                pygame.display.set_icon(pygame.image.load(icon_path))
            except Exception:
                pass

        try:
            hwnd = pygame.display.get_wm_info()["window"]
            user32 = ctypes.windll.user32
            user32.ShowWindow(hwnd, 3)
        except Exception:
            pass

        self.clock = pygame.time.Clock()
        self.running = True
        self.state = Game.SPLASH

        self._fonts = self._load_fonts()
        self._colors = {
            "bg": hex_to_rgb(COLORS["bg_top"]),
            "card": hex_to_rgb(COLORS["surface_card"]),
            "card_border": hex_to_rgb(COLORS["border_primary"]),
            "text_primary": hex_to_rgb(COLORS["text_primary"]),
            "text_muted": hex_to_rgb(COLORS["text_muted"]),
            "accent": hex_to_rgb(COLORS["accent_primary"]),
            "success": hex_to_rgb(COLORS["success"]),
            "danger": hex_to_rgb(COLORS["danger"]),
        }

        self.hand_tracker = HandTracker()
        self.snippet_manager = SnippetManager()
        self.snippet_manager.load()
        self.highscores = HighScoreManager()
        from src.menu import Menu
        self.menu = Menu(self.snippet_manager, self._fonts, highscores=self.highscores)
        self.ui = UI()
        self.audio = Audio()
        self.flash = FlashOverlay()
        self.float_text = FloatingText()
        self.transition = TransitionFade()
        self.confetti = ConfettiSystem()

        self.score = 0
        self.lives = LIVES_START
        self.snippets_completed = 0
        self.current_language = ""
        self.chosen_language_key = "python"
        self.total_snippets = 0
        self._wrong_answer_triggered = False
        self._language_icon = None
        self._is_new_high_score = False
        self._best_score = 0

        self._calc_layout()
        self.code_card = CodeCard(self.card_rect, self._fonts["code"], self._fonts["small"])
        self.timer_bar = TimerBar(self.timer_rect)

        self.chips: list[Chip] = []
        self.held_chip: Optional[Chip] = None

        self._was_grabbing = False
        self._mouse_pos = (self._window_w // 2, self._window_h // 2)
        self._mouse_active_until = 0

        # Keyboard chip selection state
        self._focused_chip_index = -1
        self._chip_keyboard_held = False

        self._is_fullscreen = False
        self._windowed_size = (self._window_w, self._window_h)

        self.splash = SplashScreen(self._window_w, self._window_h)
        self._background = AnimatedBackground(self._window_w, self._window_h)

    def _update_splash(self, dt: float):
        self.splash.update(dt)
        if self.splash.is_done:
            self.state = Game.MENU
            self.menu.state = self.menu.MODE
            self.menu.notify_resize()

    def _draw_splash(self, cursor_x, cursor_y, is_grabbing):
        self.splash.draw(self.screen, (cursor_x, cursor_y))
        self.ui.draw_cursor(self.screen, cursor_x, cursor_y, is_grabbing, holding_chip=False)

    def _recalc_layout_on_resize(self, new_w: int, new_h: int):
        self._window_w = new_w
        self._window_h = new_h
        self._calc_layout()
        self.code_card.rect = self.card_rect
        self.timer_bar.rect = self.timer_rect
        if self.snippet_manager.current:
            self.code_card.set_snippet(self.snippet_manager.current, self.snippet_manager.progress[0] - 1)
        for i, chip in enumerate(self.chips):
            chip.width = self._chip_width
            chip.slot_x = self._chips_x
            chip.slot_y = self._chips_y_start + i * CHIP_VERTICAL_SPACING
            chip.x = chip.slot_x
            chip.y = chip.slot_y

    def _load_fonts(self) -> dict:
        fonts_dir = os.path.dirname(FONT_PATH)
        fallback = FONT_FALLBACK

        def _font(filename: str, size: int) -> pygame.font.Font:
            path = os.path.join(fonts_dir, filename)
            try:
                return pygame.font.Font(path, size)
            except (FileNotFoundError, OSError):
                return pygame.font.SysFont(fallback, size)

        return {
            "code": _font("RobotoMono-Regular.ttf", FONT_SIZE_CODE),
            "chip": _font("RobotoMono-Regular.ttf", FONT_SIZE_CHIP),
            "header": _font("Exo2-ExtraBold.ttf", FONT_SIZE_HEADER),
            "score": _font("Exo2-ExtraBold.ttf", FONT_SIZE_SCORE),
            "float": _font("RobotoMono-Regular.ttf", FONT_SIZE_FLOAT),
            "small": _font("RobotoMono-Regular.ttf", 14),
            "large": _font("Exo2-ExtraBold.ttf", 36),
            "extra_large": _font("BruceForeverRegular-X3jd2.ttf", 50),
            "bruce_title": _font("BruceForeverRegular-X3jd2.ttf", 68),
            "bruce_logo": _font("BruceForeverRegular-X3jd2.ttf", 22),
        }

    def _calc_layout(self):
        w = self._window_w
        h = self._window_h
        header_h = int(h * HEADER_HEIGHT_RATIO)
        self.header_rect = pygame.Rect(0, 0, w, header_h)
        gap_top = 12
        remaining_y = header_h + gap_top
        remaining_h = h - remaining_y - 20
        col_gap = int(w * 0.025)
        margin_x = int(w * CARD_WIDTH_OFFSET)
        card_w = int(w * CARD_WIDTH_RATIO)
        card_h = int(remaining_h * 0.84)
        card_x = margin_x
        card_y = remaining_y + (remaining_h - card_h) // 2 - 10
        self.card_rect = pygame.Rect(card_x, card_y, card_w, card_h)
        timer_y = card_y + card_h + 14
        self.timer_rect = pygame.Rect(card_x, timer_y, card_w, 18)

        # Right column: Options Tray panel aligned with CodeCard
        chips_w = max(240, w - (card_x + card_w + col_gap) - margin_x)
        chips_x = card_x + card_w + col_gap
        self.chips_panel_rect = pygame.Rect(chips_x, card_y, chips_w, card_h)

        self._chip_width = min(max(CHIP_WIDTH, chips_w - 48), 320)
        tray_header_h = 56
        stack_h = 3 * CHIP_VERTICAL_SPACING + 54  # 4 chips total height
        tray_body_top = card_y + tray_header_h
        tray_body_h = card_h - tray_header_h
        chips_y_start = tray_body_top + max(16, (tray_body_h - stack_h) // 2)
        self.chips_rect = pygame.Rect(chips_x, chips_y_start, chips_w, stack_h)
        self._chips_x = chips_x + (chips_w - self._chip_width) // 2
        self._chips_y_start = chips_y_start

    def _setup_current_snippet(self):
        snippet = self.snippet_manager.current
        if not snippet:
            return
        is_trivia = getattr(self.snippet_manager, "mode", "code") == "trivia"
        self.code_card.set_snippet(snippet, self.snippet_manager.progress[0] - 1, self.menu.chosen_language, is_trivia=is_trivia)
        self.chips.clear()
        self.held_chip = None
        self._last_answer_correct = False
        self._correct_chip_text = None
        self._focused_chip_index = -1
        for i, opt in enumerate(snippet["options"]):
            chip = Chip(opt, i, self._chips_x, self._chips_y_start, width=self._chip_width)
            self.chips.append(chip)
        self.timer_bar.start()

    def _poll_input(self) -> tuple[int, int, bool]:
        cursor_x, cursor_y, is_grabbing = self.hand_tracker.update()
        mouse_pressed = pygame.mouse.get_pressed()[0]
        mouse_recent = pygame.time.get_ticks() < self._mouse_active_until
        hand_ok = (
            self.hand_tracker.cap is not None
            and self.hand_tracker.cap.isOpened()
            and getattr(self.hand_tracker, "hand_detected", False)
        )
        if mouse_pressed or mouse_recent or not hand_ok:
            mouse_pos = pygame.mouse.get_pos()
            cursor_x, cursor_y = mouse_pos
            is_grabbing = mouse_pressed
        else:
            scale_x = self._window_w / WINDOW_WIDTH
            scale_y = self._window_h / WINDOW_HEIGHT
            cursor_x = cursor_x * scale_x
            cursor_y = cursor_y * scale_y
        return int(cursor_x), int(cursor_y), is_grabbing

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            cursor_x, cursor_y, is_grabbing = self._poll_input()
            self._handle_events(cursor_x, cursor_y, is_grabbing)
            if self.state == Game.SPLASH:
                self._update_splash(dt)
                self._draw_splash(cursor_x, cursor_y, is_grabbing)
            elif self.state == Game.MENU:
                self.menu.update(dt)
                self._draw_menu(cursor_x, cursor_y, is_grabbing)
            elif self.state == Game.PLAYING:
                self._update(dt, cursor_x, cursor_y, is_grabbing)
                self._draw(cursor_x, cursor_y, is_grabbing)
            elif self.state == Game.GAME_OVER:
                self.confetti.update(dt)
                self._draw_game_over()
            elif self.state == Game.VICTORY:
                self.confetti.update(dt)
                self._draw_victory()
            pygame.display.flip()
        self._cleanup()

    def _toggle_fullscreen(self):
        self._is_fullscreen = not self._is_fullscreen
        if self._is_fullscreen:
            try:
                user32 = ctypes.windll.user32
                fs_w = user32.GetSystemMetrics(0)
                fs_h = user32.GetSystemMetrics(1)
            except Exception:
                fs_w, fs_h = 1920, 1080
            new_w, new_h = fs_w, fs_h
            flags = pygame.FULLSCREEN
        else:
            new_w, new_h = self._windowed_size
            flags = pygame.RESIZABLE
        self.screen = pygame.display.set_mode((new_w, new_h), flags)
        self._recalc_layout_on_resize(new_w, new_h)
        self.splash = SplashScreen(new_w, new_h)
        self._background = AnimatedBackground(new_w, new_h)
        if self.state == Game.MENU:
            self.menu.notify_resize()

    def _handle_events(self, cursor_x, cursor_y, is_grabbing):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.VIDEORESIZE:
                if not self._is_fullscreen:
                    self._windowed_size = (event.w, event.h)
                if not self._is_fullscreen:
                    self.screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
                self._recalc_layout_on_resize(event.w, event.h)
                self.menu.notify_resize()
            elif event.type == pygame.KEYDOWN:
                if self.state == Game.MENU:
                    in_editor = (self.menu.state == self.menu.EDITOR)
                    self.menu.handle_key_event(event, self._window_w, self._window_h)
                    if self.menu.start_requested:
                        self._start_game_from_menu()
                    if in_editor and event.key == pygame.K_ESCAPE:
                        continue
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_F11:
                    self._toggle_fullscreen()
                elif event.key == pygame.K_r and (self.state in (Game.GAME_OVER, Game.VICTORY)):
                    self._replay_same_mode()
                elif event.key == pygame.K_m and (self.state in (Game.GAME_OVER, Game.VICTORY)):
                    self._restart()
                elif self.state == Game.SPLASH:
                    self.splash.skip()
                elif self.state == Game.PLAYING:
                    if event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                        idx = event.key - pygame.K_1
                        if 0 <= idx < len(self.chips):
                            chip = self.chips[idx]
                            if chip.state == Chip.IDLE or chip.state == Chip.FOCUSED:
                                for c in self.chips:
                                    c.focused = False
                                chip.focused = True
                                self._focused_chip_index = idx
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        if self.held_chip:
                            self._try_drop_chip(cursor_x, cursor_y)
                            self._was_grabbing = False
                        elif self._focused_chip_index >= 0:
                            idx = self._focused_chip_index
                            if idx < len(self.chips):
                                chip = self.chips[idx]
                                if chip.state == Chip.IDLE or chip.state == Chip.FOCUSED:
                                    chip.grab(cursor_x, cursor_y)
                                    self.held_chip = chip
                                    self.audio.play("grab")
                                    chip.focused = False
                    elif event.key == pygame.K_TAB:
                        if self.chips:
                            modifiers = pygame.key.get_mods()
                            if modifiers & pygame.KMOD_SHIFT:
                                self._focused_chip_index = ((self._focused_chip_index - 1) if self._focused_chip_index >= 0 else len(self.chips) - 1) % len(self.chips)
                            else:
                                self._focused_chip_index = (self._focused_chip_index + 1) % len(self.chips) if self._focused_chip_index >= 0 else 0
                            for i, c in enumerate(self.chips):
                                c.focused = (i == self._focused_chip_index)
                    elif event.key == pygame.K_UP:
                        self.code_card.scroll_by(-CARD_LINE_HEIGHT)
                    elif event.key == pygame.K_DOWN:
                        self.code_card.scroll_by(CARD_LINE_HEIGHT)
                    elif event.key == pygame.K_PAGEUP:
                        self.code_card.scroll_by(-self.code_card._get_viewport_height())
                    elif event.key == pygame.K_PAGEDOWN:
                        self.code_card.scroll_by(self.code_card._get_viewport_height())
                    elif event.key == pygame.K_HOME:
                        self.code_card.scroll_to_top()
                    elif event.key == pygame.K_END:
                        self.code_card.scroll_to_bottom()
            elif event.type == pygame.MOUSEMOTION:
                self._mouse_pos = event.pos
                self._mouse_active_until = pygame.time.get_ticks() + 1500
                if self.state == Game.MENU:
                    self.menu.update_hover(event.pos, self._window_w, self._window_h)
                if self.state == Game.PLAYING:
                    self.code_card._scrollbar_hovered = self.code_card.is_scrollbar_hit(event.pos[0], event.pos[1])
                    if self.code_card._scrollbar_dragging:
                        self.code_card.handle_scrollbar_drag(event.pos[0], event.pos[1])
            elif event.type == pygame.MOUSEWHEEL and self.state == Game.MENU and self.menu.state == self.menu.EDITOR:
                self.menu.handle_event(event, self._window_w, self._window_h)
            elif event.type == pygame.MOUSEWHEEL and self.state == Game.PLAYING:
                self.code_card.scroll_by(-event.y * CARD_LINE_HEIGHT)
            elif event.type == pygame.MOUSEBUTTONDOWN and self.state == Game.SPLASH:
                if self.splash.check_click(event.pos):
                    pass
                else:
                    self.splash.skip()
            elif event.type == pygame.MOUSEBUTTONDOWN and self.state in (Game.GAME_OVER, Game.VICTORY):
                pos = event.pos
                if hasattr(self.ui, '_restart_btn_rect') and self.ui._restart_btn_rect.collidepoint(pos):
                    self._replay_same_mode()
                elif hasattr(self.ui, '_menu_btn_rect') and self.ui._menu_btn_rect.collidepoint(pos):
                    self._restart()
                elif hasattr(self.ui, '_quit_btn_rect') and self.ui._quit_btn_rect.collidepoint(pos):
                    self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and self.state == Game.MENU:
                self.menu.handle_event(event, self._window_w, self._window_h)
                if self.menu.start_requested:
                    self._start_game_from_menu()
            elif event.type == pygame.MOUSEBUTTONDOWN and self.state == Game.PLAYING:
                self._mouse_active_until = pygame.time.get_ticks() + 1500
                if self.code_card.is_scrollbar_hit(event.pos[0], event.pos[1]):
                    self.code_card.handle_scrollbar_drag(event.pos[0], event.pos[1])
                elif not self.held_chip:
                    self._try_grab_chip(event.pos[0], event.pos[1])
                    if self.held_chip:
                        self.audio.play("grab")
            elif event.type == pygame.MOUSEBUTTONUP and self.state == Game.PLAYING:
                if self.code_card._scrollbar_dragging:
                    self.code_card.stop_scrollbar_drag()
                elif self.held_chip:
                    self._try_drop_chip(event.pos[0], event.pos[1])

        if self.state == Game.SPLASH and is_grabbing and not self._was_grabbing:
            self.splash.check_click((cursor_x, cursor_y))

        if self.state == Game.PLAYING:
            if not is_grabbing:
                card_rect = self.code_card.rect
                if card_rect.collidepoint(cursor_x, cursor_y):
                    if hasattr(self, '_gesture_prev_y'):
                        delta_y = self._gesture_prev_y - cursor_y
                        if abs(delta_y) > 3:
                            self.code_card.scroll_by(int(delta_y * SCROLL_GESTURE_SPEED))
                    self._gesture_prev_y = cursor_y
                else:
                    self._gesture_prev_y = cursor_y
            else:
                self._gesture_prev_y = cursor_y

        if self.state == Game.MENU:
            # Only trigger gesture click on rising edge of hand-fist (real mouse clicks use MOUSEBUTTONDOWN)
            if is_grabbing and not self._was_grabbing and not pygame.mouse.get_pressed()[0]:
                self.menu.handle_gesture(cursor_x, cursor_y, True, self._window_w, self._window_h)
                if self.menu.start_requested:
                    self._start_game_from_menu()
            self._was_grabbing = is_grabbing

    def _start_game_from_menu(self):
        self.snippet_manager.select(self.menu.chosen_language)
        self.chosen_language_key = self.menu.get_score_key(self.menu.chosen_language) if hasattr(self.menu, "get_score_key") else self.menu.chosen_language
        cats = dict(self.snippet_manager.get_categories())
        self.current_language = cats.get(self.menu.chosen_language, self.menu.chosen_language)
        self.total_snippets = len(self.snippet_manager.snippets)
        self._was_grabbing = True
        self._setup_current_snippet()
        self.state = Game.PLAYING
        self.menu.start_requested = False
        self._language_icon = None
        icon_path = os.path.join(IMAGES_DIR, f"{self.menu.chosen_language}.png")
        if os.path.exists(icon_path):
            try:
                raw = pygame.image.load(icon_path)
                scale = min(36 / raw.get_width(), 36 / raw.get_height())
                new_w = int(raw.get_width() * scale)
                new_h = int(raw.get_height() * scale)
                self._language_icon = pygame.transform.smoothscale(raw, (new_w, new_h))
            except Exception:
                self._language_icon = None

    def _draw_menu(self, cursor_x, cursor_y, is_grabbing):
        self.menu.update_hover((cursor_x, cursor_y), self._window_w, self._window_h)
        self.menu.draw(self.screen, self._window_w, self._window_h)
        self.ui.draw_cursor(self.screen, cursor_x, cursor_y, is_grabbing, holding_chip=False)

    def _update(self, dt: float, cursor_x: int, cursor_y: int, is_grabbing: bool):
        self._wrong_answer_triggered = False
        if self.transition.active:
            self.transition.update(dt)
            return
        self._background.update(dt)
        self.flash.update(dt)
        self.float_text.update(dt)
        self.confetti.update(dt)
        timer_expired = self.timer_bar.update(dt)
        if timer_expired:
            self._was_grabbing = True
            self.held_chip = None
            self._handle_wrong_answer()
            return
        for chip in self.chips:
            chip.update(dt, cursor_x, cursor_y, is_grabbing)
        if is_grabbing and not self._was_grabbing:
            self._try_grab_chip(cursor_x, cursor_y)
            self.audio.play("grab")
        elif not is_grabbing and self._was_grabbing:
            if self.held_chip:
                self._try_drop_chip(cursor_x, cursor_y)
        self._was_grabbing = is_grabbing

    def _try_grab_chip(self, cx, cy):
        for chip in self.chips:
            if chip.state == Chip.IDLE and chip.rect.collidepoint(cx, cy):
                chip.grab(cx, cy)
                self.held_chip = chip
                break

    def _try_drop_chip(self, cx, cy):
        if not self.held_chip:
            return
        chip_center = self.held_chip.center
        ccx, ccy = chip_center
        snippet = self.snippet_manager.current
        if not snippet:
            self.held_chip.reset_position()
            self.held_chip = None
            return
        scrolled_dz = self.code_card.get_drop_zone()
        on_blank = scrolled_dz.collidepoint(ccx, ccy)
        is_correct = snippet["correct_option"] == self.held_chip.text
        if on_blank:
            if is_correct:
                self.held_chip.drop(on_blank=True, is_correct=True)
                self._handle_correct_answer(ccx, ccy)
            else:
                self.held_chip.drop(on_blank=True, is_correct=False)
                self._handle_wrong_answer()
        else:
            self.held_chip.drop(on_blank=False, is_correct=False)
        self.held_chip = None

    def _handle_correct_answer(self, cx, cy):
        self.timer_bar.stop()
        time_bonus = self.timer_bar.time_left / SNIPPET_TIME_SECONDS
        points = int(round(SCORE_CORRECT_BASE * time_bonus / 10) * 10)
        if points < 10:
            points = 10
        self.score += points
        self.snippets_completed += 1
        self.flash.trigger(self._colors["success"])
        self.audio.play("correct")
        drop_zone = self.code_card.get_drop_zone()
        float_x = drop_zone.centerx
        float_y = drop_zone.top
        self.float_text.spawn(f"+{points}", float_x, float_y, self._fonts["float"])
        self.confetti.burst(drop_zone.centerx, drop_zone.centery, count=36)
        has_more = self.snippet_manager.advance()
        if has_more:
            self.transition.start()
            self._setup_current_snippet()
        else:
            self._is_new_high_score, self._best_score = self.highscores.update_score(
                self.chosen_language_key, self.score
            )
            self.confetti.celebrate(self._window_w, self._window_h, count=120)
            self.state = Game.VICTORY

    def _handle_wrong_answer(self):
        if self._wrong_answer_triggered:
            return
        self._wrong_answer_triggered = True
        self.lives -= 1
        self.timer_bar.stop()
        self.flash.trigger(self._colors["danger"])
        self.audio.play("wrong")
        if self.lives <= 0:
            self._is_new_high_score, self._best_score = self.highscores.update_score(
                self.chosen_language_key, self.score
            )
            if self._is_new_high_score:
                self.confetti.celebrate(self._window_w, self._window_h, count=90)
            self.state = Game.GAME_OVER
        else:
            for chip in self.chips:
                chip.reset_position()
            self.held_chip = None
            self.timer_bar.start()

    def _draw_chips_tray(self):
        """Draw the right-column tactile 3D Options Tray behind the answer chips."""
        r = self.chips_panel_rect
        tray_bg = hex_to_rgb(COLORS["surface_panel"])
        tray_header_bg = hex_to_rgb(COLORS["surface_secondary"])
        border_col = self._colors["card_border"]

        draw_bevel_rect(self.screen, r, tray_bg, radius=14, lip=6, gloss=False)

        # Header band
        header_rect = pygame.Rect(r.x + 2, r.y + 2, r.width - 4, 46)
        pygame.draw.rect(
            self.screen,
            tray_header_bg,
            header_rect,
            border_top_left_radius=12,
            border_top_right_radius=12,
        )
        pygame.draw.line(self.screen, border_col, (r.x + 2, header_rect.bottom), (r.right - 2, header_rect.bottom), 2)

        title_s = self._fonts["small"].render("OPTIONS", True, hex_to_rgb(COLORS["accent_secondary"]))
        hint_s = self._fonts["small"].render("1–4 or drag", True, self._colors["text_muted"])
        self.screen.blit(title_s, title_s.get_rect(midleft=(r.x + 18, header_rect.centery)))
        self.screen.blit(hint_s, hint_s.get_rect(midright=(r.right - 18, header_rect.centery)))

    def _draw(self, cursor_x=None, cursor_y=None, is_grabbing=False):
        self._background.draw(self.screen)
        self._draw_chips_tray()
        if self.snippet_manager.current:
            flash_color = self.flash.color if self.flash.active else None
            self.code_card.draw(self.screen, flash_color)
            self.timer_bar.draw(self.screen)
        for chip in self.chips:
            chip.draw(self.screen, self._fonts["chip"])
        self.float_text.draw(self.screen)
        self.confetti.draw(self.screen)
        self.flash.draw(self.screen)
        self.transition.draw(self.screen)
        self.ui.draw_header(
            self.screen, self.header_rect, self.score, self.lives,
            self.snippet_manager.progress[0], self.snippet_manager.progress[1],
            self._fonts["header"], self._fonts["score"], self._fonts["small"],
            language=self.current_language,
            language_icon=self._language_icon,
        )
        if cursor_x is None:
            if self.hand_tracker.cap and self.hand_tracker.cap.isOpened():
                cursor_x = self.hand_tracker.cursor_x
                cursor_y = self.hand_tracker.cursor_y
                is_grabbing = self.hand_tracker.is_grabbing
            else:
                cursor_x, cursor_y = self._mouse_pos
                is_grabbing = pygame.mouse.get_pressed()[0]
        chip_center = self.held_chip.center if self.held_chip else None
        self.ui.draw_cursor(
            self.screen, cursor_x, cursor_y, is_grabbing,
            holding_chip=self.held_chip is not None, chip_center=chip_center,
        )

    def _draw_game_over(self):
        self._background.draw(self.screen)
        self.ui.draw_header(
            self.screen, self.header_rect, self.score, 0,
            self.snippets_completed, self.total_snippets,
            self._fonts["header"], self._fonts["score"], self._fonts["small"],
            language=self.current_language,
            language_icon=self._language_icon,
        )
        self.ui.draw_game_over(
            self.screen, self.score, self.snippets_completed,
            self.total_snippets,
            self._fonts["large"], self._fonts["small"], self._fonts["score"],
            is_new_high_score=self._is_new_high_score,
            best_score=self._best_score,
        )
        self.confetti.draw(self.screen)

    def _draw_victory(self):
        self._background.draw(self.screen)
        self.ui.draw_header(
            self.screen, self.header_rect, self.score, self.lives,
            self.snippets_completed, self.total_snippets,
            self._fonts["header"], self._fonts["score"], self._fonts["small"],
            language=self.current_language,
            language_icon=self._language_icon,
        )
        self.ui.draw_victory(
            self.screen, self.score,
            self._fonts["large"], self._fonts["small"], self._fonts["score"],
            snippets_completed=self.snippets_completed,
            total_snippets=self.total_snippets,
            is_new_high_score=self._is_new_high_score,
            best_score=self._best_score,
        )
        self.confetti.draw(self.screen)

    def _replay_same_mode(self):
        """Immediately replay the current mode and category."""
        self.score = 0
        self.lives = LIVES_START
        self.snippets_completed = 0
        self._is_new_high_score = False
        self._best_score = 0
        self.held_chip = None
        self.chips = []
        self._was_grabbing = False
        self.flash = FlashOverlay()
        self.float_text = FloatingText()
        self.transition = TransitionFade()
        self.confetti = ConfettiSystem()
        self.timer_bar.stop()
        self.timer_bar.reset()
        self.snippet_manager.select(self.menu.chosen_language)
        self.total_snippets = len(self.snippet_manager.snippets)
        self._setup_current_snippet()
        self.state = Game.PLAYING

    def _restart(self):
        from src.menu import Menu
        self.score = 0
        self.lives = LIVES_START
        self.snippets_completed = 0
        self._is_new_high_score = False
        self._best_score = 0
        self.held_chip = None
        self.chips = []
        self._was_grabbing = False
        self._language_icon = None
        self.flash = FlashOverlay()
        self.float_text = FloatingText()
        self.transition = TransitionFade()
        self.confetti = ConfettiSystem()
        self.timer_bar.stop()
        self.timer_bar.reset()
        self.menu = Menu(self.snippet_manager, self._fonts, highscores=self.highscores)
        self.menu.state = Menu.MODE
        self.menu.notify_resize()
        self.state = Game.MENU

    def _cleanup(self):
        self.hand_tracker.release()
        pygame.quit()
