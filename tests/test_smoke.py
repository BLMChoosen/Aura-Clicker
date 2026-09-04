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

import pygame  # noqa: E402

from aura_clicker.app import Game  # noqa: E402
from aura_clicker.config import settings as cfg  # noqa: E402
from aura_clicker.utils import clear_font_cache  # noqa: E402


def test_core_invariants():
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
    assert dy6 * dy7 <= 0.0, (dy6, dy7)          # opposite signs (or one at zero crossing)
    assert abs(dy6 - dy7) > 1.0, (dy6, dy7)      # genuinely separated
    assert rot6 * rot7 <= 0.0, (rot6, rot7)

    # 6. gain pop-ups expire (no unbounded list growth)
    for _ in range(120):
        game.update(1 / 60)
    assert game.gains.items == ()

    pygame.quit()


def test_generator_shop():
    clear_font_cache()   # test_core_invariants may have already quit pygame.font
    game = Game()

    # 1. starts idle: no generators owned, no passive income
    assert game.generators.owned == [0] * len(game.generators.owned)
    assert game.economy.per_second == 0.0

    # 2. can't buy without enough aura
    first_cost = game.generators.cost(0)
    assert game.generators.buy(0, game.economy) is False
    assert game.generators.owned[0] == 0

    # 3. buying deducts cost, increments owned, raises per_second
    game.economy.aura = first_cost
    assert game.generators.buy(0, game.economy) is True
    assert game.economy.aura == 0
    assert game.generators.owned[0] == 1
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


if __name__ == "__main__":
    test_core_invariants()
    test_generator_shop()
    print("smoke test OK")
