"""Making bots: the creation pipeline and the jobs that run it.

A bot is created in a fixed order, because each step needs the one before it
and a failure part-way must never leave half an account behind:

1. **Names** are reserved first.  The language model is asked for a batch,
   shown the example usernames, and every candidate is normalised, checked
   against the site's rules, against the database and against the rest of the
   batch.  Names that are taken or broken are *told to the model* -- "these
   are taken: ..., give me N more" -- in the same conversation, a bounded
   number of times; whatever is still missing comes from the built-in
   generator (or is simply not created, if the model is the only source
   allowed).  Nothing waits forever: every request has a timeout.
2. **Persona**: tags drawn per group, then the traits they imply.
3. **Dates**: a join date inside the configured window, a last-seen after it.
4. **Profile**: about-me and location, from the model in batches or from the
   generator, written in the bot's own typing style.
5. **Things**: a balance, items chosen by persona (collectors own hats,
   tycoon fans own the burger shirt, snipers the Longshot), an Unusual roll
   per hat, an outfit worn from what it owns, a hotbar from its weapons.
6. **History**: play statistics in proportion to the account's age.
7. **One transaction** writes the account, ledger, inventory, avatar, bot
   profile and statistics together; a name somebody registered in the
   meantime just skips that one bot.
8. Then the **folder** (account.json), older bots' **friendships**, and the
   bot is handed to the director.
"""
from __future__ import annotations

import json
import random
import threading
import time
import traceback
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from .. import db
from ..models import catalog, users
from ..models import event_worlds as _event_worlds
from . import config as bot_config
from . import arms, llm, names, personas, petgen, prompts, social, storage

BOT_PASSWORD_HASH = "!bot"      # never verifies: bots cannot be signed in to

# Skin and outfit colours a new bot is dealt.  Both are drawn from the
# random palette, which leaves out the five colours in
# catalog.RANDOM_EXCLUDED_COLORS; the filter on SKIN keeps that true even if
# somebody adds a tone back here by hand.
SKIN = [c for c in ["#f5cd30", "#f3cf9b", "#d7c59a", "#f0b47b", "#f5cd30",
                    "#f3cf9b", "#d7c59a", "#f0b47b"]
        if c not in catalog.RANDOM_EXCLUDED_COLORS]
PALETTE = [e["hex"] for e in catalog.RANDOM_PALETTE]

_lock = threading.RLock()
_job: Optional[Dict[str, Any]] = None
_finished: List[Dict[str, Any]] = []
_reserved: Set[str] = set()
_auto = {"carry": 0.0, "at": 0.0}


def _now() -> int:
    return int(time.time())


# ============================================================== job control
def job_status() -> Dict[str, Any]:
    with _lock:
        job = dict(_job) if _job else None
        if job:
            job["log"] = list(job.get("log", []))[-30:]
        return {"job": job, "history": list(_finished[-10:])}


def _log(job: Dict[str, Any], text: str) -> None:
    job.setdefault("log", []).append({"at": _now(), "text": text})
    del job["log"][:-200]


def start_create(count: int, origin: str = "manual") -> Tuple[bool, str]:
    global _job
    count = max(1, min(100000, int(count)))
    with _lock:
        if _job and _job.get("running"):
            return False, "A job is already running."
        _job = {"id": _now(), "kind": "create", "origin": origin, "total": count,
                "done": 0, "failed": 0, "skipped": 0, "running": True,
                "cancel": False, "started": _now(), "log": [],
                "names_llm": 0, "names_generated": 0, "duplicates": 0,
                "profiles_llm": 0}
        job = _job
    threading.Thread(target=_run_create, args=(job,), daemon=True,
                     name="bots-create").start()
    return True, "Creating %d bot%s." % (count, "" if count == 1 else "s")


def start_delete(uids: Optional[Sequence[int]] = None) -> Tuple[bool, str]:
    global _job
    with _lock:
        if _job and _job.get("running"):
            return False, "A job is already running."
        if uids is None:
            uids = [int(r["id"]) for r in db.query("SELECT id FROM users WHERE is_bot=1")]
        else:
            wanted = [int(u) for u in uids]
            uids = []
            for start in range(0, len(wanted), 500):
                chunk = wanted[start:start + 500]
                marks = ",".join("?" * len(chunk))
                uids += [int(r["id"]) for r in db.query(
                    "SELECT id FROM users WHERE is_bot=1 AND id IN (%s)" % marks, chunk)]
        _job = {"id": _now(), "kind": "delete", "total": len(uids), "done": 0,
                "failed": 0, "running": True, "cancel": False, "started": _now(),
                "log": []}
        job = _job
    threading.Thread(target=_run_delete, args=(job, list(uids)), daemon=True,
                     name="bots-delete").start()
    return True, "Deleting %d bot%s." % (len(uids), "" if len(uids) == 1 else "s")


def start_shuffle(uids: Sequence[int]) -> Tuple[bool, str]:
    """Shuffle the hotbars of ``uids`` (the Bots Zone's "Shuffle loadouts"):
    every one of the five slots chosen again from the bot's own inventory
    (``arms.shuffle_all``), as a background job like creation."""
    global _job
    uids = [int(u) for u in uids]
    with _lock:
        if _job and _job.get("running"):
            return False, "A job is already running."
        _job = {"id": _now(), "kind": "shuffle", "total": len(uids), "done": 0,
                "failed": 0, "skipped": 0, "changed": 0, "running": True,
                "cancel": False, "started": _now(), "log": []}
        job = _job
    threading.Thread(target=_run_shuffle, args=(job, uids), daemon=True,
                     name="bots-shuffle").start()
    return True, "Shuffling the hotbars of %d bot%s." % (len(uids), "" if len(uids) == 1 else "s")


def market_weapons(now: Optional[int] = None) -> List[str]:
    """Every weapon the marketplace sells right now -- the everyday shelf and
    the Event Armory, by the same rule the shelf is drawn from
    (``crates.for_sale``) -- bar the free three and the held items (gear)."""
    from ..models import crates
    now = int(now if now is not None else time.time())
    out = []
    for item in catalog.by_slot("usable"):
        if item.get("pet") or arms.free(item["id"]) or arms.role(item) == "gear":
            continue
        if not crates.for_sale(item, now) or int(crates.price_of(item, now)) <= 0:
            continue
        out.append(item["id"])
    return sorted(out)


def start_open_shuffle(uids: Sequence[int]) -> Tuple[bool, str]:
    """The Bots Zone's "Open shuffle": every bot in ``uids`` is dealt a
    fresh hotbar of weapons picked at random from the marketplace
    (``market_weapons``) -- the ones it does not own yet are added to its
    inventory -- as a background job like the plain shuffle."""
    global _job
    uids = [int(u) for u in uids]
    with _lock:
        if _job and _job.get("running"):
            return False, "A job is already running."
        _job = {"id": _now(), "kind": "open_shuffle", "total": len(uids), "done": 0,
                "failed": 0, "skipped": 0, "changed": 0, "given": 0, "running": True,
                "cancel": False, "started": _now(), "log": []}
        job = _job
    threading.Thread(target=_run_open_shuffle, args=(job, uids), daemon=True,
                     name="bots-open-shuffle").start()
    return True, "Dealing market weapons to %d bot%s." % (len(uids), "" if len(uids) == 1 else "s")


def start_pet_shuffle(uids: Sequence[int]) -> Tuple[bool, str]:
    """Deal pets afresh to ``uids`` (the Bots Zone's "Shuffle pets"): each one
    loses whatever pet it had, and at the "Arrive with a pet" chance gets a
    brand-new one (app/bots/petgen.py), as a background job like creation."""
    global _job
    uids = [int(u) for u in uids]
    chance = int(round(float(bot_config.get("creation.pet_chance") or 0)))
    with _lock:
        if _job and _job.get("running"):
            return False, "A job is already running."
        _job = {"id": _now(), "kind": "pet_shuffle", "total": len(uids), "done": 0,
                "failed": 0, "skipped": 0, "given": 0, "removed": 0, "chance": chance,
                "running": True, "cancel": False, "started": _now(), "log": []}
        job = _job
    threading.Thread(target=_run_pet_shuffle, args=(job, uids), daemon=True,
                     name="bots-pet-shuffle").start()
    return True, "Dealing pets to %d bot%s at %d%%." % (len(uids), "" if len(uids) == 1 else "s",
                                                     chance)


