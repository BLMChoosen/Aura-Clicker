"""Animated strips of owned Brainrot sprites with bounded rendering work."""
import math

import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.systems.generators import GENERATOR_DEFS
from aura_clicker.ui.widgets import draw_outlined_text, format_count
from aura_clicker.utils import load_font
from aura_clicker.utils.assets import load_sprite


class Collection:
    def __init__(self):
        self.title_font = load_font(cfg.COLLECTION_TITLE_FONT_SIZE)
        self.name_font = load_font(cfg.COLLECTION_NAME_FONT_SIZE)
        self.letter_font = load_font(cfg.COLLECTION_TILE_LETTER_FONT_SIZE)
        self._scroll = 0.0
        self._time = 0.0
        self._sprites = [
            load_sprite("brainrots", item.id + ".png", size=cfg.COLLECTION_TILE_SIZE)
            for item in GENERATOR_DEFS
        ]

    def update(self, dt):
        self._time += dt

    def reset(self):
        self._scroll = 0.0
        self._time = 0.0

    # -- geometry / scrolling (mirrors Shop's _visible_rect/_max_scroll) --
    def _visible_rect(self):
        return pygame.Rect(cfg.COLLECTION_PANEL_X, cfg.COLLECTION_ROW_TOP,
                            cfg.COLLECTION_PANEL_WIDTH,
                            cfg.WINDOW_SIZE[1] - cfg.COLLECTION_ROW_TOP)

    def _max_scroll(self):
        content_h = len(GENERATOR_DEFS) * cfg.COLLECTION_ROW_HEIGHT
        return max(0.0, content_h - self._visible_rect().height)

    def scroll_by(self, delta_px):
        max_scroll = self._max_scroll()
        self._scroll = max(0.0, min(max_scroll, self._scroll + delta_px))

    def row_rect(self, index):
        x = cfg.COLLECTION_PANEL_X
        y = cfg.COLLECTION_ROW_TOP + index * cfg.COLLECTION_ROW_HEIGHT - self._scroll
        w = cfg.COLLECTION_PANEL_WIDTH
        h = cfg.COLLECTION_ROW_HEIGHT - cfg.COLLECTION_ROW_GAP
        return pygame.Rect(x, y, w, h)

    # -- draw -------------------------------------------------------------
    def draw(self, surface, generators):
        panel = pygame.Rect(cfg.COLLECTION_PANEL_X, 0,
                             cfg.COLLECTION_PANEL_WIDTH, cfg.WINDOW_SIZE[1])
        pygame.draw.rect(surface, cfg.COLLECTION_PANEL_BG, panel)
        pygame.draw.line(surface, cfg.COLLECTION_PANEL_BORDER,
                          (panel.left, 0), (panel.left, panel.height), 2)
        pygame.draw.line(surface, cfg.COLLECTION_PANEL_BORDER,
                          (panel.right - 1, 0), (panel.right - 1, panel.height), 2)

        title = self.title_font.render("BRAINROTS", True, cfg.COLLECTION_TITLE_TEXT)
        surface.blit(title, title.get_rect(midtop=(panel.centerx, 10)))

        visible = self._visible_rect()
        prev_clip = surface.get_clip()
        surface.set_clip(visible)

        first = int(self._scroll // cfg.COLLECTION_ROW_HEIGHT)
        past_last = math.ceil((self._scroll + visible.height) / cfg.COLLECTION_ROW_HEIGHT)
        for i in range(first, min(past_last, len(GENERATOR_DEFS))):
            d = GENERATOR_DEFS[i]
            rect = self.row_rect(i)

            owned = generators.owned[i]
            bg = cfg.COLLECTION_PANEL_BG if i % 2 == 0 else cfg.COLLECTION_PANEL_BG_ALT
            pygame.draw.rect(surface, bg, rect)
            pygame.draw.line(surface, cfg.COLLECTION_PANEL_BG_ALT,
                              (rect.left, rect.bottom), (rect.right, rect.bottom), 1)

            label = self.name_font.render(f"{d.name}  x{format_count(owned)}",
                                          True, cfg.COLLECTION_NAME_TEXT)
            surface.blit(label, label.get_rect(topleft=(rect.x + cfg.COLLECTION_ROW_PADDING,
                                                          rect.y + 6)))

            self._draw_tiles(surface, rect, d, i, owned)

        surface.set_clip(prev_clip)

        max_scroll = self._max_scroll()
        if max_scroll > 0:
            track = pygame.Rect(panel.right - cfg.COLLECTION_SCROLLBAR_WIDTH - 3, visible.top,
                                 cfg.COLLECTION_SCROLLBAR_WIDTH, visible.height)
            content_h = len(GENERATOR_DEFS) * cfg.COLLECTION_ROW_HEIGHT
            thumb_h = max(24, round(visible.height * visible.height / content_h))
            thumb_y = track.top + round((self._scroll / max_scroll) * (track.height - thumb_h))
            thumb = pygame.Rect(track.x, thumb_y, track.width, thumb_h)
            pygame.draw.rect(surface, cfg.SHOP_TAB_BG, track, border_radius=2)
            pygame.draw.rect(surface, cfg.SHOP_TAB_ACTIVE_UNDERLINE, thumb, border_radius=2)

    def _draw_tiles(self, surface, rect, generator_def, index, owned):
        sprite = self._sprites[index]
        size = cfg.COLLECTION_TILE_SIZE
        gap = cfg.COLLECTION_TILE_GAP
        x = rect.x + cfg.COLLECTION_ROW_PADDING
        y = rect.y + 34
        max_tiles = cfg.COLLECTION_TILE_MAX_PER_ROW - (owned > cfg.COLLECTION_TILE_MAX_PER_ROW)
        shown = max_tiles if owned == 0 else min(owned, max_tiles)

        for t in range(shown):
            tile = pygame.Rect(x + t * (size + gap), y, size, size)
            if tile.right > rect.right - cfg.COLLECTION_ROW_PADDING:
                break
            if owned == 0:
                pygame.draw.rect(surface, cfg.SHOP_TAB_BG, tile, 2, border_radius=5)
                continue
            if sprite is None:
                pygame.draw.rect(surface, cfg.ACCENT_PURPLE, tile, border_radius=5)
                letter = self.letter_font.render(generator_def.name[0], True, (255, 255, 255))
                surface.blit(letter, letter.get_rect(center=tile.center))
            else:
                bob = round(2 * math.sin(self._time * 4 + index * 0.7 + t * 0.55))
                surface.blit(sprite, tile.move(0, bob))

        if owned == 0:
            return

        overflow = owned - shown
        if overflow > 0:
            badge_x = x + shown * (size + gap)
            draw_outlined_text(surface, f"+{format_count(overflow)}", self.letter_font,
                                fg=(255, 255, 255), outline_color=cfg.OUTLINE_COLOR,
                                midleft=(badge_x, y + size // 2))
