"""Gameplay rules with no draw code.

A "system" is headless: it owns state and advances it in ``update(dt)``, and the
scene reads it back to render. This is where Cookie-Clicker growth lands without
touching rendering:

``economy``   aura balance + how clicks and time convert to aura   (implemented)
``upgrades``  buildings / multipliers that raise ``Economy.per_click`` / ``per_second``
``save``      serialise every system to disk and back
``bonuses``   golden-cookie-style random "aura +10000" events
``audio``     sound + music bus

Each is a new module here; :class:`~aura_clicker.app.Game` wires it in.
"""
from aura_clicker.systems.economy import Economy

__all__ = ["Economy"]
