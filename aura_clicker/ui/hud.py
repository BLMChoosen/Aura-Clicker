"""The heads-up display: AURA label, counter, Prestige Tier badge, Ohio buff bar, hint line."""
import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.ui.widgets import draw_outlined_text, format_count, render_outlined_text
from aura_clicker.utils import load_font, smoothstep


class Hud:
    def __init__(self):
        self.aura_font = load_font(cfg.AURA_FONT_SIZE)
        self.label_font = load_font(cfg.LABEL_FONT_SIZE)
        self.badge_font = load_font(17)
        self.tier_font = load_font(15)
        self._pop = 0.0          # 0..1, snapped to 1 on a gain, then decays
        self._anim_time = 0.0

    def bump(self):
        """Call on every aura gain to make the counter swell."""
        self._pop = 1.0

    def update(self, dt):
        self._anim_time += dt
        self._pop = max(0.0, self._pop - dt / cfg.AURA_POP_DECAY_TIME)

    def draw(self, surface, aura, per_second=0.0, ohio_buff_remaining=0.0, prestige=None):
        cx = cfg.SCENE_WIDTH // 2
        h = cfg.WINDOW_SIZE[1]

        # 1. Prestige Tier Badge at very top
        if prestige is not None:
            self._draw_prestige_badge(surface, cx, 8, prestige)

        # 2. AURA Title & Big Counter
        draw_outlined_text(surface, "AURA", self.label_font, cfg.HUD_COLOR, midtop=(cx, 32))

        amount = f"{aura:,}" if aura < 10**10 else format_count(aura)
        num = render_outlined_text(amount, self.aura_font, cfg.HUD_COLOR)
        scale = 1.0 + cfg.AURA_POP_SCALE * smoothstep(self._pop)
        if scale > 1.001:
            num = pygame.transform.rotozoom(num, 0.0, scale)
        num_rect = num.get_rect(midtop=(cx, 54))
        surface.blit(num, num_rect)

        # 3. Passive gain /s
        badge_top = num_rect.bottom + 4
        if per_second > 0:
            rate = f"{per_second:,.1f}" if per_second < 10_000 else format_count(per_second)
            draw_outlined_text(surface, f"+{rate}/s", self.label_font,
                               cfg.GAIN_TEXT_COLOR, midtop=(cx, badge_top))
            badge_top += 26

        # 4. Ohio Event Buff Bar (prominent visual progress bar)
        if ohio_buff_remaining > 0:
            self._draw_ohio_buff_bar(surface, cx, badge_top, ohio_buff_remaining)

        # 5. Bottom hint line
        draw_outlined_text(surface, "click the six seven  ·  farm aura", self.label_font,
                           cfg.HUD_COLOR, midbottom=(cx, h - 20))

    def _draw_prestige_badge(self, surface, cx, top_y, prestige):
        """Draw the Prestige Tier pill on the HUD."""
        tier = prestige.tier
        is_goat = prestige.is_goat
        mult = prestige.multiplier

        if is_goat:
            text = f"G.O.A.T. · BÔNUS {mult:g}x"
            # Rainbow cycling border and highlight for GOAT
            hue = (self._anim_time * 120.0) % 360.0
            c = pygame.Color(0)
            c.hsva = (hue, 85, 100, 100)
            border_color = (c.r, c.g, c.b)
            bg_color = (45, 20, 65)
            text_color = cfg.ACCENT_YELLOW
        elif tier > 0:
            tier_name = prestige.current_tier_def.name.upper()
            text = f"TIER {tier}: {tier_name} · {mult:g}x"
            border_color = cfg.ACCENT_PURPLE
            bg_color = (36, 22, 60)
            text_color = (245, 235, 255)
        else:
            text = "TIER 0 · INICIANTE (1x)"
            border_color = (80, 70, 110)
            bg_color = (28, 18, 48)
            text_color = (175, 165, 195)

        rendered_text = self.tier_font.render(text, True, text_color)
        pill_w = rendered_text.get_width() + 24
        pill_h = 22
        pill_rect = pygame.Rect(0, 0, pill_w, pill_h)
        pill_rect.midtop = (cx, top_y)

        # Shadow & Background
        shadow = pill_rect.copy()
        shadow.y += 2
        pygame.draw.rect(surface, (12, 6, 20), shadow, border_radius=11)
        pygame.draw.rect(surface, bg_color, pill_rect, border_radius=11)
        pygame.draw.rect(surface, border_color, pill_rect, 2, border_radius=11)

        # Center text inside pill
        surface.blit(rendered_text, rendered_text.get_rect(center=pill_rect.center))

    def _draw_ohio_buff_bar(self, surface, cx, top_y, buff_remaining):
        """Draw a full visual progress bar for the active Ohio 2x click buff."""
        mins = int(buff_remaining) // 60
        secs = int(buff_remaining) % 60
        pct = max(0.0, min(1.0, buff_remaining / cfg.OHIO_BUFF_DURATION))

        bar_w, bar_h = 340, 32
        bar_rect = pygame.Rect(0, 0, bar_w, bar_h)
        bar_rect.midtop = (cx, top_y + 4)

        # Outer shadow
        shadow_rect = bar_rect.copy()
        shadow_rect.y += 3
        pygame.draw.rect(surface, (15, 8, 25), shadow_rect, border_radius=10)

        # Background track
        pygame.draw.rect(surface, cfg.PANEL_BG_DARK, bar_rect, border_radius=10)

        # Progress bar fill
        fill_w = int((bar_w - 6) * pct)
        if fill_w > 0:
            fill_rect = pygame.Rect(bar_rect.x + 3, bar_rect.y + 3, fill_w, bar_h - 6)

            # Low time flash (< 15 seconds)
            if buff_remaining < 15.0 and int(self._anim_time * 6) % 2 == 0:
                fill_color = cfg.ACCENT_RED
            else:
                fill_color = cfg.ACCENT_ORANGE

            pygame.draw.rect(surface, fill_color, fill_rect, border_radius=7)

            # Upper gloss line
            gloss_rect = pygame.Rect(fill_rect.x, fill_rect.y, fill_rect.width, fill_rect.height // 2)
            gloss_surf = pygame.Surface(gloss_rect.size, pygame.SRCALPHA)
            gloss_surf.fill((255, 255, 255, 45))
            surface.blit(gloss_surf, gloss_rect.topleft)

        # Border outline
        pygame.draw.rect(surface, cfg.OUTLINE_COLOR, bar_rect, 3, border_radius=10)

        # Centered countdown text
        text_str = f"IN OHIO: 2x CLIQUES · {mins:02d}:{secs:02d} ({int(pct * 100)}%)"
        draw_outlined_text(
            surface,
            text_str,
            self.badge_font,
            cfg.HUD_COLOR,
            center=bar_rect.center,
        )
