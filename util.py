"""Small stateless pygame helpers (fonts, easing, gradients, alpha blitting)."""
import pygame

_font_cache = {}


def load_font(size):
    """A chunky sans if the OS has one, else pygame's bundled default font."""
    if size not in _font_cache:
        path = None
        for name in ("Arial Black", "Impact", "Franklin Gothic Heavy",
                     "Verdana", "Arial", "DejaVu Sans", "Liberation Sans"):
            path = pygame.font.match_font(name)
            if path:
                break
        _font_cache[size] = pygame.font.Font(path, size)
    return _font_cache[size]


def clear_font_cache():
    _font_cache.clear()


def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def smoothstep(x):
    """0..1 -> 0..1 with zero slope at both ends (Hermite)."""
    x = clamp(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def lerp(a, b, t):
    return a + (b - a) * t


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
