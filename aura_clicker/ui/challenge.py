"""PyGame screens for challenge setup, the two phases, and the result."""
from math import ceil

import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.entities.sixseven_button import SixSevenButton
from aura_clicker.systems.challenge import ARENA, DIFFICULTIES, FARM_GENERATORS
from aura_clicker.ui.widgets import draw_bevel_button, draw_outlined_text, fit_text
from aura_clicker.utils import load_font, make_rgb_gradient
from aura_clicker.utils.assets import load_sprite


class ChallengeScreen:
    back = pygame.Rect(28, 28, 122, 44)
    start = pygame.Rect(465, 480, 310, 54)
    name_box = pygame.Rect(377, 162, 486, 52)
    choices = tuple(pygame.Rect(244 + i * 256, 268, 240, 130) for i in range(3))
    proceed = pygame.Rect(460, 420, 320, 54)
    retry = pygame.Rect(460, 487, 320, 48)
    rows = tuple(pygame.Rect(804, 292 + i * 81, 368, 65) for i in range(len(FARM_GENERATORS)))

    def __init__(self):
        self.title = load_font(38)
        self.heading = load_font(25)
        self.label = load_font(19)
        self.small = load_font(15)
        self.button = SixSevenButton((cfg.SCENE_WIDTH // 2, 354))
        self.rainbow = pygame.Surface(cfg.WINDOW_SIZE, depth=32)
        self.cursor = pygame.Vector2(ARENA.center)
        self.show_cursor = False
        self.elapsed = 0.0
        self.avocado = load_sprite("abacatudo_pixel.png", size=65)
        self.trap = load_sprite("brainrots", "bobrito_bandito.png", size=47)
        self.guide = load_sprite("goat_icon.png", size=102)
        self.sprites = [
            load_sprite("brainrots", item.id + ".png", size=49)
            for item in FARM_GENERATORS
        ]

    def reset(self):
        self.button = SixSevenButton((cfg.SCENE_WIDTH // 2, 354))
        self.cursor.update(ARENA.center)
        self.show_cursor = False
        self.elapsed = 0.0

    def update(self, dt, phase):
        self.elapsed += dt
        if phase == "farm":
            self.button.update(dt, pygame.mouse.get_pos())
        elif phase == "ohio":
            pressed = pygame.key.get_pressed()
            direction = pygame.Vector2(pressed[pygame.K_RIGHT] - pressed[pygame.K_LEFT],
                                       pressed[pygame.K_DOWN] - pressed[pygame.K_UP])
            if direction:
                self.show_cursor = True
                self.cursor += direction.normalize() * (650 * dt)
                self.cursor.x = max(ARENA.left, min(ARENA.right - 1, self.cursor.x))
                self.cursor.y = max(ARENA.top, min(ARENA.bottom - 1, self.cursor.y))

    def _text(self, surface, text, font, color=cfg.HUD_COLOR, **position):
        rendered = font.render(text, True, color)
        surface.blit(rendered, rendered.get_rect(**position))

    def _action(self, surface, rect, label, enabled=True):
        hover = rect.collidepoint(pygame.mouse.get_pos())
        if enabled:
            bg = cfg.MENU_BUTTON_BG_HOVER if hover else cfg.ACCENT_PURPLE
        else:
            bg = cfg.PANEL_BG_DARK_ALT
        draw_bevel_button(surface, rect, bg, cfg.ACCENT_PURPLE_SHADOW)
        draw_outlined_text(surface, label, self.label, cfg.HUD_COLOR, center=rect.center)

    def draw_setup(self, surface, name, difficulty, message):
        surface.fill(cfg.PANEL_BG_DARK)
        self._action(surface, self.back, "Voltar")
        self._text(surface, "Desafio T2", self.title, midtop=(620, 52))
        self._text(surface, "Nome do jogador", self.label, bottomleft=(377, 154))
        pygame.draw.rect(surface, cfg.PANEL_BG_DARK_ALT, self.name_box, border_radius=9)
        pygame.draw.rect(surface, cfg.PANEL_BORDER, self.name_box, 2, border_radius=9)
        display_name = fit_text(self.heading, name, self.name_box.width - 34)
        self._text(surface, display_name or "Digite seu nome", self.heading,
                   cfg.HUD_COLOR if name else cfg.COLLECTION_NAME_TEXT, midleft=(394, 188))
        self._text(surface, "Dificuldade", self.label, bottomleft=(244, 254))
        for preset, card in zip(DIFFICULTIES, self.choices):
            selected = preset == difficulty
            pygame.draw.rect(surface, cfg.PANEL_BG_DARK_ALT, card, border_radius=10)
            border = cfg.ACCENT_YELLOW if selected else cfg.PANEL_BORDER
            pygame.draw.rect(surface, border, card, 3 if selected else 1, border_radius=10)
            self._text(surface, preset.label, self.heading, border, midtop=(card.centerx, 280))
            self._text(surface, f"{preset.aura} aura  ·  {preset.farm_seconds} s", self.small,
                       midtop=(card.centerx, 320))
            self._text(surface, f"Ohio: {preset.hits} acertos  ·  {preset.ohio_seconds} s",
                       self.small, midtop=(card.centerx, 343))
            speed = f"{preset.speed:g}".replace(".", ",")
            self._text(surface, f"{preset.obstacles} obst.  ·  {speed}× velocidade",
                       self.small, midtop=(card.centerx, 368))
        self._action(surface, self.start, "Iniciar desafio", bool(name.strip()))
        if message:
            self._text(surface, message, self.label, cfg.ACCENT_YELLOW, midtop=(620, 548))

    def _status_bar(self, surface, heading, challenge, maximum):
        card = pygame.Rect(64, 24, cfg.WINDOW_SIZE[0] - 128, 85)
        pygame.draw.rect(surface, cfg.PANEL_BG_DARK, card, border_radius=15)
        self._text(surface, heading, self.heading, topleft=(88, 37))
        self._text(surface, challenge.difficulty.label, self.label, cfg.ACCENT_YELLOW,
                   topleft=(89, 71))
        seconds = ceil(challenge.remaining)
        self._text(surface, f"{seconds} s", self.heading, topright=(card.right - 25, 37))
        bar = pygame.Rect(card.right - 253, 77, 225, 7)
        pygame.draw.rect(surface, cfg.PANEL_BG_DARK_ALT, bar, border_radius=3)
        fill = bar.copy()
        fill.width = round(bar.width * challenge.remaining / maximum)
        color = cfg.ACCENT_RED if seconds <= 10 else cfg.ACCENT_YELLOW
        pygame.draw.rect(surface, color, fill, border_radius=3)

    def draw(self, surface, challenge, background, record_status, record_saved):
        phase = challenge.phase
        if phase == "farm":
            self._draw_farm(surface, challenge, background)
        elif phase == "ohio":
            self._draw_ohio(surface, challenge)
        else:
            self._draw_transition(surface, challenge, record_status, record_saved)

    def _draw_farm(self, surface, challenge, background):
        surface.blit(background, (0, 0))
        self._status_bar(surface, "Fase 1 · Fazenda de Aura", challenge,
                         challenge.difficulty.farm_seconds)
        self.button.draw(surface)
        self._text(surface, "Clique no 6-7 ou pressione espaço", self.label, cfg.HUD_DIM,
                   midtop=(360, 548))

        card = pygame.Rect(776, 145, 424, 365)
        pygame.draw.rect(surface, cfg.PANEL_BG_DARK, card, border_radius=13)
        pygame.draw.rect(surface, cfg.PANEL_BORDER, card, 2, border_radius=13)
        earned = challenge.stats.total_aura_earned
        self._text(surface, f"Aura produzida  {earned} / {challenge.difficulty.aura}", self.heading,
                   midtop=(card.centerx, 171))
        self._text(surface, f"Saldo  {challenge.economy.aura}   ·   +{challenge.economy.per_second:g}/s",
                   self.label, cfg.COLLECTION_NAME_TEXT, midtop=(card.centerx, 215))
        self._text(surface, "Comprar brainrots", self.label, topleft=(804, 259))
        for i, row in enumerate(self.rows):
            item = FARM_GENERATORS[i]
            cost = challenge.generators.cost(i)
            owned = challenge.generators.owned[i]
            affordable = cost <= challenge.economy.aura
            color = cfg.SHOP_ROW_AFFORDABLE_BG if affordable else cfg.SHOP_ROW_UNAFFORDABLE_BG
            draw_bevel_button(surface, row, color, cfg.SHOP_ROW_AFFORDABLE_SHADOW)
            sprite = self.sprites[i]
            if sprite is not None:
                surface.blit(sprite, sprite.get_rect(midleft=(row.x + 10, row.centery)))
            self._text(surface, f"{item.name} ×{owned}", self.label, topleft=(row.x + 65, row.y + 9))
            self._text(surface, f"{cost} aura   ·   +{item.yield_per_unit:g}/s", self.small,
                       cfg.COLLECTION_NAME_TEXT, topleft=(row.x + 65, row.y + 34))

    def _draw_ohio(self, surface, challenge):
        surface.blit(make_rgb_gradient(cfg.WINDOW_SIZE, self.elapsed, dest=self.rainbow), (0, 0))
        self._status_bar(surface, "Fase 2 · Caos em Ohio", challenge,
                         challenge.difficulty.ohio_seconds)
        pygame.draw.rect(surface, cfg.PANEL_BG_DARK, ARENA, border_radius=13)
        pygame.draw.rect(surface, cfg.PANEL_BORDER, ARENA, 2, border_radius=13)
        for obstacle in challenge.obstacles:
            x, y = obstacle.rect.center
            points = [(x, y - 34), (x + 34, y), (x, y + 34), (x - 34, y)]
            pygame.draw.polygon(surface, cfg.ACCENT_RED_SHADOW, points)
            pygame.draw.polygon(surface, cfg.ACCENT_RED, points, 3)
            if self.trap is not None:
                surface.blit(self.trap, self.trap.get_rect(center=(x, y)))
            self._text(surface, "×", self.small, cfg.HUD_COLOR, center=(x + 27, y - 24))
        center = challenge.target.rect.center
        pygame.draw.circle(surface, cfg.ACCENT_GREEN_SHADOW, center, challenge.target.radius)
        pygame.draw.circle(surface, cfg.ACCENT_GREEN, center, challenge.target.radius, 3)
        if self.avocado is not None:
            surface.blit(self.avocado, self.avocado.get_rect(center=center))
        else:
            self._text(surface, "ALVO", self.label, center=center)
        if self.show_cursor:
            pygame.draw.circle(surface, cfg.HUD_COLOR, self.cursor, 12, 2)
            pygame.draw.circle(surface, cfg.OUTLINE_COLOR, self.cursor, 9, 2)
        draw_outlined_text(surface, f"Acertos  {challenge.hits} / {challenge.difficulty.hits}",
                           self.heading, cfg.HUD_COLOR, midtop=(620, 551))
        draw_outlined_text(surface, "Clique no Abacatudo   ·   Setas + espaço para mirar e acertar",
                           self.label, cfg.HUD_COLOR, midtop=(620, 592))
        if challenge.feedback_time > 0:
            feedback = "Acertou!" if challenge.feedback == "hit" else "Errou! −2 s"
            color = cfg.ACCENT_GREEN if challenge.feedback == "hit" else cfg.ACCENT_RED
            draw_outlined_text(surface, feedback, self.label, color, center=(620, 66))

    def _draw_transition(self, surface, challenge, record_status, record_saved):
        surface.fill(cfg.PANEL_BG_DARK)
        center = cfg.WINDOW_SIZE[0] // 2
        if self.guide is not None:
            surface.blit(self.guide, self.guide.get_rect(midtop=(center, 85)))
        if challenge.phase == "briefing":
            title = "Fase 2 · Caos em Ohio"
            detail = f"Acerte {challenge.difficulty.hits} Abacatudos em {challenge.difficulty.ohio_seconds} s."
            note = "Clique no alvo verde. Evite os losangos vermelhos. Erros custam 2 s."
            label = "Entrar em Ohio"
        elif challenge.phase == "won":
            title = "Desafio concluído!"
            detail = f"{challenge.score:,} pontos  ·  {challenge.difficulty.label}"
            note = record_status
            label = "Ver ranking"
        else:
            title = "Tempo esgotado"
            detail = "A rodada terminou antes de completar o objetivo."
            note = "Tente novamente com a mesma dificuldade."
            label = "Jogar de novo"
        self._text(surface, title, self.title, midtop=(center, 206))
        self._text(surface, detail, self.heading, midtop=(center, 276))
        self._text(surface, note, self.label, cfg.COLLECTION_NAME_TEXT, midtop=(center, 326))
        self._action(surface, self.proceed, label)
        if challenge.phase == "won" and not record_saved:
            self._action(surface, self.retry, "Tentar salvar de novo")
        self._action(surface, self.back, "Menu")
