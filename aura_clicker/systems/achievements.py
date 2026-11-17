"""Achievements system and event hooks.

Defines achievements, tracks which ones have been unlocked, checks conditions
against live game systems, and exposes a queue for UI toasts.
"""
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class AchievementDef:
    id: str
    name: str
    description: str
    condition: Callable | None = None


ACHIEVEMENT_DEFS = (
    AchievementDef(
        "first_click",
        "Primeiro Clique",
        "Fez o seu primeiro 6-7 na vida.",
        lambda s, e, g, p, o: s.total_clicks >= 1,
    ),
    AchievementDef(
        "clicks_100",
        "Aquecendo os Dedos",
        "Alcançou 100 cliques manuais.",
        lambda s, e, g, p, o: s.total_clicks >= 100,
    ),
    AchievementDef(
        "clicks_1k",
        "Sigma na Prática",
        "Alcançou 1.000 cliques manuais.",
        lambda s, e, g, p, o: s.total_clicks >= 1_000,
    ),
    AchievementDef(
        "clicks_10k",
        "Grindset Pesado",
        "Alcançou 10.000 cliques manuais.",
        lambda s, e, g, p, o: s.total_clicks >= 10_000,
    ),
    AchievementDef(
        "clicks_100k",
        "100k Clicks",
        "Completou a marca épica de 100.000 cliques!",
        lambda s, e, g, p, o: s.total_clicks >= 100_000,
    ),
    AchievementDef(
        "first_generator",
        "Capitalista Brainrot",
        "Comprou seu primeiro gerador de aura.",
        lambda s, e, g, p, o: sum(g.owned) >= 1,
    ),
    AchievementDef(
        "aura_1m",
        "Milionário de Aura",
        "Conquistou 1.000.000 de aura acumulada vitalícia.",
        lambda s, e, g, p, o: s.total_aura_earned >= 1_000_000,
    ),
    AchievementDef(
        "aura_1b",
        "Bilionário de Aura",
        "Conquistou 1.000.000.000 de aura acumulada vitalícia.",
        lambda s, e, g, p, o: s.total_aura_earned >= 1_000_000_000,
    ),
    AchievementDef(
        "first_reset",
        "Primeiro Reset",
        "Fez o seu primeiro prestígio e ascendeu como Sigma.",
        lambda s, e, g, p, o: p.tier >= 1,
    ),
    AchievementDef(
        "ohio_member",
        "Membro do Ohio",
        "Ativou o poder proibido do Abacatudo em Ohio.",
        lambda s, e, g, p, o: o.is_buff_active,
    ),
    AchievementDef(
        "goat_tier",
        "O G.O.A.T.",
        "Alcançou o prestígio lendário GOAT!",
        lambda s, e, g, p, o: p.is_goat,
    ),
    AchievementDef(
        "time_1h",
        "1 Hora de Puro Foco",
        "Jogou Aura Clicker por pelo menos 1 hora (3.600s).",
        lambda s, e, g, p, o: s.time_played_seconds >= 3600.0,
    ),
)

ACHIEVEMENT_BY_ID = {ach.id: ach for ach in ACHIEVEMENT_DEFS}


class Achievements:
    def __init__(self, unlocked=None):
        self.unlocked = set(unlocked or [])
        self.recently_unlocked = []  # List of AchievementDef queued for notification toast

    def is_unlocked(self, ach_id):
        return ach_id in self.unlocked

    def unlock(self, ach_id):
        """Directly unlock an achievement by id (event hook)."""
        if ach_id not in self.unlocked and ach_id in ACHIEVEMENT_BY_ID:
            self.unlocked.add(ach_id)
            self.recently_unlocked.append(ACHIEVEMENT_BY_ID[ach_id])
            return True
        return False

    def check_all(self, stats, economy, generators, prestige, ohio_event):
        """Evaluate conditions for all locked achievements and unlock newly met ones."""
        newly_unlocked = []
        for ach in ACHIEVEMENT_DEFS:
            if (
                ach.id not in self.unlocked
                and ach.condition is not None
                and ach.condition(stats, economy, generators, prestige, ohio_event)
            ):
                self.unlocked.add(ach.id)
                self.recently_unlocked.append(ach)
                newly_unlocked.append(ach)
        return newly_unlocked

    def pop_recent(self):
        """Pop the next achievement waiting for a toast notification, or None."""
        if self.recently_unlocked:
            return self.recently_unlocked.pop(0)
        return None
