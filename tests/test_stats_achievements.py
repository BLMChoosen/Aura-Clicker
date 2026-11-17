"""Tests for Stats, Achievements, UI feedback, and SQLite persistence."""
import contextlib
import os
import tempfile

import pygame
import pytest

from aura_clicker.config import settings as cfg
from aura_clicker.entities import SixSevenButton
from aura_clicker.systems import (
    Achievements,
    Economy,
    Generators,
    Mewing,
    NpcMode,
    OhioEvent,
    Phonks,
    Prestige,
    Stats,
    db,
)
from aura_clicker.ui import Hud, Shop
from aura_clicker.ui.toast import AchievementToast
from aura_clicker.utils import clear_font_cache


@contextlib.contextmanager
def temp_db_path():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        yield path
    finally:
        if os.path.exists(path):
            os.remove(path)


def test_stats_tracking_clicks_and_aura():
    """Stats correctly registers manual clicks, passive aura, and time played."""
    stats = Stats()
    economy = Economy(stats=stats)

    assert stats.total_clicks == 0
    assert stats.total_aura_earned == 0
    assert stats.time_played_seconds == 0.0

    # 1. Manual clicks
    economy.click()
    economy.click()
    assert stats.total_clicks == 2
    assert stats.total_aura_earned >= 2
    assert economy.aura == stats.total_aura_earned

    # 2. Passive aura generation
    economy.per_second = 10.0
    economy.update(1.0)
    assert economy.aura >= 12
    assert stats.total_aura_earned >= 12
    assert stats.total_clicks == 2  # passive does not increase click count

    # 3. Time played
    stats.update(5.5)
    assert stats.time_played_seconds == pytest.approx(5.5)


def test_offline_earnings_credits_stats(monkeypatch):
    """Offline earnings from NPC mode must increment lifetime stats.total_aura_earned."""
    stats = Stats(total_clicks=10, total_aura_earned=100)
    economy = Economy(aura=50, stats=stats)
    npc_mode = NpcMode()
    npc_mode.tier = 1  # Unlocked

    # Simulate 100,000 seconds offline
    data = {
        "saved_at": 1000.0,
        "per_second_at_save": 50.0,
    }

    monkeypatch.setattr("aura_clicker.systems.db.time.time", lambda: 101_000.0)
    gained, _ = db.apply_offline_earnings(data, economy, npc_mode, stats=stats)

    assert gained > 0
    assert economy.aura == 50 + gained
    assert stats.total_aura_earned == 100 + gained


def test_achievements_unlock_conditions():
    """Verify condition-based unlocks for achievements."""
    stats = Stats(total_clicks=0, total_aura_earned=0)
    economy = Economy(stats=stats)
    generators = Generators()
    prestige = Prestige(tier=0)
    ohio = OhioEvent()
    achievements = Achievements()

    # 1. Initial check - nothing unlocked
    achievements.check_all(stats, economy, generators, prestige, ohio)
    assert not achievements.is_unlocked("first_click")
    assert not achievements.is_unlocked("first_reset")
    assert not achievements.is_unlocked("ohio_member")
    assert not achievements.is_unlocked("clicks_100k")
    assert not achievements.is_unlocked("goat_tier")

    # 2. First click
    economy.click()
    newly = achievements.check_all(stats, economy, generators, prestige, ohio)
    assert any(a.id == "first_click" for a in newly)
    assert achievements.is_unlocked("first_click")

    # 3. First reset (Prestige)
    prestige.tier = 1
    newly = achievements.check_all(stats, economy, generators, prestige, ohio)
    assert any(a.id == "first_reset" for a in newly)
    assert achievements.is_unlocked("first_reset")

    # 4. Ohio event hook unlock
    achievements.unlock("ohio_member")
    assert achievements.is_unlocked("ohio_member")

    # 5. 100k clicks
    stats.total_clicks = 100_000
    newly = achievements.check_all(stats, economy, generators, prestige, ohio)
    assert any(a.id == "clicks_100k" for a in newly)
    assert achievements.is_unlocked("clicks_100k")

    # 6. GOAT tier
    prestige.tier = 5
    newly = achievements.check_all(stats, economy, generators, prestige, ohio)
    assert any(a.id == "goat_tier" for a in newly)
    assert achievements.is_unlocked("goat_tier")


