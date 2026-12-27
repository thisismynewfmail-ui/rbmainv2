"""The Pocket Worlds' tables, and the saves kept in one of them.

Applied by ``db.init_db`` after the main schema, the way the family tables
are (app/family/store.py), so an existing database gains them on its next
start.  Everything hangs off ``users`` with ON DELETE CASCADE: deleting an
account takes its scores, stars and saves with it.
"""
from __future__ import annotations

import json
import time
from typing import Any, Dict, Optional, Tuple

from .. import db

SCHEMA = """
-- A player's record on one map: the best score ever, the stars it earned,
-- how often they have played and whether they found the map's Golden Nooger.
CREATE TABLE IF NOT EXISTS pocket_bests (
    user_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    world_id  TEXT NOT NULL,
    map_id    TEXT NOT NULL,
    best      INTEGER NOT NULL DEFAULT 0,
    stars     INTEGER NOT NULL DEFAULT 0,
    plays     INTEGER NOT NULL DEFAULT 0,
    secret    INTEGER NOT NULL DEFAULT 0,
    first_at  INTEGER NOT NULL DEFAULT 0,
    best_at   INTEGER NOT NULL DEFAULT 0,
    last_at   INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, world_id, map_id)
);
-- (whose score it is comes last so that a place can be counted from the index
-- alone, however many scores a map has)
CREATE INDEX IF NOT EXISTS idx_pocket_bests_board ON pocket_bests(world_id, map_id, best DESC, user_id);

-- The same, a UTC day at a time: today's board, and the traces today's
-- ghosts are drawn from (a short string the game keeps with a run; only the
-- day's best run's is kept).  Swept after KEEP_DAYS.
CREATE TABLE IF NOT EXISTS pocket_days (
    day       TEXT NOT NULL,
    user_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    world_id  TEXT NOT NULL,
    map_id    TEXT NOT NULL,
    best      INTEGER NOT NULL DEFAULT 0,
    trace     TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (day, user_id, world_id, map_id)
);
CREATE INDEX IF NOT EXISTS idx_pocket_days_board ON pocket_days(day, world_id, map_id, best DESC, user_id);
CREATE INDEX IF NOT EXISTS idx_pocket_days_ghosts ON pocket_days(day, world_id, map_id, best) WHERE trace<>'';
CREATE INDEX IF NOT EXISTS idx_pocket_days_user ON pocket_days(user_id);

-- What a world keeps between runs (a logbook, unlocked hats): one JSON
-- object per player per world, the world's own business entirely.
CREATE TABLE IF NOT EXISTS pocket_saves (
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    world_id   TEXT NOT NULL,
    data       TEXT NOT NULL DEFAULT '{}',
    updated_at INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, world_id)
);
"""

#: Days of ``pocket_days`` kept.  Bots' rows only ever fill a day's board, so
#: they go as soon as nobody can be looking at it any more.
KEEP_DAYS = 8
KEEP_DAYS_BOTS = 2
#: ...and a bot's best on a map it has not been back to for this long.  A big
#: population would fill the table for ever otherwise -- and as the bots'
#: scores fade, it is people's records that last.
KEEP_BESTS_BOTS = 14

#: A save is a small thing: this many bytes of JSON at most.
SAVE_MAX = 32 * 1024


def day_of(at: Optional[float] = None) -> str:
    """The UTC day a moment belongs to, ``YYYY-MM-DD``."""
    return time.strftime("%Y-%m-%d", time.gmtime(time.time() if at is None else at))


def sweep(now: Optional[float] = None) -> int:
    """Forget what nobody can see any more; how many rows went."""
    now = time.time() if now is None else now
    # (asked of each old row, not the other way round: there may be a hundred
    # thousand bots, and only a few rows are old)
    bots = " AND (SELECT is_bot FROM users WHERE id=user_id)=1"
    return (_clear("pocket_days", "day<=?", day_of(now - KEEP_DAYS * 86400))
            + _clear("pocket_days", "day<=?" + bots, day_of(now - KEEP_DAYS_BOTS * 86400))
            + _clear("pocket_bests", "last_at<?" + bots, int(now - KEEP_BESTS_BOTS * 86400)))


def _clear(table: str, where: str, value: Any, step: int = 1000) -> int:
    """Delete the rows that match, found first and then taken out a thousand
    at a time: reading holds nobody up, and a big sweep never keeps the write
    lock from the people playing."""
    rows = [(row[0],) for row in db.query("SELECT rowid FROM %s WHERE %s" % (table, where), (value,))]
    for start in range(0, len(rows), step):
        db.executemany("DELETE FROM %s WHERE rowid=?" % table, rows[start:start + step])
    return len(rows)


# ------------------------------------------------------------------- saves
class SaveError(Exception):
    """A save that cannot be kept; the text says why."""


def load_save(user_id: int, world_id: str) -> Tuple[Dict[str, Any], int]:
    """A world's save for a player, and when it was kept (0: never).  A phone
    that could not reach us keeps its own copy with the time on it, and puts
    it back unless another has been kept since."""
    row = db.query_one("SELECT data, updated_at FROM pocket_saves WHERE user_id=? AND world_id=?",
                       (int(user_id), world_id))
    try:
        data = json.loads(row["data"]) if row else {}
    except ValueError:
        data = {}
    return data if isinstance(data, dict) else {}, int(row["updated_at"]) if row else 0


def write_save(user_id: int, world_id: str, data: Any) -> int:
    """Keep a world's save for a player, replacing the last; its size in
    bytes.  Only an object, only real JSON (a NaN would be read back as a
    script error on the next visit) and only SAVE_MAX of it."""
    if not isinstance(data, dict):
        raise SaveError("That save is not something we can keep.")
    try:
        text = json.dumps(data, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError, RecursionError):
        raise SaveError("That save is not something we can keep.")
    size = len(text.encode("utf-8"))
    if size > SAVE_MAX:
        raise SaveError("That save is too big to keep.")
    db.execute("INSERT INTO pocket_saves(user_id, world_id, data, updated_at) VALUES(?,?,?,?)"
               " ON CONFLICT(user_id, world_id) DO UPDATE SET data=excluded.data,"
               " updated_at=excluded.updated_at",
               (int(user_id), world_id, text, int(time.time())))
    return size
