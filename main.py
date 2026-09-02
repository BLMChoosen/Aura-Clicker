"""Entry point -- ``python main.py``.

The game lives in the :mod:`aura_clicker` package; this is just the launcher.
Equivalent: ``python -m aura_clicker``.
"""
from aura_clicker.app import Game


def main() -> None:
    Game().run()


if __name__ == "__main__":
    main()
