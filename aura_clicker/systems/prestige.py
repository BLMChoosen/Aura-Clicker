"""Prestige system: resets current run for permanent multiplier tiers up to GOAT.

A soft reset wipes:
- Current aura (economy.aura = 0)
- Owned generators (generators.owned = [0, 0, ...])

While permanently preserving:
- Lifetime statistics (total_clicks, total_aura_earned, time_played_seconds)
- Prestige tier reached + permanent global multiplier
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class PrestigeTierDef:
    tier: int
    name: str
    req_aura: int          # Lifetime total aura earned required to reach this tier
    multiplier: float      # Permanent multiplier applied to base aura production
    description: str


PRESTIGE_TIERS = (
    PrestigeTierDef(0, "Iniciante", 0, 1.0, "Ainda sem prestígio. Grinde aura para ascender."),
    PrestigeTierDef(1, "Sigma", 1_000_000, 2.0, "Primeira ascensão. O grind começa de verdade."),
    PrestigeTierDef(2, "Rizzler", 10_000_000, 5.0, "Rizz magnético. A aura flui com força colossal."),
    PrestigeTierDef(3, "Ohio Emperor", 100_000_000, 12.0, "Governante supremo de Ohio."),
    PrestigeTierDef(4, "Gigachad", 1_000_000_000, 25.0, "Mandíbula de titânio, presença inabalável."),
    PrestigeTierDef(5, "G.O.A.T.", 10_000_000_000, 67.0, "Greatest Of All Time. O poder supremo do 6-7!"),
)

GOAT_TIER_INDEX = 5


class Prestige:
    def __init__(self, tier=0):
        self.tier = max(0, min(int(tier), len(PRESTIGE_TIERS) - 1))

    @property
    def current_tier_def(self):
        return PRESTIGE_TIERS[self.tier]

    @property
    def is_max_tier(self):
        return self.tier >= len(PRESTIGE_TIERS) - 1

    @property
    def is_goat(self):
        return self.tier >= GOAT_TIER_INDEX

    @property
    def next_tier_def(self):
        if self.is_max_tier:
            return None
        return PRESTIGE_TIERS[self.tier + 1]

    @property
    def multiplier(self):
        return self.current_tier_def.multiplier

    def get_eligible_tier(self, lifetime_aura):
        """Return the highest tier index unlocked by `lifetime_aura`."""
        highest = 0
        for i, t in enumerate(PRESTIGE_TIERS):
            if lifetime_aura >= t.req_aura:
                highest = i
        return highest

    def can_prestige(self, lifetime_aura):
        """True if the player qualifies to ascend to a higher prestige tier."""
        if self.is_max_tier:
            return False
        return lifetime_aura >= self.next_tier_def.req_aura

    def soft_reset(self, economy, generators, lifetime_aura=None, force=False):
        """Execute a soft reset if eligible (or if forced).

        Zeros current aura and all generators, advances the prestige tier to
        the eligible tier (or at least next tier), and returns True.
        Preserves all stats and grants the permanent multiplier.
        """
        aura_metric = lifetime_aura if lifetime_aura is not None else (
            economy.stats.total_aura_earned if getattr(economy, "stats", None) else economy.aura
        )

        if not force and not self.can_prestige(aura_metric):
            return False

        # Advance tier to the highest eligible tier beyond current
        target_tier = self.get_eligible_tier(aura_metric)
        if target_tier <= self.tier and not force:
            return False

        if force and target_tier <= self.tier:
            self.tier = min(self.tier + 1, len(PRESTIGE_TIERS) - 1)
        else:
            self.tier = min(target_tier, len(PRESTIGE_TIERS) - 1)

        # Soft reset: zero current aura and generators
        economy.aura = 0
        for i in range(len(generators.owned)):
            generators.owned[i] = 0

        return True
