"""The shop panel: 6 clickable tabs (Brainrot / Phonks / Ego Poses / Mewing /
NPC Mode / Prestígio) sharing one generic row layout. Each tab's data is turned into a
list of ``ShopRow`` view-models by a small per-tab adapter function below, so
``Shop.draw``/``index_at`` stay tab-agnostic instead of duplicating the
row-drawing/hit-testing code six times.
"""
from dataclasses import dataclass

import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.systems.ego_poses import EGO_POSE_DEFS
from aura_clicker.systems.generators import GENERATOR_DEFS
from aura_clicker.systems.mewing import MEWING_LEVEL_BONUS_PCT, MEWING_MAX_LEVEL
from aura_clicker.systems.npc_mode import NPC_TIER_DEFS
from aura_clicker.systems.phonks import PHONK_DEFS
from aura_clicker.ui.widgets import draw_bevel_button
from aura_clicker.utils import draw_alpha, load_font

# short labels for the cramped tab bar; TAB_TITLES are the full names shown
# as the panel's title once a tab is active (plenty of room there).
TAB_LABELS = ("BRAIN", "PHONK", "EGO", "MEW", "NPC", "PRES")
TAB_TITLES = ("BRAINROT", "PHONKS", "EGO POSES", "MEWING", "NPC MODE", "PRESTÍGIO")


@dataclass(frozen=True)
class ShopRow:
    label: str
    detail: str
    affordable: bool
    owned_or_maxed: bool = False


def _row_count(tab):
    return (
        len(GENERATOR_DEFS), len(PHONK_DEFS), len(EGO_POSE_DEFS),
        len(GENERATOR_DEFS), 1, 4,
    )[tab]


def _rows_brainrot(generators, economy, *_):
    rows = []
    for i, d in enumerate(GENERATOR_DEFS):
        owned = generators.owned[i]
        cost = generators.cost(i)
        rows.append(ShopRow(
            f"{d.name}  x{owned}",
            f"{cost:,} aura   +{d.yield_per_unit:g}/s",
            economy.aura >= cost,
        ))
    return rows


def _rows_phonks(generators, economy, phonks, ego_poses, mewing, npc_mode, *args, **kwargs):
    rows = []
    for i, d in enumerate(PHONK_DEFS):
        if phonks.owned[i]:
            rows.append(ShopRow(d.name, "OWNED", True, True))
        else:
            cost = phonks.cost(i)
            rows.append(ShopRow(
                d.name, f"{cost:,} aura   +{d.bonus_pct:g}% APS",
                economy.aura >= cost,
            ))
    return rows


def _rows_ego_poses(generators, economy, phonks, ego_poses, mewing, npc_mode, *args, **kwargs):
    rows = []
    for i, d in enumerate(EGO_POSE_DEFS):
        if ego_poses.owned[i]:
            rows.append(ShopRow(d.name, "OWNED", True, True))
        else:
            cost = ego_poses.cost(i)
            rows.append(ShopRow(
                d.name, f"{cost:,} aura   +{d.bonus_pct:g}% APS/click",
                economy.aura >= cost,
            ))
    return rows


def _rows_mewing(generators, economy, phonks, ego_poses, mewing, npc_mode, *args, **kwargs):
    rows = []
    for i, d in enumerate(GENERATOR_DEFS):
        level = mewing.levels[i]
        cost = mewing.cost(i)
        label = f"{d.name}  Lv.{level}/{MEWING_MAX_LEVEL}"
        if cost is None:
            rows.append(ShopRow(label, "MAXED", True, True))
        else:
            rows.append(ShopRow(
                label, f"{cost:,} aura   +{MEWING_LEVEL_BONUS_PCT}% yield",
                economy.aura >= cost,
            ))
    return rows


def _rows_npc_mode(generators, economy, phonks, ego_poses, mewing, npc_mode, *args, **kwargs):
    tier = npc_mode.tier
    total = len(NPC_TIER_DEFS)
    label = f"NPC Mode  Tier {tier}/{total}"
    cost = npc_mode.next_cost()
    if cost is None:
        rate = npc_mode.offline_rate() * 100
        return [ShopRow(label, f"MAXED  ({rate:g}%/s offline)", True, True)]
    next_def = NPC_TIER_DEFS[tier]
    return [ShopRow(
        label, f"{cost:,} aura   +{next_def.offline_rate_pct:g}%/s offline",
        economy.aura >= cost,
    )]


