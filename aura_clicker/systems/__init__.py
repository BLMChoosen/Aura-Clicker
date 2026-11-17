"""Gameplay rules with no draw code.

A "system" is headless: it owns state and advances it in ``update(dt)`` (or, for
the shop systems, exposes ``cost``/``can_afford``/``buy``), and the scene reads
it back to render. This is where Cookie-Clicker growth lands without touching
rendering:

``economy``      aura balance + how clicks and time convert to aura   (implemented)
``generators``   Brainrot buildings, the base source of aura/sec      (implemented)
``phonks``       one-time upgrades: global % boost to aura/sec        (implemented)
``ego_poses``    one-time upgrades: global % boost to aura/click      (implemented)
``mewing``       per-Brainrot leveling track: % boost to that one gen (implemented)
``npc_mode``     tiered track: tiny % of aura/sec earned while offline (implemented)
``stats``        lifetime metrics: total clicks, lifetime aura, play time (implemented)
``prestige``     soft reset system with multiplier tiers up to GOAT   (implemented)
``achievements`` achievement tracking, event hooks, and unlocks       (implemented)
``db``           SQLite save slots + settings, serialise systems      (implemented)
"""
from aura_clicker.systems import db
from aura_clicker.systems.achievements import (
    ACHIEVEMENT_BY_ID,
    ACHIEVEMENT_DEFS,
    AchievementDef,
    Achievements,
)
from aura_clicker.systems.economy import Economy
from aura_clicker.systems.ego_poses import EGO_POSE_DEFS, EgoPoseDef, EgoPoses
from aura_clicker.systems.generators import GENERATOR_DEFS, GeneratorDef, Generators
from aura_clicker.systems.mewing import MEWING_MAX_LEVEL, Mewing
from aura_clicker.systems.npc_mode import NPC_TIER_DEFS, NpcMode, NpcTierDef
from aura_clicker.systems.ohio_event import OhioEvent
from aura_clicker.systems.phonks import PHONK_DEFS, PhonkDef, Phonks
from aura_clicker.systems.prestige import (
    GOAT_TIER_INDEX,
    PRESTIGE_TIERS,
    Prestige,
    PrestigeTierDef,
)
from aura_clicker.systems.stats import Stats

__all__ = [
    "ACHIEVEMENT_BY_ID",
    "ACHIEVEMENT_DEFS",
    "EGO_POSE_DEFS",
    "GENERATOR_DEFS",
    "GOAT_TIER_INDEX",
    "MEWING_MAX_LEVEL",
    "NPC_TIER_DEFS",
    "PHONK_DEFS",
    "PRESTIGE_TIERS",
    "AchievementDef",
    "Achievements",
    "Economy",
    "EgoPoseDef",
    "EgoPoses",
    "GeneratorDef",
    "Generators",
    "Mewing",
    "NpcMode",
    "NpcTierDef",
    "OhioEvent",
    "PhonkDef",
    "Phonks",
    "Prestige",
    "PrestigeTierDef",
    "Stats",
    "db",
]