def _run_pet_shuffle(job: Dict[str, Any], uids: List[int]) -> None:
    """The pet shuffle, two hundred bots at a time, each chunk in one
    transaction.  A bot in a live round -- one with people in it -- is left
    alone (nobody sees a pet appear or vanish at a bot's side mid-round),
    including one that went into a live round after the button was pressed."""
    from . import director as director_module
    rng = random.Random()
    chance = max(0.0, min(1.0, float(job.get("chance") or 0) / 100.0))
    try:
        director = director_module.running() or director_module.get()
        names, looks = petgen.taken()
        for start in range(0, len(uids), 200):
            if job["cancel"]:
                break
            chunk = uids[start:start + 200]
            live = director.live_uids()
            marks = ",".join("?" * len(chunk))
            info = {int(r["id"]): r for r in db.query(
                "SELECT u.id, u.created_at, b.tags, b.traits, a.user_id AS has_avatar"
                " FROM users u LEFT JOIN bot_profiles b ON b.user_id=u.id"
                " LEFT JOIN avatars a ON a.user_id=u.id"
                " WHERE u.is_bot=1 AND u.id IN (%s)" % marks, chunk)}
            now = _now()
            with db.transaction() as conn:
                serial: Dict[str, int] = {}

                def next_serial(item_id: str) -> int:
                    if item_id not in serial:
                        serial[item_id] = int(conn.execute(
                            "SELECT COALESCE(MAX(serial),0) FROM inventory WHERE item_id=?",
                            (item_id,)).fetchone()[0])
                    serial[item_id] += 1
                    return serial[item_id]

                for uid in chunk:
                    row = info.get(uid)
                    if row is None or uid in live or not row["has_avatar"]:
                        job["skipped"] += 1
                        continue
                    job["removed"] += petgen.clear(conn, uid)
                    if rng.random() >= chance:
                        continue
                    tags = [t for t in str(row["tags"] or "").split(",") if t]
                    traits = personas.unpack_traits(row["traits"] or "")
                    pet = petgen.design(rng, traits, tags, names, looks)
                    joined = int(row["created_at"] or now)
                    # she has been with them a while -- never before they joined
                    earliest = max(joined, now - 86400 * 150)
                    acquired = int(earliest + (max(earliest, now - 3600) - earliest) * rng.random())
                    petgen.write(conn, uid, pet, acquired, now, next_serial, rng)
                    job["given"] += 1
            job["done"] += len(chunk)
        _log(job, "finished: %d bots dealt a new pet, %d pets taken away, %d left as they were"
             % (job["given"], job["removed"], job["skipped"]))
        db.audit(None, "bots.pet_shuffle", "", {"given": job["given"], "removed": job["removed"],
                                                "skipped": job["skipped"], "chance": job["chance"]})
    except Exception as exc:
        traceback.print_exc()
        _log(job, "stopped: %s" % exc)
    finally:
        _finish(job)


def cancel() -> bool:
    with _lock:
        if _job and _job.get("running"):
            _job["cancel"] = True
            return True
    return False


def _finish(job: Dict[str, Any]) -> None:
    with _lock:
        job["running"] = False
        job["finished"] = _now()
        _finished.append({k: job.get(k) for k in (
            "id", "kind", "origin", "total", "done", "failed", "skipped", "changed", "given",
            "removed", "pets", "chance",
            "started", "finished", "names_llm", "names_generated", "duplicates")})
        del _finished[:-30]


def _run_create(job: Dict[str, Any]) -> None:
    rng = random.Random()
    try:
        remaining = job["total"]
        batch_size = 40
        while remaining > 0 and not job["cancel"]:
            size = min(batch_size, remaining)
            made = create_batch(size, rng, job)
            job["done"] += len(made)
            remaining -= size
            if not made:
                job["failed"] += size
        _log(job, "finished: %d created" % job["done"])
    except Exception as exc:
        traceback.print_exc()
        _log(job, "stopped: %s" % exc)
    finally:
        _finish(job)


def _run_delete(job: Dict[str, Any], uids: List[int]) -> None:
    from . import director as director_module
    director = director_module.get()
    try:
        names_rows: Dict[int, str] = {}
        for start in range(0, len(uids), 400):
            if job["cancel"]:
                break
            chunk = uids[start:start + 400]
            marks = ",".join("?" * len(chunk))
            for row in db.query("SELECT id, username FROM users WHERE id IN (%s)"
                                % marks, chunk):
                names_rows[int(row["id"])] = row["username"]
            director.remove_bots(chunk)
            with db.transaction() as conn:
                conn.execute("DELETE FROM users WHERE is_bot=1 AND id IN (%s)" % marks,
                             chunk)
            for uid in chunk:
                storage.remove(uid, names_rows.get(uid, ""))
            job["done"] += len(chunk)
        _log(job, "deleted %d bots" % job["done"])
        db.audit(None, "bots.delete", "", {"count": job["done"]})
    except Exception as exc:
        traceback.print_exc()
        _log(job, "stopped: %s" % exc)
    finally:
        try:
            director.reload()
        except Exception:
            traceback.print_exc()
        _finish(job)


# A shuffle is an admin's own choice: for a day afterwards the bots it dealt
# keep those hotbars -- loadout planning between games and hotbar changes in
# a round leave them be, and a restart's backfill never lays them out again.
HOLD_KEY = "bots.shuffle_hold"
HOLD_SECONDS = 24 * 3600
_held: Dict[str, Any] = {"at": 0, "uids": frozenset(), "loaded": False}


def _hold_state() -> Dict[str, Any]:
    if not _held["loaded"]:
        try:
            data = json.loads(db.get_meta(HOLD_KEY, "{}") or "{}")
        except (TypeError, ValueError):
            data = {}
        if not isinstance(data, dict):
            data = {}
        _held.update(at=int(data.get("at", 0) or 0),
                     uids=frozenset(int(u) for u in data.get("uids") or []), loaded=True)
    return _held


def shuffle_held(uid: int, now: Optional[int] = None) -> bool:
    """Did an admin's shuffle deal this bot its hotbar within the day?"""
    held = _hold_state()
    if not held["uids"]:
        return False
    return (now if now is not None else _now()) - held["at"] < HOLD_SECONDS and int(uid) in held["uids"]


def _hold(uids: Sequence[int], now: int) -> None:
    """Start (or extend) the hold for the bots a shuffle just dealt."""
    held = _hold_state()
    keep = held["uids"] if now - held["at"] < HOLD_SECONDS else frozenset()
    union = frozenset(int(u) for u in uids) | keep
    _held.update(at=now, uids=union, loaded=True)
    db.set_meta(HOLD_KEY, json.dumps({"at": now, "uids": sorted(union)}, separators=(",", ":")))


def _hotbar_ids(raw: Any) -> List[int]:
    """A saved hotbar as the five inventory ids (0 for an empty slot)."""
    try:
        values = json.loads(raw or "[]")
    except (TypeError, ValueError):
        values = []
    if not isinstance(values, list):
        values = []
    bar = [int(v) if isinstance(v, (int, float)) and int(v) > 0 else 0
           for v in values][:catalog.HOTBAR_SIZE]
    return bar + [0] * (catalog.HOTBAR_SIZE - len(bar))


