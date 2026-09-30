"""One floating "+aura" number that drifts up from the click point and fades out."""
import math
import random

import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.utils import draw_alpha


class GainText:
    """A "+1 aura" that drifts up from the click point and fades out."""

    def __init__(self, pos, amount, font):
        self._img = font.render(f"+{amount:,}", True, cfg.GAIN_TEXT_COLOR).convert_alpha()
        w, h = self._img.get_size()
        self.pos = pygame.Vector2(pos[0] - w / 2 + random.uniform(-16, 16),
                                  pos[1] - h - 5 + random.uniform(-6, 4))
        self.vel = pygame.Vector2(random.uniform(-cfg.GAIN_TEXT_DRIFT, cfg.GAIN_TEXT_DRIFT),
                                  -cfg.GAIN_TEXT_RISE)
        self.age = 0.0

    def update(self, dt):
        self.age += dt
        self.pos += self.vel * dt
        self.vel *= math.exp(-2.0 * dt)      # ease the drift out, frame-rate independent

    @property
    def done(self):
        return self.age >= cfg.GAIN_TEXT_LIFETIME

    def draw(self, surface):
        t = self.age / cfg.GAIN_TEXT_LIFETIME
        draw_alpha(surface, self._img,
                   (round(self.pos.x), round(self.pos.y)),
                   255 * (1.0 - t * t))
