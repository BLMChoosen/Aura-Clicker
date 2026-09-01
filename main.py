"""Aura Clicker -- click the six seven, farm aura.

    python main.py

A Cookie-Clicker-style incremental toy. Instead of a cookie you click the
"six seven" (6-7) -- the 2025 hand-gesture meme where two open palms bob up and
down like the pans of a scale. Here the two digits do exactly that, and every
click is a little bit of "aura farming".

Controls:  left click the button  (or press SPACE) to do the six seven.
           ESC quits.
"""
import pygame

import settings as cfg
from util import load_font, smoothstep, make_vertical_gradient
from effects import AuraGlow, GainText
from sixseven_button import SixSevenButton


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(cfg.WINDOW_SIZE)
        pygame.display.set_caption(cfg.WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        w, h = cfg.WINDOW_SIZE
        center = (w // 2, int(h * cfg.BUTTON_CENTER_Y))
        self.background = make_vertical_gradient(cfg.WINDOW_SIZE, cfg.BACKGROUND_TOP, cfg.BACKGROUND_BOTTOM)
        self.button = SixSevenButton(center)
        self.glow = AuraGlow(center)

        self.aura = 0
        self.aura_pop = 0.0
        self.gains = []
        self._gain_anchor = (center[0], center[1] - cfg.BUTTON_RADIUS - 10)
        self._pending_gain = 0
        self._gain_timer = 0.0

        self.aura_font = load_font(cfg.AURA_FONT_SIZE)
        self.label_font = load_font(cfg.LABEL_FONT_SIZE)
        self.gain_font = load_font(cfg.GAIN_TEXT_FONT_SIZE)

    # -- main loop ------------------------------------------------------
    def run(self):
        while self.running:
            dt = min(self.clock.tick(cfg.FPS) / 1000.0, 0.1)   # clamp long stalls
            self.handle_events()
            self.update(dt)
            self.draw()
            pygame.display.flip()
        pygame.quit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    self.do_click()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.button.contains(event.pos):
                    self.do_click()

    def do_click(self):
        self.aura += cfg.AURA_PER_CLICK
        self.aura_pop = 1.0
        self.button.click()
        # Fast clicks accumulate into one "+N" pop-up instead of an unreadable
        # stack (see _spawn_gains); the bob and the counter give the per-click kick.
        self._pending_gain += cfg.AURA_PER_CLICK

    # -- update -------------------------------------------------------
    def update(self, dt):
        self.button.update(dt, pygame.mouse.get_pos())
        self.glow.update(dt)
        self.aura_pop = max(0.0, self.aura_pop - dt / cfg.AURA_POP_DECAY_TIME)
        self._spawn_gains(dt)
        for g in self.gains:
            g.update(dt)
        self.gains = [g for g in self.gains if not g.done]

    def _spawn_gains(self, dt):
        self._gain_timer = max(0.0, self._gain_timer - dt)
        if self._pending_gain and self._gain_timer == 0.0:
            self.gains.append(GainText(self._gain_anchor, self._pending_gain, self.gain_font))
            self._pending_gain = 0
            self._gain_timer = cfg.GAIN_TEXT_INTERVAL

    # -- draw ---------------------------------------------------------
    def draw(self):
        s = self.screen
        s.blit(self.background, (0, 0))
        self.glow.draw(s, self.button.energy)
        self.button.draw(s)
        for g in self.gains:
            g.draw(s)
        self._draw_hud(s)

    def _draw_hud(self, s):
        w, h = cfg.WINDOW_SIZE

        label = self.label_font.render("AURA", True, cfg.HUD_DIM)
        s.blit(label, label.get_rect(midtop=(w // 2, 24)))

        num = self.aura_font.render(f"{self.aura:,}", True, cfg.HUD_COLOR)
        pop = 1.0 + cfg.AURA_POP_SCALE * smoothstep(self.aura_pop)
        if pop > 1.001:
            num = pygame.transform.rotozoom(num, 0.0, pop)
        s.blit(num, num.get_rect(midtop=(w // 2, 46)))

        hint = self.label_font.render("click the six seven  ·  farm aura", True, cfg.HUD_DIM)
        s.blit(hint, hint.get_rect(midbottom=(w // 2, h - 20)))


if __name__ == "__main__":
    Game().run()
