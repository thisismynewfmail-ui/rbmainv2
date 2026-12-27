"""SQLite persistence layer.

WAL journalling, and a connection lent to each thread that needs one, so the
threaded HTTP server can read and write concurrently without tripping over
sqlite's threading rules.

Connections are pooled rather than owned for life by whichever thread opened
them.  A request hands its connection back when it is answered (see
``release``), and the connection of a thread that has ended is taken back the
next time one is wanted.  Owning one for life was the old way, and on a busy
server it ran the process out of file descriptors after some hours: every
thread that had ever touched the database -- a request, a websocket proxied
for as long as the player stays, a bot's errand -- kept a connection open,
and sqlite cannot really close the database file of a finished connection
while any other connection in the process holds a lock on it, which in WAL
mode is always.  Its descriptor is parked for reuse instead, so the count
only ever grew to the most connections ever open at once.  Past the limit
every open failed ("unable to open database file"), and so did accepting a
socket, which took the site and every world's heartbeat down with it.
"""
from __future__ import annotations

import gc
import json
import sqlite3
import threading
import time
from typing import Any, Dict, Iterable, List, Optional, Tuple

from . import config

_local = threading.local()
_write_lock = threading.RLock()

SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT NOT NULL,
    username_lower  TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    created_at      INTEGER NOT NULL,
    last_seen       INTEGER NOT NULL DEFAULT 0,
    last_login      INTEGER NOT NULL DEFAULT 0,
    blurb           TEXT NOT NULL DEFAULT '',
    location        TEXT NOT NULL DEFAULT '',
    credits         INTEGER NOT NULL DEFAULT 0,
    is_admin        INTEGER NOT NULL DEFAULT 0,
    is_banned       INTEGER NOT NULL DEFAULT 0,
    place_visits    INTEGER NOT NULL DEFAULT 0,
    forum_posts     INTEGER NOT NULL DEFAULT 0,
    theme           TEXT NOT NULL DEFAULT 'auto',
    privacy         TEXT NOT NULL DEFAULT '{}',
    pinned          TEXT NOT NULL DEFAULT '[]',
    prefs           TEXT NOT NULL DEFAULT '{}',
    controls        TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS sessions (
    token       TEXT PRIMARY KEY,
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    csrf        TEXT NOT NULL,
    created_at  INTEGER NOT NULL,
    expires_at  INTEGER NOT NULL,
    user_agent  TEXT NOT NULL DEFAULT '',
    ip          TEXT NOT NULL DEFAULT '',
    spotlight_seen INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);

CREATE TABLE IF NOT EXISTS items (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    slot        TEXT NOT NULL,
    price       INTEGER NOT NULL DEFAULT 0,
    rarity      TEXT NOT NULL DEFAULT 'common',
    description TEXT NOT NULL DEFAULT '',
    creator     TEXT NOT NULL DEFAULT 'BLOCKHAVEN',
    data        TEXT NOT NULL DEFAULT '{}',
    on_sale     INTEGER NOT NULL DEFAULT 1,
    is_default  INTEGER NOT NULL DEFAULT 0,
    sort_order  INTEGER NOT NULL DEFAULT 0,
    created_at  INTEGER NOT NULL DEFAULT 0
);

-- every owned copy of an item is its own row so per-copy properties
-- (unusual effects, serials, trade history) have somewhere to live.
CREATE TABLE IF NOT EXISTS inventory (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    item_id     TEXT NOT NULL REFERENCES items(id),
    tier        TEXT NOT NULL DEFAULT 'normal',
    effect      TEXT NOT NULL DEFAULT '',
    serial      INTEGER NOT NULL DEFAULT 0,
    acquired_at INTEGER NOT NULL,
    source      TEXT NOT NULL DEFAULT 'market'
);
CREATE INDEX IF NOT EXISTS idx_inv_user ON inventory(user_id);
CREATE INDEX IF NOT EXISTS idx_inv_item ON inventory(item_id);

