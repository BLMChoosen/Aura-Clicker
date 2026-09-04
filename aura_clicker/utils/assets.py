"""Resolves paths under the top-level assets/ folder (see assets/README.md)."""
import os

_UTILS_DIR = os.path.dirname(os.path.abspath(__file__))
_PACKAGE_DIR = os.path.dirname(_UTILS_DIR)        # aura_clicker/
_REPO_ROOT = os.path.dirname(_PACKAGE_DIR)         # repo root
ASSETS_DIR = os.path.join(_REPO_ROOT, "assets")


def asset_path(*parts):
    return os.path.join(ASSETS_DIR, *parts)
