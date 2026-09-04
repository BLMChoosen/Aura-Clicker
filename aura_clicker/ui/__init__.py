"""Overlay widgets drawn on top of the scene.

``hud``   the AURA counter, label and hint line.
``shop``  the generator shop side panel.

Future panels (settings, stats) each get a module here and are drawn by
:class:`~aura_clicker.app.Game` after the scene.
"""
from aura_clicker.ui.hud import Hud
from aura_clicker.ui.shop import Shop

__all__ = ["Hud", "Shop"]
