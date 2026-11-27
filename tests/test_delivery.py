"""Regression checks for the completed catalog and late-game progression."""
import sqlite3
from contextlib import closing
from pathlib import Path

import pygame
import pytest

from aura_clicker.config import settings as cfg
from aura_clicker.systems import (
    Achievements,
    Economy,
    EgoPoses,
    Generators,
    Mewing,
    NpcMode,
    OhioEvent,
    Phonks,
    Prestige,
    Stats,
    db,
)
from aura_clicker.systems.achievements import ACHIEVEMENT_DEFS
from aura_clicker.systems.ego_poses import EGO_POSE_DEFS
from aura_clicker.systems.generators import GENERATOR_DEFS
from aura_clicker.systems.phonks import PHONK_DEFS
from aura_clicker.utils import asset_path


def test_free_mode_brainrots_follow_ascending_fame_and_prices():
    assert [item.id for item in GENERATOR_DEFS] == [
        "caprino_prismatico", "granchietto_cassetto", "gufetto_gelatino",
        "alpacina_fiorentina", "balenina_tubettina", "furettino_saturnino",
        "medusella_ombrella", "iguanino_pizzarino", "polpino_mokaccino",
        "fragolina_rotellina", "bobrito_bandito", "bombombini_gusini",
        "lirili_larila", "chimpanzini_bananini", "cappuccino_assassino",
        "brr_brr_patapim", "bombardino_crocodilo", "ballerina_cappuccina",
        "tralalero_tralala", "tung_tung_tung_sahur",
    ]
    prices = [item.base_cost for item in GENERATOR_DEFS]
    assert prices == sorted(set(prices))


def test_legacy_brainrot_inventory_and_mewing_keep_character_ids(tmp_path):
    path = tmp_path / "legacy-order.sqlite"
    db.save_slot(path, 0, Economy(), Generators(), Phonks(), EgoPoses(), Mewing(), NpcMode())
    with closing(sqlite3.connect(path)) as conn:
        conn.execute("UPDATE slots SET generators_owned = ?, mewing_levels = ?",
                     ("[3,0,7,0,9]", "[2,0,1,0,5]"))
        conn.commit()

    def inventory(data, column):
        return {item.id: count for item, count in zip(GENERATOR_DEFS, data[column]) if count}

    data = db.load_slot(path, 0)
    assert inventory(data, "generators_owned") == {
        "ballerina_cappuccina": 3, "tralalero_tralala": 7, "tung_tung_tung_sahur": 9,
    }
    assert inventory(data, "mewing_levels") == {
        "ballerina_cappuccina": 2, "tralalero_tralala": 1, "tung_tung_tung_sahur": 5,
    }
    generators, mewing = Generators(), Mewing()
    generators.owned = data["generators_owned"]
    mewing.levels = data["mewing_levels"]
    db.save_slot(path, 0, Economy(), generators, Phonks(), EgoPoses(), mewing, NpcMode())
    reloaded = db.load_slot(path, 0)
    assert reloaded["generators_owned"] == generators.owned
    assert reloaded["mewing_levels"] == mewing.levels


def test_catalog_has_a_distinct_asset_per_entry():
    for folder, definitions, count in (
        ("brainrots", GENERATOR_DEFS, 20),
        ("ego_poses", EGO_POSE_DEFS, 10),
    ):
        assert len(definitions) == count
        paths = [asset_path("images", folder, item.id + ".png") for item in definitions]
        assert len({Path(path).read_bytes() for path in paths}) == count
        for path in paths:
            image = pygame.image.load(path)
            assert image.get_at((0, 0)).a == 0
            assert image.get_bounding_rect(min_alpha=128)


def test_prestige_advances_one_tier_at_a_time_and_max_is_safe():
    prestige, economy, generators = Prestige(), Economy(aura=99), Generators()
    for tier in range(1, 6):
        assert prestige.soft_reset(economy, generators, lifetime_aura=10**10)
        assert prestige.tier == tier
    economy.aura = 123
    assert not prestige.soft_reset(economy, generators, force=True)
    assert economy.aura == 123


def test_offline_credit_is_capped(monkeypatch):
    npc = NpcMode()
    npc.tier = 1
    data = {"saved_at": 0, "per_second_at_save": 250}
    cap = cfg.NPC_WELCOME_BACK_MAX_OFFLINE_SECONDS
    monkeypatch.setattr(db.time, "time", lambda: 2 * cap)
    credited, elapsed = db.apply_offline_earnings(data, Economy(), npc)
    assert elapsed == cap
    assert credited == int(cap * 250 * npc.offline_rate())


