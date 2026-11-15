"""Ego Poses: one-time upgrades that each add a small % of the CURRENT aura/sec
to every click (see Economy.recalculate), instead of multiplying the flat base
click value. Bonuses stack additively. Kept as a separate module rather than a
shared base class with Phonks, to stay in line with the codebase's preference
for small, focused modules.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class EgoPoseDef:
    id: str
    name: str
    cost: int
    bonus_pct: float   # additive percentage points of Economy.per_second added per click


EGO_POSE_DEFS = (
    EgoPoseDef("mirror_pin", "Mirror Pin", 300, 1),
    EgoPoseDef("hood_stare", "Hood Stare", 1_800, 1.5),
    EgoPoseDef("jaw_flex", "Jaw Flex", 9_000, 2),
    EgoPoseDef("main_character_walk", "Main Character Walk", 45_000, 3),
    EgoPoseDef("shoulder_pop_freeze", "Shoulder Pop Freeze", 220_000, 4),
    EgoPoseDef("aura_lock_in", "Aura Lock-In", 1_100_000, 6),
    EgoPoseDef("rizz_heart", "Rizz Heart", 5_500_000, 7),
    EgoPoseDef("over_the_shoulder", "Over the Shoulder", 27_000_000, 8),
    EgoPoseDef("thunder_stance", "Thunder Stance", 130_000_000, 9),
    EgoPoseDef("rainbow_coronation", "Rainbow Coronation", 650_000_000, 10),
)


class EgoPoses:
    """Owned one-time upgrades. No draw code (see ui/shop.py)."""

    def __init__(self):
        self.owned = [False] * len(EGO_POSE_DEFS)
        self.equipped = None

    @property
    def equipped_id(self):
        return None if self.equipped is None else EGO_POSE_DEFS[self.equipped].id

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
