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


if __name__ == "__main__":
    test_core_invariants()
    print("smoke test OK")
