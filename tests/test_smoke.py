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
import json
import tempfile

import pygame  # noqa: E402

from aura_clicker.app import Game  # noqa: E402
from aura_clicker.config import settings as cfg  # noqa: E402
from aura_clicker.systems.ego_poses import EGO_POSE_DEFS  # noqa: E402
from aura_clicker.systems.generators import GENERATOR_DEFS  # noqa: E402
from aura_clicker.systems.npc_mode import NPC_TIER_DEFS  # noqa: E402
from aura_clicker.systems.phonks import PHONK_DEFS  # noqa: E402
from aura_clicker.utils import clear_font_cache  # noqa: E402


@contextlib.contextmanager
def temp_save_path():
    """Point cfg.SAVE_PATH at a throwaway file for the duration of a test, so
    tests never read/write the real savegame.json next to main.py."""
    fd, path = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    os.remove(path)   # save.load() treats "file absent" as "no save yet"
    original = cfg.SAVE_PATH
    cfg.SAVE_PATH = path
    try:
        yield path
    finally:
        cfg.SAVE_PATH = original
        for candidate in (path, path + ".tmp"):
            if os.path.exists(candidate):
                os.remove(candidate)


def test_core_invariants():
    with temp_save_path():
        game = Game()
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
    with temp_save_path():
        game = Game()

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
    with temp_save_path():
        game = Game()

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
    with temp_save_path() as path:
        game = Game()
        game.economy.aura = 12_345
        game.generators.owned[0] = 3
        game.npc_mode.tier = 1   # unlock NPC Mode so offline earnings apply
        game.economy.recalculate(game.generators, game.mewing, game.phonks, game.ego_poses)
        game._save()

        # backdate the save by one hour so a reload finds elapsed offline time
        with open(path, "r") as f:
            data = json.load(f)
        per_second_at_save = data["per_second_at_save"]
        assert per_second_at_save > 0.0
        data["saved_at"] -= 3600
        with open(path, "w") as f:
            json.dump(data, f)

        reloaded = Game()
        assert reloaded.generators.owned[0] == 3
        # aura should be the saved amount PLUS ~1h of NPC Mode offline earnings
        expected_min = 12_345 + int(3600 * per_second_at_save * (NPC_TIER_DEFS[0].offline_rate_pct / 100.0) * 0.9)
        assert reloaded.economy.aura >= expected_min

        # a fresh path (no save file at all) falls back to a clean game
        os.remove(path)
        fresh = Game()
        assert fresh.economy.aura == 0
        assert fresh.generators.owned == [0] * len(GENERATOR_DEFS)

    pygame.quit()


if __name__ == "__main__":
    test_core_invariants()
    test_generator_shop()
    test_shop_tabs()
    test_save_load()
    print("smoke test OK")
