"""The aura balance and how it grows.

``per_click`` and ``per_second`` are *derived* values: ``recalculate()`` rebuilds
them from the base generator yields plus every multiplier source (Mewing's
per-generator boosts, Phonks' global APS %, Ego Poses' click bonus). Call it
after any purchase that could change those inputs (buying a generator, a Phonk,
an Ego Pose, or a Mewing level) and once at startup after a save is loaded.

Ego Poses do NOT multiply the base click value -- they add a small percentage
of the CURRENT aura/sec to each click, so clicking stays a relevant top-up as
the player's building economy grows, instead of being a flat, ever-shrinking
trickle.
"""
from aura_clicker.config import settings as cfg
from aura_clicker.systems.generators import GENERATOR_DEFS


class Economy:
    def __init__(self, aura=0):
        self.aura = aura
        self.base_per_click = cfg.AURA_PER_CLICK
        self.per_second_mult = 1.0
        self.per_click = self.base_per_click
        self.per_second = 0.0
        self._fraction = 0.0     # sub-1 passive aura carried between frames

    def recalculate(self, generators, mewing, phonks, ego_poses):
        """Rebuild per_click/per_second from base sources + all multipliers."""
        self.per_second_mult = 1.0 + phonks.total_bonus_pct() / 100.0

        raw = 0.0
        for i, d in enumerate(GENERATOR_DEFS):
            owned = generators.owned[i]
            if owned:
                raw += owned * d.yield_per_unit * mewing.yield_multiplier(i)
        self.per_second = raw * self.per_second_mult

        ego_bonus_pct = ego_poses.total_bonus_pct()
        self.per_click = self.base_per_click + self.per_second * (ego_bonus_pct / 100.0)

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
