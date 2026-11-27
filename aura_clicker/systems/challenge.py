"""Two timed T2 phases with a fresh economy for each ranked attempt."""
from dataclasses import dataclass, replace
from random import Random
from uuid import uuid4

import pygame

from aura_clicker.config import settings as cfg
from aura_clicker.systems.economy import Economy
from aura_clicker.systems.generators import GENERATOR_DEFS, Generators
from aura_clicker.systems.stats import Stats


@dataclass(frozen=True)
class Difficulty:
    id: str
    label: str
    aura: int
    farm_seconds: int
    hits: int
    ohio_seconds: int
    speed: float
    obstacles: int


DIFFICULTIES = (
    Difficulty("easy", "Fácil", 120, 90, 8, 45, 1.0, 1),
    Difficulty("medium", "Médio", 150, 75, 12, 35, 1.35, 2),
    Difficulty("hard", "Difícil", 180, 60, 16, 30, 1.7, 3),
)
ARENA = pygame.Rect(64, 130, cfg.WINDOW_SIZE[0] - 128, 410)
LANES = (181, 284, 387, 490)
TARGET_RADIUS = 41
_BRAINROTS_BY_ID = {item.id: item for item in GENERATOR_DEFS}
FARM_GENERATORS = (
    replace(_BRAINROTS_BY_ID["tung_tung_tung_sahur"],
            base_cost=15, cost_growth=1.13, yield_per_unit=0.1),
    replace(_BRAINROTS_BY_ID["tralalero_tralala"],
            base_cost=60, cost_growth=1.13, yield_per_unit=0.5),
)
NAME_LIMIT = 20
MISS_SECONDS = 2


def player_name(value):
    """Keep printable single-line text that fits both the form and ranking."""
    return "".join(c for c in value if c.isprintable())[:NAME_LIMIT]


@dataclass
class MovingToken:
    x: float
    y: int
    vx: float
    radius: int = TARGET_RADIUS

    @property
    def rect(self):
        rect = pygame.Rect(0, 0, 2 * self.radius, 2 * self.radius)
        rect.center = (round(self.x), self.y)
        return rect

    def contains(self, pos):
        return (pos[0] - self.x) ** 2 + (pos[1] - self.y) ** 2 <= self.radius ** 2

    def update(self, dt):
        left, right = ARENA.left + self.radius, ARENA.right - self.radius
        self.x += self.vx * dt
        if self.x < left:
            self.x = left
            self.vx = abs(self.vx)
        elif self.x > right:
            self.x = right
            self.vx = -abs(self.vx)


class Challenge:
    def __init__(self, name, difficulty, rng=None):
        self.name = player_name(name).strip()
        if not self.name:
            raise ValueError("O nome do jogador é obrigatório.")
        self.difficulty = difficulty
        self.attempt_id = uuid4().hex
        self.rng = rng if rng is not None else Random()
        self.stats = Stats()
        self.economy = Economy(stats=self.stats)
        self.generators = Generators(FARM_GENERATORS)
        self.phase = "farm"
        self.remaining = float(difficulty.farm_seconds)
        self.time_bonus = 0.0
        self.hits = 0
        self.target = None
        self.obstacles = ()
        self.feedback = None
        self.feedback_time = 0.0

    @property
    def score(self):
        if self.phase == "won":
            return self.stats.total_aura_earned + self.hits * 25 + int(self.time_bonus) * 5
        return None

    def update(self, dt):
        self.feedback_time = max(0, self.feedback_time - dt)
        if self.phase not in ("farm", "ohio"):
            return
        elapsed = min(dt, self.remaining)
        self.remaining = max(0.0, self.remaining - elapsed)
        if self.phase == "farm":
            self.economy.update(elapsed)
            self._check_aura_goal()
        else:
            self.target.update(elapsed)
            for obstacle in self.obstacles:
                obstacle.update(elapsed)
        if self.remaining <= 0 and self.phase in ("farm", "ohio"):
            self.phase = "lost"

    def _check_aura_goal(self):
        if self.stats.total_aura_earned >= self.difficulty.aura:
            self.time_bonus = self.remaining
            self.phase = "briefing"

    def farm_click(self):
        if self.phase != "farm":
            return 0
        gained = self.economy.click()
        self._check_aura_goal()
        return gained

    def buy_generator(self, index):
        if self.phase != "farm" or not 0 <= index < len(FARM_GENERATORS):
            return False
        bought = self.generators.buy(index, self.economy)
        if bought:
            self.economy.per_second += FARM_GENERATORS[index].yield_per_unit
        return bought

    def start_ohio(self):
        if self.phase != "briefing":
            return False
        self.phase = "ohio"
        self.remaining = float(self.difficulty.ohio_seconds)
        lanes = self.rng.sample(LANES, self.difficulty.obstacles + 1)
        self.obstacles = tuple(
            MovingToken(self.rng.randint(175, ARENA.right - 100), lane,
                        self.rng.choice((-1, 1)) * 135 * self.difficulty.speed, radius=34)
            for lane in lanes[1:]
        )
        self.target = self._new_target(lanes[0], from_left=True)
        return True

    def _new_target(self, lane, from_left):
        x = ARENA.left + 100 if from_left else ARENA.right - 100
        return MovingToken(x, lane, (1 if from_left else -1) * 180 * self.difficulty.speed)

    def hit(self, pos):
        if self.phase != "ohio" or not ARENA.collidepoint(pos):
            return None
        self.feedback_time = 0.7
        if self.target.contains(pos):
            self.hits += 1
            self.feedback = "hit"
            if self.hits >= self.difficulty.hits:
                self.time_bonus += self.remaining
                self.phase = "won"
            else:
                blocked = {obstacle.y for obstacle in self.obstacles}
                lanes = [lane for lane in LANES if lane not in blocked]
                self.target = self._new_target(self.rng.choice(lanes),
                                               from_left=self.target.x > ARENA.centerx)
        else:
            self.feedback = "miss"
            self.remaining = max(0.0, self.remaining - MISS_SECONDS)
            if self.remaining <= 0:
                self.phase = "lost"
        return self.feedback