def _rows_prestige(generators, economy, phonks, ego_poses, mewing, npc_mode, prestige=None, stats=None, *args, **kwargs):
    if prestige is None:
        return [
            ShopRow("Prestígio", "Indisponível", False),
            ShopRow("", "", False),
            ShopRow("", "", False),
            ShopRow("", "", False),
        ]

    lifetime = stats.total_aura_earned if stats else (
        economy.stats.total_aura_earned if getattr(economy, "stats", None) else economy.aura
    )

    rows = [
        ShopRow(
            f"Tier Atual: {prestige.tier} ({prestige.current_tier_def.name})",
            f"Bônus: {prestige.multiplier:g}x Produção",
            True, True,
        ),
        ShopRow(
            "Aura Vitalícia Total",
            f"{lifetime:,} aura acumulada",
            True, True,
        ),
    ]

    if not prestige.is_max_tier:
        next_d = prestige.next_tier_def
        eligible = prestige.can_prestige(lifetime)
        rows.append(ShopRow(
            f"Meta: Tier {next_d.tier} ({next_d.name})",
            f"Requer {next_d.req_aura:,} ({next_d.multiplier:g}x mult)",
            eligible, eligible,
        ))
        if eligible:
            rows.append(ShopRow(
                f"⚡ ASCENDER AO TIER {next_d.tier}!",
                f"Soft Reset (+{next_d.multiplier:g}x Bônus)",
                True, False,
            ))
        else:
            diff = next_d.req_aura - lifetime
            rows.append(ShopRow(
                "⚡ ASCENDER (BLOQUEADO)",
                f"Faltam {max(0, diff):,} aura acumulada",
                False, False,
            ))
    else:
        rows.append(ShopRow(
            "👑 G.O.A.T. CONQUISTADO!",
            "Bônus Máximo 67x · Modo Rainbow Ativo",
            True, True,
        ))
        rows.append(ShopRow(
            "Lenda do 6-7",
            "Você atingiu o ápice absoluto da aura!",
            True, True,
        ))

    return rows


_ROW_BUILDERS = (
    _rows_brainrot,
    _rows_phonks,
    _rows_ego_poses,
    _rows_mewing,
    _rows_npc_mode,
    _rows_prestige,
)


