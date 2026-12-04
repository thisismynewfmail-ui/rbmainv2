#!/usr/bin/env python3
"""Database connection pool checks (app/db.py), on a scratch database.

    python3 tools/dbtests.py

A long-running server once ran itself out of file descriptors because every
thread that had ever touched the database kept a connection for life.  These
checks hold the pool to what replaced that: a request hands its connection
back, a thread that ends still holding one has it taken back, the number
open at once stays under the cap however many threads come and go, and the
descriptors the process holds stay flat across thousands of threads.
"""
from __future__ import annotations

import os
import pathlib
import random
import sys
import tempfile
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from app import config  # noqa: E402

config.DB_PATH = pathlib.Path(tempfile.mkdtemp(prefix="bh-dbtests-")) / "db.sqlite3"

from app import db  # noqa: E402

PASSED = 0
FAILED = []


def check(name, ok, detail=""):
    global PASSED
    if ok:
        PASSED += 1
        print("  PASS  %s" % name)
    else:
        FAILED.append(name)
        print("  FAIL  %s  -- %s" % (name, detail))


def open_files():
    try:
        return len(os.listdir("/proc/self/fd"))
    except OSError:
        return None


def in_thread(fn):
    out = {}

    def run():
        try:
            out["value"] = fn()
        except BaseException as exc:      # pragma: no cover - reported below
            out["error"] = exc
    t = threading.Thread(target=run)
    t.start()
    t.join()
    if "error" in out:
        raise out["error"]
    return out.get("value")


def main():
    db.init_db()
    db.execute("CREATE TABLE IF NOT EXISTS t (x INTEGER)")
    db.RECLAIM_EVERY = 0.2

    print("== hand back and take back")
    before = db.pool_stats()

    def request():
        db.query("SELECT 1")
        lent = db.pool_stats()["lent"]
        db.release()
        return lent
    lent_during = in_thread(request)
    after = db.pool_stats()
    check("a request holds a connection while it works and hands it back",
          lent_during == before["lent"] + 1 and after["lent"] == before["lent"],
          (before, lent_during, after))
    check("the connection it handed back waits idle for the next one",
          after["idle"] >= 1, after)

    opened = db.pool_stats()["opened"]
    for _ in range(20):
        in_thread(request)
    check("twenty requests in a row reuse it rather than opening more",
          db.pool_stats()["opened"] == opened, db.pool_stats())

    in_thread(lambda: db.query("SELECT 1"))        # ends without handing back
    time.sleep(0.3)
    in_thread(request)                             # the next borrower reclaims
    check("a thread that ends holding a connection has it taken back",
          db.pool_stats()["lent"] == before["lent"], db.pool_stats())

    def mid_transaction():
        with db.transaction() as conn:
            conn.execute("INSERT INTO t VALUES (1)")
            db.release()                           # must not give it away
            conn.execute("INSERT INTO t VALUES (2)")
        db.release()
        return db.scalar("SELECT count(*) FROM t")
    check("handing back inside a transaction is a no-op, and it commits",
          in_thread(mid_transaction) == 2)

    def rollback():
        try:
            with db.transaction() as conn:
                conn.execute("INSERT INTO t VALUES (3)")
                raise RuntimeError("abandon")
        except RuntimeError:
            pass
        db.release()
        return db.scalar("SELECT count(*) FROM t")
    check("a failed transaction rolls back and the connection is clean",
          in_thread(rollback) == 2)

    print("== thousands of threads")
    hold = threading.Event()

    def holder():
        db.query("SELECT 1")
        hold.wait()
    holders = [threading.Thread(target=holder, daemon=True) for _ in range(12)]
    for h in holders:
        h.start()

    def errand():                                  # a bot's: never hands back
        db.query("SELECT count(*) FROM t")
        with db.transaction() as conn:
            conn.execute("INSERT INTO t VALUES (?)", (random.random(),))

    def page():
        try:
            db.query("SELECT 1")
            db.execute("INSERT INTO t VALUES (0)")
        finally:
            db.release()

    rows0 = db.scalar("SELECT count(*) FROM t")
    fds = []
    peak_open = [0]
    stop = threading.Event()

    def watch():
        while not stop.is_set():
            st = db.pool_stats()
            peak_open[0] = max(peak_open[0], st["idle"] + st["lent"] + st["opening"])
            time.sleep(0.005)
    watcher = threading.Thread(target=watch, daemon=True)
    watcher.start()
    ran = 0
    for rnd in range(30):
        batch = [threading.Thread(target=random.choice((errand, page, page)))
                 for _ in range(150)]
        for t in batch:
            t.start()
        for t in batch:
            t.join()
        ran += len(batch)
        if rnd in (4, 29):
            fds.append(open_files())
    stop.set()
    watcher.join()
    hold.set()
    rows = db.scalar("SELECT count(*) FROM t") - rows0
    check("every one of %d threads got its writes in" % ran, rows == ran, rows)
    check("never more than %d connections open at once" % db.MAX_OPEN,
          peak_open[0] <= db.MAX_OPEN + 1, "peak %d" % peak_open[0])
    check("none had to open past the cap", db.pool_stats()["over_cap"] == 0,
          db.pool_stats())
    if fds[0] is not None:
        check("open files stay flat across them (%s then %s)" % (fds[0], fds[-1]),
              fds[-1] <= fds[0] + 40 and fds[-1] < 3 * db.MAX_OPEN, fds)

    print()
    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    if FAILED:
        print("  failed: " + "; ".join(FAILED))
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
