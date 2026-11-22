"""SQLite-backed persistence: up to ``cfg.SAVE_SLOT_COUNT`` independent save
slots plus a small key/value settings table (music/SFX volume). Replaces the
old single-file JSON save (see git history for ``systems/save.py``).

Plain functions (not a class) -- this module has no state of its own, every
call opens a short-lived connection, does its work, and closes it. That keeps
it trivial to point at a throwaway path in tests (see ``conftest``/tests).
"""
import json
import math
import sqlite3
import time

from aura_clicker.config import settings as cfg

_SCHEMA = """
CREATE TABLE IF NOT EXISTS slots (
    slot_id INTEGER PRIMARY KEY,
    aura INTEGER NOT NULL,
    per_second_at_save REAL NOT NULL,
    saved_at REAL NOT NULL,
    created_at REAL NOT NULL,
    generators_owned TEXT NOT NULL,
    phonks_owned TEXT NOT NULL,
    ego_poses_owned TEXT NOT NULL,
    mewing_levels TEXT NOT NULL,
    npc_mode_tier INTEGER NOT NULL,
    total_clicks INTEGER NOT NULL DEFAULT 0,
    total_aura_earned INTEGER NOT NULL DEFAULT 0,
    time_played_seconds REAL NOT NULL DEFAULT 0.0,
    prestige_tier INTEGER NOT NULL DEFAULT 0,
    achievements TEXT NOT NULL DEFAULT '[]',
    selected_phonk TEXT,
    equipped_pose TEXT,
    ohio_spawn_remaining REAL NOT NULL DEFAULT 0.0
);
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


def _connect(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.executescript(_SCHEMA)
    cursor = conn.execute("PRAGMA table_info(slots)")
    cols = {row["name"] for row in cursor.fetchall()}
    if "ohio_buff_remaining" not in cols:
        conn.execute("ALTER TABLE slots ADD COLUMN ohio_buff_remaining REAL DEFAULT 0.0")
    if "ohio_cooldown_remaining" not in cols:
        conn.execute("ALTER TABLE slots ADD COLUMN ohio_cooldown_remaining REAL DEFAULT 0.0")
    if "total_clicks" not in cols:
        conn.execute("ALTER TABLE slots ADD COLUMN total_clicks INTEGER DEFAULT 0")
    if "total_aura_earned" not in cols:
        conn.executescript("""
            BEGIN;
            ALTER TABLE slots ADD COLUMN total_aura_earned INTEGER DEFAULT 0;
            UPDATE slots SET total_aura_earned = aura;
            COMMIT;
        """)
    if "time_played_seconds" not in cols:
        conn.execute("ALTER TABLE slots ADD COLUMN time_played_seconds REAL DEFAULT 0.0")
    if "prestige_tier" not in cols:
        conn.execute("ALTER TABLE slots ADD COLUMN prestige_tier INTEGER DEFAULT 0")
    if "achievements" not in cols:
        conn.execute("ALTER TABLE slots ADD COLUMN achievements TEXT DEFAULT '[]'")
    if "selected_phonk" not in cols:
        conn.execute("ALTER TABLE slots ADD COLUMN selected_phonk TEXT")
    if "equipped_pose" not in cols:
        conn.execute("ALTER TABLE slots ADD COLUMN equipped_pose TEXT")
    if "ohio_spawn_remaining" not in cols:
        conn.execute("ALTER TABLE slots ADD COLUMN ohio_spawn_remaining REAL NOT NULL DEFAULT 0.0")
    return conn


def _safe_int(value, default=0):
    if isinstance(value, bool):
        return default
    if isinstance(value, float) and not math.isfinite(value):
        return default
    try:
        return int(value)
    except (TypeError, ValueError, OverflowError):
        return default


def _safe_float(value, default=0.0):
    if isinstance(value, bool):
        return default
    try:
        f = float(value)
    except (TypeError, ValueError):
        return default
    return f if math.isfinite(f) else default


def _sqlite_int(value):
    # INTEGER affinity would round oversized numeric text into a REAL.
    # A BLOB holding ASCII digits round-trips exactly through int().
    return value if -(2**63) <= value < 2**63 else str(value).encode("ascii")


def _row_to_dict(row):
    keys = row.keys()
    ach_raw = row["achievements"] if "achievements" in keys else "[]"
    try:
        ach_list = list(json.loads(ach_raw)) if ach_raw else []
    except (TypeError, ValueError, json.JSONDecodeError):
        ach_list = []

    return {
        "aura": _safe_int(row["aura"]),
        "per_second_at_save": _safe_float(row["per_second_at_save"]),
        "saved_at": _safe_float(row["saved_at"]),
        "created_at": _safe_float(row["created_at"]),
        "generators_owned": [_safe_int(v) for v in json.loads(row["generators_owned"])],
        "phonks_owned": list(json.loads(row["phonks_owned"])),
        "ego_poses_owned": list(json.loads(row["ego_poses_owned"])),
        "mewing_levels": [_safe_int(v) for v in json.loads(row["mewing_levels"])],
        "npc_mode_tier": _safe_int(row["npc_mode_tier"]),
        "ohio_buff_remaining": _safe_float(row["ohio_buff_remaining"]) if "ohio_buff_remaining" in keys else 0.0,
        "ohio_cooldown_remaining": _safe_float(row["ohio_cooldown_remaining"]) if "ohio_cooldown_remaining" in keys else 0.0,
        "ohio_spawn_remaining": _safe_float(row["ohio_spawn_remaining"]),
        "total_clicks": _safe_int(row["total_clicks"]) if "total_clicks" in keys else 0,
        "total_aura_earned": _safe_int(row["total_aura_earned"]) if "total_aura_earned" in keys else 0,
        "time_played_seconds": _safe_float(row["time_played_seconds"]) if "time_played_seconds" in keys else 0.0,
        "prestige_tier": _safe_int(row["prestige_tier"]) if "prestige_tier" in keys else 0,
        "achievements": ach_list,
        "selected_phonk": row["selected_phonk"],
        "equipped_pose": row["equipped_pose"],
    }


def list_slots(db_path):
    """Return ``{slot_id: slot_dict_or_None}`` for every slot 0..SAVE_SLOT_COUNT-1."""
    conn = _connect(db_path)
    try:
        rows = {row["slot_id"]: _row_to_dict(row) for row in conn.execute("SELECT * FROM slots")}
    finally:
        conn.close()
    return {i: rows.get(i) for i in range(cfg.SAVE_SLOT_COUNT)}


def load_slot(db_path, slot_id):
    """Return the slot's saved dict, or None if it's empty/corrupt."""
    conn = _connect(db_path)
    try:
        row = conn.execute("SELECT * FROM slots WHERE slot_id = ?", (slot_id,)).fetchone()
    finally:
        conn.close()
    if row is None:
        return None
    try:
        return _row_to_dict(row)
    except (TypeError, ValueError, json.JSONDecodeError):
        return None


def save_slot(db_path, slot_id, economy, generators, phonks, ego_poses, mewing, npc_mode,
              ohio_event=None, stats=None, prestige=None, achievements=None):
    """Upsert slot `slot_id` from the live system objects."""
    conn = _connect(db_path)
    try:
        existing = conn.execute(
            "SELECT created_at FROM slots WHERE slot_id = ?", (slot_id,)).fetchone()
        created_at = existing["created_at"] if existing is not None else time.time()
        ohio_buff = float(ohio_event.buff_remaining) if ohio_event is not None else 0.0
        ohio_cooldown = float(ohio_event.cooldown_remaining) if ohio_event is not None else 0.0
        ohio_spawn = float(ohio_event.spawn_remaining) if ohio_event is not None else 0.0

        live_stats = stats or getattr(economy, "stats", None)
        total_clicks = live_stats.total_clicks if live_stats is not None else 0
        total_aura = live_stats.total_aura_earned if live_stats is not None else economy.aura
        time_played = live_stats.time_played_seconds if live_stats is not None else 0.0

        p_tier = prestige.tier if prestige is not None else 0
        ach_json = json.dumps(list(achievements.unlocked)) if achievements is not None else "[]"

        conn.execute(
            """INSERT INTO slots
                   (slot_id, aura, per_second_at_save, saved_at, created_at,
                    generators_owned, phonks_owned, ego_poses_owned, mewing_levels,
                    npc_mode_tier, ohio_buff_remaining, ohio_cooldown_remaining,
                    total_clicks, total_aura_earned, time_played_seconds,
                    prestige_tier, achievements, selected_phonk, equipped_pose, ohio_spawn_remaining)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(slot_id) DO UPDATE SET
                   aura=excluded.aura,
                   per_second_at_save=excluded.per_second_at_save,
                   saved_at=excluded.saved_at,
                   generators_owned=excluded.generators_owned,
                   phonks_owned=excluded.phonks_owned,
                   ego_poses_owned=excluded.ego_poses_owned,
                   mewing_levels=excluded.mewing_levels,
                   npc_mode_tier=excluded.npc_mode_tier,
                   ohio_buff_remaining=excluded.ohio_buff_remaining,
                   ohio_cooldown_remaining=excluded.ohio_cooldown_remaining,
                   ohio_spawn_remaining=excluded.ohio_spawn_remaining,
                   total_clicks=excluded.total_clicks,
                   total_aura_earned=excluded.total_aura_earned,
                   time_played_seconds=excluded.time_played_seconds,
                   prestige_tier=excluded.prestige_tier,
                   achievements=excluded.achievements,
                   selected_phonk=excluded.selected_phonk,
                   equipped_pose=excluded.equipped_pose""",
            (
                slot_id, _sqlite_int(economy.aura), economy.per_second, time.time(), created_at,
                json.dumps(list(generators.owned)), json.dumps(list(phonks.owned)),
                json.dumps(list(ego_poses.owned)), json.dumps(list(mewing.levels)),
                npc_mode.tier, ohio_buff, ohio_cooldown,
                _sqlite_int(total_clicks), _sqlite_int(total_aura), time_played,
                p_tier, ach_json, phonks.selected_id, ego_poses.equipped_id, ohio_spawn,
            ),
        )
        conn.commit()
    finally:
        conn.close()


def delete_slot(db_path, slot_id):
    conn = _connect(db_path)
    try:
        conn.execute("DELETE FROM slots WHERE slot_id = ?", (slot_id,))
        conn.commit()
    finally:
        conn.close()


def get_setting(db_path, key, default=None):
    conn = _connect(db_path)
    try:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    finally:
        conn.close()
    return row["value"] if row is not None else default


def get_setting_float(db_path, key, default=0.0):
    return _safe_float(get_setting(db_path, key, default), default)


def set_setting(db_path, key, value):
    conn = _connect(db_path)
    try:
        conn.execute(
            """INSERT INTO settings (key, value) VALUES (?, ?)
               ON CONFLICT(key) DO UPDATE SET value=excluded.value""",
            (key, str(value)),
        )
        conn.commit()
    finally:
        conn.close()


def apply_offline_earnings(data, economy, npc_mode, stats=None):
    """Credit aura earned while the game was closed, based on NPC Mode's
    unlocked rate and the APS recorded at save time. Returns
    ``(credited, elapsed_seconds)`` -- `credited` is 0 if NPC Mode is locked
    or no time has meaningfully passed; `elapsed_seconds` is the real time
    away (clamped, always computed) so callers can show it regardless.
    """
    elapsed = time.time() - data["saved_at"]
    elapsed = max(0.0, min(elapsed, cfg.NPC_WELCOME_BACK_MAX_OFFLINE_SECONDS))

    if not npc_mode.is_unlocked() or elapsed <= 0:
        return 0, elapsed

    gained = elapsed * data["per_second_at_save"] * npc_mode.offline_rate()
    gained = int(gained)
    if gained > 0:
        economy.aura += gained
        if stats is not None:
            stats.add_aura(gained)
        elif getattr(economy, "stats", None) is not None:
            economy.stats.add_aura(gained)
    return gained, elapsed
