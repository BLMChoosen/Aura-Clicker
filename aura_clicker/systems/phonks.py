"""Phonks: one-time upgrades that each grant a global % boost to Economy.per_second.

Bonuses stack additively (5% + 8% + ... = one combined multiplier), which keeps
balancing simple and avoids runaway multiplicative compounding across the
Phonks / Ego Poses / Mewing categories.

Each Phonk is a real track under assets/sounds/Musics/ -- buying one starts it
playing on loop (see Game._play_phonk in app.py). ``name`` is the file's title
with the leading track number, any " - ..." suffix (Slowed, Ultra Slowed) and
the extension stripped; ``file`` is the exact filename to load from disk.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class PhonkDef:
    id: str
    name: str
    file: str           # filename under assets/sounds/Musics/
    cost: int
    bonus_pct: float     # additive percentage points toward Economy.per_second_mult


PHONK_DEFS = (
    PhonkDef("acelerada", "ACELERADA", "01 ACELERADA.mp3", 400, 4),
    PhonkDef("aura", "AURA", "01 AURA.mp3", 900, 6),
    PhonkDef("dia_de_fiesta", "Dia De Fiesta", "01 Dia De Fiesta.mp3", 1_800, 8),
    PhonkDef("fenomenal", "FENOMENAL", "01 FENOMENAL.mp3", 3_500, 10),
    PhonkDef("glory", "GLORY", "01 GLORY.mp3", 6_500, 12),
    PhonkDef("homage_funk", "HOMAGE FUNK", "01 HOMAGE FUNK.mp3", 12_000, 14),
    PhonkDef("los_voltaje", "LOS VOLTAJE", "01 LOS VOLTAJE.mp3", 22_000, 16),
    PhonkDef("lua_na_praca", "LUA NA PRAÇA", "01 LUA NA PRAÇA.mp3", 40_000, 18),
    PhonkDef("montagem_bailao", "MONTAGEM BAILÃO", "01 MONTAGEM BAILÃO.mp3", 75_000, 20),
    PhonkDef("montagem_direcao", "MONTAGEM DIREÇÃO", "01 MONTAGEM DIREÇÃO.mp3", 140_000, 22),
    PhonkDef("montagem_rugada", "MONTAGEM RUGADA", "01 MONTAGEM RUGADA.mp3", 260_000, 24),
    PhonkDef("montagem_xonada", "MONTAGEM XONADA", "01 MONTAGEM XONADA.mp3", 480_000, 26),
    PhonkDef("no_batidao", "NO BATIDÃO", "01 NO BATIDÃO.mp3", 900_000, 28),
    PhonkDef("sem_saida", "SEM SAÍDA", "01 SEM SAÍDA.mp3", 1_650_000, 30),
    PhonkDef("xonada_funk", "XONADA FUNK", "01 XONADA FUNK.mp3", 3_000_000, 32),
    PhonkDef("luna_bala", "LUNA BALA", "02 LUNA BALA - Slowed.mp3", 5_500_000, 34),
    PhonkDef("montagem_tomada", "MONTAGEM TOMADA", "02 MONTAGEM TOMADA - Slowed.mp3", 10_000_000, 36),
    PhonkDef("tiki_tiki", "TIKI TIKI", "02 TIKI TIKI - Slowed.mp3", 18_000_000, 38),
    PhonkDef("yara_yara_ya_phonk", "Yara Yara Ya Phonk",
             "02 Yara Yara Ya Phonk - Sua Amiga Eu Vou Pegar - Slowed.mp3", 33_000_000, 40),
    PhonkDef("nunca_muda", "NUNCA MUDA", "05 NUNCA MUDA_ - Ultra Slowed.mp3", 60_000_000, 45),
)


class Phonks:
    """Owned one-time upgrades. No draw code (see ui/shop.py)."""

    def __init__(self):
        self.owned = [False] * len(PHONK_DEFS)
        self.selected = None

    @property
    def selected_id(self):
        return None if self.selected is None else PHONK_DEFS[self.selected].id

    def cost(self, index):
        return PHONK_DEFS[index].cost

    def can_afford(self, index, economy):
        return not self.owned[index] and economy.aura >= self.cost(index)

    def buy(self, index, economy):
        """Attempt to buy Phonk `index`. Returns True on success."""
        if self.owned[index] or economy.aura < self.cost(index):
            return False
        economy.aura -= self.cost(index)
        self.owned[index] = True
        return True

    def total_bonus_pct(self):
        return sum(d.bonus_pct for d, on in zip(PHONK_DEFS, self.owned) if on)
