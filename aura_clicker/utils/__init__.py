"""Stateless pygame helpers, grouped by concern.

``easing``  clamp / smoothstep / lerp -- pure maths, no pygame
``fonts``   font loading + cache
``render``  gradient / glow builders and alpha-correct blitting
``assets``  resolves paths under the top-level assets/ folder

Re-exported here so callers can just ``from aura_clicker.utils import smoothstep``.
"""
from aura_clicker.utils.assets import ASSETS_DIR, asset_path
from aura_clicker.utils.easing import clamp, lerp, smoothstep
from aura_clicker.utils.fonts import clear_font_cache, load_font
from aura_clicker.utils.render import (
    draw_alpha,
    draw_outlined_text,
    make_radial_glow,
    make_rgb_gradient,
    make_vertical_gradient,
    render_outlined_text,
)

__all__ = [
    "ASSETS_DIR",
    "asset_path",
    "clamp",
    "clear_font_cache",
    "draw_alpha",
    "draw_outlined_text",
    "lerp",
    "load_font",
    "make_radial_glow",
    "make_rgb_gradient",
    "make_vertical_gradient",
    "render_outlined_text",
    "smoothstep",
]