CREATE TABLE IF NOT EXISTS avatars (
    user_id     INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    colors      TEXT NOT NULL DEFAULT '{}',
    equipped    TEXT NOT NULL DEFAULT '{}',
    hotbar      TEXT NOT NULL DEFAULT '[]',
    body_type   TEXT NOT NULL DEFAULT 'male',
    updated_at  INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS credit_ledger (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    delta         INTEGER NOT NULL,
    balance_after INTEGER NOT NULL,
    reason        TEXT NOT NULL,
    actor_id      INTEGER,
    created_at    INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_ledger_user ON credit_ledger(user_id, id DESC);

CREATE TABLE IF NOT EXISTS friendships (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_low     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    user_high    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    requester_id INTEGER NOT NULL,
    status       TEXT NOT NULL DEFAULT 'pending',
    created_at   INTEGER NOT NULL,
    updated_at   INTEGER NOT NULL,
    UNIQUE(user_low, user_high)
);

CREATE TABLE IF NOT EXISTS follows (
    follower_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    followee_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at  INTEGER NOT NULL,
    PRIMARY KEY (follower_id, followee_id)
);

CREATE TABLE IF NOT EXISTS posts (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    body       TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    likes      INTEGER NOT NULL DEFAULT 0,
    hidden     INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_posts_user ON posts(user_id, id DESC);

CREATE TABLE IF NOT EXISTS post_likes (
    post_id INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    PRIMARY KEY (post_id, user_id)
);

CREATE TABLE IF NOT EXISTS post_comments (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id    INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    body       TEXT NOT NULL,
    created_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_pcomments_post ON post_comments(post_id, id);

CREATE TABLE IF NOT EXISTS profile_comments (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    author_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    body       TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    hidden     INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_profcomments ON profile_comments(profile_id, id DESC);

CREATE TABLE IF NOT EXISTS messages (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    recipient_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    subject      TEXT NOT NULL,
    body         TEXT NOT NULL,
    created_at   INTEGER NOT NULL,
    read_at      INTEGER NOT NULL DEFAULT 0,
    del_sender   INTEGER NOT NULL DEFAULT 0,
    del_recipient INTEGER NOT NULL DEFAULT 0,
    reply_to     INTEGER
);
CREATE INDEX IF NOT EXISTS idx_msg_recipient ON messages(recipient_id, id DESC);
CREATE INDEX IF NOT EXISTS idx_msg_sender ON messages(sender_id, id DESC);

CREATE TABLE IF NOT EXISTS world_stats (
    world_id     TEXT PRIMARY KEY,
    visits       INTEGER NOT NULL DEFAULT 0,
    favourites   INTEGER NOT NULL DEFAULT 0,
    likes        INTEGER NOT NULL DEFAULT 0,
    dislikes     INTEGER NOT NULL DEFAULT 0,
    peak_players INTEGER NOT NULL DEFAULT 0,
    updated_at   INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS world_votes (
    world_id TEXT NOT NULL,
    user_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    vote     INTEGER NOT NULL,
    PRIMARY KEY (world_id, user_id)
);

CREATE TABLE IF NOT EXISTS world_favourites (
    world_id TEXT NOT NULL,
    user_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at INTEGER NOT NULL,
    PRIMARY KEY (world_id, user_id)
);

CREATE TABLE IF NOT EXISTS world_visits (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    world_id   TEXT NOT NULL,
    user_id    INTEGER NOT NULL,
    created_at INTEGER NOT NULL,
    seconds    INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_visits_world ON world_visits(world_id, id DESC);

CREATE TABLE IF NOT EXISTS game_stats (
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    world_id   TEXT NOT NULL,
    kills      INTEGER NOT NULL DEFAULT 0,  -- players (and bots) only
    deaths     INTEGER NOT NULL DEFAULT 0,
    wins       INTEGER NOT NULL DEFAULT 0,
    rounds     INTEGER NOT NULL DEFAULT 0,
    playtime   INTEGER NOT NULL DEFAULT 0,
    score      INTEGER NOT NULL DEFAULT 0,
    zkills     INTEGER NOT NULL DEFAULT 0,  -- the infected, in Last Light
    PRIMARY KEY (user_id, world_id)
);

CREATE TABLE IF NOT EXISTS badges (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    description TEXT NOT NULL,
    icon        TEXT NOT NULL DEFAULT 'star',
    color       TEXT NOT NULL DEFAULT '#3a6ea5'
);

CREATE TABLE IF NOT EXISTS user_badges (
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    badge_id   TEXT NOT NULL REFERENCES badges(id) ON DELETE CASCADE,
    awarded_at INTEGER NOT NULL,
    PRIMARY KEY (user_id, badge_id)
);

-- Every crate ever opened: the drop history the market's live feed reads,
-- and the record of what came out of which crate for whom.
CREATE TABLE IF NOT EXISTS crate_openings (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    series      TEXT NOT NULL,
    crate_item  TEXT NOT NULL,
    key_item    TEXT NOT NULL,
    item_id     TEXT NOT NULL,
    inv_id      INTEGER NOT NULL DEFAULT 0,
    grade       TEXT NOT NULL DEFAULT 'common',
    tier        TEXT NOT NULL DEFAULT 'normal',
    effect      TEXT NOT NULL DEFAULT '',
    created_at  INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_openings_recent ON crate_openings(id DESC);
CREATE INDEX IF NOT EXISTS idx_openings_user ON crate_openings(user_id, id DESC);

-- Things that happened to a player while they were not looking: a badge
-- earned in a round, a crate an administrator dropped them.  The site shows
-- each one once (seen_at) and the game host shows a badge as it happens.
CREATE TABLE IF NOT EXISTS notifications (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    kind        TEXT NOT NULL,
    title       TEXT NOT NULL,
    body        TEXT NOT NULL DEFAULT '',
    data        TEXT NOT NULL DEFAULT '{}',
    created_at  INTEGER NOT NULL,
    seen_at     INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_notes_user ON notifications(user_id, seen_at, id);

-- Badges (app/models/badges.py).  Stats are plain counters and records per
-- player -- flags captured, best wave -- and a badge is earned (and levelled)
-- from them, so a badge added later can be awarded from history already kept.
CREATE TABLE IF NOT EXISTS badge_stats (
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    stat       TEXT NOT NULL,
    value      INTEGER NOT NULL DEFAULT 0,
    updated_at INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, stat)
);

CREATE TABLE IF NOT EXISTS badge_awards (
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    badge_id    TEXT NOT NULL,
    level       INTEGER NOT NULL DEFAULT 1,
    awarded_at  INTEGER NOT NULL,
    levelled_at INTEGER NOT NULL,
    PRIMARY KEY (user_id, badge_id)
);
CREATE INDEX IF NOT EXISTS idx_badge_awards_badge ON badge_awards(badge_id);

CREATE TABLE IF NOT EXISTS audit_log (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_id   INTEGER,
    action     TEXT NOT NULL,
    target     TEXT NOT NULL DEFAULT '',
    detail     TEXT NOT NULL DEFAULT '',
    created_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_audit ON audit_log(id DESC);

CREATE TABLE IF NOT EXISTS rate_limits (
    bucket     TEXT PRIMARY KEY,
    count      INTEGER NOT NULL DEFAULT 0,
    window_end INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

-- Synthetic players.  The account itself is an ordinary ``users`` row (so a
-- bot has a profile, an inventory, friends and a wall like anybody else) and
-- carries ``users.is_bot = 1``; everything that only a bot has lives here.
-- A pet's name, look, persona tags and outfit, keyed on the inventory row
-- that is the pet (app/models/pets.py).
CREATE TABLE IF NOT EXISTS pets (
    inv_id      INTEGER PRIMARY KEY,
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name        TEXT NOT NULL DEFAULT '',
    colors      TEXT NOT NULL DEFAULT '{}',
    tags        TEXT NOT NULL DEFAULT '[]',
    equipped    TEXT NOT NULL DEFAULT '{}',
    updated_at  INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_pets_user ON pets(user_id);

-- How a pet is doing, for the Pet Zone (app/models/pet_care.py), keyed like
-- ``pets`` on her inventory row.  The four needs are stored as they stood at
-- ``settled_at`` and every read works out where they have got to since, so
-- nothing runs in the background.  ``cooldowns`` and ``counts`` are small
-- JSON maps: when each action was last done, and how often ever.
CREATE TABLE IF NOT EXISTS pet_care (
    inv_id        INTEGER PRIMARY KEY,
    user_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    fullness      REAL NOT NULL DEFAULT 75,
    happiness     REAL NOT NULL DEFAULT 80,
    energy        REAL NOT NULL DEFAULT 85,
    cleanliness   REAL NOT NULL DEFAULT 90,
    settled_at    INTEGER NOT NULL DEFAULT 0,
    napping_since INTEGER NOT NULL DEFAULT 0,
    bond          INTEGER NOT NULL DEFAULT 0,
    bond_day      INTEGER NOT NULL DEFAULT 0,
    bond_today    INTEGER NOT NULL DEFAULT 0,
    greeted_day   INTEGER NOT NULL DEFAULT 0,
    streak        INTEGER NOT NULL DEFAULT 0,
    cooldowns     TEXT NOT NULL DEFAULT '{}',
    counts        TEXT NOT NULL DEFAULT '{}',
    created_at    INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_pet_care_user ON pet_care(user_id);

CREATE TABLE IF NOT EXISTS bot_profiles (
    user_id     INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    tags        TEXT NOT NULL DEFAULT '',
    traits      TEXT NOT NULL DEFAULT '{}',
    voice       TEXT NOT NULL DEFAULT '',
    generator   TEXT NOT NULL DEFAULT '',
    created_at  INTEGER NOT NULL DEFAULT 0
);

-- Indexes the platform only needs once it carries a lot of accounts.  Every
-- one of them turns a whole-table scan on a page view into a lookup.
CREATE INDEX IF NOT EXISTS idx_friend_high ON friendships(user_high);
-- Partial: it can only ever be chosen for the pending-request scan, so it
-- never tempts the planner away from the per-user indexes on other queries.
CREATE INDEX IF NOT EXISTS idx_friend_pending ON friendships(id) WHERE status='pending';
CREATE INDEX IF NOT EXISTS idx_follows_followee ON follows(followee_id);
CREATE INDEX IF NOT EXISTS idx_users_seen ON users(last_seen);
CREATE INDEX IF NOT EXISTS idx_users_created ON users(created_at);
CREATE INDEX IF NOT EXISTS idx_game_stats_world ON game_stats(world_id, score);
CREATE INDEX IF NOT EXISTS idx_pcomments_author ON profile_comments(author_id);
CREATE INDEX IF NOT EXISTS idx_visits_user ON world_visits(user_id);
"""

# Run after the column migrations, because they name columns that an older
# database only gains in ``_migrate``.
POST_MIGRATION = """
CREATE INDEX IF NOT EXISTS idx_users_bot ON users(is_bot);
DROP INDEX IF EXISTS idx_friend_status;
DROP INDEX IF EXISTS idx_friend_requester;
"""


# The pool.  ``_idle`` holds connections nobody is using; ``_lent`` maps each
# connection out on loan (by id) to the thread holding it, so a thread that
# ends without handing its connection back can be found and the connection
# taken back.  At most POOL_IDLE connections wait idle; any more are closed.
#
# MAX_OPEN caps how many are open at once.  It matters even though every
# request hands its connection back: the descriptor of a closed connection
# stays parked for reuse (above), so the descriptors sqlite holds never fall
# below the most connections that were ever open together, and a burst of a
# few hundred simultaneous requests would set that high-water mark for good.
# A thread that wants one while all are out waits a moment for one to come
# back -- requests hold theirs for milliseconds -- and opens one anyway past
# WAIT_FOR_CONNECTION rather than fail.
POOL_IDLE = 32
MAX_OPEN = 96
WAIT_FOR_CONNECTION = 10.0
RECLAIM_EVERY = 5.0
_last_reclaim = 0.0
_opening = 0
_counts = {"opened": 0, "over_cap": 0, "waited": 0}
_pool_lock = threading.Lock()
_pool_free = threading.Condition(_pool_lock)
_idle: List[sqlite3.Connection] = []
_lent: Dict[int, Tuple[threading.Thread, sqlite3.Connection]] = {}


def _open() -> sqlite3.Connection:
    # check_same_thread is off because a connection moves between threads
    # through the pool -- only ever to one thread at a time.
    _counts["opened"] += 1
    conn = sqlite3.connect(str(config.DB_PATH), timeout=30.0,
                           isolation_level=None, check_same_thread=False)
    try:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA busy_timeout=20000")
    except BaseException:
        conn.close()
        raise
    return conn


def _close(conn: sqlite3.Connection) -> None:
    try:
        conn.close()
    except Exception:
        pass


def _park(conn: sqlite3.Connection) -> None:
    """Put a connection nobody holds back in the pool. Caller has the lock."""
    if conn.in_transaction:
        # Only a thread that died inside a transaction leaves one open.
        try:
            conn.rollback()
        except Exception:
            _close(conn)
            return
    if len(_idle) < POOL_IDLE:
        _idle.append(conn)
        _pool_free.notify()
    else:
        _close(conn)


def _reclaim(force: bool = False) -> int:
    """Take back the connections of threads that have ended. Caller has the
    lock. Runs when forced (the pool is empty) and otherwise every few
    seconds: requests keep the pool stocked, so without the clock a stream
    of short-lived bot errands could leave connections behind for ever.
    Returns how many came back."""
    global _last_reclaim
    now = time.monotonic()
    if not force and now - _last_reclaim < RECLAIM_EVERY:
        return 0
    _last_reclaim = now
    back = 0
    for key, (thread, conn) in list(_lent.items()):
        if not thread.is_alive():
            del _lent[key]
            _park(conn)
            back += 1
    return back


def _lend(conn: sqlite3.Connection) -> sqlite3.Connection:
    """Book a connection out to the calling thread. Caller has the lock."""
    _lent[id(conn)] = (threading.current_thread(), conn)
    return conn


def _borrow() -> Optional[sqlite3.Connection]:
    """An idle connection, already booked out to the caller -- or None once
    the caller may open a new one, with a slot held for it in ``_opening``."""
    global _opening
    deadline = 0.0
    with _pool_free:
        while True:
            _reclaim(force=not _idle)
            if _idle:
                return _lend(_idle.pop())
            now = time.monotonic()
            if not deadline:
                deadline = now + WAIT_FOR_CONNECTION
            if len(_lent) + _opening < MAX_OPEN:
                _opening += 1
                return None
            if now >= deadline:
                _counts["over_cap"] += 1
                _opening += 1
                return None
            if now + WAIT_FOR_CONNECTION == deadline:
                _counts["waited"] += 1
            # Wake on a release, or every so often to look for threads that
            # have ended still holding one.
            _pool_free.wait(min(0.25, deadline - now))


def connect() -> sqlite3.Connection:
    """The calling thread's connection, lent from the pool on first use."""
    global _opening
    conn = getattr(_local, "conn", None)
    if conn is not None:
        return conn
    conn = _borrow()
    if conn is None:
        try:
            conn = _open()
        except sqlite3.OperationalError:
            # Most likely out of descriptors.  Connections that only the
            # garbage collector can reach still hold theirs: free them, take
            # back what the dead threads had, and try once more.
            gc.collect()
            with _pool_lock:
                _reclaim(force=True)
                conn = _idle.pop() if _idle else None
            try:
                conn = conn or _open()
            except BaseException:
                with _pool_lock:
                    _opening -= 1
                raise
        except BaseException:
            with _pool_lock:
                _opening -= 1
            raise
        with _pool_lock:
            _opening -= 1
            _lend(conn)
    _local.conn = conn
    return conn


def release() -> None:
    """Hand the calling thread's connection back to the pool.

    Called once a request has been answered, so a thread that goes on living
    -- a keep-alive socket waiting for its next request, a websocket proxied
    for an hour -- does not sit on a connection it is not using.  Safe to call
    with no connection, and a no-op inside an open transaction.
    """
    conn = getattr(_local, "conn", None)
    if conn is None or conn.in_transaction:
        return
    _local.conn = None
    with _pool_lock:
        _lent.pop(id(conn), None)
        _park(conn)
        _reclaim()


def pool_stats() -> Dict[str, int]:
    """Connections idle and on loan, for the console's dashboard."""
    with _pool_lock:
        return dict(_counts, idle=len(_idle), lent=len(_lent),
                    opening=_opening)


# Columns added after the first release.  ``init_db`` adds any that are
# missing so an existing data/blockhaven.sqlite3 keeps working across upgrades.
MIGRATIONS = [
    ("users", "theme", "TEXT NOT NULL DEFAULT 'auto'"),
    ("users", "privacy", "TEXT NOT NULL DEFAULT '{}'"),
    ("users", "pinned", "TEXT NOT NULL DEFAULT '[]'"),
    ("users", "prefs", "TEXT NOT NULL DEFAULT '{}'"),
    # Key bindings and aim settings belong to the player, not to whichever
    # machine they last sat at, so they live on the account rather than in
    # one browser's localStorage.
    ("users", "controls", "TEXT NOT NULL DEFAULT '{}'"),
    ("avatars", "body_type", "TEXT NOT NULL DEFAULT 'male'"),
    # The weekly spotlight banner is a once-per-sign-in greeting, so the fact
    # that it has been shown belongs to the session rather than the account:
    # signing out and back in issues a new session row and the banner returns.
    ("sessions", "spotlight_seen", "INTEGER NOT NULL DEFAULT 0"),
    # Synthetic players (see app/bots).  A bot is an ordinary account with
    # this flag set, so every page treats it exactly like a person while the
    # admin dashboard can still tell the two apart.
    ("users", "is_bot", "INTEGER NOT NULL DEFAULT 0"),
    # The four badges a player shows on their profile, in order, and the one
    # they wear on the right of the chest.
    ("users", "badges_shown", "TEXT NOT NULL DEFAULT '[]'"),
    ("avatars", "badge", "TEXT NOT NULL DEFAULT ''"),
    # The profile's Kills are other players; the infected cut down in Last
    # Light are counted on their own (see AFTER_ADDING below).
    ("game_stats", "zkills", "INTEGER NOT NULL DEFAULT 0"),
    # The pet who follows the player about: an inventory row, 0 for none.
    ("avatars", "pet", "INTEGER NOT NULL DEFAULT 0"),
    # A family that signed up while memberships were on (app/family/
    # billing.py).  The family tables are created after this runs, so a
    # fresh database gets the column from app/family/store.py instead.
    ("family_parents", "needs_plan", "INTEGER NOT NULL DEFAULT 0"),
]

# Data to move when a column first appears.  Until zkills existed every
# infected a survivor put down was booked as a kill, so the day it arrives
# Last Light's kills move across to it (Last Light is co-operative: nobody
# there has ever killed another player).
AFTER_ADDING = {
    ("game_stats", "zkills"): [
        "UPDATE game_stats SET zkills=zkills+kills, kills=0 WHERE world_id='last_light'",
    ],
}


def _migrate(conn: sqlite3.Connection) -> None:
    for table, column, decl in MIGRATIONS:
        try:
            existing = {row["name"] for row in
                        conn.execute("PRAGMA table_info(%s)" % table).fetchall()}
        except sqlite3.Error:
            continue
        if not existing or column in existing:
            continue
        try:
            conn.execute("ALTER TABLE %s ADD COLUMN %s %s"
                         % (table, column, decl))
        except sqlite3.Error:
            continue
        for sql in AFTER_ADDING.get((table, column), ()):
            try:
                conn.execute(sql)
            except sqlite3.Error:
                pass


def init_db() -> None:
    # The family tables (parents, the children they made, play-time
    # metering) and the Pocket Worlds' (scores, saves) live in their own
    # packages; they hang off ``users``, so they are created straight after
    # it.
    from .family import store as family_store
    from .pocket import store as pocket_store
    conn = connect()
    with _write_lock:
        conn.executescript(SCHEMA)
        _migrate(conn)
        conn.executescript(POST_MIGRATION)
        conn.executescript(family_store.SCHEMA)
        conn.executescript(pocket_store.SCHEMA)


def query(sql: str, params: Iterable[Any] = ()) -> List[sqlite3.Row]:
    return connect().execute(sql, tuple(params)).fetchall()


def query_one(sql: str, params: Iterable[Any] = ()) -> Optional[sqlite3.Row]:
    return connect().execute(sql, tuple(params)).fetchone()


def scalar(sql: str, params: Iterable[Any] = (), default: Any = 0) -> Any:
    row = query_one(sql, params)
    if row is None:
        return default
    val = row[0]
    return default if val is None else val


# The writers below take their connection before the write lock: a thread
# that has to wait for a connection must not hold up every other writer --
# including the ones that would hand a connection back -- while it waits.

def execute(sql: str, params: Iterable[Any] = ()) -> sqlite3.Cursor:
    conn = connect()
    with _write_lock:
        return conn.execute(sql, tuple(params))


def executemany(sql: str, seq: Iterable[Iterable[Any]]) -> None:
    conn = connect()
    with _write_lock:
        conn.executemany(sql, [tuple(p) for p in seq])


class transaction:
    """Context manager giving an exclusive write transaction."""

    def __enter__(self):
        self.conn = connect()
        _write_lock.acquire()
        try:
            self.conn.execute("BEGIN IMMEDIATE")
        except BaseException:
            _write_lock.release()
            raise
        return self.conn

    def __exit__(self, exc_type, exc, tb):
        try:
            if exc_type is None:
                self.conn.execute("COMMIT")
            else:
                self.conn.execute("ROLLBACK")
        finally:
            _write_lock.release()
        return False


class AttrDict(dict):
    """Dict whose keys are also readable as attributes.

    Templates read ``user.username`` rather than ``user['username']``; every
    mapping that reaches a template goes through here.
    """

    def __getattr__(self, item):
        try:
            return self[item]
        except KeyError:
            raise AttributeError(item)

    def __setattr__(self, key, value):
        self[key] = value


def row_to_dict(row: Optional[sqlite3.Row]) -> Optional[AttrDict]:
    return AttrDict(row) if row is not None else None


def rows_to_dicts(rows: Iterable[sqlite3.Row]) -> List[AttrDict]:
    return [AttrDict(r) for r in rows]


_memo: Dict[str, Any] = {}
_memo_lock = threading.Lock()


def cached(key: str, ttl: float, compute):
    """``compute()``, remembered for ``ttl`` seconds.

    For the whole-table figures the dashboard and the terminal read every
    few seconds (counts over the friendships, the inventory, the ledger).
    With a large bot population those tables run to millions of rows, and a
    number that is a few seconds old is exactly as useful as one that is not.
    """
    now = time.time()
    with _memo_lock:
        hit = _memo.get(key)
        if hit is not None and now - hit[0] < ttl:
            return hit[1]
    value = compute()
    with _memo_lock:
        _memo[key] = (now, value)
    return value


def get_meta(key: str, default: Optional[str] = None) -> Optional[str]:
    row = query_one("SELECT value FROM meta WHERE key=?", (key,))
    return row["value"] if row else default


def set_meta(key: str, value: str) -> None:
    execute("INSERT INTO meta(key,value) VALUES(?,?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))


def audit(actor_id: Optional[int], action: str, target: str = "",
          detail: Any = "") -> None:
    if not isinstance(detail, str):
        detail = json.dumps(detail, separators=(",", ":"))[:2000]
    execute("INSERT INTO audit_log(actor_id,action,target,detail,created_at)"
            " VALUES(?,?,?,?,?)", (actor_id, action, target, detail,
                                   int(time.time())))


def rate_limit(bucket: str, limit: int, window: int) -> bool:
    """Return True when the action is allowed; False when throttled."""
    now = int(time.time())
    conn = connect()
    with _write_lock:
        row = conn.execute("SELECT count, window_end FROM rate_limits WHERE bucket=?",
                           (bucket,)).fetchone()
        if row is None or row["window_end"] <= now:
            conn.execute(
                "INSERT INTO rate_limits(bucket,count,window_end) VALUES(?,1,?)"
                " ON CONFLICT(bucket) DO UPDATE SET count=1, window_end=excluded.window_end",
                (bucket, now + window))
            return True
        if row["count"] >= limit:
            return False
        conn.execute("UPDATE rate_limits SET count=count+1 WHERE bucket=?", (bucket,))
        return True
