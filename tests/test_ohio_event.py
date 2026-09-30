"""Tests for the 'in Ohio' special event (Abacatudo spawn, 2x click buff, and cooldown)."""
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame

pygame.init()

from aura_clicker.app import Game
from aura_clicker.config import settings as cfg
from aura_clicker.entities.abacatudo import Abacatudo
from aura_clicker.systems.economy import Economy
from aura_clicker.systems.ohio_event import OhioEvent
from aura_clicker.ui.hud import Hud
from aura_clicker.utils import clear_font_cache
from tests.test_smoke import temp_db_path


def test_abacatudo_movement_and_hit_test():
    clear_font_cache()
    surf = pygame.Surface(cfg.WINDOW_SIZE)
    abacate = Abacatudo(pos=(150, 200), velocity=(100, 50))
    assert abacate.contains((150, 200))
    assert abacate.contains((150 + abacate.radius * 0.5, 200))
    assert not abacate.contains((999, 999))

    # Move with bounds bouncing
    bounds = pygame.Rect(0, 0, cfg.SCENE_WIDTH, cfg.WINDOW_SIZE[1])
    abacate.update(1.0, bounds)
    assert abacate.anim_time == 1.0
    assert abacate.lifetime < cfg.OHIO_SPAWN_LIFETIME

    # Draw should execute cleanly without error
    abacate.draw(surf)


def test_ohio_event_spawning_and_despawn():
    event = OhioEvent(initial_cooldown=10.0)
    assert event.state == OhioEvent.STATE_COOLDOWN
    assert not event.is_spawned
    assert not event.is_buff_active
    assert event.click_multiplier == 1.0

    # Advance time halfway through cooldown
    event.update(5.0)
    assert event.state == OhioEvent.STATE_COOLDOWN
    assert 4.9 < event.cooldown_remaining < 5.1

    # Finish cooldown -> spawns Abacatudo
    event.update(6.0)
    assert event.state == OhioEvent.STATE_SPAWNED
    assert event.is_spawned
    assert event.abacatudo is not None

    # Let lifetime expire (25s) without clicking -> returns to cooldown
    event.update(cfg.OHIO_SPAWN_LIFETIME + 1.0)
    assert event.state == OhioEvent.STATE_COOLDOWN
    assert not event.is_spawned
    assert event.cooldown_remaining > 0.0


def test_ohio_event_click_and_buff_multiplication():
    event = OhioEvent()
    start_called = []
    end_called = []
    event.on_buff_start = lambda: start_called.append(True)
    event.on_buff_end = lambda: end_called.append(True)

    # Force spawn Abacatudo at known position
    event.spawn(pos=(200, 250))
    assert event.is_spawned
    pos = event.abacatudo.pos

    # Click Abacatudo
    hit = event.on_click((pos.x, pos.y))
    assert hit is True
    assert event.state == OhioEvent.STATE_BUFF_ACTIVE
    assert event.is_buff_active is True
    # Abacatudo must remain on screen during the entire buff!
    assert event.is_spawned is True
    assert event.abacatudo is not None
    assert event.abacatudo.is_persistent is True
    assert event.click_multiplier == 2.0
    assert abs(event.buff_remaining - cfg.OHIO_BUFF_DURATION) < 1e-3
    assert len(start_called) == 1

    # Economy click verification
    economy = Economy()
    assert economy.per_click == cfg.AURA_PER_CLICK
    # Regular click: 1
    regular_gain = economy.click(multiplier=1.0)
    assert regular_gain == cfg.AURA_PER_CLICK

    # Event buff click: 2
    buff_gain = economy.click(multiplier=event.click_multiplier)
    assert buff_gain == cfg.AURA_PER_CLICK * 2

    # Advance 119 seconds (well past normal 25s lifetime; Abacatudo must still be on screen!)
    event.update(119.0)
    assert event.is_buff_active is True
    assert event.is_spawned is True
    assert event.abacatudo is not None
    assert not event.abacatudo.is_expired
    assert 0.5 < event.buff_remaining < 1.5

    # Advance past 120s (buff expires -> Abacatudo despawns and cooldown starts)
    event.update(2.0)
    assert event.state == OhioEvent.STATE_COOLDOWN
    assert not event.is_buff_active
    assert not event.is_spawned
    assert event.abacatudo is None
    assert event.click_multiplier == 1.0
    assert len(end_called) == 1
    assert event.cooldown_remaining > 0.0


def test_rgb_gradient_background():
    from aura_clicker.utils import make_rgb_gradient
    bg1 = make_rgb_gradient((100, 100), anim_time=0.0)
    bg2 = make_rgb_gradient((100, 100), anim_time=1.5)
    assert bg1.get_size() == (100, 100)
    assert bg2.get_size() == (100, 100)
    # Colors must vary with anim_time
    assert bg1.get_at((50, 50)) != bg2.get_at((50, 50))


def test_hud_draw_with_buff():
    clear_font_cache()
    surf = pygame.Surface(cfg.WINDOW_SIZE)
    hud = Hud()
    hud.update(0.1)
    # Draw without buff
    hud.draw(surf, aura=1000, per_second=25.0, ohio_buff_remaining=0.0)
    # Draw with active buff
    hud.draw(surf, aura=1000, per_second=25.0, ohio_buff_remaining=115.5)


def test_game_integration_and_persistence():
    clear_font_cache()
    with temp_db_path():
        game = Game()
        game.start_slot(0, is_new=True)

        # Trigger Ohio event buff
        game.ohio_event.spawn(pos=(100, 100))
        assert game.ohio_event.is_spawned

        # Handle mouse click on Abacatudo
        game._handle_click((100, 100))
        assert game.ohio_event.is_buff_active
        assert game.ohio_event.buff_remaining > 0.0

        # Click the 6-7 button and confirm doubled gain
        before_aura = game.economy.aura
        game.do_click()
        assert game.economy.aura - before_aura == 2

        # Save and reload
        game._save()

        reloaded = Game()
        reloaded.start_slot(0, is_new=False)
        assert reloaded.ohio_event.is_buff_active
        assert reloaded.ohio_event.buff_remaining > 0.0

        # Exit to menu cleans up music and resets active slot
        reloaded.exit_to_menu()
        assert reloaded.active_slot is None


def test_spawn_keyboard_shortcut():
    clear_font_cache()
    with temp_db_path():
        game = Game()
        game.start_slot(0, is_new=True)
        assert not game.ohio_event.is_spawned

        # Post K_o event
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_o)
        pygame.event.post(event)
        game.handle_events()
        assert game.ohio_event.is_spawned
