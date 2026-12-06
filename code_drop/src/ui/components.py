import pygame
from .theme import COLORS, RADIUS
from .color_utils import hex_to_rgb


def _darken(rgb: tuple, factor: float = 0.62) -> tuple:
    return tuple(max(0, int(c * factor)) for c in rgb[:3])


def _lighten(rgb: tuple, amount: int = 38) -> tuple:
    return tuple(min(255, c + amount) for c in rgb[:3])


def draw_bevel_rect(
    surface: pygame.Surface,
    rect: pygame.Rect,
    face_color: tuple,
    radius: int = 12,
    lip: int = 5,
    lip_color: tuple | None = None,
    border_color: tuple | None = None,
    gloss: bool = True,
):
    """Draw a chunky, tactile 2D game button/card with a 3D bottom lip and top gloss."""
    lip_col = lip_color if lip_color is not None else _darken(face_color, 0.58)
    outline_col = border_color if border_color is not None else (20, 22, 38)

    # Outer drop shadow
    shadow_rect = rect.move(0, 3)
    pygame.draw.rect(surface, (14, 10, 34), shadow_rect, border_radius=radius)

    # Bottom 3D lip
    pygame.draw.rect(surface, lip_col, rect, border_radius=radius)

    # Main raised face
    face_h = max(4, rect.height - lip)
    face_rect = pygame.Rect(rect.x, rect.y, rect.width, face_h)
    pygame.draw.rect(surface, face_color, face_rect, border_radius=radius)

    # Top glossy highlight strip
    if gloss and face_rect.width > 16 and face_rect.height > 12:
        gloss_rect = pygame.Rect(face_rect.x + 6, face_rect.y + 3, face_rect.width - 12, max(3, face_rect.height // 5))
        gloss_surf = pygame.Surface((gloss_rect.width, gloss_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(gloss_surf, (255, 255, 255, 42), gloss_surf.get_rect(), border_radius=max(2, radius // 2))
        surface.blit(gloss_surf, gloss_rect.topleft)

    # Crisp outer outline
    pygame.draw.rect(surface, outline_col, rect, width=2, border_radius=radius)


def draw_glossy_circle(surface: pygame.Surface, center: tuple, radius: int, color: tuple):
    """Draw a tactile glossy arcade circle badge (like A/B/C/D buttons)."""
    cx, cy = int(center[0]), int(center[1])
    lip_col = _darken(color, 0.55)
    pygame.draw.circle(surface, (14, 10, 34), (cx, cy + 3), radius)
    pygame.draw.circle(surface, lip_col, (cx, cy + 2), radius)
    pygame.draw.circle(surface, color, (cx, cy), radius)
    # Top shine
    shine_r = max(2, int(radius * 0.45))
    shine_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    pygame.draw.ellipse(shine_surf, (255, 255, 255, 70), (radius - shine_r, 3, shine_r * 2, max(4, radius // 2)))
    surface.blit(shine_surf, (cx - radius, cy - radius))
    pygame.draw.circle(surface, (20, 22, 38), (cx, cy), radius, width=2)


def draw_banner_plate(surface: pygame.Surface, rect: pygame.Rect, text: str, font: pygame.font.Font):
    """Draw a 'Character Select'-style header banner with amber side brackets."""
    slate = hex_to_rgb(COLORS["surface_secondary"])
    gold = hex_to_rgb(COLORS["accent_primary"])
    gold_bright = hex_to_rgb(COLORS["accent_secondary"])

    # Side amber brackets
    bracket_w = 14
    left_b = pygame.Rect(rect.x - 8, rect.y + 6, bracket_w + 8, rect.height - 12)
    right_b = pygame.Rect(rect.right - bracket_w, rect.y + 6, bracket_w + 8, rect.height - 12)
    draw_bevel_rect(surface, left_b, gold, radius=6, lip=3, gloss=False)
    draw_bevel_rect(surface, right_b, gold, radius=6, lip=3, gloss=False)

    # Center slate plate with gold bottom lip
    draw_bevel_rect(surface, rect, slate, radius=12, lip=5, lip_color=_darken(gold, 0.72), border_color=gold_bright, gloss=True)

    ts = font.render(text, True, hex_to_rgb(COLORS["text_primary"]))
    surface.blit(ts, ts.get_rect(center=(rect.centerx, rect.centery - 2)))


class Button:
    def __init__(self, text, font, rect, callback, style="primary"):
        self.text = text
        self.font = font
        self.rect = rect
        self.callback = callback
        self.style = style
        self.hovered = False

    def draw(self, surface):
        if self.style == "primary":
            face = hex_to_rgb(COLORS["success"])
            text_col = (255, 255, 255)
        elif self.style == "amber":
            face = hex_to_rgb(COLORS["accent_primary"])
            text_col = (255, 255, 255)
        else:
            face = (226, 232, 240)  # Crisp light button like Start/Options/Back
            text_col = (30, 34, 58)

        if self.hovered:
            face = _lighten(face, 20)

        draw_bevel_rect(
            surface,
            self.rect,
            face,
            radius=RADIUS["button_radius"],
            lip=5,
            gloss=True,
        )

        text_surf = self.font.render(self.text, True, text_col)
        text_rect = text_surf.get_rect(center=(self.rect.centerx, self.rect.centery - 2))
        surface.blit(text_surf, text_rect)

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and self.hovered:
            self.callback()
