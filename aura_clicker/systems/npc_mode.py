"""NPC Mode: a single tiered track that grants a tiny fraction of APS as
offline earnings (aura credited for real-world time the game was closed, see
systems/save.py). Deliberately a very small rate -- this is a slow trickle
bonus, not a way to skip the clicking/building loop.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class NpcTierDef:
    id: str
    name: str
    cost: int
    offline_rate_pct: float   # % of APS credited per real second while offline


NPC_TIER_DEFS = (
    NpcTierDef("npc_tier_1", "NPC Mode: Idle Extra", 5_000, 0.002),
    NpcTierDef("npc_tier_2", "NPC Mode: Background Grind", 40_000, 0.004),
    NpcTierDef("npc_tier_3", "NPC Mode: Ambient Rizz", 250_000, 0.007),
    NpcTierDef("npc_tier_4", "NPC Mode: Full Sigma Autopilot", 1_800_000, 0.012),
)


class NpcMode:
    """Owned tier (0 = locked). No draw code (see ui/shop.py)."""

    def __init__(self):
        self.tier = 0

    def is_unlocked(self):
        return self.tier > 0

    def next_cost(self):
        """Aura cost of the next tier, or None if already maxed."""
        if self.tier >= len(NPC_TIER_DEFS):
            return None
        return NPC_TIER_DEFS[self.tier].cost

    def can_afford(self, economy):
        cost = self.next_cost()
        return cost is not None and economy.aura >= cost

    def buy(self, economy):
        """Attempt to buy the next NPC Mode tier. Returns True on success."""
        cost = self.next_cost()
        if cost is None or economy.aura < cost:
            return False
        economy.aura -= cost
        self.tier += 1
        return True

    def offline_rate(self):
        """Fraction (not %) of APS earned per real second while offline."""
        if self.tier == 0:
            return 0.0
        return NPC_TIER_DEFS[self.tier - 1].offline_rate_pct / 100.0
