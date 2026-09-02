"""The soft halo behind the button."""
import math

from aura_clicker.config import settings as cfg
from aura_clicker.utils import draw_alpha, make_radial_glow, smoothstep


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
