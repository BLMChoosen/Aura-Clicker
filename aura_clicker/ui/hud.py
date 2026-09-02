"""The heads-up display: AURA label, counter (with a swell on each gain), hint line."""
import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.utils import load_font, smoothstep


class Hud:
    def __init__(self):
        self.aura_font = load_font(cfg.AURA_FONT_SIZE)
        self.label_font = load_font(cfg.LABEL_FONT_SIZE)
        self._pop = 0.0          # 0..1, snapped to 1 on a gain, then decays

    def bump(self):
        """Call on every aura gain to make the counter swell."""
        self._pop = 1.0

    def update(self, dt):
        self._pop = max(0.0, self._pop - dt / cfg.AURA_POP_DECAY_TIME)

    def draw(self, surface, aura):
        w, h = cfg.WINDOW_SIZE

        label = self.label_font.render("AURA", True, cfg.HUD_DIM)
        surface.blit(label, label.get_rect(midtop=(w // 2, 24)))

        num = self.aura_font.render(f"{aura:,}", True, cfg.HUD_COLOR)
        scale = 1.0 + cfg.AURA_POP_SCALE * smoothstep(self._pop)
        if scale > 1.001:
            num = pygame.transform.rotozoom(num, 0.0, scale)
        surface.blit(num, num.get_rect(midtop=(w // 2, 46)))

        hint = self.label_font.render("click the six seven  ·  farm aura", True, cfg.HUD_DIM)
        surface.blit(hint, hint.get_rect(midbottom=(w // 2, h - 20)))
