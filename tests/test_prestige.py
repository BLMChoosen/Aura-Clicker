"""Tests for the Prestige system and soft reset mechanics."""
import pytest

from aura_clicker.config import settings as cfg
from aura_clicker.systems import (
    GOAT_TIER_INDEX,
    PRESTIGE_TIERS,
    Economy,
    EgoPoses,
    Generators,
    Mewing,
    Phonks,
    Prestige,
    Stats,
)


def test_prestige_tiers_definition():
    """Verify all tiers from Tier 0 to GOAT exist and have ascending requirements."""
    assert len(PRESTIGE_TIERS) >= 6
    assert PRESTIGE_TIERS[0].tier == 0
    assert PRESTIGE_TIERS[0].req_aura == 0
    assert PRESTIGE_TIERS[0].multiplier == 1.0

    # Verify increasing requirements and multipliers
    for i in range(1, len(PRESTIGE_TIERS)):
        prev = PRESTIGE_TIERS[i - 1]
        curr = PRESTIGE_TIERS[i]
        assert curr.tier == i
        assert curr.req_aura > prev.req_aura
        assert curr.multiplier > prev.multiplier

    # Check GOAT tier
    goat = PRESTIGE_TIERS[GOAT_TIER_INDEX]
    assert goat.name == "G.O.A.T."
    assert goat.multiplier == 67.0
    assert goat.req_aura == 10_000_000_000


def test_prestige_eligibility():
    """Check qualification checks for next prestige tier."""
    p = Prestige(tier=0)
    assert not p.is_max_tier
    assert not p.is_goat
    assert p.multiplier == 1.0

    # Tier 1 requires 1,000,000 aura
    assert not p.can_prestige(999_999)
    assert p.can_prestige(1_000_000)
    assert p.can_prestige(5_000_000)

    # When at GOAT tier
    goat_p = Prestige(tier=GOAT_TIER_INDEX)
    assert goat_p.is_goat
    assert goat_p.is_max_tier
    assert goat_p.multiplier == 67.0
    assert not goat_p.can_prestige(999_999_999_999)


def test_soft_reset_resets_aura_and_generators_but_preserves_stats():
    """Core requirement: soft reset zeros aura and generators, but preserves stats."""
    stats = Stats(total_clicks=500, total_aura_earned=1_500_000, time_played_seconds=120.0)
    economy = Economy(aura=250_000, stats=stats)
    generators = Generators()
    generators.owned[0] = 10
    generators.owned[1] = 5

    prestige = Prestige(tier=0)

    # Attempt soft reset when eligible
    success = prestige.soft_reset(economy, generators, lifetime_aura=stats.total_aura_earned)
    assert success is True
    assert prestige.tier == 1
    assert prestige.multiplier == 2.0

    # Verify soft reset: aura and generators zeroed
    assert economy.aura == 0
    assert generators.owned == [0] * len(generators.owned)

    # Verify statistics PRESERVED!
    assert stats.total_clicks == 500
    assert stats.total_aura_earned == 1_500_000
    assert stats.time_played_seconds == 120.0


def test_soft_reset_ineligible_fails():
    """Soft reset fails if player does not meet next tier aura requirement."""
    stats = Stats(total_clicks=10, total_aura_earned=500, time_played_seconds=10.0)
    economy = Economy(aura=500, stats=stats)
    generators = Generators()
    generators.owned[0] = 2
    prestige = Prestige(tier=0)

    success = prestige.soft_reset(economy, generators, lifetime_aura=stats.total_aura_earned)
    assert success is False
    assert prestige.tier == 0
    # Nothing was wiped
    assert economy.aura == 500
    assert generators.owned[0] == 2


def test_prestige_multiplier_affects_economy():
    """Verify that prestige multiplier boosts economy yields."""
    economy = Economy()
    generators = Generators()
    mewing = Mewing()
    phonks = Phonks()
    ego_poses = EgoPoses()

    generators.owned[0] = 10  # Ballerina Cappuccina: 0.1 yield per unit -> 1.0 APS

    # Tier 0 (1.0x)
    p0 = Prestige(tier=0)
    economy.recalculate(generators, mewing, phonks, ego_poses, prestige=p0)
    aps_tier0 = economy.per_second
    click_tier0 = economy.per_click
    assert aps_tier0 == pytest.approx(1.0)
    assert click_tier0 == pytest.approx(cfg.AURA_PER_CLICK)

    # Tier 1 (2.0x)
    p1 = Prestige(tier=1)
    economy.recalculate(generators, mewing, phonks, ego_poses, prestige=p1)
    assert economy.per_second == pytest.approx(aps_tier0 * 2.0)
    assert economy.per_click >= click_tier0 * 2.0

    # Tier 5 GOAT (67.0x)
    p_goat = Prestige(tier=GOAT_TIER_INDEX)
    economy.recalculate(generators, mewing, phonks, ego_poses, prestige=p_goat)
    assert economy.per_second == pytest.approx(aps_tier0 * 67.0)
    assert economy.per_click >= click_tier0 * 67.0
