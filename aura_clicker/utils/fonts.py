"""Font loading with a size-keyed cache."""
import pygame

_font_cache = {}

# Preference order: comic-sans-style handwriting fonts first (the game's
# theme), falling back to a chunky sans if the OS has neither, else pygame's
# bundled default.
_PREFERRED = (
    "Comic Sans MS", "Comic Sans", "Comic Neue", "Chalkboard SE",
    "Arial Black", "Impact", "Franklin Gothic Heavy",
    "Verdana", "Arial", "DejaVu Sans", "Liberation Sans",
)


def load_font(size):
    if not pygame.font.get_init():
        pygame.font.init()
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
