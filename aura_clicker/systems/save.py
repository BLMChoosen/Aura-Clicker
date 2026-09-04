"""Serialise every system to a JSON file on disk and back, plus the offline
aura calculation that NPC Mode relies on. Plain functions (not a class) --
save.py has no state of its own, it just moves state between the live system
objects and disk.
"""
import json
import os
import time

from aura_clicker.config import settings as cfg

SAVE_VERSION = 1


def to_dict(economy, generators, phonks, ego_poses, mewing, npc_mode):
    return {
        "version": SAVE_VERSION,
        "saved_at": time.time(),
        "aura": economy.aura,
        "per_second_at_save": economy.per_second,
        "generators_owned": list(generators.owned),
        "phonks_owned": list(phonks.owned),
        "ego_poses_owned": list(ego_poses.owned),
        "mewing_levels": list(mewing.levels),
        "npc_mode_tier": npc_mode.tier,
    }


def save(path, economy, generators, phonks, ego_poses, mewing, npc_mode):
    """Write state to `path`. Writes to a temp file then renames, so a crash
    mid-write can never corrupt an existing save."""
    data = to_dict(economy, generators, phonks, ego_poses, mewing, npc_mode)
    tmp_path = path + ".tmp"
    with open(tmp_path, "w") as f:
        json.dump(data, f)
    os.replace(tmp_path, path)


def load(path):
    """Return the saved dict, or None if there is no save file, or it can't be
    parsed (corrupt JSON, missing keys) -- the caller should fall back to a
    fresh game state in either case."""
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r") as f:
            data = json.load(f)
        required = (
            "aura", "per_second_at_save", "generators_owned", "phonks_owned",
            "ego_poses_owned", "mewing_levels", "npc_mode_tier", "saved_at",
        )
        if not all(k in data for k in required):
            return None
        return data
    except (json.JSONDecodeError, OSError, ValueError):
        return None


def apply_offline_earnings(data, economy, npc_mode):
    """Credit aura earned while the game was closed, based on NPC Mode's
    unlocked rate and the APS recorded at save time. Returns the amount
    credited (0 if NPC Mode is locked or no time has meaningfully passed).
    """
    if not npc_mode.is_unlocked():
        return 0

    elapsed = time.time() - data["saved_at"]
    elapsed = max(0.0, min(elapsed, cfg.NPC_WELCOME_BACK_MAX_OFFLINE_SECONDS))
    if elapsed <= 0:
        return 0

    gained = elapsed * data["per_second_at_save"] * npc_mode.offline_rate()
    gained = int(gained)
    if gained > 0:
        economy.aura += gained
    return gained
