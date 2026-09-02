"""Render a few frames to PNG so you can eyeball the look without a window.

    python tools/preview.py [OUT_DIR]

Writes aura_idle.png, aura_clicking.png and aura_clicking2.png.
"""
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame  # noqa: E402

from aura_clicker.app import Game  # noqa: E402

STEP = 1 / 60


def _advance(game, seconds):
    for _ in range(int(seconds / STEP)):
        game.update(STEP)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)

    game = Game()

    _advance(game, 0.6)
    game.draw()
    pygame.image.save(game.screen, os.path.join(out, "aura_idle.png"))

    # simulate ~1.5 s of steady clicking (~12 clicks/s)
    for _ in range(18):
        game.do_click()
        _advance(game, 1 / 12)
    game.draw()
    pygame.image.save(game.screen, os.path.join(out, "aura_clicking.png"))

    _advance(game, 0.12)          # a different point in the same bob
    game.draw()
    pygame.image.save(game.screen, os.path.join(out, "aura_clicking2.png"))

    print("saved previews to", os.path.abspath(out))
    pygame.quit()


if __name__ == "__main__":
    main()
