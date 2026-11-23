"""The :class:`Game` -- window, main loop, input, and the wiring that connects
every subsystem. A small state machine drives which screen is active:

    menu -> slots -> welcome_back -> playing   (welcome_back only when NPC
     |  \\-> ranking                             Mode earned offline aura)
      \\-> settings

Controls while playing:  left click the button (or press SPACE) to do the six
seven.  ESC returns to the main menu (and saves). ESC at the main menu quits.
"""
import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.effects import AuraGlow, GainEmitter
from aura_clicker.entities import SixSevenButton
from aura_clicker.systems import (
    Achievements,
    Economy,
    EgoPoses,
    Generators,
    Mewing,
    NpcMode,
    OhioEvent,
    Phonks,
    Prestige,
    Stats,
    db,
)
from aura_clicker.systems.ego_poses import EGO_POSE_DEFS
from aura_clicker.systems.generators import GENERATOR_DEFS
from aura_clicker.systems.npc_mode import NPC_TIER_DEFS
from aura_clicker.systems.phonks import PHONK_DEFS
from aura_clicker.ui import (
    Collection,
    Hud,
    MainMenu,
    RankingMenu,
    SettingsMenu,
    Shop,
    SlotsMenu,
    WelcomeBackMenu,
)
from aura_clicker.ui.progress import ProgressPanel
from aura_clicker.ui.toast import AchievementToast
from aura_clicker.ui.widgets import draw_outlined_text
from aura_clicker.utils import (
    asset_path,
    clear_font_cache,
    make_rgb_gradient,
    make_vertical_gradient,
)
from aura_clicker.utils.assets import load_sprite


def _fit(values, size, fill):
    """Pad/truncate a saved list to `size` -- keeps an old save from crashing
    the game after a def table (e.g. PHONK_DEFS) gains or loses entries."""
    values = list(values)[:size]
    values += [fill] * (size - len(values))
    return values


