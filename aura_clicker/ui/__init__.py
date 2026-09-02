"""Overlay widgets drawn on top of the scene.

``hud``  the AURA counter, label and hint line.

Future panels (upgrades list, settings, stats) each get a module here and are
drawn by :class:`~aura_clicker.app.Game` after the scene.
"""
from aura_clicker.ui.hud import Hud

__all__ = ["Hud"]
