"""Shared "brainrot mobile game" drawing primitives: thick-outlined, bevelled
buttons and bold outlined text. Every screen that used to hand-roll
``pygame.draw.rect(bg) + pygame.draw.rect(border, 2) + blit`` goes through
these two helpers instead, so the button style only lives in one place.
"""
import pygame

from aura_clicker.config import settings as cfg

_ANCHOR_KWARGS = (
    "center", "topleft", "topright", "bottomleft", "bottomright",
    "midtop", "midbottom", "midleft", "midright",
)


def draw_bevel_button(surface, rect, accent, shadow, outline=None, radius=None,
                       border_width=None, shadow_offset=None):
    """Thick-outlined rounded rect with a drop-shadow layer for a 3D "pop".

    Draws (bottom to top): a `shadow`-filled rect offset down by
    `shadow_offset`, the main `accent`-filled rect, then an `outline` stroke.
    Callers draw their own text on top (see :func:`draw_outlined_text`).
    """
    outline = cfg.OUTLINE_COLOR if outline is None else outline
    radius = cfg.BEVEL_BORDER_RADIUS if radius is None else radius
    border_width = cfg.OUTLINE_WIDTH if border_width is None else border_width
    shadow_offset = cfg.BEVEL_SHADOW_OFFSET if shadow_offset is None else shadow_offset

    shadow_rect = rect.move(0, shadow_offset)
    pygame.draw.rect(surface, shadow, shadow_rect, border_radius=radius)
    pygame.draw.rect(surface, accent, rect, border_radius=radius)
    pygame.draw.rect(surface, outline, rect, border_width, border_radius=radius)


def render_outlined_text(text, font, fg, outline_color=None, outline_width=2):
    """Render `text` with a dark outline behind a bold fill, as one
    SRCALPHA surface -- useful when the caller needs to transform the
    result further (e.g. HUD's pop-scale rotozoom)."""
    outline_color = cfg.TEXT_OUTLINE_COLOR if outline_color is None else outline_color

    fill = font.render(text, True, fg)
    pad = outline_width * 2
    combined = pygame.Surface(
        (fill.get_width() + pad * 2, fill.get_height() + pad * 2), pygame.SRCALPHA)

    outline = font.render(text, True, outline_color)
    for dx in range(-outline_width, outline_width + 1):
        for dy in range(-outline_width, outline_width + 1):
            if dx == 0 and dy == 0:
                continue
            combined.blit(outline, (pad + dx, pad + dy))
    combined.blit(fill, (pad, pad))
    return combined


def draw_outlined_text(surface, text, font, fg, outline_color=None, outline_width=2, **anchor):
    """Render + blit outlined text at one Rect anchor kwarg (`center=`,
    `topleft=`, etc. -- exactly one must be given)."""
    keys = [k for k in anchor if k in _ANCHOR_KWARGS]
    if len(keys) != 1:
        raise ValueError("draw_outlined_text needs exactly one anchor kwarg")
    combined = render_outlined_text(text, font, fg, outline_color, outline_width)
    surface.blit(combined, combined.get_rect(**anchor))
def fit_text(font, text, width):
    """Keep a label inside its column, including the truncation marker."""
    if font.size(text)[0] <= width:
        return text
    while text and font.size(text + "…")[0] > width:
        text = text[:-1]
    return text + "…"


def format_count(value):
    """Compact large economy figures for narrow panels."""
    if value < 10_000:
        return f"{value:,}"
    for scale, suffix in ((10**12, "T"), (10**9, "B"), (10**6, "M"), (10**3, "K")):
        if scale <= value < scale * 1000:
            return f"{value / scale:.3g}{suffix}"
    return f"{value:.2e}" if value < 10**308 else "∞"
