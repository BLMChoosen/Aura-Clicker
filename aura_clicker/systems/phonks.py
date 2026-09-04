"""Phonks: one-time upgrades that each grant a global % boost to Economy.per_second.

Bonuses stack additively (5% + 8% + ... = one combined multiplier), which keeps
balancing simple and avoids runaway multiplicative compounding across the
Phonks / Ego Poses / Mewing categories.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class PhonkDef:
    id: str
    name: str
    cost: int
    bonus_pct: float   # additive percentage points toward Economy.per_second_mult


PHONK_DEFS = (
    PhonkDef("skibidi_bassline", "Skibidi Bassline", 500, 5),
    PhonkDef("gyatt_drop", "Gyatt Drop", 2_500, 8),
    PhonkDef("sigma_grindset_loop", "Sigma Grindset Loop", 12_000, 12),
    PhonkDef("rizz_reverb", "Rizz Reverb", 60_000, 18),
    PhonkDef("ohio_final_boss_remix", "Ohio Final Boss Remix", 300_000, 25),
    PhonkDef("gigachad_808", "Gigachad 808", 1_500_000, 35),
)


class Phonks:
    """Owned one-time upgrades. No draw code (see ui/shop.py)."""

    def __init__(self):
        self.owned = [False] * len(PHONK_DEFS)

    def cost(self, index):
        return PHONK_DEFS[index].cost

    def can_afford(self, index, economy):
        return not self.owned[index] and economy.aura >= self.cost(index)

    def buy(self, index, economy):
        """Attempt to buy Phonk `index`. Returns True on success."""
        if self.owned[index] or economy.aura < self.cost(index):
            return False
        economy.aura -= self.cost(index)
        self.owned[index] = True
        return True

    def total_bonus_pct(self):
        return sum(d.bonus_pct for d, on in zip(PHONK_DEFS, self.owned) if on)