def test_achievement_toast_queue():
    """Toast notification displays and pops achievements."""
    clear_font_cache()
    pygame.init()
    try:
        from aura_clicker.systems.achievements import ACHIEVEMENT_BY_ID
        toast = AchievementToast()
        ach1 = ACHIEVEMENT_BY_ID["first_click"]
        ach2 = ACHIEVEMENT_BY_ID["first_reset"]

        toast.show(ach1)
        assert toast.current == ach1
        assert toast.timer == AchievementToast.DURATION

        # Second achievement gets queued
        toast.show(ach2)
        assert len(toast.queue) == 1

        # Advance time past first toast duration
        toast.update(AchievementToast.DURATION + 0.1)
        assert toast.current == ach2
        assert len(toast.queue) == 0
    finally:
        pygame.quit()


def test_db_persistence_roundtrip_with_stats_and_prestige():
    """Ensure stats, prestige tier, and achievements are saved and restored accurately."""
    with temp_db_path() as path:
        stats = Stats(total_clicks=4200, total_aura_earned=88_888_888, time_played_seconds=1234.5)
        economy = Economy(aura=10_000, stats=stats)
        generators = Generators()
        phonks = Phonks()
        from aura_clicker.systems import EgoPoses
        ego_poses = EgoPoses()
        mewing = Mewing()
        npc_mode = NpcMode()
        prestige = Prestige(tier=3)
        achievements = Achievements(["first_click", "first_reset", "ohio_member"])

        db.save_slot(
            path,
            slot_id=0,
            economy=economy,
            generators=generators,
            phonks=phonks,
            ego_poses=ego_poses,
            mewing=mewing,
            npc_mode=npc_mode,
            stats=stats,
            prestige=prestige,
            achievements=achievements,
        )

        data = db.load_slot(path, 0)
        assert data is not None
        assert data["aura"] == 10_000
        assert data["total_clicks"] == 4200
        assert data["total_aura_earned"] == 88_888_888
        assert data["time_played_seconds"] == pytest.approx(1234.5)
        assert data["prestige_tier"] == 3
        assert set(data["achievements"]) == {"first_click", "first_reset", "ohio_member"}


def test_button_rainbow_mode_for_goat():
    """SixSevenButton activates rainbow mode when GOAT prestige tier is reached."""
    clear_font_cache()
    pygame.init()
    try:
        pygame.display.set_mode((1, 1))
        btn = SixSevenButton((200, 200))
        assert btn.rainbow is False

        # Simulate reaching GOAT tier
        prestige = Prestige(tier=5)
        btn.rainbow = prestige.is_goat
        assert btn.rainbow is True

        # Render without crashing
        surf = pygame.Surface((400, 400), pygame.SRCALPHA)
        btn.draw(surf)
    finally:
        pygame.quit()


def test_hud_rendering_with_prestige_and_ohio():
    """HUD renders prestige indicator and Ohio buff bar smoothly."""
    clear_font_cache()
    pygame.init()
    try:
        pygame.display.set_mode((1, 1))
        hud = Hud()
        prestige = Prestige(tier=2)
        surf = pygame.Surface(cfg.WINDOW_SIZE)

        # Draw with Ohio buff active and prestige tier
        hud.draw(surf, aura=50_000, per_second=120.5, ohio_buff_remaining=75.0, prestige=prestige)

        # Draw with GOAT tier
        goat_prestige = Prestige(tier=5)
        hud.draw(surf, aura=1_000_000, per_second=9999.0, ohio_buff_remaining=10.0, prestige=goat_prestige)
    finally:
        pygame.quit()


def test_shop_prestige_tab():
    """Shop tab 5 provides prestige info and soft reset action."""
    clear_font_cache()
    pygame.init()
    try:
        pygame.display.set_mode((1, 1))
        shop = Shop()
        shop.active_tab = 5  # PRESTÍGIO tab
        stats = Stats(total_clicks=100, total_aura_earned=2_000_000)
        economy = Economy(aura=100_000, stats=stats)
        generators = Generators()
        phonks = Phonks()
        from aura_clicker.systems import EgoPoses
        ego_poses = EgoPoses()
        mewing = Mewing()
        npc_mode = NpcMode()
        prestige = Prestige(tier=0)

        surf = pygame.Surface(cfg.WINDOW_SIZE)
        shop.draw(surf, generators, economy, phonks, ego_poses, mewing, npc_mode, prestige, stats)

        # Eligible to prestige to Tier 1
        assert prestige.can_prestige(stats.total_aura_earned)
        rect = shop.row_rect(3)
        assert rect is not None
    finally:
        pygame.quit()
