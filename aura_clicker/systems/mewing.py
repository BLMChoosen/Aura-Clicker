"""Mewing: a per-Brainrot leveling track (0..MEWING_MAX_LEVEL), one independent
level per generator. Each level raises that specific generator's yield -- the
equivalent of Cookie Clicker's sugar-lump building upgrades, but bought with
plain aura and scoped to a single Brainrot at a time.
"""
import math

from aura_clicker.systems.generators import GENERATOR_DEFS

MEWING_MAX_LEVEL = 5
MEWING_BASE_COST_MULT = 8.0     # level-1 cost = generator.base_cost * this
MEWING_LEVEL_COST_GROWTH = 2.2  # cost multiplier per level already owned
MEWING_LEVEL_BONUS_PCT = 15     # % yield boost per level, additive across levels


class Mewing:
    """Owned per-generator levels. No draw code (see ui/shop.py)."""

    def __init__(self):
        self.levels = [0] * len(GENERATOR_DEFS)

    def cost(self, index):
        """Aura cost of the next level for generator `index`, or None if maxed."""
        level = self.levels[index]
        if level >= MEWING_MAX_LEVEL:
            return None
        base = GENERATOR_DEFS[index].base_cost * MEWING_BASE_COST_MULT
        try:
            growth = MEWING_LEVEL_COST_GROWTH ** level
        except OverflowError:
            growth = math.inf
        if not math.isfinite(growth):
            return 10 ** 18
        return math.ceil(base * growth)

    def can_afford(self, index, economy):
        cost = self.cost(index)
        return cost is not None and economy.aura >= cost

    def buy(self, index, economy):
        """Attempt to level up Mewing for generator `index`. Returns True on success."""
        cost = self.cost(index)
        if cost is None or economy.aura < cost:
            return False
        economy.aura -= cost
        self.levels[index] += 1
        return True

    def yield_multiplier(self, index):
        """Per-generator yield multiplier consumed by Economy.recalculate()."""
        return 1.0 + (self.levels[index] * MEWING_LEVEL_BONUS_PCT) / 100.0
