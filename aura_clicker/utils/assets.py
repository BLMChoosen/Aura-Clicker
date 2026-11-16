"""Resolves paths under the top-level assets/ folder (see assets/README.md)."""
import os

import pygame

_UTILS_DIR = os.path.dirname(os.path.abspath(__file__))
_PACKAGE_DIR = os.path.dirname(_UTILS_DIR)        # aura_clicker/
_REPO_ROOT = os.path.dirname(_PACKAGE_DIR)         # repo root
ASSETS_DIR = os.path.join(_REPO_ROOT, "assets")


def asset_path(*parts):
    return os.path.join(ASSETS_DIR, *parts)


def load_sprite(*parts, size):
    """Load a transparent game sprite and scale to its display size once."""
    try:
        image = pygame.image.load(asset_path("images", *parts))
    except (FileNotFoundError, pygame.error):
        return None
    return pygame.transform.scale(image, (size, size))
