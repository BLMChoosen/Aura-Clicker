"""The 'in Ohio' special event system.

Controls Abacatudo spawning, the 2-minute 2x click buff timer, and the 3-5 minute
cooldown cycle between appearances.
"""
import random

import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.entities.abacatudo import Abacatudo


class OhioEvent:
    STATE_COOLDOWN = "cooldown"
    STATE_SPAWNED = "spawned"
    STATE_BUFF_ACTIVE = "buff_active"

    def __init__(self, initial_cooldown=None):
        self.state = self.STATE_COOLDOWN
        if initial_cooldown is not None:
            self.cooldown_timer = float(initial_cooldown)
        else:
            self.cooldown_timer = random.uniform(cfg.OHIO_COOLDOWN_MIN, cfg.OHIO_COOLDOWN_MAX)
        self.buff_timer = 0.0
        self.abacatudo = None

        self.on_buff_start = None
        self.on_buff_end = None
        self.on_click_callback = None

    @property
    def is_spawned(self):
        return self.state in (self.STATE_SPAWNED, self.STATE_BUFF_ACTIVE) and self.abacatudo is not None

    @property
    def is_buff_active(self):
        return self.state == self.STATE_BUFF_ACTIVE and self.buff_timer > 0.0

    @property
    def click_multiplier(self):
        return cfg.OHIO_CLICK_MULTIPLIER if self.is_buff_active else 1.0

    @property
    def buff_remaining(self):
        return max(0.0, self.buff_timer) if self.is_buff_active else 0.0

    @property
    def cooldown_remaining(self):
        return max(0.0, self.cooldown_timer) if self.state == self.STATE_COOLDOWN else 0.0

    @property
    def spawn_remaining(self):
        if self.state == self.STATE_SPAWNED and self.abacatudo is not None:
            return self.abacatudo.lifetime
        return 0.0

    def spawn(self, pos=None, velocity=None):
        """Force or trigger an Abacatudo spawn on screen."""
        self.abacatudo = Abacatudo(pos=pos, velocity=velocity)
        self.state = self.STATE_SPAWNED

    def trigger_buff(self):
        """Activate the 2-minute double clicks buff. Abacatudo stays on screen."""
        if self.abacatudo is None:
            self.abacatudo = Abacatudo()
        self.abacatudo.is_persistent = True
        self.state = self.STATE_BUFF_ACTIVE
        self.buff_timer = cfg.OHIO_BUFF_DURATION
        if callable(self.on_buff_start):
            self.on_buff_start()

    def contains(self, point):
        """Check if `point` clicks on Abacatudo while spawned."""
        if self.is_spawned:
            return self.abacatudo.contains(point)
        return False

    def on_click(self, point):
        """Handle click: if hits Abacatudo, triggers the buff and returns True."""
        if self.contains(point):
            if self.state == self.STATE_SPAWNED:
                self.trigger_buff()
            if callable(self.on_click_callback):
                self.on_click_callback()
            return True
        return False

    def _start_cooldown(self):
        self.state = self.STATE_COOLDOWN
        self.abacatudo = None
        self.buff_timer = 0.0
        self.cooldown_timer = random.uniform(cfg.OHIO_COOLDOWN_MIN, cfg.OHIO_COOLDOWN_MAX)

    def update(self, dt, bounds_rect=None):
        if bounds_rect is None:
            bounds_rect = pygame.Rect(0, 0, cfg.SCENE_WIDTH, cfg.WINDOW_SIZE[1])

        if self.state == self.STATE_COOLDOWN:
            self.cooldown_timer -= dt
            if self.cooldown_timer <= 0.0:
                self.spawn()

        elif self.state == self.STATE_SPAWNED:
            if self.abacatudo is not None:
                self.abacatudo.update(dt, bounds_rect)
                if self.abacatudo.is_expired:
                    self._start_cooldown()
            else:
                self._start_cooldown()

        elif self.state == self.STATE_BUFF_ACTIVE:
            if self.abacatudo is not None:
                self.abacatudo.update(dt, bounds_rect)
            self.buff_timer -= dt
            if self.buff_timer <= 0.0:
                if callable(self.on_buff_end):
                    self.on_buff_end()
                self._start_cooldown()

    def draw(self, surface):
        if self.is_spawned:
            self.abacatudo.draw(surface)

    def to_dict(self):
        return {
            "state": self.state,
            "cooldown_timer": self.cooldown_timer,
            "buff_timer": self.buff_timer,
        }

    def from_dict(self, data):
        if not data:
            return
        state = data.get("state", self.STATE_COOLDOWN)
        if state in (self.STATE_COOLDOWN, self.STATE_SPAWNED, self.STATE_BUFF_ACTIVE):
            self.state = state
        self.cooldown_timer = float(data.get("cooldown_timer", cfg.OHIO_COOLDOWN_MIN))
        self.buff_timer = float(data.get("buff_timer", 0.0))
        if self.state == self.STATE_SPAWNED:
            self.spawn()
        elif self.state == self.STATE_BUFF_ACTIVE:
            if self.buff_timer <= 0.0:
                self._start_cooldown()
            else:
                self.spawn()
                self.state = self.STATE_BUFF_ACTIVE
                if self.abacatudo is not None:
                    self.abacatudo.is_persistent = True
