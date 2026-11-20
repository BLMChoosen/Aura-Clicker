"""Statistics, achievement medals, and illustrated prestige feedback."""
import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.systems.achievements import ACHIEVEMENT_DEFS
from aura_clicker.ui.menu import _format_duration
from aura_clicker.ui.widgets import draw_bevel_button, draw_outlined_text, format_count
from aura_clicker.utils import load_font
from aura_clicker.utils.assets import load_sprite

MEDAL_COLORS = {
    "bronze": (227, 157, 110),
    "prata": (196, 211, 236),
    "ouro": (255, 215, 65),
    "platina": (131, 250, 240),
}


def draw_medal(surface, center, medal, unlocked=True):
    x, y = center
    color = MEDAL_COLORS[medal] if unlocked else (112, 99, 137)
    pygame.draw.polygon(surface, cfg.ACCENT_PURPLE,
                        [(x - 8, y + 1), (x - 4, y + 14), (x, y + 10),
                         (x + 4, y + 14), (x + 8, y + 1)])
    points = [(x, y - 12), (x + 11, y - 6), (x + 11, y + 5),
              (x, y + 10), (x - 11, y + 5), (x - 11, y - 6)]
    pygame.draw.polygon(surface, color, points)
    pygame.draw.polygon(surface, cfg.OUTLINE_COLOR, points, 2)
    pygame.draw.polygon(surface, cfg.OUTLINE_COLOR,
                        [(x, y - 6), (x + 5, y - 1), (x, y + 4), (x - 5, y - 1)])


class ProgressPanel:
    button = pygame.Rect(16, 579, 140, 42)
    card = pygame.Rect(70, 37, 580, 565)
    close = pygame.Rect(594, 55, 36, 36)
    list_rect = pygame.Rect(90, 177, 540, 400)
    row_height = 50

    def __init__(self):
        self.title = load_font(29)
        self.label = load_font(17)
        self.detail = load_font(14)
        self.scroll = 0
        self.open = False
        self.goat = load_sprite("goat_icon.png", size=144)
        self.ascension = load_sprite("ego_poses", "rainbow_coronation.png", size=144)

    def scroll_by(self, rows):
        limit = len(ACHIEVEMENT_DEFS) - self.list_rect.height // self.row_height
        self.scroll = max(0, min(limit, self.scroll + rows))

    def draw_button(self, surface):
        draw_bevel_button(surface, self.button, cfg.ACCENT_PURPLE, cfg.ACCENT_PURPLE_SHADOW)
        draw_outlined_text(surface, "Progresso", self.label, cfg.HUD_COLOR,
                           center=self.button.center)

    def draw(self, surface, stats, achievements):
        pygame.draw.rect(surface, cfg.PANEL_BG_DARK, self.card, border_radius=16)
        pygame.draw.rect(surface, cfg.PANEL_BORDER, self.card, width=2, border_radius=16)
        draw_outlined_text(surface, "Progresso", self.title, cfg.HUD_COLOR, topleft=(90, 54))
        draw_bevel_button(surface, self.close, cfg.ACCENT_PURPLE, cfg.ACCENT_PURPLE_SHADOW)
        draw_outlined_text(surface, "×", self.label, cfg.HUD_COLOR, center=self.close.center)

        for i, (label, value) in enumerate((
            ("Aura vitalícia", format_count(stats.total_aura_earned)),
            ("Cliques totais", format_count(stats.total_clicks)),
            ("Tempo de jogo", _format_duration(stats.time_played_seconds)),
        )):
            x = 97 + 180 * i
            surface.blit(self.detail.render(label, True, cfg.COLLECTION_NAME_TEXT), (x, 101))
            surface.blit(self.label.render(value, True, cfg.HUD_COLOR), (x, 120))

        count = sum(achievements.is_unlocked(item.id) for item in ACHIEVEMENT_DEFS)
        caption = f"Conquistas {count}/{len(ACHIEVEMENT_DEFS)} · role para ver todas"
        surface.blit(self.label.render(caption, True, cfg.HUD_COLOR), (97, 152))
        for visible, item in enumerate(
            ACHIEVEMENT_DEFS[self.scroll:self.scroll + self.list_rect.height // self.row_height]
        ):
            row = pygame.Rect(self.list_rect.x, self.list_rect.y + visible * self.row_height,
                              self.list_rect.width, self.row_height - 3)
            unlocked = achievements.is_unlocked(item.id)
            pygame.draw.rect(surface, cfg.PANEL_BG_DARK_ALT, row, border_radius=8)
            draw_medal(surface, (row.x + 24, row.centery), item.medal, unlocked)
            hidden = item.secret and not unlocked
            title = "Conquista secreta" if hidden else item.name
            detail = "Critério revelado ao desbloquear." if hidden else item.description
            status = "Desbloqueada" if unlocked else "Bloqueada"
            surface.blit(self.label.render(title, True, cfg.HUD_COLOR), (row.x + 47, row.y + 6))
            surface.blit(self.detail.render(detail, True, cfg.COLLECTION_NAME_TEXT),
                         (row.x + 47, row.y + 25))
            tag = self.detail.render(status, True, cfg.COLLECTION_NAME_TEXT)
            surface.blit(tag, tag.get_rect(topright=(row.right - 9, row.y + 7)))

    def draw_ascension(self, surface, prestige, remaining):
        card = pygame.Rect(144, 164, 432, 288)
        pygame.draw.rect(surface, cfg.PANEL_BG_DARK, card, border_radius=18)
        color = pygame.Color(0)
        color.hsva = ((1.8 - remaining) * 340 % 360, 70, 100, 100)
        pygame.draw.rect(surface, color, card, width=4, border_radius=18)
        sprite = self.goat if prestige.is_goat else self.ascension
        if sprite is not None:
            lift = round(17 * min(remaining / 1.8, 1) ** 2)
            surface.blit(sprite, sprite.get_rect(center=(card.centerx, 255 + lift)))
        draw_outlined_text(surface, prestige.current_tier_def.name, self.title,
                           cfg.HUD_COLOR, center=(card.centerx, 358))
        draw_outlined_text(surface, f"Tier {prestige.tier} · {prestige.multiplier:g}× permanente",
                           self.label, cfg.COLLECTION_NAME_TEXT, center=(card.centerx, 397))