def _run_shuffle(job: Dict[str, Any], uids: List[int]) -> None:
    """The shuffle, two hundred bots at a time: their inventories and hotbars
    read in one query each, the new hotbars written in one transaction.  A
    bot in a live round -- one with people in it -- is left alone, so nobody
    sees a bot's weapons change in its hands; that includes one that went
    into a live round after the button was pressed.  Bots asleep in a round
    take the new hotbar the next time their round is played for real."""
    from . import director as director_module
    rng = random.Random()
    usable: Dict[str, bool] = {}

    def is_usable(item_id: str) -> bool:
        if item_id not in usable:
            usable[item_id] = (catalog.get(item_id) or {}).get("slot") == "usable"
        return usable[item_id]

    try:
        director = director_module.running() or director_module.get()
        for start in range(0, len(uids), 200):
            if job["cancel"]:
                break
            chunk = uids[start:start + 200]
            live = director.live_uids()
            marks = ",".join("?" * len(chunk))
            owned: Dict[int, List[Tuple[int, str]]] = {uid: [] for uid in chunk}
            for row in db.query("SELECT id, user_id, item_id FROM inventory WHERE user_id IN (%s)"
                                " ORDER BY id" % marks, chunk):
                if is_usable(row["item_id"]):
                    owned[int(row["user_id"])].append((int(row["id"]), row["item_id"]))
            bars = {int(row["user_id"]): _hotbar_ids(row["hotbar"]) for row in db.query(
                "SELECT user_id, hotbar FROM avatars WHERE user_id IN (%s)" % marks, chunk)}
            writes = []
            for uid in chunk:
                if uid in live or uid not in bars:
                    job["skipped"] += 1
                    continue
                new = arms.shuffle_all(owned[uid], rng, bars[uid])
                mine = {inv for inv, _item in owned[uid]}
                if new == bars[uid] or any(inv and inv not in mine for inv in new):
                    job["skipped"] += 1
                    continue
                writes.append((json.dumps(new, separators=(",", ":")), _now(), uid))
            if writes:
                # these keep what they were dealt (see HOLD_SECONDS)
                _hold([w[2] for w in writes], _now())
            if writes:
                with db.transaction() as conn:
                    conn.executemany("UPDATE avatars SET hotbar=?, updated_at=? WHERE user_id=?",
                                     writes)
                job["changed"] += len(writes)
            job["done"] += len(chunk)
        _log(job, "finished: %d hotbars shuffled, %d left as they were"
             % (job["changed"], job["skipped"]))
        db.audit(None, "bots.shuffle", "", {"changed": job["changed"], "skipped": job["skipped"]})
    except Exception as exc:
        traceback.print_exc()
        _log(job, "stopped: %s" % exc)
    finally:
        _finish(job)


def _run_open_shuffle(job: Dict[str, Any], uids: List[int]) -> None:
    """The open shuffle, two hundred bots at a time.  Each bot not in a live
    round is dealt up to five different marketplace weapons at random
    (``arms.open_loadout``); any it does not own yet is added to its
    inventory -- a plain copy, no Unusual, marked as the shuffle's -- and
    the five are laid on its hotbar in their random order.  A weapon it
    already owns is not given twice: its first copy goes on the hotbar.
    The new items and hotbars of a batch are written in one transaction, so
    a bot never ends up with a hotbar naming items it does not have, and
    the bots dealt keep their hotbars for a day like a plain shuffle's."""
    from . import director as director_module
    rng = random.Random()
    try:
        pool = market_weapons()
        if not pool:
            job["skipped"] = len(uids)
            job["done"] = len(uids)
            _log(job, "finished: the marketplace has no weapons for sale right now")
            return
        director = director_module.running() or director_module.get()
        for start in range(0, len(uids), 200):
            if job["cancel"]:
                break
            chunk = uids[start:start + 200]
            live = director.live_uids()
            marks = ",".join("?" * len(chunk))
            have: Dict[int, Dict[str, int]] = {uid: {} for uid in chunk}
            for row in db.query("SELECT id, user_id, item_id FROM inventory WHERE user_id IN (%s)"
                                " ORDER BY id" % marks, chunk):
                have[int(row["user_id"])].setdefault(row["item_id"], int(row["id"]))
            bars = {int(row["user_id"]): _hotbar_ids(row["hotbar"]) for row in db.query(
                "SELECT user_id, hotbar FROM avatars WHERE user_id IN (%s)" % marks, chunk)}
            plans: List[Tuple[int, List[str]]] = []
            for uid in chunk:
                if uid in live or uid not in bars:
                    job["skipped"] += 1
                    continue
                picks = arms.open_loadout(pool, rng)
                if not picks:
                    job["skipped"] += 1
                    continue
                plans.append((uid, picks))
            if plans:
                now = _now()
                writes = []
                given = 0
                with db.transaction() as conn:
                    serial: Dict[str, int] = {}
                    for uid, picks in plans:
                        bar: List[int] = []
                        for item_id in picks:
                            inv = have[uid].get(item_id)
                            if inv is None:
                                if item_id not in serial:
                                    serial[item_id] = int(conn.execute(
                                        "SELECT COALESCE(MAX(serial),0) FROM inventory WHERE item_id=?",
                                        (item_id,)).fetchone()[0])
                                serial[item_id] += 1
                                cur = conn.execute(
                                    "INSERT INTO inventory(user_id,item_id,tier,effect,serial,"
                                    "acquired_at,source) VALUES(?,?,'normal','',?,?,'shuffle')",
                                    (uid, item_id, serial[item_id], now))
                                inv = int(cur.lastrowid)
                                have[uid][item_id] = inv
                                given += 1
                            bar.append(inv)
                        bar += [0] * (catalog.HOTBAR_SIZE - len(bar))
                        writes.append((json.dumps(bar[:catalog.HOTBAR_SIZE], separators=(",", ":")), now, uid))
                    conn.executemany("UPDATE avatars SET hotbar=?, updated_at=? WHERE user_id=?", writes)
                # these keep what they were dealt (see HOLD_SECONDS)
                _hold([w[2] for w in writes], now)
                job["changed"] += len(writes)
                job["given"] += given
            job["done"] += len(chunk)
        _log(job, "finished: %d bots dealt market weapons (%d new items in their inventories), "
             "%d left as they were" % (job["changed"], job["given"], job["skipped"]))
        db.audit(None, "bots.open_shuffle", "", {"changed": job["changed"], "given": job["given"],
                                                 "skipped": job["skipped"]})
    except Exception as exc:
        traceback.print_exc()
        _log(job, "stopped: %s" % exc)
    finally:
        _finish(job)


def auto_tick(t: float) -> None:
    """Grow the population by itself when auto-creation is switched on."""
    if not bot_config.get("creation.enabled"):
        _auto["carry"] = 0.0
        _auto["at"] = t
        return
    if t - _auto["at"] < 10.0:
        return
    elapsed = t - _auto["at"] if _auto["at"] else 10.0
    _auto["at"] = t
    with _lock:
        if _job and _job.get("running"):
            return
    target = int(bot_config.get("creation.target_population") or 0)
    have = int(db.scalar("SELECT COUNT(*) FROM users WHERE is_bot=1"))
    if have >= target:
        return
    rate = float(bot_config.get("creation.rate_per_minute") or 0)
    _auto["carry"] += rate * min(60.0, elapsed) / 60.0
    count = int(_auto["carry"])
    if count <= 0:
        return
    _auto["carry"] -= count
    start_create(min(count, target - have), origin="auto")


# ================================================================== names
def _taken(candidates: Sequence[str]) -> Set[str]:
    lowers = [c.lower() for c in candidates]
    if not lowers:
        return set()
    marks = ",".join("?" * len(lowers))
    rows = db.query("SELECT username_lower FROM users WHERE username_lower IN (%s)"
                    % marks, lowers)
    return {r["username_lower"] for r in rows}


def _ask_model(messages: List[Dict[str, str]], max_tokens: int,
               timeout: float) -> Optional[str]:
    """One request through the shared queue, waited for (with a timeout)."""
    client = llm.client()
    if not client.available():
        return None
    done = threading.Event()
    result: Dict[str, Any] = {}

    def finished(text, error):
        result["text"], result["error"] = text, error
        done.set()

    if not client.submit("names", llm.P_NAMES,
                         lambda: {"messages": messages, "max_tokens": max_tokens},
                         finished, ttl=timeout):
        return None
    if not done.wait(timeout + 5):
        return None
    return result.get("text")


