"""The generator shop: a right-side panel listing all 10 Brainrots Italianos,
their owned count, current cost and yield/sec, each a clickable buy row."""
import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.systems.generators import GENERATOR_DEFS
from aura_clicker.utils import draw_alpha, load_font


class Shop:
    def __init__(self):
        self.title_font = load_font(cfg.SHOP_TITLE_FONT_SIZE)
        self.name_font = load_font(cfg.SHOP_NAME_FONT_SIZE)
        self.detail_font = load_font(cfg.SHOP_DETAIL_FONT_SIZE)
        self._flash = [0.0] * len(GENERATOR_DEFS)  # per-row purchase pulse, 0..1

    def row_rect(self, index):
        x = cfg.SHOP_PANEL_X + cfg.SHOP_PANEL_MARGIN
        y = cfg.SHOP_ROW_TOP + index * cfg.SHOP_ROW_HEIGHT
        w = cfg.SHOP_PANEL_WIDTH - 2 * cfg.SHOP_PANEL_MARGIN
        h = cfg.SHOP_ROW_HEIGHT - cfg.SHOP_ROW_GAP
        return pygame.Rect(x, y, w, h)

    def index_at(self, point):
        """Row index under `point`, or None. Used by Game.handle_events."""
        for i in range(len(GENERATOR_DEFS)):
            if self.row_rect(i).collidepoint(point):
                return i
        return None

    def flash(self, index):
        self._flash[index] = 1.0

    def update(self, dt):
        for i, v in enumerate(self._flash):
            if v:
                self._flash[i] = max(0.0, v - dt / cfg.SHOP_FLASH_DECAY_TIME)

    def draw(self, surface, generators, economy):
        panel = pygame.Rect(cfg.SHOP_PANEL_X, 0, cfg.SHOP_PANEL_WIDTH, cfg.WINDOW_SIZE[1])
        pygame.draw.rect(surface, cfg.SHOP_PANEL_BG, panel)
        pygame.draw.line(surface, cfg.SHOP_PANEL_BORDER,
                          (panel.left, 0), (panel.left, panel.height), 2)

        title = self.title_font.render("GENERATORS", True, cfg.HUD_COLOR)
        surface.blit(title, title.get_rect(midtop=(panel.centerx, 16)))

        for i, d in enumerate(GENERATOR_DEFS):
            rect = self.row_rect(i)
            owned = generators.owned[i]
            cost = generators.cost(i)
            affordable = economy.aura >= cost

            bg = cfg.SHOP_ROW_AFFORDABLE_BG if affordable else cfg.SHOP_ROW_UNAFFORDABLE_BG
            text = cfg.SHOP_ROW_AFFORDABLE_TEXT if affordable else cfg.SHOP_ROW_UNAFFORDABLE_TEXT
            pygame.draw.rect(surface, bg, rect, border_radius=6)

            name = self.name_font.render(f"{d.name}  x{owned}", True, text)
            surface.blit(name, name.get_rect(topleft=(rect.x + 8, rect.y + 4)))

            detail = self.detail_font.render(
                f"{cost:,} aura   +{d.yield_per_unit:g}/s", True, text)
            surface.blit(detail, detail.get_rect(topleft=(rect.x + 8, rect.y + 26)))

            if self._flash[i]:
                glow = pygame.Surface(rect.size, pygame.SRCALPHA)
                glow.fill((*cfg.SHOP_ROW_FLASH_COLOR, 255))
                draw_alpha(surface, glow, rect.center, 90 * self._flash[i])