class Shop:
    def __init__(self):
        self.title_font = load_font(cfg.SHOP_TITLE_FONT_SIZE)
        self.tab_font = load_font(cfg.SHOP_TAB_FONT_SIZE)
        self.name_font = load_font(cfg.SHOP_NAME_FONT_SIZE)
        self.detail_font = load_font(cfg.SHOP_DETAIL_FONT_SIZE)
        self.active_tab = 0
        self._flash = {}   # {(tab_index, row_index): 0..1} purchase pulse
        self._scroll = [0.0] * len(TAB_LABELS)   # px scrolled down, per tab

    # -- geometry / hit-testing -----------------------------------------
    def tab_rect(self, index):
        tab_w = cfg.SHOP_PANEL_WIDTH / len(TAB_LABELS)
        x = cfg.SHOP_PANEL_X + round(index * tab_w)
        w = round((index + 1) * tab_w) - round(index * tab_w)
        return pygame.Rect(x, 0, w, cfg.SHOP_TAB_BAR_HEIGHT)

    def tab_at(self, point):
        for i in range(len(TAB_LABELS)):
            if self.tab_rect(i).collidepoint(point):
                return i
        return None

    def _visible_rect(self):
        """The scrollable row area, below the title/tab bar."""
        return pygame.Rect(cfg.SHOP_PANEL_X, cfg.SHOP_ROW_TOP,
                            cfg.SHOP_PANEL_WIDTH, cfg.WINDOW_SIZE[1] - cfg.SHOP_ROW_TOP)

    def _max_scroll(self, tab):
        content_h = _row_count(tab) * cfg.SHOP_ROW_HEIGHT
        return max(0.0, content_h - self._visible_rect().height)

    def scroll_by(self, delta_px):
        """Scroll the ACTIVE tab's row list by `delta_px` (positive = down),
        clamped so it never scrolls past the first/last row."""
        tab = self.active_tab
        max_scroll = self._max_scroll(tab)
        self._scroll[tab] = max(0.0, min(max_scroll, self._scroll[tab] + delta_px))

    def row_rect(self, index):
        x = cfg.SHOP_PANEL_X + cfg.SHOP_PANEL_MARGIN
        y = cfg.SHOP_ROW_TOP + index * cfg.SHOP_ROW_HEIGHT - self._scroll[self.active_tab]
        w = cfg.SHOP_PANEL_WIDTH - 2 * cfg.SHOP_PANEL_MARGIN
        h = cfg.SHOP_ROW_HEIGHT - cfg.SHOP_ROW_GAP
        return pygame.Rect(x, y, w, h)

    def index_at(self, point):
        """Row index within the ACTIVE tab under `point`, or None."""
        if not self._visible_rect().collidepoint(point):
            return None
        for i in range(_row_count(self.active_tab)):
            if self.row_rect(i).collidepoint(point):
                return i
        return None

    def flash(self, index):
        self._flash[(self.active_tab, index)] = 1.0

    def update(self, dt):
        for key, v in list(self._flash.items()):
            if v:
                self._flash[key] = max(0.0, v - dt / cfg.SHOP_FLASH_DECAY_TIME)

    # -- draw -------------------------------------------------------------
    def draw(self, surface, generators, economy, phonks, ego_poses, mewing, npc_mode, prestige=None, stats=None):
        panel = pygame.Rect(cfg.SHOP_PANEL_X, 0, cfg.SHOP_PANEL_WIDTH, cfg.WINDOW_SIZE[1])
        pygame.draw.rect(surface, cfg.SHOP_PANEL_BG, panel)
        pygame.draw.line(surface, cfg.SHOP_PANEL_BORDER,
                          (panel.left, 0), (panel.left, panel.height), 2)

        for i, label in enumerate(TAB_LABELS):
            rect = self.tab_rect(i)
            active = i == self.active_tab
            bg = cfg.SHOP_TAB_ACTIVE_BG if active else cfg.SHOP_TAB_BG
            text_color = cfg.SHOP_TAB_ACTIVE_TEXT if active else cfg.SHOP_TAB_TEXT
            pygame.draw.rect(surface, bg, rect)
            pygame.draw.rect(surface, cfg.OUTLINE_COLOR, rect, 2)
            text = self.tab_font.render(label, True, text_color)
            surface.blit(text, text.get_rect(center=rect.center))
            if active:
                pygame.draw.line(surface, cfg.SHOP_TAB_ACTIVE_UNDERLINE,
                                  (rect.left, rect.bottom - 2), (rect.right, rect.bottom - 2), 3)

        title = self.title_font.render(TAB_TITLES[self.active_tab], True, (255, 255, 255))
        surface.blit(title, title.get_rect(midtop=(panel.centerx, cfg.SHOP_TAB_BAR_HEIGHT + 16)))

        visible = self._visible_rect()
        prev_clip = surface.get_clip()
        surface.set_clip(visible)

        builder = _ROW_BUILDERS[self.active_tab]
        rows = builder(generators, economy, phonks, ego_poses, mewing, npc_mode, prestige, stats)
        for i, row in enumerate(rows):
            rect = self.row_rect(i)
            if rect.bottom < visible.top or rect.top > visible.bottom:
                continue   # scrolled out of view -- skip drawing

            if row.owned_or_maxed:
                bg, shadow = cfg.SHOP_ROW_OWNED_BG, cfg.SHOP_ROW_OWNED_SHADOW
                text_color = cfg.SHOP_ROW_OWNED_TEXT
            elif row.affordable:
                bg, shadow = cfg.SHOP_ROW_AFFORDABLE_BG, cfg.SHOP_ROW_AFFORDABLE_SHADOW
                text_color = cfg.SHOP_ROW_AFFORDABLE_TEXT
            else:
                bg, shadow = cfg.SHOP_ROW_UNAFFORDABLE_BG, cfg.SHOP_ROW_UNAFFORDABLE_SHADOW
                text_color = cfg.SHOP_ROW_UNAFFORDABLE_TEXT
            draw_bevel_button(surface, rect, bg, shadow, radius=6, border_width=2,
                               shadow_offset=3)

            name = self.name_font.render(row.label, True, text_color)
            surface.blit(name, name.get_rect(topleft=(rect.x + 8, rect.y + 4)))

            detail = self.detail_font.render(row.detail, True, text_color)
            surface.blit(detail, detail.get_rect(topleft=(rect.x + 8, rect.y + 26)))

            flash_v = self._flash.get((self.active_tab, i), 0.0)
            if flash_v:
                glow = pygame.Surface(rect.size, pygame.SRCALPHA)
                glow.fill((*cfg.SHOP_ROW_FLASH_COLOR, 255))
                draw_alpha(surface, glow, rect.center, 90 * flash_v)

        surface.set_clip(prev_clip)

        max_scroll = self._max_scroll(self.active_tab)
        if max_scroll > 0:
            track = pygame.Rect(panel.right - cfg.SHOP_SCROLLBAR_WIDTH - 3, visible.top,
                                 cfg.SHOP_SCROLLBAR_WIDTH, visible.height)
            content_h = _row_count(self.active_tab) * cfg.SHOP_ROW_HEIGHT
            thumb_h = max(24, round(visible.height * visible.height / content_h))
            thumb_y = track.top + round(
                (self._scroll[self.active_tab] / max_scroll) * (track.height - thumb_h))
            thumb = pygame.Rect(track.x, thumb_y, track.width, thumb_h)
            pygame.draw.rect(surface, cfg.SHOP_TAB_BG, track, border_radius=2)
            pygame.draw.rect(surface, cfg.SHOP_TAB_ACTIVE_UNDERLINE, thumb, border_radius=2)
