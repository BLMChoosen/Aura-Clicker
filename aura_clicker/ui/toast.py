"""Toast notification banner for newly unlocked achievements."""
import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.ui.progress import MEDAL_COLORS, draw_medal
from aura_clicker.utils import clamp, load_font, smoothstep


class AchievementToast:
    DURATION = 3.5  # seconds displayed
    SLIDE_TIME = 0.4

    def __init__(self):
        self.current = None
        self.timer = 0.0
        self.queue = []
        self.title_font = load_font(16)
        self.name_font = load_font(18)
        self.desc_font = load_font(13)

    def show(self, achievement):
        if self.current is None:
            self.current = achievement
            self.timer = self.DURATION
        else:
            self.queue.append(achievement)

    def update(self, dt):
        if self.current is None:
            if self.queue:
                self.current = self.queue.pop(0)
                self.timer = self.DURATION
            return

        self.timer -= dt
        if self.timer <= 0:
            self.current = None
            if self.queue:
                self.current = self.queue.pop(0)
                self.timer = self.DURATION

    def draw(self, surface):
        if self.current is None:
            return

        # Slide up into the space below the click button, leaving the tier visible.
        time_alive = self.DURATION - self.timer
        if time_alive < self.SLIDE_TIME:
            progress = smoothstep(clamp(time_alive / self.SLIDE_TIME, 0.0, 1.0))
        elif self.timer < self.SLIDE_TIME:
            progress = smoothstep(clamp(self.timer / self.SLIDE_TIME, 0.0, 1.0))
        else:
            progress = 1.0

        card_w, card_h = 420, 64
        cx = cfg.SCENE_WIDTH // 2
        y = round(cfg.WINDOW_SIZE[1] - 126 * progress)

        card_rect = pygame.Rect(0, 0, card_w, card_h)
        card_rect.midtop = (cx, y)

        # Shadow
        shadow_rect = card_rect.copy()
        shadow_rect.y += 4
        pygame.draw.rect(surface, (15, 8, 25), shadow_rect, border_radius=12)

        # Body
        pygame.draw.rect(surface, cfg.PANEL_BG_DARK, card_rect, border_radius=12)
        pygame.draw.rect(surface, cfg.ACCENT_YELLOW, card_rect, 2, border_radius=12)

        # Accent icon tag
        icon_rect = pygame.Rect(card_rect.left + 10, card_rect.top + 10, 44, 44)
        pygame.draw.rect(surface, cfg.PANEL_BG_DARK_ALT, icon_rect, border_radius=8)
        draw_medal(surface, icon_rect.center, self.current.medal)

        # Texts
        text_x = icon_rect.right + 12
        title_surf = self.title_font.render("CONQUISTA DESBLOQUEADA!", True,
                                            MEDAL_COLORS[self.current.medal])
        surface.blit(title_surf, (text_x, card_rect.top + 8))

        name_surf = self.name_font.render(self.current.name, True, (255, 255, 255))
        surface.blit(name_surf, (text_x, card_rect.top + 24))

        desc_surf = self.desc_font.render(self.current.description, True, (200, 190, 220))
        surface.blit(desc_surf, (text_x, card_rect.top + 44))