def reserve_names(count: int, rng: random.Random,
                  job: Optional[Dict[str, Any]] = None) -> List[str]:
    source = bot_config.get("creation.username_source") or "llm_then_procedural"
    got: List[str] = []
    batch_taken: Set[str] = set()
    with _lock:
        batch_taken |= _reserved
    if source in ("llm", "llm_then_procedural") and llm.client().available():
        per = max(1, int(bot_config.get("creation.names_per_request") or 24))
        retries = int(bot_config.get("creation.username_retries") or 0)
        max_tokens = int(bot_config.get("llm.max_tokens_names") or 400)
        timeout = float(bot_config.get("llm.timeout_seconds") or 90)
        examples = {e.lower() for e in bot_config.get("creation.username_examples") or []}
        messages = prompts.names(min(per, max(count, 4)))
        rounds = 0
        while len(got) < count and rounds <= retries:
            rounds += 1
            reply = _ask_model(messages, max_tokens, timeout)
            if reply is None:
                if job:
                    _log(job, "the model did not answer the name request")
                break
            raw = names.parse_model_list(reply)
            cleaned: List[Tuple[str, str]] = []
            broken: List[str] = []
            for item in raw:
                name = names.normalise(item, rng)
                if not names.acceptable(name) or name.lower() in examples:
                    broken.append(str(item)[:30])
                    continue
                cleaned.append((str(item), name))
            in_db = _taken([n for _r, n in cleaned])
            duplicates: List[str] = []
            for original, name in cleaned:
                key = name.lower()
                if key in in_db or key in batch_taken:
                    duplicates.append(name)
                    continue
                batch_taken.add(key)
                got.append(name)
                if len(got) >= count:
                    break
            if job is not None:
                job["duplicates"] = job.get("duplicates", 0) + len(duplicates)
            if len(got) >= count:
                break
            # tell the model what went wrong and ask again, same conversation
            need = count - len(got)
            complaint = []
            if duplicates:
                complaint.append("These names are already taken: %s."
                                 % ", ".join(duplicates[:30]))
            if broken:
                complaint.append("These do not follow the rules: %s."
                                 % ", ".join(broken[:15]))
            if not raw:
                complaint.append("I could not read a JSON array of names in your answer.")
            complaint.append("Give me %d more usernames, all different from every "
                             "name so far. Answer with a JSON array only." % min(per, need))
            messages = messages + [{"role": "assistant", "content": reply[:2000]},
                                   {"role": "user", "content": " ".join(complaint)}]
            if job and (duplicates or broken):
                _log(job, "model repeated %d taken name(s)%s; asked for %d more"
                     % (len(duplicates), " and %d broken" % len(broken) if broken else "",
                        min(per, need)))
        if job is not None:
            job["names_llm"] = job.get("names_llm", 0) + len(got)
    if len(got) < count and source in ("procedural", "llm_then_procedural"):
        want = count - len(got)
        generated: List[str] = []
        guard = 0
        while len(generated) < want and guard < 8:
            guard += 1
            fresh = names.generate_unique(rng, set(batch_taken), (want - len(generated)) * 2)
            in_db = _taken(fresh)
            for name in fresh:
                key = name.lower()
                if key in in_db or key in batch_taken:
                    continue
                batch_taken.add(key)
                generated.append(name)
                if len(generated) >= want:
                    break
        got += generated
        if job is not None:
            job["names_generated"] = job.get("names_generated", 0) + len(generated)
    with _lock:
        _reserved.update(n.lower() for n in got)
    return got


def release_names(taken: Sequence[str]) -> None:
    with _lock:
        for name in taken:
            _reserved.discard(name.lower())


# ============================================================ profile text
OPENERS = {
    "tycoon_fan": ["burger tycoon grinder", "8 plots 8 empires", "golden arches or bust",
                   "my restaurant > yours", "fry station enjoyer"],
    "ctf_main": ["ctf or nothing", "red team forever", "blue team supremacy",
                 "flag runner", "crossroads main"],
    "payload_enjoyer": ["push the cart", "fortress team 2 main", "cart pusher 4 life",
                        "i live on dustworks"],
    "relay_regular": ["blackout relay tunnels are mine", "ironvale regular",
                      "i know every tunnel", "relay main"],
    "survivor": ["last light wave 20 club", "i always ring the bell", "medic main",
                 "tanks dont scare me", "harrow main street survivor",
                 "never leave a teammate down"],
    "collector": ["collecting every hat", "one day i will get an unusual",
                  "hat collector", "ask me about my hats"],
    "fashionista": ["outfit > kd", "fits on point", "drip check"],
    "sniper_main": ["longshot only", "sniper main", "headshots only"],
    "shotgun_rusher": ["shotgun in your face", "close range only"],
    "melee_maniac": ["blockblade gang", "i will bonk you"],
    "rocket_spammer": ["rocket jumping is a lifestyle", "blast launcher spam"],
    "music": ["music + games", "headphones always on", "lofi and ctf"],
    "anime": ["anime pfp energy", "watching one piece rn", "weeb and proud"],
    "sports": ["football on weekends", "go team"],
    "memes": ["professional memer", "no thoughts just vibes", "certified goofball"],
    "builder": ["i build things", "builder at heart"],
    "speedrunner": ["speedrunning everything", "any% burger tycoon"],
    "roleplayer": ["rp enjoyer", "lore first"],
    "streamer_wannabe": ["streaming soon", "future streamer"],
    "retro_gamer": ["old school gamer", "remember when this place was new"],
    "trader": ["trading hats, dm me", "always buying unusuals"],
    "artist": ["i draw stuff", "art + games"],
    "pets": ["my cat walks on my keyboard", "dog person"],
    "sweaty": ["tryhard and proud", "sweat mode on", "gg ez (jk)"],
    "newbie": ["new here!", "still learning lol", "just started"],
    "veteran": ["here since day one", "vet", "been here forever"],
    "chill": ["just vibing", "chill player", "here for fun"],
    "wholesome": ["be nice :)", "gg to everyone", "have a good day"],
    "trash_talker": ["you will lose", "get good", "ez"],
    "social_butterfly": ["add me!!", "friend me", "always down to play"],
    "night_owl": ["up at 3am", "night shift gamer"],
    "early_bird": ["morning gamer", "on before school"],
}
GENERIC = ["hi", "add me", "hello", "just playing", "gg", "i like this game",
           "dont message me for trades lol", "busy", "", "", "", ":)",
           "follow me", "hmm", "idk what to put here", "yes"]


def style_text(text: str, traits: Dict[str, float], rng: random.Random) -> str:
    """Rewrite a line in a persona's typing habits."""
    if not text:
        return text
    if traits.get("grammar", 0) > 0.55:
        text = text[:1].upper() + text[1:]
        if text[-1:] not in ".!?:)":
            text += "."
    elif traits.get("lower", 0) > 0.5:
        text = text.lower()
    if traits.get("caps", 0) > 0.4 and rng.random() < 0.5:
        text = text.upper()
    if traits.get("emoji", 0) > 0.4:
        text += " " + rng.choice([":D", "xD", ":P", "<3", ":)", "^_^", ";)"])
    return text[:180]


def _between_hours(pair, rng: random.Random) -> float:
    lo, hi = float(pair[0]), float(pair[1])
    return rng.uniform(min(lo, hi), max(lo, hi))


def procedural_profile(card: Dict[str, Any], rng: random.Random) -> Tuple[str, str]:
    tags = card["tags"]
    traits = card["traits"]
    quiet = traits.get("chatty", 0.4) < 0.25 or "loner" in tags or "shy" in tags
    if quiet and rng.random() < 0.5:
        blurb = ""
    else:
        pool: List[str] = []
        for tag in tags:
            pool += OPENERS.get(tag, [])
        parts = []
        if pool:
            parts.append(rng.choice(pool))
            if rng.random() < 0.4 and len(pool) > 1:
                second = rng.choice(pool)
                if second not in parts:
                    parts.append(second)
        if not parts or rng.random() < 0.25:
            generic = rng.choice(GENERIC)
            if generic:
                parts.append(generic)
        if "kid" in tags and rng.random() < 0.3:
            parts.append(str(rng.randint(10, 13)) + (" yrs" if rng.random() < 0.5 else ""))
        elif "teen" in tags and rng.random() < 0.25:
            parts.append(str(rng.randint(13, 18)))
        joiner = rng.choice([" | ", ". ", " - ", " / ", ", "])
        blurb = style_text(joiner.join(parts), traits, rng)
    locations = bot_config.get("creation.locations") or bot_config.DEFAULT_LOCATIONS
    location = rng.choice(locations) if locations else ""
    return blurb, location


def llm_profiles(cards: List[Dict[str, Any]], job: Optional[Dict[str, Any]]) -> Dict[str, Tuple[str, str]]:
    """About-me lines for a batch of bots from the model, keyed by name."""
    if not cards or not llm.client().available():
        return {}
    spec = prompts.profiles(cards)
    done = threading.Event()
    result: Dict[str, Any] = {}

    def finished(text, error):
        result["text"] = text
        done.set()

    timeout = float(bot_config.get("llm.timeout_seconds") or 90)
    if not llm.client().submit("profile", llm.P_PROFILE, lambda: spec, finished,
                               ttl=timeout):
        return {}
    if not done.wait(timeout + 5):
        return {}
    text = result.get("text") or ""
    start, end = text.find("["), text.rfind("]")
    out: Dict[str, Tuple[str, str]] = {}
    if start < 0 or end <= start:
        return out
    try:
        rows = json.loads(text[start:end + 1])
    except ValueError:
        return out
    if not isinstance(rows, list):
        return out
    by_order = [c["name"] for c in cards]
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            continue
        name = str(row.get("name") or (by_order[index] if index < len(by_order) else ""))
        about = prompts.tidy(str(row.get("about") or ""), "post", name) or ""
        location = str(row.get("location") or "")[:40]
        if name:
            out[name.lower()] = (about[:180], location)
    if job is not None:
        job["profiles_llm"] = job.get("profiles_llm", 0) + len(out)
    return out


