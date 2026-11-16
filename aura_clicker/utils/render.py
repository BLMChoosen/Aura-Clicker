import colorsys

import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.utils.easing import clamp, lerp

_ANCHOR_KWARGS = (
    "center", "topleft", "topright", "bottomleft", "bottomright",
    "midtop", "midbottom", "midleft", "midright",
)


def draw_alpha(dest, src, center, alpha):
    """Blit `src` centred at `center` at `alpha` (0..255).

    Uses BLEND_RGBA_MULT so it *scales* any existing per-pixel alpha instead of
    clobbering it the way Surface.set_alpha() does on a converted-alpha surface.
    """
    a = int(clamp(alpha, 0, 255))
    if a == 0:
        return
    tmp = src.copy()
    tmp.fill((255, 255, 255, a), special_flags=pygame.BLEND_RGBA_MULT)
    dest.blit(tmp, tmp.get_rect(center=center))


def make_vertical_gradient(size, top, bottom):
    """A solid top->bottom colour ramp. Built once at start-up."""
    w, h = size
    surf = pygame.Surface(size).convert()
    denom = max(1, h - 1)
    for y in range(h):
        t = y / denom
        surf.fill((round(lerp(top[0], bottom[0], t)),
                   round(lerp(top[1], bottom[1], t)),
                   round(lerp(top[2], bottom[2], t))),
                  (0, y, w, 1))
    return surf


def make_rgb_gradient(size, anim_time, speed=0.35, dest=None):
    """A vibrant animated RGB rainbow gradient surface."""
    surf = pygame.Surface((2, 2), depth=32)
    h0 = (anim_time * speed) % 1.0
    for x, y, h_off in ((0, 0, 0.0), (1, 0, 0.18), (0, 1, 0.35), (1, 1, 0.52)):
        r, g, b = colorsys.hsv_to_rgb((h0 + h_off) % 1.0, 0.72, 0.95)
        surf.set_at((x, y), (int(r * 255), int(g * 255), int(b * 255)))
    if dest is None:
        return pygame.transform.smoothscale(surf, size)
    return pygame.transform.smoothscale(surf, size, dest)


def make_radial_glow(radius, color, steps=64, falloff=2.6):
    """A soft circular glow (opaque-ish centre -> transparent edge) on its own
    surface. Built once; per-frame brightness is applied by the caller with
    ``draw_alpha``."""
    surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    center = (radius, radius)
    for i in range(steps, 0, -1):
        frac = i / steps
        a = int(255 * (1.0 - frac) ** falloff)
        pygame.draw.circle(surf, (color[0], color[1], color[2], a), center, radius * frac)
    return surf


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
