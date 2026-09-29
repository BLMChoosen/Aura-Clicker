"""The heads-up display: AURA label, counter (with a swell on each gain), hint line."""
import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.ui.widgets import draw_outlined_text, render_outlined_text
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

    def draw(self, surface, aura, per_second=0.0):
        cx = cfg.SCENE_WIDTH // 2
        h = cfg.WINDOW_SIZE[1]

        draw_outlined_text(surface, "AURA", self.label_font, cfg.HUD_COLOR, midtop=(cx, 24))

        num = render_outlined_text(f"{aura:,}", self.aura_font, cfg.HUD_COLOR)
        scale = 1.0 + cfg.AURA_POP_SCALE * smoothstep(self._pop)
        if scale > 1.001:
            num = pygame.transform.rotozoom(num, 0.0, scale)
        num_rect = num.get_rect(midtop=(cx, 46))
        surface.blit(num, num_rect)

        if per_second > 0:
            draw_outlined_text(surface, f"+{per_second:,.1f}/s", self.label_font,
                                cfg.GAIN_TEXT_COLOR, midtop=(cx, num_rect.bottom + 2))

        draw_outlined_text(surface, "click the six seven  ·  farm aura", self.label_font,
                            cfg.HUD_COLOR, midbottom=(cx, h - 20))