# ============================================================== the things
def _choose_items(traits: Dict[str, float], tags: Sequence[str],
                  rng: random.Random) -> List[str]:
    lo, hi = bot_config.get("creation.items_owned") or [3, 16]
    appetite = 0.35 + traits.get("collector", 0.3) * 0.9 + traits.get("fashion", 0.4) * 0.4
    if "newbie" in tags:
        appetite *= 0.45
    if "veteran" in tags:
        appetite *= 1.3
    count = int(round(float(lo) + (float(hi) - float(lo)) * min(1.0, appetite * rng.uniform(0.45, 1.0))))
    wanted: List[str] = []

    def pick(slot: str, bias=None):
        pool = [it for it in catalog.by_slot(slot) if it["price"] > 0 and it["id"] not in wanted]
        if not pool:
            return
        weights = []
        for it in pool:
            w = 1.0 / (1.0 + it["price"] / 700.0)
            if it.get("rarity") in ("rare", "legendary"):
                w *= 0.5 + traits.get("collector", 0.3)
            if bias and it["id"] in bias:
                w *= 6.0
            weights.append(w)
        wanted.append(rng.choices(pool, weights)[0]["id"])

    # what this persona would go for first: the shirt for a tycoon fan, then
    # weapons (app/bots/arms.py) -- the shelf ones it likes, a hammer, a
    # medkit, and from the Event Armory for a veteran or a collector
    if ("tycoon_fan" in tags or "builder" in tags) and rng.random() < 0.6:
        wanted.append("shirt_burger")
    from ..models import crates
    armory = [it for it in catalog.by_slot("usable") if crates.in_armory(it)]
    wanted += arms.wanted(traits, tags, rng, armory)
    order = ["hair", "shirt", "pants", "hat", "face", "hat", "belt", "back", "hat",
             "shirt", "pants", "hat", "face", "hair", "hat", "back", "hat", "belt"]
    if traits.get("collector", 0) > 0.55:
        order = ["hat", "hat", "hair", "shirt", "hat", "pants", "hat", "face",
                 "hat", "back", "hat", "belt", "hat", "hat"] + order
    for slot in order:
        if len(wanted) >= count:
            break
        if slot == "hair" and rng.random() < 0.15:
            continue
        pick(slot)
    return list(dict.fromkeys(wanted))[:max(count, 0) + 2]


def _pick_share(shares: Any, rng: random.Random, fallback: str) -> str:
    """One option from a {option: percent} table (see ``profiles.*``)."""
    if not isinstance(shares, dict):
        return fallback
    total = sum(max(0.0, float(v or 0)) for v in shares.values())
    if total <= 0:
        return fallback
    roll = rng.random() * total
    for option, weight in shares.items():
        roll -= max(0.0, float(weight or 0))
        if roll < 0:
            return option
    return fallback


def profile_settings(rng: random.Random) -> Tuple[Dict[str, str], str, Dict[str, Any]]:
    """The privacy, theme and preferences a new bot starts with.

    Each setting is dealt on its own from the chances on the Profile Settings
    subtab.  Only the ones that differ from the site default are stored, the
    same as an account whose owner changed just those in the editor.
    """
    if not bot_config.get("profiles.vary"):
        return {}, "auto", {}
    privacy: Dict[str, str] = {}
    for key, default in users.PRIVACY_FIELDS.items():
        pick = _pick_share(bot_config.get("profiles." + key), rng, default)
        if pick in users.VISIBILITIES and pick != default:
            privacy[key] = pick
    theme = _pick_share(bot_config.get("profiles.theme"), rng, "auto")
    if theme not in users.THEMES:
        theme = "auto"
    prefs: Dict[str, Any] = {}
    if _pick_share(bot_config.get("profiles.messenger"), rng, "on") == "off":
        prefs["messenger"] = False
    return privacy, theme, prefs


def _colors(traits: Dict[str, float], rng: random.Random) -> Dict[str, str]:
    skin = rng.choice(SKIN)
    torso = rng.choice(PALETTE)
    legs = rng.choice(PALETTE)
    if traits.get("fashion", 0.4) > 0.55:
        # a coordinated look: neighbouring palette colours
        index = PALETTE.index(torso)
        legs = PALETTE[(index + rng.choice((-2, -1, 1, 2))) % len(PALETTE)]
    elif rng.random() < 0.18:
        legs = torso
    return {"head": skin, "left_arm": skin, "right_arm": skin, "torso": torso,
            "hips": legs, "left_leg": legs, "right_leg": legs}


def _history(joined: int, traits: Dict[str, float], rng: random.Random,
             now: int) -> Dict[str, Dict[str, int]]:
    days = max(0.0, (now - joined) / 86400.0)
    minutes = days * rng.uniform(4, 34) * (0.3 + traits.get("gamer", 0.6))
    minutes = min(minutes, 60 * 24 * 365 * 0.25)
    # only the worlds that are open: a new bot has no history in a retired one
    worlds = bot_config.OPEN_WORLD_IDS
    prefs = [max(0.05, traits.get("w_" + w, 1.0)) for w in worlds]
    total = sum(prefs)
    skill = traits.get("skill", 0.5)
    out = {}
    for world, pref in zip(worlds, prefs):
        share = minutes * pref / total * rng.uniform(0.6, 1.3)
        if share < 1:
            continue
        rate = 0.08 if world == "burger_tycoon" else 0.95
        kills = int(share * rate * (0.35 + skill * 1.3))
        deaths = int(share * rate * (1.45 - skill * 0.9))
        rounds = int(share / (9 if world != "blackout_relay" else 24))
        if world == "last_light":
            # the horde dies by the dozen; a survivor dies once a round or so
            kills = int(share * (2.5 + skill * 6.0))
            deaths = int(share * 0.05 * (1.6 - skill))
            rounds = int(share / 26)
        win_rate = 0.3 + skill * 0.35
        module = _event_worlds.by_id(world)
        if module is not None:
            # an event world says how its rounds go: how often anybody is
            # knocked out there (nobody, in a race), how long a round runs
            # and how often one is won (rarely, in a free-for-all)
            plan = module.HISTORY
            kills = int(share * plan.get("kills", 0.9) * (0.35 + skill * 1.3))
            deaths = int(share * plan.get("deaths", plan.get("kills", 0.9))
                         * (1.45 - skill * 0.9))
            rounds = int(share / plan.get("round_minutes", 6.0))
            win_rate = plan.get("win", 0.45) * (0.6 + skill * 0.8)
        zkills = 0
        if world == "last_light":
            kills, zkills = 0, kills      # the infected are not kills
        out[world] = {"kills": kills, "zkills": zkills, "deaths": deaths, "rounds": rounds,
                      "wins": int(rounds * min(0.95, win_rate)),
                      "playtime": int(share * 60),
                      "score": int(kills * 10 + share * (6 + traits.get("objective", 0.6) * 12)),
                      "visits": max(1, int(share / rng.uniform(12, 45)))}
    return out


