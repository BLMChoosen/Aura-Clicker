"""The :class:`Game` -- window, main loop, input, and the wiring that connects
every subsystem. Deliberately thin: each concern lives in its own module and
this class just advances and draws them in order.

Controls:  left click the button  (or press SPACE) to do the six seven.
           ESC quits.
"""
import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.effects import AuraGlow, GainEmitter
from aura_clicker.entities import SixSevenButton
from aura_clicker.systems import Economy, Generators
from aura_clicker.ui import Hud, Shop
from aura_clicker.utils import make_vertical_gradient


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(cfg.WINDOW_SIZE)
        pygame.display.set_caption(cfg.WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        h = cfg.WINDOW_SIZE[1]
        center = (cfg.SCENE_WIDTH // 2, int(h * cfg.BUTTON_CENTER_Y))

        # -- scene ----------------------------------------------------------
        self.background = make_vertical_gradient(cfg.WINDOW_SIZE, cfg.BACKGROUND_TOP,
                                                 cfg.BACKGROUND_BOTTOM)
        self.button = SixSevenButton(center)
        self.glow = AuraGlow(center)
        self.gains = GainEmitter((center[0], center[1] - cfg.BUTTON_RADIUS - 10))

        # -- systems + overlay -------------------------------------------
        self.economy = Economy()
        self.generators = Generators()
        self.hud = Hud()
        self.shop = Shop()

    @property
    def aura(self):
        return self.economy.aura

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
                else:
                    index = self.shop.index_at(event.pos)
                    if index is not None:
                        self.buy_generator(index)

    def do_click(self):
        gain = self.economy.click()
        self.button.click()
        self.hud.bump()
        # Fast clicks accumulate into one "+N" pop-up (see GainEmitter); the bob
        # and the counter swell give the per-click kick.
        self.gains.add(gain)

    def buy_generator(self, index):
        if self.generators.buy(index, self.economy):
            self.shop.flash(index)

    # -- update -------------------------------------------------------
    def update(self, dt):
        self.economy.update(dt)
        self.button.update(dt, pygame.mouse.get_pos())
        self.glow.update(dt)
        self.gains.update(dt)
        self.hud.update(dt)
        self.shop.update(dt)

    # -- draw ---------------------------------------------------------
    def draw(self):
        s = self.screen
        s.blit(self.background, (0, 0))
        self.glow.draw(s, self.button.energy)
        self.button.draw(s)
        self.gains.draw(s)
        self.hud.draw(s, self.economy.aura, self.economy.per_second)
        self.shop.draw(s, self.generators, self.economy)
