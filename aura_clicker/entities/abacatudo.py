"""The Abacatudo entity for the 'in Ohio' special event.

Spawns randomly within the scene, floats and gently bounces off screen borders
with a pulsating aura, and triggers the 2-minute double-clicks buff when clicked.
"""
import math
import os
import random

import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.utils import asset_path, draw_outlined_text, load_font


class Abacatudo:
    def __init__(self, pos=None, velocity=None):
        if pos is None:
            # Default inside safe scene margins
            x = random.uniform(80, cfg.SCENE_WIDTH - 80)
            y = random.uniform(140, cfg.WINDOW_SIZE[1] - 120)
            self.pos = pygame.Vector2(x, y)
        else:
            self.pos = pygame.Vector2(pos)

        if velocity is None:
            speed = random.uniform(35.0, 65.0)
            angle = random.uniform(0, math.tau)
            self.velocity = pygame.Vector2(math.cos(angle) * speed, math.sin(angle) * speed)
        else:
            self.velocity = pygame.Vector2(velocity)

        self.is_persistent = False
        self.size = cfg.OHIO_ABACATUDO_SIZE
        self.radius = max(self.size) * 0.48
        self.lifetime = cfg.OHIO_SPAWN_LIFETIME
        self.max_lifetime = cfg.OHIO_SPAWN_LIFETIME
        self.anim_time = 0.0
        self.hovered = False
        self.font = load_font(16)

        self._sprite = None
        self._load_sprite()

    def _load_sprite(self):
        sprite_path = asset_path("images", "abacatudo_pixel.png")
        if os.path.exists(sprite_path):
            try:
                img = pygame.image.load(sprite_path)
                self._sprite = pygame.transform.smoothscale(img, self.size)
            except (pygame.error, OSError):
                self._sprite = None

    def contains(self, point):
        return self.pos.distance_to(point) <= self.radius

    @property
    def is_expired(self):
        if self.is_persistent:
            return False
        return self.lifetime <= 0.0

    def update(self, dt, bounds_rect=None):
        self.anim_time += dt
        if not self.is_persistent:
            self.lifetime = max(0.0, self.lifetime - dt)

        # Move
        self.pos += self.velocity * dt

        # Bounce off screen bounds
        if bounds_rect is not None:
            min_x = bounds_rect.left + self.radius
            max_x = bounds_rect.right - self.radius
            min_y = bounds_rect.top + self.radius
            max_y = bounds_rect.bottom - self.radius

            if self.pos.x < min_x:
                self.pos.x = min_x
                self.velocity.x = abs(self.velocity.x)
            elif self.pos.x > max_x:
                self.pos.x = max_x
                self.velocity.x = -abs(self.velocity.x)

            if self.pos.y < min_y:
                self.pos.y = min_y
                self.velocity.y = abs(self.velocity.y)
            elif self.pos.y > max_y:
                self.pos.y = max_y
                self.velocity.y = -abs(self.velocity.y)

    def draw(self, surface):
        if self.is_expired:
            return

        cx, cy = self.pos.x, self.pos.y
        # Vertical sine bob
        bob_speed = 5.0 if self.is_persistent else 3.5
        bob_y = math.sin(self.anim_time * bob_speed) * 8.0
        draw_y = cy + bob_y

        # Pulsating aura halo
        pulse_speed = 9.0 if self.is_persistent else 6.0
        pulse = 0.5 + 0.5 * math.sin(self.anim_time * pulse_speed)
        halo_radius = int(self.radius * (1.25 + 0.25 * pulse if self.is_persistent else 1.15 + 0.2 * pulse))
        halo_alpha = int(60 + 65 * pulse if self.is_persistent else 45 + 50 * pulse)

        halo_surf = pygame.Surface((halo_radius * 2, halo_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(
            halo_surf,
            (*cfg.ACCENT_YELLOW, halo_alpha),
            (halo_radius, halo_radius),
            halo_radius,
        )
        pygame.draw.circle(
            halo_surf,
            (*cfg.ACCENT_ORANGE, int(halo_alpha * 0.7)),
            (halo_radius, halo_radius),
            int(halo_radius * 0.75),
        )
        surface.blit(halo_surf, halo_surf.get_rect(center=(int(cx), int(draw_y))))

        # Draw sprite or procedural fallback
        if self._sprite is not None:
            # Slight tilt while moving
            tilt_speed = 4.0 if self.is_persistent else 2.5
            tilt = math.sin(self.anim_time * tilt_speed) * 7.0
            tilted = pygame.transform.rotozoom(self._sprite, tilt, 1.0)
            rect = tilted.get_rect(center=(int(cx), int(draw_y)))
            surface.blit(tilted, rect)
        else:
            self._draw_fallback(surface, cx, draw_y)

        # Label above
        label_y = draw_y - self.radius - 14
        label_text = "CHAD IN OHIO!" if self.is_persistent else "ABACATUDO!"
        label_color = cfg.ACCENT_ORANGE if self.is_persistent else cfg.ACCENT_YELLOW
        draw_outlined_text(
            surface,
            label_text,
            self.font,
            label_color,
            midbottom=(int(cx), int(label_y)),
        )

    def _draw_fallback(self, surface, cx, cy):
        """Crisp cartoon avocado fallback when sprite image is not found."""
        w, h = self.size
        # Outer green skin
        outer_rect = pygame.Rect(0, 0, w, h)
        outer_rect.center = (int(cx), int(cy))
        pygame.draw.ellipse(surface, (35, 115, 45), outer_rect)
        pygame.draw.ellipse(surface, cfg.OUTLINE_COLOR, outer_rect, cfg.OUTLINE_WIDTH)

        # Inner lime pulp
        inner_rect = outer_rect.inflate(-18, -18)
        pygame.draw.ellipse(surface, (165, 220, 85), inner_rect)

        # Brown seed pit
        seed_rect = pygame.Rect(0, 0, int(w * 0.48), int(h * 0.42))
        seed_rect.center = (int(cx), int(cy + h * 0.12))
        pygame.draw.ellipse(surface, (135, 65, 30), seed_rect)
        pygame.draw.ellipse(surface, cfg.OUTLINE_COLOR, seed_rect, 2)

        # Eyes & Smile
        eye_y = int(cy - h * 0.15)
        pygame.draw.circle(surface, cfg.OUTLINE_COLOR, (int(cx - 10), eye_y), 4)
        pygame.draw.circle(surface, cfg.OUTLINE_COLOR, (int(cx + 10), eye_y), 4)
        pygame.draw.arc(
            surface,
            cfg.OUTLINE_COLOR,
            pygame.Rect(int(cx - 8), eye_y, 16, 10),
            math.pi,
            math.tau,
            2,
        )
