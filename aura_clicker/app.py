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
from aura_clicker.systems import Economy, EgoPoses, Generators, Mewing, NpcMode, Phonks, save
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
        self.phonks = Phonks()
        self.ego_poses = EgoPoses()
        self.mewing = Mewing()
        self.npc_mode = NpcMode()
        self.hud = Hud()
        self.shop = Shop()
        self._save_timer = 0.0

        self._load_save()

    @property
    def aura(self):
        return self.economy.aura

    # -- persistence ------------------------------------------------------
    def _load_save(self):
        """Restore state from disk (if any) and credit NPC Mode offline
        earnings for the time the game was closed."""
        data = save.load(cfg.SAVE_PATH)
        if data is not None:
            self.economy.aura = data["aura"]
            self.generators.owned = list(data["generators_owned"])
            self.phonks.owned = list(data["phonks_owned"])
            self.ego_poses.owned = list(data["ego_poses_owned"])
            self.mewing.levels = list(data["mewing_levels"])
            self.npc_mode.tier = data["npc_mode_tier"]

        self.economy.recalculate(self.generators, self.mewing, self.phonks, self.ego_poses)

        if data is not None:
            credited = save.apply_offline_earnings(data, self.economy, self.npc_mode)
            if credited > 0:
                self.gains.add(credited)

    def _save(self):
        save.save(cfg.SAVE_PATH, self.economy, self.generators,
                   self.phonks, self.ego_poses, self.mewing, self.npc_mode)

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
                self.quit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.quit()
                elif event.key == pygame.K_SPACE:
                    self.do_click()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.button.contains(event.pos):
                    self.do_click()
                else:
                    tab = self.shop.tab_at(event.pos)
                    if tab is not None:
                        self.shop.active_tab = tab
                    else:
                        index = self.shop.index_at(event.pos)
                        if index is not None:
                            self.buy_active_tab(index)

    def quit(self):
        self._save()
        self.running = False

    def do_click(self):
        gain = self.economy.click()
        self.button.click()
        self.hud.bump()
        # Fast clicks accumulate into one "+N" pop-up (see GainEmitter); the bob
        # and the counter swell give the per-click kick.
        self.gains.add(gain)

    def buy_active_tab(self, index):
        """Attempt to buy row `index` of the shop's currently active tab."""
        tab = self.shop.active_tab
        if tab == 0:
            bought = self.generators.buy(index, self.economy)
        elif tab == 1:
            bought = self.phonks.buy(index, self.economy)
        elif tab == 2:
            bought = self.ego_poses.buy(index, self.economy)
        elif tab == 3:
            bought = self.mewing.buy(index, self.economy)
        else:
            bought = self.npc_mode.buy(self.economy)

        if bought:
            self.economy.recalculate(self.generators, self.mewing, self.phonks, self.ego_poses)
            self.shop.flash(index)

    # -- update -------------------------------------------------------
    def update(self, dt):
        self.economy.update(dt)
        self.button.update(dt, pygame.mouse.get_pos())
        self.glow.update(dt)
        self.gains.update(dt)
        self.hud.update(dt)
        self.shop.update(dt)

        self._save_timer += dt
        if self._save_timer >= cfg.SAVE_INTERVAL_SECONDS:
            self._save_timer = 0.0
            self._save()

    # -- draw ---------------------------------------------------------
    def draw(self):
        s = self.screen
        s.blit(self.background, (0, 0))
        self.glow.draw(s, self.button.energy)
        self.button.draw(s)
        self.gains.draw(s)
        self.hud.draw(s, self.economy.aura, self.economy.per_second)
        self.shop.draw(s, self.generators, self.economy,
                        self.phonks, self.ego_poses, self.mewing, self.npc_mode)
