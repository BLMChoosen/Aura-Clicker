"""Aura Clicker -- a Cookie-Clicker-style incremental game about doing the six seven.

Package layout
--------------
``aura_clicker.app``       the :class:`~aura_clicker.app.Game` -- window, loop, input, wiring
``aura_clicker.config``    every tunable number (``from aura_clicker.config import settings``)
``aura_clicker.entities``  interactive things that live in the scene (the six-seven button)
``aura_clicker.effects``   transient flourishes (aura glow, floating ``+aura`` numbers)
``aura_clicker.systems``   gameplay rules with no draw code (economy today; upgrades / save next)
``aura_clicker.ui``        HUD and other overlay widgets
``aura_clicker.utils``     stateless helpers (easing, fonts, rendering)

Each subpackage is a seam: a new system, entity or effect is a new module that
hangs off :class:`~aura_clicker.app.Game` without touching the others.
"""

__version__ = "0.1.0"
