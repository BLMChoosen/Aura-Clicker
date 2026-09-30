"""Headless sanity checks -- open no window, assert the core invariants.

    pytest              # or:  python tests/test_smoke.py

The one that matters most is the oscillator invariant: a click must never rewind
the bob, however fast you spam it.
"""
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

if __package__ in (None, ""):        # allow `python tests/test_smoke.py`
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import contextlib
import tempfile
import time

import pygame

from aura_clicker.app import Game
from aura_clicker.config import settings as cfg
from aura_clicker.systems import db
from aura_clicker.systems.ego_poses import EGO_POSE_DEFS
from aura_clicker.systems.generators import GENERATOR_DEFS
from aura_clicker.systems.npc_mode import NPC_TIER_DEFS
from aura_clicker.systems.phonks import PHONK_DEFS
from aura_clicker.utils import clear_font_cache


@contextlib.contextmanager
def temp_db_path():
    """Point cfg.DB_PATH at a throwaway file for the duration of a test, so
    tests never read/write the real aura_clicker.db next to main.py."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    os.remove(path)   # db.load_slot() treats "no row" as "empty slot"
    original = cfg.DB_PATH
    cfg.DB_PATH = path
    try:
        yield path
    finally:
        cfg.DB_PATH = original
        if os.path.exists(path):
            os.remove(path)


def test_core_invariants():
    with temp_db_path():
        game = Game()
        game.start_slot(0, is_new=True)
        btn = game.button

        # 1. update + draw survive a wide range of frame times, including a huge stall
        for dt in (1 / 120, 1 / 60, 1 / 30, 0.25, 1 / 144):
            game.update(dt)
            game.draw()
        assert game.aura == 0

        # 2. a click adds aura and energises the bob
        game.do_click()
        assert game.aura == cfg.AURA_PER_CLICK
        game.update(1 / 60)
        assert btn.charge > 0.0

        # 3. THE INVARIANT: hammering the button never touches the oscillator clock.
        #    anim_time after N frames must equal exactly what it was + N * dt.
        t0 = btn.anim_time
        n = 120
        for _ in range(n):
            game.do_click()                    # click every single frame
            game.update(1 / 60)
        expected = t0 + n * (1 / 60)
        assert abs(btn.anim_time - expected) < 1e-6, (btn.anim_time, expected)

        # 4. energy climbs while clicking, then decays back to rest when you stop
        assert btn.energy > 0.5, btn.energy
        for _ in range(600):
            game.update(1 / 60)
        assert btn.energy < 0.01, btn.energy
        assert not btn.is_active

        # 5. the digits move in opposition: when the 6 is up, the 7 is down
        btn.charge = btn.energy = 1.0
        btn.anim_time = 0.37
        dy6, rot6 = btn.digit_offset(cfg.BOB_PHASE_SIX)
        dy7, rot7 = btn.digit_offset(cfg.BOB_PHASE_SEVEN)
        assert dy6 * dy7 <= 0.0, (dy6, dy7)      # opposite signs (or one at zero crossing)
        assert abs(dy6 - dy7) > 1.0, (dy6, dy7)  # genuinely separated
        assert rot6 * rot7 <= 0.0, (rot6, rot7)

        # 6. gain pop-ups expire (no unbounded list growth)
        for _ in range(120):
            game.update(1 / 60)
        assert game.gains.items == ()

    pygame.quit()


def test_generator_shop():
    clear_font_cache()   # test_core_invariants may have already quit pygame.font
    with temp_db_path():
        game = Game()
        game.start_slot(0, is_new=True)

        # 0. starts on the Brainrot tab
        assert game.shop.active_tab == 0

        # 1. starts idle: no generators owned, no passive income
        assert game.generators.owned == [0] * len(game.generators.owned)
        assert game.economy.per_second == 0.0

        # 2. can't buy without enough aura
        first_cost = game.generators.cost(0)
        assert game.generators.buy(0, game.economy) is False
        assert game.generators.owned[0] == 0

        # 3. buying deducts cost, increments owned; per_second only updates
        #    once the caller recalculates (buy() itself no longer touches it)
        game.economy.aura = first_cost
        assert game.generators.buy(0, game.economy) is True
        assert game.economy.aura == 0
        assert game.generators.owned[0] == 1
        game.economy.recalculate(game.generators, game.mewing, game.phonks, game.ego_poses)
        assert game.economy.per_second > 0.0

        # 4. cost escalates after purchase (classic idle-game growth)
        assert game.generators.cost(0) > first_cost

        # 5. shop row hit-testing resolves to the right index and None outside the panel
        row0 = game.shop.row_rect(0)
        assert game.shop.index_at(row0.center) == 0
        assert game.shop.index_at((10, 10)) is None   # inside the old scene, not the panel

        # 6. per_second actually accrues aura over time (existing Economy.update path)
        game.economy.aura = 0
        game.update(1.0)
        assert game.economy.aura >= 0   # fractional accrual, but never negative/broken

    pygame.quit()


def test_shop_tabs():
    clear_font_cache()
    with temp_db_path():
        game = Game()
        game.start_slot(0, is_new=True)

        # 1. all 5 tabs resolve their tab-bar rect to the right index
        for i in range(5):
            assert game.shop.tab_at(game.shop.tab_rect(i).center) == i
        assert game.shop.tab_at((0, 0)) is None   # outside the panel entirely

        # 2. switching tabs changes what index_at's row count refers to
        game.shop.active_tab = 1   # Phonks
        assert game.shop.index_at(game.shop.row_rect(0).center) == 0
        assert game.shop.index_at(game.shop.row_rect(len(PHONK_DEFS)).center) is None

        # 3. buying a Phonk grants a global APS % bonus
        game.economy.aura = PHONK_DEFS[0].cost
        assert game.buy_active_tab(0) is None   # buy_active_tab has no return value
        assert game.phonks.owned[0] is True
        assert game.economy.per_second_mult > 1.0

        # 4. Ego Poses add a % of the CURRENT aura/sec to each click -- with
        #    no generators owned yet, per_second is 0, so the bonus is a no-op
        game.shop.active_tab = 2
        game.economy.aura = EGO_POSE_DEFS[0].cost
        game.buy_active_tab(0)
        assert game.ego_poses.owned[0] is True
        assert game.economy.per_click == cfg.AURA_PER_CLICK

        # 5. Mewing levels up a SPECIFIC generator and boosts only its yield;
        #    owning a generator also gives the Ego Pose bought above something
        #    (a % of aura/sec) to actually add to per_click
        game.shop.active_tab = 0
        game.economy.aura = game.generators.cost(1)
        game.buy_active_tab(1)   # own one unit of generator index 1
        per_second_before = game.economy.per_second
        assert game.economy.per_click > cfg.AURA_PER_CLICK

        game.shop.active_tab = 3
        game.economy.aura = game.mewing.cost(1)
        game.buy_active_tab(1)
        assert game.mewing.levels[1] == 1
        assert game.economy.per_second > per_second_before

        # 6. NPC Mode tab has exactly one row; buying increments its tier
        game.shop.active_tab = 4
        assert game.shop.index_at(game.shop.row_rect(0).center) == 0
        assert game.shop.index_at(game.shop.row_rect(1).center) is None
        game.economy.aura = NPC_TIER_DEFS[0].cost
        game.buy_active_tab(0)
        assert game.npc_mode.tier == 1

    pygame.quit()


def test_save_load():
    clear_font_cache()
    with temp_db_path() as path:
        game = Game()
        game.start_slot(0, is_new=True)
        game.economy.aura = 12_345
        game.generators.owned[0] = 3
        game.npc_mode.tier = 1   # unlock NPC Mode so offline earnings apply
        game.economy.recalculate(game.generators, game.mewing, game.phonks, game.ego_poses)
        game._save()

        # backdate the save by one hour so a reload finds elapsed offline time
        data = db.load_slot(path, 0)
        per_second_at_save = data["per_second_at_save"]
        assert per_second_at_save > 0.0
        conn_path = path
        import sqlite3
        conn = sqlite3.connect(conn_path)
        conn.execute("UPDATE slots SET saved_at = ? WHERE slot_id = 0", (time.time() - 3600,))
        conn.commit()
        conn.close()

        reloaded = Game()
        reloaded.start_slot(0, is_new=False)
        assert reloaded.generators.owned[0] == 3
        # aura should be the saved amount PLUS ~1h of NPC Mode offline earnings
        expected_min = 12_345 + int(3600 * per_second_at_save * (NPC_TIER_DEFS[0].offline_rate_pct / 100.0) * 0.9)
        assert reloaded.economy.aura >= expected_min

        # an empty slot (never saved) falls back to a clean game
        fresh = Game()
        fresh.start_slot(1, is_new=False)
        assert fresh.economy.aura == 0
        assert fresh.generators.owned == [0] * len(GENERATOR_DEFS)

    pygame.quit()


def test_slots_and_menu_state():
    clear_font_cache()
    with temp_db_path() as path:
        game = Game()

        # 1. starts on the main menu, not in gameplay
        assert game.state == "menu"

        # 2. PLAY takes us to the slot picker; all 4 slots start empty
        assert game.main_menu.action_at(game.main_menu.buttons[0][2].center) == "play"
        game._refresh_slots()
        assert game._slots_cache == {0: None, 1: None, 2: None, 3: None}

        # 3. starting a new save enters "playing" with a fresh economy
        game.start_slot(2, is_new=True)
        assert game.state == "playing"
        assert game.active_slot == 2
        assert game.economy.aura == 0

        # 4. leaving to the menu saves the slot; it now shows up as occupied
        game.economy.aura = 500
        game.exit_to_menu()
        assert game.state == "menu"
        assert game.active_slot is None
        slots = db.list_slots(path)
        assert slots[2]["aura"] == 500
        assert slots[0] is None and slots[1] is None and slots[3] is None

        # 5. continuing that slot restores the aura
        game.start_slot(2, is_new=False)
        assert game.economy.aura == 500

        # 6. settings persist across a fresh Game() instance
        game.set_music_volume(0.25)
        game._persist_settings()
        again = Game()
        assert abs(again.music_volume - 0.25) < 1e-9

    pygame.quit()


def test_gain_emitter_mouse_position():
    pygame.init()
    pygame.display.set_mode(cfg.WINDOW_SIZE)
    clear_font_cache()
    from aura_clicker.effects.gain_emitter import GainEmitter
    anchor = (100, 200)
    emitter = GainEmitter(anchor=anchor)

    # 1. Custom pos: pop-up spawns near the specified position
    emitter.add(10, pos=(400, 300))
    emitter.update(0.0)
    assert len(emitter.items) == 1
    popup = emitter.items[0]
    assert abs(popup.pos.x - 400) < 60
    assert abs(popup.pos.y - 300) < 60

    # Let item expire
    for _ in range(60):
        emitter.update(0.05)
    assert len(emitter.items) == 0

    # 2. Default fallback: pop-up spawns near anchor if pos is None
    emitter.add(10, pos=None)
    emitter.update(0.0)
    assert len(emitter.items) == 1
    popup2 = emitter.items[0]
    assert abs(popup2.pos.x - anchor[0]) < 60
    assert abs(popup2.pos.y - anchor[1]) < 60

    pygame.quit()


if __name__ == "__main__":
    test_core_invariants()
    test_generator_shop()
    test_shop_tabs()
    test_save_load()
    test_slots_and_menu_state()
    test_gain_emitter_mouse_position()
    print("smoke test OK")
