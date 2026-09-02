"""Font loading with a size-keyed cache."""
import pygame

_font_cache = {}

# Preference order: a chunky sans if the OS has one, else pygame's bundled default.
_PREFERRED = (
    "Arial Black", "Impact", "Franklin Gothic Heavy",
    "Verdana", "Arial", "DejaVu Sans", "Liberation Sans",
)


def load_font(size):
    if size not in _font_cache:
        path = None
        for name in _PREFERRED:
            path = pygame.font.match_font(name)
            if path:
                break
        _font_cache[size] = pygame.font.Font(path, size)
    return _font_cache[size]


def clear_font_cache():
    _font_cache.clear()
