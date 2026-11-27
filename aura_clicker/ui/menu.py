"""Menu screens: main menu, save-slot picker, settings, and the SQLite
ranking board. Each screen owns its own widget rects and exposes a hit-test
plus a ``draw`` -- :class:`~aura_clicker.app.Game` just dispatches to
whichever screen is active for the current state.
"""
from datetime import datetime

import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.systems.challenge import DIFFICULTIES
from aura_clicker.ui.widgets import draw_bevel_button, draw_outlined_text, fit_text, format_count
from aura_clicker.utils import clamp, load_font
from aura_clicker.utils.assets import load_sprite


def _button_rect(cx, cy, w=None, h=None):
    w = w or cfg.MENU_BUTTON_WIDTH
    h = h or cfg.MENU_BUTTON_HEIGHT
    rect = pygame.Rect(0, 0, w, h)
    rect.center = (cx, cy)
    return rect


def _draw_back_button(surface, rect, font):
    mouse = pygame.mouse.get_pos()
    bg = cfg.MENU_BUTTON_BG_HOVER if rect.collidepoint(mouse) else cfg.MENU_BUTTON_BG
    draw_bevel_button(surface, rect, bg, cfg.MENU_BUTTON_SHADOW)
    draw_outlined_text(surface, "< BACK", font, cfg.MENU_BUTTON_TEXT, center=rect.center)


def _format_duration(seconds):
    """"2h 15m" / "15m 30s" / "42s" -- whichever two units are most relevant."""
    seconds = int(seconds)
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    if hours > 0:
        return f"{hours}h {minutes}m"
    if minutes > 0:
        return f"{minutes}m {secs}s"
    return f"{secs}s"


