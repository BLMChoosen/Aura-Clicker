"""The passive Brainrot generators and their purchase logic.

Each generator is a tiered, always-on aura source. Cost grows exponentially per
unit owned (classic idle-game curve), so early tiers are cheap/weak and late
tiers are expensive/strong.

``buy`` only deducts cost and increments ``owned`` -- it does NOT touch
``Economy.per_second`` directly (Mewing/Phonks multipliers mean per_second must
be recomputed from scratch). Callers must call ``Economy.recalculate(...)``
after a successful buy.
"""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class GeneratorDef:
    id: str
    name: str
    base_cost: int
    cost_growth: float     # cost multiplier per unit already owned
    yield_per_unit: float  # aura/sec added to Economy.per_second per unit


GENERATOR_DEFS = (
    GeneratorDef("ballerina_cappuccina", "Ballerina Cappuccina", 15, 1.13, 0.1),
    GeneratorDef("cappuccino_assassino", "Cappuccino Assassino", 60, 1.13, 0.5),
    GeneratorDef("tralalero_tralala", "Tralalero Tralala", 300, 1.14, 2.5),
    GeneratorDef("bombardino_crocodilo", "Bombardino Crocodilo", 1_400, 1.14, 12),
    GeneratorDef("tung_tung_tung_sahur", "Tung Tung Tung Sahur", 7_000, 1.15, 60),
    GeneratorDef("lirili_larila", "Lirilì Larilà", 32_000, 1.15, 300),
    GeneratorDef("chimpanzini_bananini", "Chimpanzini Bananini", 150_000, 1.16, 1_500),
    GeneratorDef("bombombini_gusini", "Bombombini Gusini", 700_000, 1.16, 7_500),
    GeneratorDef("bobrito_bandito", "Bobrito Bandito", 3_200_000, 1.17, 37_000),
    GeneratorDef("brr_brr_patapim", "Brr Brr Patapim", 15_000_000, 1.17, 180_000),
    GeneratorDef("fragolina_rotellina", "Fragolina Rotellina", 60_000_000, 1.18, 720_000),
    GeneratorDef("polpino_mokaccino", "Polpino Mokaccino", 240_000_000, 1.18, 2_800_000),
    GeneratorDef("iguanino_pizzarino", "Iguanino Pizzarino", 960_000_000, 1.19, 11_000_000),
    GeneratorDef("medusella_ombrella", "Medusella Ombrella", 3_800_000_000, 1.19, 42_000_000),
    GeneratorDef("furettino_saturnino", "Furettino Saturnino", 15_000_000_000, 1.20, 160_000_000),
    GeneratorDef("balenina_tubettina", "Balenina Tubettina", 60_000_000_000, 1.20, 610_000_000),
    GeneratorDef("gufetto_gelatino", "Gufetto Gelatino", 240_000_000_000, 1.21, 2_300_000_000),
    GeneratorDef("granchietto_cassetto", "Granchietto Cassetto", 960_000_000_000, 1.21, 8_700_000_000),
    GeneratorDef("alpacina_fiorentina", "Alpacina Fiorentina", 3_800_000_000_000, 1.22, 33_000_000_000),
    GeneratorDef("caprino_prismatico", "Caprino Prismatico", 15_000_000_000_000, 1.22, 125_000_000_000),
)


class Generators:
    """Owned counts + cost/afford/buy logic. No draw code (see ui/shop.py)."""

    def __init__(self):
        self.owned = [0] * len(GENERATOR_DEFS)

    def cost(self, index):
        d = GENERATOR_DEFS[index]
        try:
            price = d.base_cost * d.cost_growth ** self.owned[index]
        except OverflowError:
            return math.inf
        return math.ceil(price) if math.isfinite(price) else math.inf

    def can_afford(self, index, economy):
        return economy.aura >= self.cost(index)

    def buy(self, index, economy):
        """Attempt to buy one unit of generator `index`. Returns True on success.

        Does not update economy.per_second -- call economy.recalculate(...)
        afterward (see module docstring).
        """
        price = self.cost(index)
        if economy.aura < price:
            return False
        economy.aura -= price
        self.owned[index] += 1
        return True
