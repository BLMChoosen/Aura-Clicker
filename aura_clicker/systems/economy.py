"""The aura balance and how it grows.

``per_click`` and ``per_second`` are *derived* values: ``recalculate()`` rebuilds
them from the base generator yields plus every multiplier source (Mewing's
per-generator boosts, Phonks' global APS %, Ego Poses' click bonus, Prestige global multiplier).
Call it after any purchase that could change those inputs (buying a generator, a Phonk,
an Ego Pose, a Mewing level, or a Prestige reset) and once at startup after a save is loaded.

Ego Poses do NOT multiply the base click value -- they add a small percentage
of the CURRENT aura/sec to each click, so clicking stays a relevant top-up as
the player's building economy grows, instead of being a flat, ever-shrinking
trickle.
"""
from aura_clicker.config import settings as cfg
from aura_clicker.systems.generators import GENERATOR_DEFS


class Economy:
    def __init__(self, aura=0, stats=None):
        # `aura` is always a plain int -- Python ints have no size limit, unlike
        # floats (53-bit mantissa), so it can grow forever without losing
        # precision or overflowing. Every place that touches `aura` must keep
        # it an int; only the *rates* below (per_click, per_second) are floats.
        self.aura = int(aura)
        self.stats = stats
        self.base_per_click = cfg.AURA_PER_CLICK
        self.per_second_mult = 1.0
        self.per_click = float(self.base_per_click)
        self.per_second = 0.0
        self.click_multiplier = 1.0
        self._fraction = 0.0        # sub-1 passive aura carried between frames
        self._click_fraction = 0.0  # sub-1 click aura carried between clicks

    def reset_balance(self):
        self.aura = 0
        self._fraction = 0.0
        self._click_fraction = 0.0

    def recalculate(self, generators, mewing, phonks, ego_poses, prestige=None):
        """Rebuild per_click/per_second from base sources + all multipliers."""
        prestige_mult = prestige.multiplier if prestige is not None else 1.0
        self.per_second_mult = (1.0 + phonks.total_bonus_pct() / 100.0) * prestige_mult

        raw = 0.0
        for i, d in enumerate(GENERATOR_DEFS):
            owned = generators.owned[i]
            if owned:
                raw += owned * d.yield_per_unit * mewing.yield_multiplier(i)
        self.per_second = raw * self.per_second_mult

        ego_bonus_pct = ego_poses.total_bonus_pct()
        self.per_click = (self.base_per_click * prestige_mult) + self.per_second * (ego_bonus_pct / 100.0)

    def click(self, multiplier=1.0):
        """Apply one click. Returns the whole int amount gained (for the pop-up).

        `per_click` can be fractional (Ego Poses add a % of per_second), so the
        leftover fraction is carried to the next click instead of being added
        to `aura` -- that keeps `aura` a pure int with no lost progress.
        """
        effective_click = self.per_click * self.click_multiplier * multiplier
        self._click_fraction += effective_click
        whole = int(self._click_fraction)
        self._click_fraction -= whole
        self.aura += whole
        if self.stats is not None:
            self.stats.add_click()
            self.stats.add_aura(whole)
        return whole

    def update(self, dt):
        if self.per_second:
            self._fraction += self.per_second * dt
            whole = int(self._fraction)
            if whole:
                self.aura += whole
                self._fraction -= whole
                if self.stats is not None:
                    self.stats.add_aura(whole)
