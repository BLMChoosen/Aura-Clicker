"""The aura balance and how it grows.

Right now it is just "click -> +AURA_PER_CLICK". The two knobs ``per_click`` and
``per_second`` are already here so upgrades have something to multiply, and
``update`` already accrues passive aura so wiring in a building panel is additive.
"""
from aura_clicker.config import settings as cfg


class Economy:
    def __init__(self, aura=0):
        self.aura = aura
        self.per_click = cfg.AURA_PER_CLICK
        self.per_second = 0.0
        self._fraction = 0.0     # sub-1 passive aura carried between frames

    def click(self):
        """Apply one click. Returns the amount gained (for the pop-up)."""
        gain = self.per_click
        self.aura += gain
        return gain

    def update(self, dt):
        if self.per_second:
            self._fraction += self.per_second * dt
            whole = int(self._fraction)
            if whole:
                self.aura += whole
                self._fraction -= whole
