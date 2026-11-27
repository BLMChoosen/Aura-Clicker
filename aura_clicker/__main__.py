"""``python -m aura_clicker`` -- launch the game."""
import logging
from contextlib import closing
from logging.handlers import RotatingFileHandler
from pathlib import Path

import pygame

from aura_clicker.app import Game
from aura_clicker.config import settings as cfg


def main() -> None:
    path = Path(cfg.DB_PATH).resolve().with_name("error.log")
    path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("aura_clicker")
    with closing(RotatingFileHandler(path, maxBytes=1_000_000, backupCount=2,
                                     encoding="utf-8")) as handler:
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s | %(message)s"))
        logger.addHandler(handler)
        previous_level = logger.level
        logger.setLevel(logging.INFO)
        try:
            logger.info("Aura Clicker iniciado")
            Game().run()
            logger.info("Aura Clicker encerrado")
        except Exception:
            logger.exception("Exceção durante a execução do jogo")
            raise
        finally:
            logger.removeHandler(handler)
            logger.setLevel(previous_level)
            pygame.quit()


if __name__ == "__main__":
    main()
