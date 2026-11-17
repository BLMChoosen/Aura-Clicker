"""The big "six seven" button and its two independently-bobbing digits."""
import math

import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.utils import lerp, load_font, smoothstep

_OMEGA = cfg.BOB_HZ * math.tau      # angular frequency of the bob, rad/s


class SixSevenButton:
    """Click it to farm aura.

    The two digits ride ONE sine wave whose phase comes *only* from
    ``self.anim_time`` -- a clock that never rewinds. A click tops up
    ``self.charge`` (which feeds the wave's amplitude through ``self.energy``);
    it never touches the phase. So however fast you click, the bob stays one
    smooth, continuous motion -- it never snaps back to the start.
    """

    def __init__(self, center):
        self.center = pygame.Vector2(center)
        self.radius = cfg.BUTTON_RADIUS

        self.anim_time = 0.0     # oscillator clock -- only ever grows
        self.charge = 0.0        # 0..1, snapped to 1 by a click, then linear decay
        self.energy = 0.0        # 0..1, smoothed amplitude factor, chases `charge`
        self.press = 0.0         # 0..1, quick per-click squash
        self.hovered = False
        self.rainbow = False     # Enabled when reaching GOAT tier prestige

        font = load_font(cfg.DIGIT_FONT_SIZE)
        self._six = font.render("6", True, cfg.DIGIT_COLOR).convert_alpha()
        self._seven = font.render("7", True, cfg.DIGIT_COLOR).convert_alpha()

    # -- input ------------------------------------------------------------
    def contains(self, point):
        return self.center.distance_to(point) <= self.radius

    def click(self):
        """Register a click. Note what this deliberately does NOT do: touch
        ``anim_time``. That is the whole trick behind the continuous bob."""
        self.charge = 1.0
        self.press = 1.0

    # -- per-frame ------------------------------------------------------
    def update(self, dt, mouse_pos=(0, 0)):
        self.anim_time += dt
        self.hovered = self.contains(mouse_pos)

        self.charge = max(0.0, self.charge - dt / cfg.ENERGY_DECAY_TIME)
        # frame-rate-independent exponential smoothing toward `charge`
        self.energy += (self.charge - self.energy) * (1.0 - math.exp(-dt / cfg.ENERGY_SMOOTH_TAU))
        self.press = max(0.0, self.press - dt / cfg.PRESS_DECAY_TIME)

    @property
    def is_active(self):
        return self.energy > 0.01

    # -- drawing -----------------------------------------------------
    def digit_offset(self, phase):
        """(dy_px, rotation_deg) for a digit at ``phase`` given the current bob."""
        amp = smoothstep(self.energy)
        wave = math.sin(self.anim_time * _OMEGA + phase)
        return -wave * cfg.BOB_AMPLITUDE * amp, -wave * cfg.BOB_ROTATION * amp

    def draw(self, surface):
        cx, cy = self.center.x, self.center.y
        press = smoothstep(self.press)
        squash = 1.0 - cfg.PRESS_SQUASH * press
        e = smoothstep(self.energy)

        body = pygame.Rect(0, 0, int(self.radius * 2), int(self.radius * 2 * squash))
        body.center = (int(cx), int(cy))

        if self.rainbow:
            # Full rainbow cycling effect for GOAT tier
            hue = (self.anim_time * 110.0) % 360.0
            c_body = pygame.Color(0)
            c_body.hsva = (hue, 70 if not self.hovered else 50, 98, 100)
            body_color = (c_body.r, c_body.g, c_body.b)

            c_rim = pygame.Color(0)
            c_rim.hsva = ((hue + 60.0) % 360.0, 95, 100, 100)
            rim = (c_rim.r, c_rim.g, c_rim.b)
            rim_w = round(lerp(cfg.BUTTON_RIM_WIDTH + 2, cfg.BUTTON_RIM_WIDTH_HOT + 4, e))

            # Outer orbiting rainbow ring
            c_ring = pygame.Color(0)
            c_ring.hsva = ((hue + 140.0) % 360.0, 90, 100, 100)
            ring_rect = body.inflate(16, 16)
            pygame.draw.ellipse(surface, (c_ring.r, c_ring.g, c_ring.b), ring_rect, 3)
        else:
            body_color = cfg.BUTTON_BODY_HOVER if self.hovered else cfg.BUTTON_BODY
            rim = tuple(round(lerp(a, b, e)) for a, b in zip(cfg.BUTTON_RIM, cfg.BUTTON_RIM_HOT))
            rim_w = round(lerp(cfg.BUTTON_RIM_WIDTH, cfg.BUTTON_RIM_WIDTH_HOT, e))

        pygame.draw.ellipse(surface, body_color, body)
        pygame.draw.ellipse(surface, rim, body, rim_w)

        for glyph, phase, dx in ((self._six, cfg.BOB_PHASE_SIX, -cfg.DIGIT_SPREAD),
                                 (self._seven, cfg.BOB_PHASE_SEVEN, cfg.DIGIT_SPREAD)):
            dy, rot = self.digit_offset(phase)
            img = glyph if abs(rot) < 0.05 else pygame.transform.rotozoom(glyph, rot, 1.0)
            surface.blit(img, img.get_rect(center=(cx + dx, cy + dy * squash)))
