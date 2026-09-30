"""The heads-up display: AURA label, counter (with a swell on each gain), hint line."""
import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.ui.widgets import draw_outlined_text, render_outlined_text
from aura_clicker.utils import load_font, smoothstep


class Hud:
    def __init__(self):
        self.aura_font = load_font(cfg.AURA_FONT_SIZE)
        self.label_font = load_font(cfg.LABEL_FONT_SIZE)
        self.badge_font = load_font(18)
        self._pop = 0.0          # 0..1, snapped to 1 on a gain, then decays
        self._anim_time = 0.0

    def bump(self):
        """Call on every aura gain to make the counter swell."""
        self._pop = 1.0

    def update(self, dt):
        self._anim_time += dt
        self._pop = max(0.0, self._pop - dt / cfg.AURA_POP_DECAY_TIME)

    def draw(self, surface, aura, per_second=0.0, ohio_buff_remaining=0.0):
        cx = cfg.SCENE_WIDTH // 2
        h = cfg.WINDOW_SIZE[1]

        draw_outlined_text(surface, "AURA", self.label_font, cfg.HUD_COLOR, midtop=(cx, 24))

        num = render_outlined_text(f"{aura:,}", self.aura_font, cfg.HUD_COLOR)
        scale = 1.0 + cfg.AURA_POP_SCALE * smoothstep(self._pop)
        if scale > 1.001:
            num = pygame.transform.rotozoom(num, 0.0, scale)
        num_rect = num.get_rect(midtop=(cx, 46))
        surface.blit(num, num_rect)

        badge_top = num_rect.bottom + 4
        if per_second > 0:
            draw_outlined_text(surface, f"+{per_second:,.1f}/s", self.label_font,
                                cfg.GAIN_TEXT_COLOR, midtop=(cx, badge_top))
            badge_top += 26

        if ohio_buff_remaining > 0:
            self._draw_ohio_badge(surface, cx, badge_top, ohio_buff_remaining)

        draw_outlined_text(surface, "click the six seven  ·  farm aura", self.label_font,
                            cfg.HUD_COLOR, midbottom=(cx, h - 20))

    def _draw_ohio_badge(self, surface, cx, top_y, buff_remaining):
        mins = int(buff_remaining) // 60
        secs = int(buff_remaining) % 60
        text_str = f"IN OHIO: 2x CLIQUES ({mins:02d}:{secs:02d})"

        badge_w, badge_h = 320, 34
        badge_rect = pygame.Rect(0, 0, badge_w, badge_h)
        badge_rect.midtop = (cx, top_y + 4)

        # Shadow
        shadow_rect = badge_rect.copy()
        shadow_rect.y += 3
        pygame.draw.rect(surface, cfg.ACCENT_ORANGE_SHADOW, shadow_rect, border_radius=10)

        # Body
        pygame.draw.rect(surface, cfg.ACCENT_ORANGE, badge_rect, border_radius=10)
        pygame.draw.rect(surface, cfg.OUTLINE_COLOR, badge_rect, 3, border_radius=10)

        # Progress bar underline
        pct = max(0.0, min(1.0, buff_remaining / cfg.OHIO_BUFF_DURATION))
        bar_w = int((badge_w - 16) * pct)
        if bar_w > 0:
            bar_rect = pygame.Rect(badge_rect.left + 8, badge_rect.bottom - 6, bar_w, 3)
            pygame.draw.rect(surface, cfg.ACCENT_YELLOW, bar_rect, border_radius=2)

        # Text
        draw_outlined_text(
            surface,
            text_str,
            self.badge_font,
            cfg.HUD_COLOR,
            center=(badge_rect.centerx, badge_rect.centery - 2),
        )
