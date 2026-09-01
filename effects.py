"""Transient flourishes: the aura glow behind the button and the floating
"+aura" numbers that pop off each click."""
import math
import random

import pygame

import settings as cfg
from util import make_radial_glow, draw_alpha, smoothstep


class AuraGlow:
    """A soft halo behind the button. Breathes slowly at rest, flares with energy."""

    def __init__(self, center):
        self.center = (int(center[0]), int(center[1]))
        self._img = make_radial_glow(cfg.GLOW_RADIUS, cfg.GLOW_COLOR)
        self._t = 0.0

    def update(self, dt):
        self._t += dt

    def draw(self, surface, energy):
        breath = 0.5 + 0.5 * math.sin(self._t * cfg.GLOW_BREATH_HZ * math.tau)
        idle = cfg.GLOW_IDLE_ALPHA * (0.55 + 0.45 * breath)
        alpha = idle + (cfg.GLOW_ACTIVE_ALPHA - idle) * smoothstep(energy)
        draw_alpha(surface, self._img, self.center, alpha)


class GainText:
    """A "+1 aura" that drifts up from the click point and fades out."""

    def __init__(self, pos, amount, font):
        self.pos = pygame.Vector2(pos[0] + random.uniform(-26, 26),
                                  pos[1] + random.uniform(-20, 2))
        self.vel = pygame.Vector2(random.uniform(-cfg.GAIN_TEXT_DRIFT, cfg.GAIN_TEXT_DRIFT),
                                  -cfg.GAIN_TEXT_RISE)
        self.age = 0.0
        self._img = font.render(f"+{amount:,}", True, cfg.GAIN_TEXT_COLOR).convert_alpha()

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