class MainMenu:
    ITEMS = (
        ("play", "MODO LIVRE"),
        ("challenge", "DESAFIO T2"),
        ("difficulty", "DIFICULDADE"),
        ("ranking", "RANKING"),
        ("settings", "AJUSTES"),
        ("quit", "SAIR"),
    )

    def __init__(self):
        self.title_font = load_font(cfg.MENU_TITLE_FONT_SIZE)
        self.subtitle_font = load_font(cfg.MENU_SUBTITLE_FONT_SIZE)
        self.button_font = load_font(cfg.MENU_BUTTON_FONT_SIZE)

        cx = cfg.WINDOW_SIZE[0] // 2
        top = 237
        step = 62
        self.buttons = [
            (action, label, _button_rect(cx, top + i * step, h=48))
            for i, (action, label) in enumerate(self.ITEMS)
        ]

    def action_at(self, pos):
        for action, _label, rect in self.buttons:
            if rect.collidepoint(pos):
                return action
        return None

    def draw(self, surface):
        surface.fill(cfg.BACKGROUND_BOTTOM)
        cx = cfg.WINDOW_SIZE[0] // 2

        draw_outlined_text(surface, "AURA CLICKER", self.title_font, cfg.HUD_COLOR,
                            center=(cx, cfg.WINDOW_SIZE[1] // 2 - 170))

        subtitle = self.subtitle_font.render(
            "click the six seven  ·  farm aura", True, cfg.HUD_DIM)
        surface.blit(subtitle, subtitle.get_rect(center=(cx, cfg.WINDOW_SIZE[1] // 2 - 120)))

        mouse = pygame.mouse.get_pos()
        for _action, label, rect in self.buttons:
            hover = rect.collidepoint(mouse)
            bg = cfg.MENU_BUTTON_BG_HOVER if hover else cfg.MENU_BUTTON_BG
            draw_bevel_button(surface, rect, bg, cfg.MENU_BUTTON_SHADOW)
            draw_outlined_text(surface, label, self.button_font, cfg.MENU_BUTTON_TEXT,
                                center=rect.center)


class SlotsMenu:
    """4 save-slot cards, 2x2. A card is a single "continue"/"new save"
    button; a filled card also gets a small delete ("X") corner button."""

    def __init__(self):
        self.title_font = load_font(cfg.MENU_BUTTON_FONT_SIZE)
        self.name_font = load_font(cfg.SHOP_NAME_FONT_SIZE + 4)
        self.detail_font = load_font(cfg.SHOP_DETAIL_FONT_SIZE)
        self.back_font = load_font(cfg.LABEL_FONT_SIZE)
        self.x_font = load_font(cfg.SHOP_DETAIL_FONT_SIZE)

        cols, rows = 2, 2
        w, h, gap = cfg.SLOT_CARD_WIDTH, cfg.SLOT_CARD_HEIGHT, cfg.SLOT_CARD_GAP
        total_w = cols * w + (cols - 1) * gap
        total_h = rows * h + (rows - 1) * gap
        origin_x = cfg.WINDOW_SIZE[0] // 2 - total_w // 2
        origin_y = cfg.WINDOW_SIZE[1] // 2 - total_h // 2 + 30

        self.cards = []
        for i in range(cfg.SAVE_SLOT_COUNT):
            col, row = i % cols, i // cols
            x = origin_x + col * (w + gap)
            y = origin_y + row * (h + gap)
            self.cards.append(pygame.Rect(x, y, w, h))

        self.back_rect = pygame.Rect(24, 24, *cfg.MENU_BACK_BUTTON_SIZE)

    def delete_rect(self, index):
        card = self.cards[index]
        size = cfg.SLOT_DELETE_SIZE
        return pygame.Rect(card.right - size - 8, card.top + 8, size, size)

    def hit_test(self, pos, slots):
        if self.back_rect.collidepoint(pos):
            return ("back", None)
        for i, card in enumerate(self.cards):
            if slots.get(i) is not None and self.delete_rect(i).collidepoint(pos):
                return ("delete", i)
            if card.collidepoint(pos):
                return ("continue" if slots.get(i) is not None else "new", i)
        return (None, None)

    def draw(self, surface, slots):
        surface.fill(cfg.BACKGROUND_BOTTOM)
        cx = cfg.WINDOW_SIZE[0] // 2

        draw_outlined_text(surface, "SELECT A SAVE", self.title_font, cfg.HUD_COLOR,
                            midtop=(cx, 50))

        mouse = pygame.mouse.get_pos()
        for i, card in enumerate(self.cards):
            data = slots.get(i)
            hover = card.collidepoint(mouse)
            if data is None:
                bg, shadow = cfg.SLOT_CARD_EMPTY_BG, cfg.SLOT_CARD_EMPTY_SHADOW
                if hover:
                    bg = cfg.MENU_BUTTON_BG_HOVER
            else:
                bg, shadow = cfg.SLOT_CARD_BG, cfg.SLOT_CARD_SHADOW
                if hover:
                    bg = cfg.MENU_BUTTON_BG_HOVER
            draw_bevel_button(surface, card, bg, shadow)

            text_color = (30, 30, 30) if data is None else (255, 255, 255)
            label = self.name_font.render(f"SLOT {i + 1}", True, text_color)
            surface.blit(label, label.get_rect(topleft=(card.x + 16, card.y + 12)))

            if data is None:
                hint = self.detail_font.render(
                    "Empty -- click to start a new save", True, (90, 90, 90))
                surface.blit(hint, hint.get_rect(topleft=(card.x + 16, card.y + 46)))
            else:
                p_tier = data.get("prestige_tier", 0)
                tier_str = f" · Tier {p_tier}" if p_tier > 0 else ""
                aura = self.detail_font.render(f"{data['aura']:,} aura{tier_str}", True, (255, 255, 255))
                surface.blit(aura, aura.get_rect(topleft=(card.x + 16, card.y + 44)))
                rate = self.detail_font.render(
                    f"+{data['per_second_at_save']:,.1f}/s", True, cfg.GAIN_TEXT_COLOR)
                surface.blit(rate, rate.get_rect(topleft=(card.x + 16, card.y + 68)))

                del_rect = self.delete_rect(i)
                pygame.draw.rect(surface, cfg.SLOT_CARD_EMPTY_BG, del_rect, border_radius=6)
                pygame.draw.rect(surface, cfg.OUTLINE_COLOR, del_rect, 2, border_radius=6)
                x_text = self.x_font.render("X", True, (30, 30, 30))
                surface.blit(x_text, x_text.get_rect(center=del_rect.center))

        _draw_back_button(surface, self.back_rect, self.back_font)


class SettingsMenu:
    """Music/SFX volume sliders. Dragging is driven by Game via
    handle_mouse_down/drag_value/handle_mouse_up (mouse-motion routing lives
    in Game.handle_events, since only it sees MOUSEMOTION events)."""

    def __init__(self):
        self.title_font = load_font(cfg.MENU_BUTTON_FONT_SIZE)
        self.label_font = load_font(cfg.LABEL_FONT_SIZE)
        self.back_font = load_font(cfg.LABEL_FONT_SIZE)

        cx = cfg.WINDOW_SIZE[0] // 2
        top = cfg.WINDOW_SIZE[1] // 2 - 40
        self.sliders = {
            "music": pygame.Rect(0, 0, cfg.SLIDER_WIDTH, cfg.SLIDER_HEIGHT),
            "sfx": pygame.Rect(0, 0, cfg.SLIDER_WIDTH, cfg.SLIDER_HEIGHT),
        }
        self.sliders["music"].center = (cx, top)
        self.sliders["sfx"].center = (cx, top + cfg.SLIDER_GAP)
        self.labels = {"music": "MUSIC VOLUME", "sfx": "SFX VOLUME"}

        self.back_rect = pygame.Rect(24, 24, *cfg.MENU_BACK_BUTTON_SIZE)
        self.dragging = None   # "music" | "sfx" | None

    def _handle_pos(self, rect, value):
        return (rect.x + int(value * rect.width), rect.centery)

    def _value_at(self, rect, pos_x):
        return clamp((pos_x - rect.x) / rect.width, 0.0, 1.0)

    def handle_mouse_down(self, pos):
        """Returns ("back", None), ("slider", name, value) or (None, None)."""
        if self.back_rect.collidepoint(pos):
            return ("back", None, None)
        for name, rect in self.sliders.items():
            if rect.inflate(0, cfg.SLIDER_HANDLE_RADIUS * 2).collidepoint(pos):
                self.dragging = name
                return ("slider", name, self._value_at(rect, pos[0]))
        return (None, None, None)

    def handle_mouse_up(self):
        self.dragging = None

    def drag_value(self, pos_x):
        """Value 0..1 for the slider currently being dragged, or None."""
        if self.dragging is None:
            return None
        return self._value_at(self.sliders[self.dragging], pos_x)

    def draw(self, surface, music_volume, sfx_volume):
        surface.fill(cfg.BACKGROUND_BOTTOM)
        cx = cfg.WINDOW_SIZE[0] // 2

        draw_outlined_text(surface, "SETTINGS", self.title_font, cfg.HUD_COLOR, midtop=(cx, 50))

        self._draw_slider(surface, "music", music_volume)
        self._draw_slider(surface, "sfx", sfx_volume)

        _draw_back_button(surface, self.back_rect, self.back_font)

    def _draw_slider(self, surface, name, value):
        rect = self.sliders[name]
        label_surf = self.label_font.render(
            f"{self.labels[name]}  {round(value * 100)}%", True, cfg.HUD_DIM)
        surface.blit(label_surf, label_surf.get_rect(midbottom=(rect.centerx, rect.top - 16)))

        pygame.draw.rect(surface, cfg.SHOP_ROW_UNAFFORDABLE_BG, rect, border_radius=4)
        fill = rect.copy()
        fill.width = max(4, int(rect.width * value))
        pygame.draw.rect(surface, cfg.ACCENT_ORANGE, fill, border_radius=4)
        handle_pos = self._handle_pos(rect, value)
        pygame.draw.circle(surface, (255, 255, 255), handle_pos, cfg.SLIDER_HANDLE_RADIUS)
        pygame.draw.circle(surface, cfg.OUTLINE_COLOR, handle_pos, cfg.SLIDER_HANDLE_RADIUS, 2)


class RankingMenu:
    """Best SQLite records for the selected difficulty."""

    def __init__(self):
        self.title_font = load_font(cfg.MENU_BUTTON_FONT_SIZE)
        self.row_font = load_font(cfg.SHOP_NAME_FONT_SIZE + 4)
        self.back_font = load_font(cfg.LABEL_FONT_SIZE)
        self.back_rect = pygame.Rect(24, 24, *cfg.MENU_BACK_BUTTON_SIZE)
        self.tabs = tuple(pygame.Rect(300 + i * 218, 109, 204, 44) for i in range(3))

    def hit_test(self, pos):
        if self.back_rect.collidepoint(pos):
            return "back"
        return next((preset.id for preset, rect in zip(DIFFICULTIES, self.tabs)
                     if rect.collidepoint(pos)), None)

    def draw(self, surface, rows=(), difficulty="medium", error=False):
        surface.fill(cfg.PANEL_BG_DARK)
        cx = cfg.WINDOW_SIZE[0] // 2

        draw_outlined_text(surface, "Ranking do Desafio", self.title_font, cfg.HUD_COLOR,
                            midtop=(cx, 47))
        for preset, rect in zip(DIFFICULTIES, self.tabs):
            active = preset.id == difficulty
            color = cfg.ACCENT_PURPLE if active else cfg.PANEL_BG_DARK_ALT
            draw_bevel_button(surface, rect, color, cfg.ACCENT_PURPLE_SHADOW)
            draw_outlined_text(surface, preset.label, self.row_font, cfg.HUD_COLOR,
                               center=rect.center)
        columns = (285, 341, 665, 779)
        for label, x in zip(("#", "Jogador", "Pontos", "Data e hora"), columns):
            surface.blit(self.row_font.render(label, True, cfg.COLLECTION_NAME_TEXT), (x, 181))
        for i, row in enumerate(rows):
            y = 213 + i * 34
            pygame.draw.rect(surface, cfg.PANEL_BG_DARK_ALT, (270, y, 700, 31), border_radius=5)
            stamp = datetime.fromisoformat(row["recorded_at"]).astimezone()
            name = fit_text(self.row_font, row["player_name"], 306)
            values = (str(i + 1), name, format_count(row["score"]),
                      stamp.strftime("%d/%m/%Y %H:%M"))
            for value, x in zip(values, columns):
                cell = self.row_font.render(value, True, cfg.HUD_COLOR)
                surface.blit(cell, cell.get_rect(midleft=(x, y + 15)))
        if not rows:
            message = ("Ranking indisponível. Consulte error.log." if error
                       else "Sem recordes nesta dificuldade.")
            note = self.row_font.render(message, True, cfg.COLLECTION_NAME_TEXT)
            surface.blit(note, note.get_rect(center=(cx, 310)))
        _draw_back_button(surface, self.back_rect, self.back_font)


class WelcomeBackMenu:
    """Offline-progress summary shown right after loading a save that earned
    NPC Mode offline aura -- "you were away Xh Ym, +N aura" plus a big
    COLLECT button that hands control back to the ``playing`` state."""

    def __init__(self):
        self.title_font = load_font(cfg.WELCOME_BACK_TITLE_FONT_SIZE)
        self.subtitle_font = load_font(cfg.WELCOME_BACK_SUBTITLE_FONT_SIZE)
        self.amount_font = load_font(cfg.WELCOME_BACK_AMOUNT_FONT_SIZE)
        self.label_font = load_font(cfg.WELCOME_BACK_LABEL_FONT_SIZE)
        self.button_font = load_font(cfg.MENU_BUTTON_FONT_SIZE)
        self._npc = load_sprite("npc_idle.png", size=108)

        cx, cy = cfg.WINDOW_SIZE[0] // 2, cfg.WINDOW_SIZE[1] // 2
        self.card_rect = _button_rect(cx, cy + 10, cfg.WELCOME_BACK_CARD_WIDTH,
                                       cfg.WELCOME_BACK_CARD_HEIGHT)
        self.collect_rect = _button_rect(
            cx, self.card_rect.bottom + 60,
            cfg.WELCOME_BACK_BUTTON_WIDTH, cfg.WELCOME_BACK_BUTTON_HEIGHT)

    def hit_test(self, pos):
        return "collect" if self.collect_rect.collidepoint(pos) else None

    def draw(self, surface, credited, elapsed_seconds):
        surface.fill(cfg.BACKGROUND_BOTTOM)
        cx = cfg.WINDOW_SIZE[0] // 2

        draw_outlined_text(surface, "BEM-VINDO DE VOLTA!", self.title_font, cfg.HUD_COLOR,
                            midtop=(cx, self.card_rect.top - 90))

        away = _format_duration(elapsed_seconds)
        subtitle = self.subtitle_font.render(f"Tempo fora: {away}", True, cfg.HUD_DIM)
        surface.blit(subtitle, subtitle.get_rect(midtop=(cx, self.card_rect.top - 34)))

        draw_bevel_button(surface, self.card_rect, cfg.WELCOME_BACK_CARD_BG,
                           cfg.WELCOME_BACK_CARD_BG, outline=cfg.WELCOME_BACK_CARD_BORDER,
                           shadow_offset=0)

        if self._npc is not None:
            surface.blit(self._npc, self._npc.get_rect(midtop=(cx, self.card_rect.top + 12)))

        label = self.label_font.render("Aura produzida pelo modo NPC", True,
                                       cfg.COLLECTION_NAME_TEXT)
        surface.blit(label, label.get_rect(midtop=(cx, self.card_rect.top + 121)))
        draw_outlined_text(surface, f"+{format_count(credited)} aura", self.amount_font,
                            cfg.WELCOME_BACK_AMOUNT_COLOR,
                            center=(cx, self.card_rect.top + 177))

        mouse = pygame.mouse.get_pos()
        hover = self.collect_rect.collidepoint(mouse)
        bg = cfg.MENU_BUTTON_BG_HOVER if hover else cfg.WELCOME_BACK_BUTTON_BG
        draw_bevel_button(surface, self.collect_rect, bg, cfg.WELCOME_BACK_BUTTON_SHADOW)
        draw_outlined_text(surface, "COLETAR", self.button_font, (255, 255, 255),
                            center=self.collect_rect.center)