def test_legacy_catalog_and_selected_track_round_trip(tmp_path, monkeypatch):
    from aura_clicker.app import Game

    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    path = tmp_path / "delivery.sqlite"
    monkeypatch.setattr(cfg, "DB_PATH", path)
    generators, mewing, poses, phonks = Generators(), Mewing(), EgoPoses(), Phonks()
    generators.owned = [2] * 10
    mewing.levels = [1] * 10
    poses.owned = [True] * 6
    phonks.owned[:2] = [True, True]
    db.save_slot(path, 0, Economy(), generators, phonks, poses, mewing, NpcMode())
    game = Game()
    try:
        game.start_slot(0, is_new=False)
        assert game.generators.owned == [2] * 10 + [0] * 10
        assert game.ego_poses.owned == [True] * 6 + [False] * 4
        assert game.mewing.levels == [1] * 10 + [0] * 10
        game.shop.active_tab = 1
        game._handle_click(game.shop.preview_rect(2).center)
        assert game.shop.preview_index == 2 and not game.phonks.owned[2]
        game.buy_active_tab(0)
        assert game.shop.preview_index is None
        game.shop.active_tab = 2
        game.buy_active_tab(1)
        game.ohio_event.spawn()
        game.ohio_event.update(4.0)
        game._save()
        game.start_slot(0, is_new=False)
        assert game._current_phonk_file == PHONK_DEFS[0].file
        assert game.ego_poses.equipped == 1
        assert game.ohio_event.is_spawned
        assert game.ohio_event.abacatudo.lifetime == pytest.approx(cfg.OHIO_SPAWN_LIFETIME - 4)
        assert game.economy.per_second > 0
    finally:
        pygame.quit()


def test_platinum_requires_the_secret_achievements():
    secret = "six_seven_squad"
    achievements = Achievements(
        item.id for item in ACHIEVEMENT_DEFS if item.id not in {secret, "platinum"}
    )
    stats, economy, generators = Stats(), Economy(), Generators()
    prestige, ohio = Prestige(), OhioEvent()
    assert not achievements.check_all(stats, economy, generators, prestige, ohio)
    generators.owned[0] = 67
    assert [item.id for item in achievements.check_all(stats, economy, generators, prestige, ohio)
            ] == [secret, "platinum"]
    assert not achievements.check_all(stats, economy, generators, prestige, ohio)


@pytest.mark.parametrize("tier", range(6))
def test_progression_economy_and_reset_return(tier):
    generators, mewing, phonks, poses = Generators(), Mewing(), Phonks(), EgoPoses()
    stats = Stats()
    economy, prestige, ohio = Economy(stats=stats), Prestige(tier), OhioEvent()
    generators.owned[0] = 10
    generators.owned[-1] = 1
    mewing.levels[-1] = 5
    phonks.owned[:] = [True] * len(PHONK_DEFS)
    poses.owned[:] = [True] * len(EGO_POSE_DEFS)
    economy.recalculate(generators, mewing, phonks, poses, prestige)
    raw = 1 + GENERATOR_DEFS[-1].yield_per_unit * 1.75
    expected_aps = raw * (1 + sum(d.bonus_pct for d in PHONK_DEFS) / 100) * prestige.multiplier
    expected_click = prestige.multiplier + expected_aps * sum(d.bonus_pct for d in EGO_POSE_DEFS) / 100
    assert economy.per_second == pytest.approx(expected_aps)
    assert economy.per_click == pytest.approx(expected_click)
    economy.update(1)
    assert economy.aura == int(expected_aps)
    assert economy.click(multiplier=ohio.click_multiplier) == int(expected_click)
    if prestige.is_max_tier:
        return
    assert prestige.soft_reset(economy, generators)
    economy.recalculate(generators, mewing, phonks, poses, prestige)
    assert economy.per_second == 0
    assert economy.per_click == prestige.multiplier
    assert mewing.levels[-1] == 5 and all(phonks.owned) and all(poses.owned)
    for _ in range(8):
        economy.click()
        if generators.buy(0, economy):
            break
    assert generators.owned[0] == 1


def test_save_keeps_late_game_integers_exact(tmp_path):
    balance = 2**70 + 67
    stats = Stats(total_aura_earned=balance * 3)
    path = tmp_path / "big.sqlite"
    db.save_slot(path, 0, Economy(aura=balance, stats=stats), Generators(),
                 Phonks(), EgoPoses(), Mewing(), NpcMode())
    data = db.load_slot(path, 0)
    assert data["aura"] == balance
    assert data["total_aura_earned"] == balance * 3


def test_pre_statistics_save_migrates_lifetime_aura(tmp_path):
    path = tmp_path / "old.sqlite"
    with closing(sqlite3.connect(path)) as conn:
        conn.executescript("""
            CREATE TABLE slots (
                slot_id INTEGER PRIMARY KEY, aura INTEGER, per_second_at_save REAL,
                saved_at REAL, created_at REAL, generators_owned TEXT, phonks_owned TEXT,
                ego_poses_owned TEXT, mewing_levels TEXT, npc_mode_tier INTEGER
            );
            INSERT INTO slots VALUES (0, 1200000, 50, 100, 1, '[4]', '[]', '[]', '[1]', 0);
        """)
    data = db.load_slot(path, 0)
    assert data["total_aura_earned"] == 1_200_000
    assert data["selected_phonk"] is None
    assert Prestige().can_prestige(data["total_aura_earned"])


def test_game_and_ohio_work_without_audio_device(tmp_path, monkeypatch):
    from aura_clicker.app import Game

    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "missing-device")
    monkeypatch.setattr(cfg, "DB_PATH", tmp_path / "silent.sqlite")
    pygame.quit()
    try:
        game = Game()
        assert not pygame.mixer.get_init()
        game.start_slot(0, is_new=True)
        game.set_music_volume(0.2)
        game.ohio_event.trigger_buff()
        assert game.ohio_event.is_buff_active
        game.ohio_event.update(cfg.OHIO_BUFF_DURATION)
        game.exit_to_menu()
        assert game.state == "menu"
    finally:
        pygame.quit()