class Game:
    def __init__(self):
        pygame.init()
        clear_font_cache()
        self.screen = pygame.display.set_mode(cfg.WINDOW_SIZE)
        pygame.display.set_caption(cfg.WINDOW_TITLE)
        self._icon = load_sprite("goat_icon.png", size=64)
        if self._icon is not None:
            pygame.display.set_icon(self._icon)
        self.clock = pygame.time.Clock()
        self.running = True

        self.db_path = cfg.DB_PATH
        self.state = "menu"          # menu | slots | settings | ranking | welcome_back | playing
        self.active_slot = None
        self._slots_cache = {}
        self._welcome_back = None    # {"credited": int, "elapsed": float} or None
        self._current_phonk_file = None
        self._rgb_time = 0.0
        self._preview_timer = 0.0
        self._splash_timer = 0.0
        self._splash_goat = load_sprite("goat_icon.png", size=206)
        self._pose_portraits = [
            load_sprite("ego_poses", pose.id + ".png", size=100) for pose in EGO_POSE_DEFS
        ]

        self.music_volume = db.get_setting_float(
            self.db_path, "music_volume", cfg.DEFAULT_MUSIC_VOLUME)
        self.sfx_volume = db.get_setting_float(
            self.db_path, "sfx_volume", cfg.DEFAULT_SFX_VOLUME)
        self.set_music_volume(self.music_volume)

        # -- menu screens -----------------------------------------------
        self.main_menu = MainMenu()
        self.slots_menu = SlotsMenu()
        self.settings_menu = SettingsMenu()
        self.ranking_menu = RankingMenu()
        self.welcome_back_menu = WelcomeBackMenu()

        # -- scene --------------------------------------------------------
        h = cfg.WINDOW_SIZE[1]
        self._button_center = (cfg.SCENE_WIDTH // 2, int(h * cfg.BUTTON_CENTER_Y))
        self.background = make_vertical_gradient(cfg.WINDOW_SIZE, cfg.BACKGROUND_TOP,
                                                 cfg.BACKGROUND_BOTTOM)
        self._ohio_background = pygame.Surface((cfg.SCENE_WIDTH, h), depth=32)
        self.hud = Hud()
        self.collection = Collection()
        self.shop = Shop()
        self.progress = ProgressPanel()

        self._build_gameplay_systems()

    # -- gameplay lifecycle -------------------------------------------------
    def _build_gameplay_systems(self):
        """(Re)create every per-run system fresh (aura=0, nothing owned).
        Called once at startup and again each time a slot is entered, so
        switching slots never leaks state from a previous run."""
        center = self._button_center
        self.button = SixSevenButton(center)
        self.glow = AuraGlow(center)
        self.gains = GainEmitter((center[0], center[1] - cfg.BUTTON_RADIUS - 10))

        self.stats = Stats()
        self.prestige = Prestige()
        self.achievements = Achievements()
        self.economy = Economy(stats=self.stats)
        self.generators = Generators()
        self.phonks = Phonks()
        self.ego_poses = EgoPoses()
        self.mewing = Mewing()
        self.npc_mode = NpcMode()
        self.ohio_event = OhioEvent()
        self.ohio_event.on_buff_start = self._on_ohio_buff_start
        self.ohio_event.on_buff_end = self._on_ohio_buff_end
        self.ohio_event.on_click_callback = self._on_ohio_click
        self.shop.reset()
        self.collection.reset()
        self.progress.open = False
        self.progress.scroll = 0
        self.toast = AchievementToast()
        self._save_timer = 0.0
        self._achievement_timer = 0.0
        self._ascension_timer = 0.0
        self._preview_timer = 0.0
        self._current_phonk_file = None
        self._rgb_time = 0.0
        self.button.rainbow = self.prestige.is_goat

    @property
    def aura(self):
        return self.economy.aura

    def _refresh_slots(self):
        self._slots_cache = db.list_slots(self.db_path)

    def start_slot(self, slot_id, is_new):
        """Enter gameplay on `slot_id`. `is_new` skips loading (fresh save)."""
        self.active_slot = slot_id
        self._build_gameplay_systems()
        self._welcome_back = None
        if not is_new:
            self._load_slot(slot_id)
        self.economy.recalculate(self.generators, self.mewing, self.phonks, self.ego_poses, self.prestige)
        self.button.rainbow = self.prestige.is_goat
        self._check_achievements()
        self.state = "welcome_back" if self._welcome_back else "playing"

    def exit_to_menu(self):
        if self.state == "playing":
            self._save()
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
        self.active_slot = None
        self._refresh_slots()
        self.state = "menu"

    # -- persistence ------------------------------------------------------
    def _load_slot(self, slot_id):
        """Restore state from the DB and credit NPC Mode offline earnings for
        the time the game was closed."""
        data = db.load_slot(self.db_path, slot_id)
        if data is None:
            return

        self.economy.aura = data["aura"]
        self.generators.owned = _fit(data["generators_owned"], len(GENERATOR_DEFS), 0)
        self.phonks.owned = _fit(data["phonks_owned"], len(PHONK_DEFS), False)
        self.ego_poses.owned = _fit(data["ego_poses_owned"], len(EGO_POSE_DEFS), False)
        self.ego_poses.equipped = next(
            (i for i, pose in enumerate(EGO_POSE_DEFS)
             if self.ego_poses.owned[i] and pose.id == data.get("equipped_pose")),
            None,
        )
        self.mewing.levels = _fit(data["mewing_levels"], len(GENERATOR_DEFS), 0)
        self.npc_mode.tier = max(0, min(data["npc_mode_tier"], len(NPC_TIER_DEFS)))

        # Lifetime stats & prestige
        self.stats.total_clicks = data.get("total_clicks", 0)
        self.stats.total_aura_earned = data.get("total_aura_earned", self.economy.aura)
        self.stats.time_played_seconds = data.get("time_played_seconds", 0.0)
        self.prestige = Prestige(data.get("prestige_tier", 0))
        self.achievements = Achievements(data.get("achievements", []))
        self.button.rainbow = self.prestige.is_goat

        buff_rem = data.get("ohio_buff_remaining", 0.0)
        cd_rem = data.get("ohio_cooldown_remaining", 0.0)
        spawn_remaining = data.get("ohio_spawn_remaining", 0.0)
        if buff_rem > 0:
            self.ohio_event.spawn()
            self.ohio_event.state = OhioEvent.STATE_BUFF_ACTIVE
            self.ohio_event.buff_timer = buff_rem
            if self.ohio_event.abacatudo is not None:
                self.ohio_event.abacatudo.is_persistent = True
            self._on_ohio_buff_start()
        elif spawn_remaining > 0:
            self.ohio_event.spawn()
            self.ohio_event.abacatudo.lifetime = min(spawn_remaining, cfg.OHIO_SPAWN_LIFETIME)
        else:
            self.ohio_event.state = OhioEvent.STATE_COOLDOWN
            self.ohio_event.cooldown_timer = cd_rem if cd_rem > 0 else cfg.OHIO_COOLDOWN_MIN

        credited, elapsed = db.apply_offline_earnings(data, self.economy, self.npc_mode, self.stats)
        if credited > 0:
            self.gains.add(credited)
            self._welcome_back = {"credited": credited, "elapsed": elapsed}

        # Older saves used the highest owned track as their playback default.
        owned_indices = [i for i, on in enumerate(self.phonks.owned) if on]
        if owned_indices:
            selected = next((i for i in owned_indices
                             if PHONK_DEFS[i].id == data.get("selected_phonk")), owned_indices[-1])
            self._select_phonk(selected)

    def _save(self):
        if self.active_slot is None:
            return
        db.save_slot(
            self.db_path,
            self.active_slot,
            self.economy,
            self.generators,
            self.phonks,
            self.ego_poses,
            self.mewing,
            self.npc_mode,
            self.ohio_event,
            self.stats,
            self.prestige,
            self.achievements,
        )

    def _persist_settings(self):
        db.set_setting(self.db_path, "music_volume", self.music_volume)
        db.set_setting(self.db_path, "sfx_volume", self.sfx_volume)

    def set_music_volume(self, value):
        self.music_volume = value
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(value)

    def set_sfx_volume(self, value):
        self.sfx_volume = value

    def _on_ohio_click(self):
        self.hud.bump()

    def _on_ohio_buff_start(self):
        self._preview_timer = 0.0
        self.shop.preview_index = None
        self._play_music(cfg.OHIO_MUSIC_FILE)
        self.achievements.unlock("ohio_member")
        self._check_achievements()

    def _on_ohio_buff_end(self):
        self._resume_phonk()

    def _resume_phonk(self):
        self._preview_timer = 0.0
        self.shop.preview_index = None
        if self._current_phonk_file:
            self._play_music(self._current_phonk_file)
        elif pygame.mixer.get_init():
            pygame.mixer.music.stop()

    def _play_music(self, filename, loops=-1):
        try:
            pygame.mixer.music.load(asset_path("sounds", "Musics", filename))
            pygame.mixer.music.set_volume(self.music_volume)
            pygame.mixer.music.play(loops=loops)
        except pygame.error:
            return False
        return True

    def _play_phonk(self, filename):
        """Start `filename` (under assets/sounds/Musics/) looping forever.
        Silently no-ops if audio isn't available or the file can't be
        decoded -- missing music should never crash the game."""
        self._current_phonk_file = filename
        if not self.ohio_event.is_buff_active:
            self._play_music(filename)

    def _select_phonk(self, index):
        self.phonks.selected = index
        self._preview_timer = 0.0
        self.shop.preview_index = None
        self._play_phonk(PHONK_DEFS[index].file)

    def _preview_phonk(self, index):
        if self.ohio_event.is_buff_active:
            return
        if self.shop.preview_index == index:
            self._resume_phonk()
        elif self._play_music(PHONK_DEFS[index].file, loops=0):
            self.shop.preview_index = index
            self._preview_timer = 8.0

    def _check_achievements(self):
        """Evaluate achievement conditions and trigger toasts for newly unlocked ones."""
        self.achievements.check_all(
            self.stats, self.economy, self.generators, self.prestige, self.ohio_event
        )
        while (ach := self.achievements.pop_recent()) is not None:
            self.toast.show(ach)

    # -- main loop ------------------------------------------------------
    def run(self):
        self._splash_timer = 1.5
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
            elif self._splash_timer > 0:
                if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    self._splash_timer = 0.0
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._handle_escape()
                elif event.key == pygame.K_SPACE and self._can_click():
                    self.do_click()
                elif event.key in (pygame.K_UP, pygame.K_DOWN) and self.progress.open:
                    self.progress.scroll_by(-1 if event.key == pygame.K_UP else 1)
                elif (event.key in (pygame.K_o, pygame.K_a) and self._can_click()
                      and not self.ohio_event.is_buff_active):
                    self.ohio_event.spawn()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_click(event.pos)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if self.state == "settings":
                    self.settings_menu.handle_mouse_up()
                    self._persist_settings()
            elif event.type == pygame.MOUSEMOTION:
                if self.state == "settings" and self.settings_menu.dragging:
                    value = self.settings_menu.drag_value(event.pos[0])
                    if self.settings_menu.dragging == "music":
                        self.set_music_volume(value)
                    else:
                        self.set_sfx_volume(value)
            elif event.type == pygame.MOUSEWHEEL and self.state == "playing":
                mx = pygame.mouse.get_pos()[0]
                if self.progress.open:
                    self.progress.scroll_by(-event.y)
                elif mx >= cfg.SHOP_PANEL_X:
                    self.shop.scroll_by(-event.y * cfg.SHOP_SCROLL_STEP)
                elif mx >= cfg.COLLECTION_PANEL_X:
                    self.collection.scroll_by(-event.y * cfg.COLLECTION_SCROLL_STEP)

    def _handle_escape(self):
        if self.state == "playing":
            if self.progress.open:
                self.progress.open = False
            elif self._ascension_timer > 0:
                self._ascension_timer = 0
            else:
                self.exit_to_menu()
        elif self.state == "welcome_back":
            self._collect_welcome_back()
        elif self.state == "menu":
            self.quit()
        else:
            self.state = "menu"

    def _handle_click(self, pos):
        if self.state == "menu":
            action = self.main_menu.action_at(pos)
            if action == "play":
                self._refresh_slots()
                self.state = "slots"
            elif action == "ranking":
                self.state = "ranking"
            elif action == "settings":
                self.state = "settings"
            elif action == "quit":
                self.quit()
        elif self.state == "slots":
            kind, slot_id = self.slots_menu.hit_test(pos, self._slots_cache)
            if kind == "back":
                self.state = "menu"
            elif kind == "new":
                self.start_slot(slot_id, is_new=True)
            elif kind == "continue":
                self.start_slot(slot_id, is_new=False)
            elif kind == "delete":
                db.delete_slot(self.db_path, slot_id)
                self._refresh_slots()
        elif self.state == "settings":
            kind, _name, _value = self.settings_menu.handle_mouse_down(pos)
            if kind == "back":
                self._persist_settings()
                self.state = "menu"
        elif self.state == "ranking":
            if self.ranking_menu.hit_test(pos) == "back":
                self.state = "menu"
        elif self.state == "welcome_back":
            if self.welcome_back_menu.hit_test(pos) == "collect":
                self._collect_welcome_back()
        elif self.state == "playing":
            if self.progress.open:
                if self.progress.close.collidepoint(pos):
                    self.progress.open = False
                return
            if self._ascension_timer > 0:
                return
            if self.progress.button.collidepoint(pos):
                self.progress.open = True
                return
            if self.ohio_event.contains(pos) and self.ohio_event.on_click(pos):
                if self.ohio_event.is_buff_active:
                    self.do_click(pos)
                return
            if self.button.contains(pos):
                self.do_click(pos)
            else:
                tab = self.shop.tab_at(pos)
                if tab is not None:
                    if tab != 1 and self.shop.preview_index is not None:
                        self._resume_phonk()
                    self.shop.active_tab = tab
                else:
                    index = self.shop.index_at(pos)
                    if index is not None:
                        if self.shop.active_tab == 1 and self.shop.preview_rect(index).collidepoint(pos):
                            self._preview_phonk(index)
                        else:
                            self.buy_active_tab(index)

    def _collect_welcome_back(self):
        self._welcome_back = None
        self.state = "playing"
        self._save()

    def quit(self):
        if self.state in ("playing", "welcome_back"):
            self._save()
        self.running = False

    def do_click(self, pos=None):
        if pos is None and pygame.mouse.get_focused():
            m_pos = pygame.mouse.get_pos()
            if 0 <= m_pos[0] < cfg.SCENE_WIDTH and 0 <= m_pos[1] < cfg.WINDOW_SIZE[1]:
                pos = m_pos
        gain = self.economy.click(multiplier=self.ohio_event.click_multiplier)
        self.button.click()
        self.hud.bump()
        # Fast clicks accumulate into one "+N" pop-up (see GainEmitter); the bob
        # and the counter swell give the per-click kick.
        self.gains.add(gain, pos=pos)
        self._check_achievements()

    def _can_click(self):
        return self.state == "playing" and not self.progress.open and self._ascension_timer <= 0

    def buy_active_tab(self, index):
        """Attempt to buy row `index` of the shop's currently active tab."""
        tab = self.shop.active_tab
        if tab == 0:
            bought = self.generators.buy(index, self.economy)
        elif tab == 1:
            if self.phonks.owned[index]:
                self._select_phonk(index)
                return
            bought = self.phonks.buy(index, self.economy)
        elif tab == 2:
            if self.ego_poses.owned[index]:
                equipped = self.ego_poses.equipped
                self.ego_poses.equipped = None if equipped == index else index
                return
            bought = self.ego_poses.buy(index, self.economy)
            if bought:
                self.ego_poses.equipped = index
        elif tab == 3:
            bought = self.mewing.buy(index, self.economy)
        elif tab == 4:
            bought = self.npc_mode.buy(self.economy)
        elif tab == 5:
            # Prestige tab: index 3 is the "Ascend / Soft Reset" button
            if index == 3:
                bought = self.prestige.soft_reset(self.economy, self.generators, force=False)
                if bought:
                    self.button.rainbow = self.prestige.is_goat
                    self.hud.bump()
                    self._ascension_timer = 1.8
            else:
                bought = False
        else:
            bought = False

        if bought:
            self.economy.recalculate(self.generators, self.mewing, self.phonks, self.ego_poses, self.prestige)
            self.shop.flash(index)
            if tab == 1:
                self._select_phonk(index)
            self._check_achievements()
            if tab == 5:
                self._save()

    # -- update -------------------------------------------------------
    def update(self, dt):
        self._splash_timer = max(0.0, self._splash_timer - dt)
        if self.state != "playing":
            return

        self._ascension_timer = max(0.0, self._ascension_timer - dt)
        if self._preview_timer > 0:
            self._preview_timer -= dt
            if self._preview_timer <= 0:
                self._resume_phonk()
        if self.ohio_event.is_buff_active:
            self._rgb_time += dt
        self.ohio_event.update(dt)
        self.stats.update(dt)
        self.economy.update(dt)
        self.button.update(dt, pygame.mouse.get_pos())
        self.glow.update(dt)
        self.gains.update(dt)
        self.hud.update(dt)
        self.shop.update(dt)
        self.collection.update(dt)
        if not self.progress.open and self._ascension_timer <= 0:
            self.toast.update(dt)

        self._achievement_timer += dt
        if self._achievement_timer >= 0.25:
            self._achievement_timer %= 0.25
            self._check_achievements()

        self._save_timer += dt
        if self._save_timer >= cfg.SAVE_INTERVAL_SECONDS:
            self._save_timer = 0.0
            self._save()

    # -- draw ---------------------------------------------------------
    def draw(self):
        s = self.screen
        if self._splash_timer > 0:
            s.blit(make_rgb_gradient(cfg.WINDOW_SIZE, 1.5 - self._splash_timer), (0, 0))
            cx, cy = s.get_rect().center
            if self._splash_goat is not None:
                s.blit(self._splash_goat, self._splash_goat.get_rect(center=(cx, cy - 55)))
            draw_outlined_text(s, cfg.WINDOW_TITLE.upper(), self.main_menu.title_font,
                               cfg.HUD_COLOR, center=(cx, cy + 90))
        elif self.state == "menu":
            self.main_menu.draw(s)
        elif self.state == "slots":
            self.slots_menu.draw(s, self._slots_cache)
        elif self.state == "settings":
            self.settings_menu.draw(s, self.music_volume, self.sfx_volume)
        elif self.state == "ranking":
            self.ranking_menu.draw(s)
        elif self.state == "welcome_back":
            self.welcome_back_menu.draw(s, self._welcome_back["credited"],
                                         self._welcome_back["elapsed"])
        elif self.state == "playing":
            if self.ohio_event.is_buff_active:
                s.blit(make_rgb_gradient(self._ohio_background.get_size(), self._rgb_time,
                                         dest=self._ohio_background), (0, 0))
            else:
                s.blit(self.background, (0, 0))
            self.glow.draw(s, self.button.energy)
            self.button.draw(s)
            if self.ego_poses.equipped is not None:
                portrait = self._pose_portraits[self.ego_poses.equipped]
                if portrait is not None:
                    s.blit(portrait, portrait.get_rect(bottomright=(cfg.SCENE_WIDTH - 18, 612)))
            self.ohio_event.draw(s)
            self.gains.draw(s)
            self.hud.draw(s, self.economy.aura, self.economy.per_second,
                           ohio_buff_remaining=self.ohio_event.buff_remaining,
                           prestige=self.prestige)
            self.collection.draw(s, self.generators)
            self.shop.draw(s, self.generators, self.economy,
                            self.phonks, self.ego_poses, self.mewing, self.npc_mode,
                            self.prestige, self.stats)
            self.progress.draw_button(s)
            if self.progress.open:
                self.progress.draw(s, self.stats, self.achievements)
            elif self._ascension_timer > 0:
                self.progress.draw_ascension(s, self.prestige, self._ascension_timer)
            else:
                self.toast.draw(s)
