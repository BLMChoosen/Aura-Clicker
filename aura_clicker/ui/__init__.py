"""Overlay widgets drawn on top of the scene, plus the pre-game menu screens.

``hud``   the AURA counter, label and hint line.
``shop``  the generator shop side panel.
``menu``  main menu, save-slot picker, settings, and the challenge ranking.

Future panels (stats) each get a module here and are drawn by
:class:`~aura_clicker.app.Game` after the scene.
"""
from aura_clicker.ui.collection import Collection
from aura_clicker.ui.hud import Hud
from aura_clicker.ui.menu import (
    MainMenu,
    RankingMenu,
    SettingsMenu,
    SlotsMenu,
    WelcomeBackMenu,
)
from aura_clicker.ui.shop import Shop

__all__ = [
    "Collection", "Hud", "MainMenu", "RankingMenu", "SettingsMenu", "Shop", "SlotsMenu",
    "WelcomeBackMenu",
]
