"""Configuration layer.

Usage::

    from aura_clicker.config import settings as cfg
    cfg.WINDOW_SIZE

Keeping this a package (rather than a bare ``settings.py``) leaves room for
per-platform overrides, a user config file, or difficulty presets later -- each
a new module here that layers on top of :mod:`aura_clicker.config.settings`.
"""
from aura_clicker.config import settings

__all__ = ["settings"]
