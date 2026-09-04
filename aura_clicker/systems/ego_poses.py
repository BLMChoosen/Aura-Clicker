"""Ego Poses: one-time upgrades that each grant a global % boost to
Economy.per_click. Same shape as Phonks (aditive stacking); kept as a separate
module rather than a shared base class to stay in line with the codebase's
preference for small, focused modules.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class EgoPoseDef:
    id: str
    name: str
    cost: int
    bonus_pct: float   # additive percentage points toward Economy.per_click_mult


EGO_POSE_DEFS = (
    EgoPoseDef("mirror_pin", "Mirror Pin", 300, 5),
    EgoPoseDef("hood_stare", "Hood Stare", 1_800, 8),
    EgoPoseDef("jaw_flex", "Jaw Flex", 9_000, 12),
    EgoPoseDef("main_character_walk", "Main Character Walk", 45_000, 18),
    EgoPoseDef("shoulder_pop_freeze", "Shoulder Pop Freeze", 220_000, 25),
    EgoPoseDef("aura_lock_in", "Aura Lock-In", 1_100_000, 35),
)


class EgoPoses:
    """Owned one-time upgrades. No draw code (see ui/shop.py)."""

    def __init__(self):
        self.owned = [False] * len(EGO_POSE_DEFS)

    def cost(self, index):
        return EGO_POSE_DEFS[index].cost

    def can_afford(self, index, economy):
        return not self.owned[index] and economy.aura >= self.cost(index)

    def buy(self, index, economy):
        """Attempt to buy Ego Pose `index`. Returns True on success."""
        if self.owned[index] or economy.aura < self.cost(index):
            return False
        economy.aura -= self.cost(index)
        self.owned[index] = True
        return True

    def total_bonus_pct(self):
        return sum(d.bonus_pct for d, on in zip(EGO_POSE_DEFS, self.owned) if on)