# ================================================================ creation
def create_batch(count: int, rng: random.Random,
                 job: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    now = _now()
    reserved = reserve_names(count, rng, job)
    if not reserved:
        if job:
            _log(job, "no usable names -- nothing created in this batch")
        return []
    try:
        cards = _design(reserved, rng, now, job)
        created = _write(cards, now)
    finally:
        release_names(reserved)
    if not created:
        return []
    for card in created:
        try:
            _badges(card, rng)
        except Exception:
            import traceback
            traceback.print_exc()
    _after(created, rng, now)
    if job:
        job["pets"] = int(job.get("pets") or 0) + sum(1 for c in created if c.get("pet_inv"))
        _log(job, "created %d: %s%s" % (len(created),
                                        ", ".join(c["name"] for c in created[:6]),
                                        "..." if len(created) > 6 else ""))
    return created


def _design(reserved: List[str], rng: random.Random, now: int,
            job: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    weights = bot_config.get("personas.tag_weights") or {}
    t_lo, t_hi = bot_config.get("creation.tags_per_bot") or [6, 9]
    d_from, d_to = bot_config.get("creation.join_date") or ["2022-01-01", ""]
    start = bot_config.date_to_ts(d_from)
    end = min(now, bot_config.date_to_ts(d_to, end=True))
    if end <= start:
        start = end - 86400
    female = float(bot_config.get("creation.female_share") or 45) / 100.0
    c_lo, c_hi = bot_config.get("creation.credits") or [150, 14000]
    unusual = float(bot_config.get("creation.unusual_chance") or 0)
    off_window = bot_config.get("presence.offline_hours") or [1, 48]
    # the share of new bots that arrive with a pet (app/bots/petgen.py), and
    # the names and looks already taken, so no two pets are alike
    pet_chance = max(0.0, min(1.0, float(bot_config.get("creation.pet_chance") or 0) / 100.0))
    pet_names, pet_looks = petgen.taken() if pet_chance > 0 else (set(), set())
    # pets draw from their own stream (seeded from this batch's names), so
    # the rest of every bot is drawn exactly as it was before pets existed
    pet_rng = random.Random("pets:" + ",".join(reserved) + ":%d" % now)
    cards = []
    for name in reserved:
        tags = personas.draw_tags(rng, rng.randint(int(t_lo), int(t_hi)), weights)
        traits = personas.derive_traits(tags, rng)
        # new accounts are more common than old ones
        joined = int(start + (end - start) * (rng.random() ** 0.8))
        if rng.random() < 0.85:
            # most accounts are regulars: last seen inside the usual offline gap
            last_seen = int(max(joined, now - _between_hours(off_window, rng) * 3600))
        else:
            # the rest drifted away for a while and are coming back
            recency = rng.random() ** 2.2
            last_seen = int(max(joined, now - (now - joined) * recency * 0.3))
        privacy, theme, prefs = profile_settings(rng)
        wealth = traits.get("wealth", 0.5)
        credits = int(float(c_lo) + (float(c_hi) - float(c_lo)) * min(1.0, rng.random() ** 1.6 * (0.5 + wealth)))
        cards.append({
            "name": name, "tags": tags, "traits": traits, "joined": joined,
            "last_seen": last_seen, "credits": credits,
            "body": "female" if rng.random() < female else "male",
            "colors": _colors(traits, rng),
            "items": _choose_items(traits, tags, rng),
            "unusual": unusual,
            "privacy": privacy, "theme": theme, "prefs": prefs,
            "history": _history(joined, traits, rng, now)
            if bot_config.get("creation.seed_stats") else {},
            "pet": (petgen.design(pet_rng, traits, tags, pet_names, pet_looks)
                    if pet_chance > 0 and pet_rng.random() < pet_chance else None),
        })
    source = bot_config.get("creation.profile_source") or "llm_then_procedural"
    texts: Dict[str, Tuple[str, str]] = {}
    if source in ("llm", "llm_then_procedural"):
        for start_at in range(0, len(cards), 12):
            texts.update(llm_profiles(cards[start_at:start_at + 12], job))
    for card in cards:
        text = texts.get(card["name"].lower())
        if text is None and source in ("procedural", "llm_then_procedural"):
            text = procedural_profile(card, rng)
        card["blurb"], card["location"] = text or ("", "")
        card["generator"] = "llm" if card["name"].lower() in texts else "procedural"
    return cards


def _series_of(item: Dict[str, Any]):
    """The crate a crate-only item came out of, or None for a shelf item."""
    from ..models import crates
    if item["id"] not in crates.CRATE_EXCLUSIVE:
        return None
    for series in crates.SERIES.values():
        if item["id"] in series["loot"]:
            return series
    return crates.SERIES["classic"]


def _cost(item: Dict[str, Any]) -> int:
    """What a bot paid for an item: the market's price (an Event Armory
    piece's premium included), or for anything that only comes out of a
    crate, the crate and key it took to get it."""
    from ..models import crates
    series = _series_of(item)
    if series is None:
        return crates.price_of(item)
    return (crates.price_of(catalog.get(series["crate"]))
            + crates.price_of(catalog.get(series["key"])))


def _bought(item: Dict[str, Any]) -> str:
    series = _series_of(item)
    if series is None:
        return "Bought %s" % item["name"]
    return "Opened a %s: %s" % (series["name"], item["name"])


def _write(cards: List[Dict[str, Any]], now: int) -> List[Dict[str, Any]]:
    rng = random.Random()
    created: List[Dict[str, Any]] = []
    with db.transaction() as conn:
        serial: Dict[str, int] = {}

        def next_serial(item_id: str) -> int:
            if item_id not in serial:
                serial[item_id] = int(conn.execute(
                    "SELECT COALESCE(MAX(serial),0) FROM inventory WHERE item_id=?",
                    (item_id,)).fetchone()[0])
            serial[item_id] += 1
            return serial[item_id]

        visits_per_world: Dict[str, int] = {}
        for card in cards:
            owned = [it for it in (catalog.get(i) for i in card["items"]) if it]
            spent = sum(_cost(it) for it in owned)
            pet = card.get("pet")
            opening = card["credits"] + spent + (petgen.price(pet) if pet else 0)
            place_visits = sum(h["visits"] for h in card["history"].values())
            cur = conn.execute(
                "INSERT OR IGNORE INTO users(username, username_lower, password_hash,"
                " created_at, last_seen, last_login, credits, is_admin, blurb,"
                " location, place_visits, theme, privacy, pinned, prefs, controls,"
                " is_bot) VALUES(?,?,?,?,?,?,?,0,?,?,?,?,?,'[]',?,'{}',1)",
                (card["name"], card["name"].lower(), BOT_PASSWORD_HASH,
                 card["joined"], card["last_seen"], card["last_seen"],
                 card["credits"], card["blurb"], card["location"], place_visits,
                 card["theme"], json.dumps(card["privacy"]),
                 json.dumps(card.get("prefs") or {})))
            if not cur.rowcount:
                continue          # somebody registered that name meanwhile
            uid = int(cur.lastrowid)
            card["id"] = uid
            # ledger: the opening grant, then what it bought
            balance = opening
            ledger = [(uid, opening, balance, "Welcome bonus", card["joined"])]
            when = card["joined"]
            shown = owned[:4]
            for it in shown:
                when = min(now, when + rng.randint(600, 86400 * 20))
                balance -= _cost(it)
                ledger.append((uid, -_cost(it), balance, _bought(it), when))
            pet_at = when
            if pet:
                # she was bought on the market like anybody's, and her outfit
                # a little after
                when = min(now, when + rng.randint(3600, 86400 * 25))
                pet_at = when
                species_price = int(petgen.pet_model.SPECIES[pet["species"]]["price"])
                balance -= species_price
                label = (catalog.get(pet["item_id"]) or {}).get("name") or \
                    petgen.pet_model.SPECIES[pet["species"]]["name"]
                ledger.append((uid, -species_price, balance, "Bought %s" % label, when))
                wardrobe = petgen.price(pet) - species_price
                if wardrobe:
                    when = min(now, when + rng.randint(600, 86400 * 10))
                    balance -= wardrobe
                    pieces = len(pet.get("outfit") or [])
                    ledger.append((uid, -wardrobe, balance,
                                   "Bought %d pet item%s" % (pieces, "" if pieces == 1 else "s"), when))
            rest = owned[4:]
            if rest:
                when = min(now, when + rng.randint(600, 86400 * 40))
                total = sum(_cost(it) for it in rest)
                balance -= total
                ledger.append((uid, -total, balance, "Bought %d items" % len(rest), when))
            conn.executemany(
                "INSERT INTO credit_ledger(user_id,delta,balance_after,reason,"
                "actor_id,created_at) VALUES(?,?,?,?,NULL,?)", ledger)
            # inventory: the starter kit every account gets, then purchases
            rows: Dict[str, List[Tuple[int, str]]] = {}
            for item_id in catalog.STARTER_ITEMS:
                inv = conn.execute(
                    "INSERT INTO inventory(user_id,item_id,tier,effect,serial,"
                    "acquired_at,source) VALUES(?,?,'normal','',?,?,'starter')",
                    (uid, item_id, next_serial(item_id), card["joined"]))
                rows.setdefault(item_id, []).append((int(inv.lastrowid), "normal"))
            for it in owned:
                tier, effect = "normal", ""
                series = _series_of(it)
                if it["slot"] == "hat" and rng.random() < card["unusual"]:
                    pool = series["effects"] if series else catalog.EFFECT_IDS
                    tier, effect = "unusual", rng.choice(pool)
                inv = conn.execute(
                    "INSERT INTO inventory(user_id,item_id,tier,effect,serial,"
                    "acquired_at,source) VALUES(?,?,?,?,?,?,?)",
                    (uid, it["id"], tier, effect, next_serial(it["id"]),
                     min(now, card["joined"] + rng.randint(600, 86400 * 60)),
                     "crate:%s" % series["id"] if series else "market"))
                rows.setdefault(it["id"], []).append((int(inv.lastrowid), tier))
            equipped, hotbar, pinned = _outfit(card, rows, rng)
            conn.execute(
                "INSERT INTO avatars(user_id,colors,equipped,hotbar,body_type,updated_at)"
                " VALUES(?,?,?,?,?,?)",
                (uid, json.dumps(card["colors"]), json.dumps(equipped),
                 json.dumps(hotbar), card["body"], card["last_seen"]))
            if pinned:
                conn.execute("UPDATE users SET pinned=? WHERE id=?",
                             (json.dumps(pinned), uid))
            if pet:
                card["pet_inv"] = petgen.write(conn, uid, pet, pet_at, now, next_serial, rng)
            conn.execute(
                "INSERT INTO bot_profiles(user_id,tags,traits,voice,generator,created_at)"
                " VALUES(?,?,?,?,?,?)",
                (uid, ",".join(card["tags"]), personas.pack_traits(card["traits"]),
                 "", card["generator"], now))
            for world, h in card["history"].items():
                conn.execute(
                    "INSERT INTO game_stats(user_id,world_id,kills,deaths,wins,rounds,"
                    "playtime,score,zkills) VALUES(?,?,?,?,?,?,?,?,?)",
                    (uid, world, h["kills"], h["deaths"], h["wins"], h["rounds"],
                     h["playtime"], h["score"], h.get("zkills", 0)))
                visits_per_world[world] = visits_per_world.get(world, 0) + h["visits"]
            created.append(card)
        for world, count in visits_per_world.items():
            conn.execute("UPDATE world_stats SET visits=visits+? WHERE world_id=?",
                         (count, world))
    return created


def _outfit(card: Dict[str, Any], rows: Dict[str, List[Tuple[int, str]]],
            rng: random.Random) -> Tuple[Dict[str, int], List[int], List[int]]:
    equipped: Dict[str, int] = {}
    by_slot: Dict[str, List[Tuple[int, str, str]]] = {}
    for item_id, copies in rows.items():
        item = catalog.get(item_id)
        if not item:
            continue
        for inv_id, tier in copies:
            by_slot.setdefault(item["slot"], []).append((inv_id, tier, item_id))
    for slot in catalog.SLOTS:
        options = by_slot.get(slot) or []
        if not options:
            continue
        unusual = [o for o in options if o[1] == "unusual"]
        paid = [o for o in options if catalog.get(o[2])["price"] > 0]
        if slot == "hat" and rng.random() < 0.18 and not unusual:
            continue        # some people just do not wear a hat
        choice = (unusual or paid or options)
        equipped[slot] = rng.choice(choice)[0]
    # the hotbar: the free three, and the weapons it bought (app/bots/arms.py)
    hotbar = arms.lay_out([(inv_id, item_id) for inv_id, _tier, item_id in by_slot.get("usable", [])],
                          card.get("traits") or {}, rng)
    pinned: List[int] = []
    showable = [o for o in by_slot.get("hat", []) if o[1] == "unusual"] + \
        [o for s in ("hat", "back", "usable", "shirt") for o in by_slot.get(s, [])
         if catalog.get(o[2])["price"] >= 600]
    if showable and rng.random() < 0.55:
        pinned = [o[0] for o in showable[:rng.randint(1, 3)]]
    return equipped, hotbar, list(dict.fromkeys(pinned))


def _badges(card: Dict[str, Any], rng: random.Random) -> None:
    """Badges to match the history: a bot that has played two hundred rounds
    of Last Light has revived somebody, and its profile should say so.  The
    stats are booked the way a game host would (app/models/badges.py), so the
    levels come out of the same ladders as everyone else's, and about half
    of the bots that earned something wear their best one."""
    from ..models import badges
    traits = card["traits"]
    skill = traits.get("skill", 0.5)
    objective = traits.get("objective", 0.6)
    changes: List[Tuple[str, int, str]] = []
    ll = card["history"].get("last_light")
    if ll and ll["rounds"]:
        rounds, kills = ll["rounds"], ll["kills"] + ll.get("zkills", 0)
        best = int(min(46, 3 + skill * rng.uniform(8, 34) + min(10, rounds / 20)))
        changes += [("ll_kills", kills, "add"),
                    ("ll_headshots", int(kills * (0.08 + skill * 0.3)), "add"),
                    ("ll_specials", int(kills * rng.uniform(0.03, 0.07)), "add"),
                    ("ll_revives", int(rounds * rng.uniform(0.2, 2.2) * (0.5 + objective)), "add"),
                    ("ll_waves", int(rounds * rng.uniform(3, 4 + skill * 10)), "add"),
                    ("ll_best_wave", best, "max"),
                    ("ll_tanks", int(rounds * rng.uniform(0.02, 0.25) * skill), "add"),
                    ("ll_defuses", int(rounds * rng.uniform(0.0, 0.6) * skill), "add"),
                    ("ll_untouched", int(rounds * rng.uniform(0.0, 0.3) * skill * skill), "add")]
        if best >= 5:
            areas = ["town", "hospital", "docks", "camp"]
            rng.shuffle(areas)
            for area in areas[:1 + min(3, int(rounds / rng.uniform(15, 60)))]:
                changes.append(("ll_area_%s" % area, 1, "max"))
    br = card["history"].get("blackout_relay")
    if br and br["rounds"]:
        rounds = br["rounds"]
        captures = int(rounds * rng.uniform(0.1, 1.4) * (0.4 + objective))
        changes += [("br_kills", br["kills"], "add"),
                    ("br_captures", captures, "add"),
                    ("br_returns", int(rounds * rng.uniform(0.1, 1.2) * (0.4 + objective)), "add"),
                    ("br_carrier_kills", int(rounds * rng.uniform(0.05, 0.7) * (0.3 + skill)), "add"),
                    ("br_wins", br["wins"], "add"),
                    ("br_defends", int(br["kills"] * rng.uniform(0.04, 0.16)), "add"),
                    ("br_clutch", int(captures * rng.uniform(0.0, 0.08)), "add"),
                    ("br_sudden", int(rounds * rng.uniform(0.0, 0.02)), "add")]
    for module in _event_worlds.modules():
        played = card["history"].get(module.WORLD["id"])
        if played and played.get("rounds"):
            changes += list(module.history_badges(played, traits, rng))
    if not changes:
        return
    badges.record_many(card["id"], [c for c in changes if c[1] > 0], notify=False)
    held = badges.earned(card["id"])
    if held and rng.random() < 0.55:
        best = max(held.items(), key=lambda kv: (kv[1]["level"], rng.random()))[0]
        badges.set_worn(card["id"], best)


def usable_owned(uid: int) -> List[Tuple[int, str]]:
    """(inventory id, item id) for every weapon and held item an account owns."""
    return [(int(r["id"]), r["item_id"]) for r in db.query(
        "SELECT id, item_id FROM inventory WHERE user_id=? ORDER BY id", (uid,))
        if (catalog.get(r["item_id"]) or {}).get("slot") == "usable"]


def change_hotbar(uid: int, traits: Dict[str, float],
                  rng: random.Random) -> Optional[List[Optional[Dict[str, Any]]]]:
    """Change up one bot's hotbar (the Bots Zone's "Hotbar changes"): a
    different pick and order from what is already in its own inventory
    (``arms.change_up``) -- nothing is bought or given -- saved like any
    hotbar.  Returns the new hotbar in the join ticket's compact form, for a
    round the bot is playing in, or None when nothing changed (a bot with
    only the free three has nothing to change)."""
    return _rehotbar(uid, lambda owned, current: arms.change_up(owned, traits, rng, current))


def plan_loadout(uid: int, traits: Dict[str, float], rng: random.Random,
                 unsettled: bool = False) -> bool:
    """Between games (Dynamic Modifiers' "Loadout planning"): a bot looks
    through its inventory and chooses which weapons to take into its next
    game (``arms.plan``), saved like any hotbar.  Only what it owns: nothing
    is bought or given.  True when the hotbar changed."""
    return _rehotbar(uid, lambda owned, current: arms.plan(owned, traits, rng, current,
                                                           unsettled)) is not None


def _rehotbar(uid: int, choose) -> Optional[List[Optional[Dict[str, Any]]]]:
    """Lay one bot's hotbar out again with ``choose(owned, current)`` and
    save it.  Refused -- None -- when nothing changed or the new hotbar
    would hold anything that isn't in the bot's own inventory.  Returns the
    new hotbar in the join ticket's compact form."""
    from ..models import avatars
    if shuffle_held(uid):
        return None              # an admin dealt this hotbar today: it stays
    owned = usable_owned(uid)
    raw = avatars.raw_avatar(uid)["hotbar"]
    current = [int(x or 0) for x in list(raw)[:catalog.HOTBAR_SIZE]]
    current += [0] * (catalog.HOTBAR_SIZE - len(current))
    new = choose(owned, current)
    mine = {inv for inv, _item in owned}
    if new == current or any(inv and inv not in mine for inv in new):
        return None
    db.execute("UPDATE avatars SET hotbar=?, updated_at=? WHERE user_id=?",
               (json.dumps(new, separators=(",", ":")), _now(), uid))
    return avatars.compact(avatars.descriptor(uid))["hotbar"]


def backfill_arms(limit: int = 50000) -> Dict[str, int]:
    """Arm the bots made before they bought weapons of their own, and lay
    out the hotbars that need it.

    A bot that owns nothing beyond the free three buys what its persona
    wants (``arms.wanted``), paid from its balance like any purchase, with
    the ledger line to show for it -- what it can't afford it goes without.
    Its hotbar is then laid out from its inventory (``arms.lay_out``) when
    it needs to be: it just bought something, or the hotbar is empty, holds
    something the bot no longer owns, or carries only the free three while
    the bot owns better.  Any other hotbar is the bot's own -- dealt by an
    admin's shuffle, planned between games, changed up in a round -- and
    stays exactly as it is: this runs every time the director starts, and
    it must never undo those.  A second run changes nothing."""
    from ..models import crates, economy, inventory
    armory = [it for it in catalog.by_slot("usable") if crates.in_armory(it)]
    rows = db.query(
        "SELECT u.id, bp.traits, bp.tags, a.hotbar FROM users u"
        " JOIN bot_profiles bp ON bp.user_id=u.id JOIN avatars a ON a.user_id=u.id"
        " WHERE u.is_bot=1 ORDER BY u.id LIMIT ?", (int(limit),))
    armed = laid = 0
    for row in rows:
        uid = int(row["id"])
        try:
            traits = personas.unpack_traits(row["traits"] or "")
            tags = [t for t in (row["tags"] or "").split(",") if t]

            owned = usable_owned(uid)
            bought = False
            if not any(not arms.free(item_id) for _inv, item_id in owned):
                for item_id in arms.wanted(traits, tags, random.Random(uid * 104729 + 17), armory):
                    item = catalog.get(item_id)
                    if item is None or inventory.owns_item(uid, item_id):
                        continue
                    try:
                        economy.spend(uid, crates.price_of(item), _bought(item))
                    except economy.EconomyError:
                        continue
                    inventory.grant(uid, item_id, source="market", allow_unusual=False)
                    bought = True
                if bought:
                    armed += 1
                    owned = usable_owned(uid)
            current = _hotbar_ids(row["hotbar"])
            item_of = dict(owned)
            carried = [inv for inv in current if inv]
            valid = bool(carried) and all(inv in item_of for inv in carried)
            owns_better = any(not arms.free(item_id) for _inv, item_id in owned)
            carries_better = any(not arms.free(item_of[inv]) for inv in carried if inv in item_of)
            if valid and not bought and (carries_better or not owns_better):
                continue                 # its own hotbar: leave it be
            hotbar = arms.lay_out(owned, traits, random.Random(uid * 7919 + 3))
            if current != hotbar:
                db.execute("UPDATE avatars SET hotbar=?, updated_at=? WHERE user_id=?",
                           (json.dumps(hotbar, separators=(",", ":")), _now(), uid))
                laid += 1
        except Exception:
            import traceback
            traceback.print_exc()
    return {"armed": armed, "hotbars": laid}


def backfill_badges(limit: int = 400) -> int:
    """Give bots made before badges existed the badges their history earns.

    Runs once when the director starts (and is a no-op after that): any bot
    with game stats but no badge stats is booked from those stats."""
    rows = db.query(
        "SELECT u.id, bp.traits FROM users u JOIN bot_profiles bp ON bp.user_id=u.id"
        " WHERE u.is_bot=1 AND NOT EXISTS (SELECT 1 FROM badge_stats s WHERE s.user_id=u.id)"
        " AND EXISTS (SELECT 1 FROM game_stats g WHERE g.user_id=u.id) LIMIT ?", (int(limit),))
    done = 0
    for row in rows:
        uid = int(row["id"])
        history = {}
        for g in db.query("SELECT * FROM game_stats WHERE user_id=?", (uid,)):
            history[g["world_id"]] = {"kills": int(g["kills"]), "deaths": int(g["deaths"]),
                                      "zkills": int(g["zkills"] or 0),
                                      "wins": int(g["wins"]), "rounds": int(g["rounds"])}
        card = {"id": uid, "history": history,
                "traits": personas.unpack_traits(row["traits"] or "")}
        try:
            _badges(card, random.Random(uid * 7919))
            done += 1
        except Exception:
            import traceback
            traceback.print_exc()
    return done


def _after(created: List[Dict[str, Any]], rng: random.Random, now: int) -> None:
    from . import director as director_module
    director = director_module.get()
    for card in created:
        storage.write_account(card["id"], card["name"], {
            "id": card["id"], "username": card["name"], "is_bot": True,
            "tags": card["tags"], "tag_labels": personas.labels(card["tags"]),
            "persona": personas.describe(card["tags"]),
            "traits": card["traits"], "joined": card["joined"],
            "blurb": card["blurb"], "location": card["location"],
            "body_type": card["body"], "colors": card["colors"],
            "items": card["items"], "starting_credits": card["credits"],
            "profile_text_from": card["generator"], "created_at": now,
        })
    director.add_bots([{"id": c["id"], "tags": ",".join(c["tags"]),
                        "traits": personas.pack_traits(c["traits"]),
                        "last_seen": c["last_seen"]} for c in created])
    if bot_config.get("creation.seed_friendships"):
        _seed_friends(director, created, rng, now)
    db.audit(None, "bots.create", "", {"count": len(created),
                                       "names": [c["name"] for c in created[:20]]})
    from .. import console
    console.note("%d bot%s created" % (len(created), "" if len(created) == 1 else "s"))


def _seed_friends(director, created: List[Dict[str, Any]], rng: random.Random,
                  now: int) -> None:
    """Older accounts arrive with the friends they would already have."""
    depth = int(bot_config.get("friends.depth") or 0)
    pairs = []
    keys: Set[Tuple[int, int]] = set()
    for card in created:
        i = director.index_of(card["id"])
        if i < 0:
            continue
        age_days = (now - card["joined"]) / 86400.0
        target = director.friend_target[i] * min(1.0, age_days / 240.0) * rng.uniform(0.3, 0.9)
        wanted = int(target)
        seen: Set[int] = set()
        guard = 0
        engine = director.chatter
        while len(seen) < wanted and guard < wanted * 6 + 10:
            guard += 1
            if engine is not None:
                j = engine.candidate(i, depth, tries=10)
            else:
                j = rng.randrange(director.n) if director.n else -1
                if j >= 0 and personas.shared(director.masks[i], director.masks[j]) < depth:
                    j = -1
            if j < 0 or j == i or j in seen:
                continue
            if director.friends[j] >= director.friend_target[j]:
                continue
            seen.add(j)
            other = int(director.uids[j])
            key = (min(card["id"], other), max(card["id"], other))
            if key in keys:
                continue
            keys.add(key)
            when = int(card["joined"] + rng.random() * max(60, now - card["joined"]))
            pairs.append((card["id"], other, min(now, when)))
    if pairs:
        social.seed_friendships(pairs)
        with director.lock:
            for a, b, _w in pairs:
                for uid in (a, b):
                    k = director.index_of(uid)
                    if k >= 0:
                        director.friends[k] = min(65000, director.friends[k] + 1)


def population() -> int:
    return int(db.scalar("SELECT COUNT(*) FROM users WHERE is_bot=1"))
