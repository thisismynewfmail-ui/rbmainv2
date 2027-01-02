"""A world's built map, kept on disk between one start and the next.

Building a world's map runs the code of every place in it, which takes from a
second to the better part of a minute; and every world's host does it at once
when the server starts.  The map only changes when the code does, so a game
host keeps what it built under ``data/mapcache/``, named by a digest of the
source it was built from, and the next start reads it back in a moment (the
bots' graph over it is kept the same way: ``app/game/bots/nav.py``).

Only the game hosts read this.  The tools and the tests always build.
"""
from __future__ import annotations

import hashlib
import marshal
import os
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict

from ... import config
from . import solo

SOURCES = ("game", "models")         # every module a map could draw on is under app/ in these


def digest() -> str:
    """What every map there is was built from, in sixteen characters."""
    seen = hashlib.sha1(("%s %d" % (sys.version, marshal.version)).encode())
    root = Path(__file__).resolve().parents[2]
    for part in SOURCES:
        for path in sorted((root / part).rglob("*.py")):
            seen.update(str(path.relative_to(root)).encode())
            seen.update(path.read_bytes())
    return seen.hexdigest()[:16]


def load(world_id: str, build: Callable[[], Dict[str, Any]]) -> Dict[str, Any]:
    """The map of ``world_id``: read back if this very code has built it
    before, built (and kept) otherwise."""
    if solo.wanted() is not None:
        return build()
    folder = Path(config.DATA_DIR) / "mapcache"
    try:
        path = folder / ("%s-%s.map" % (world_id, digest()))
    except OSError:
        return build()
    try:
        with open(path, "rb") as handle:
            data = marshal.load(handle)
        if isinstance(data, dict) and data.get("parts"):
            return data
    except (OSError, ValueError, EOFError, TypeError):
        pass                         # not there, or cut short: build it
    started = time.time()
    data = build()
    if time.time() - started < 0.5:
        return data                  # quicker to build than to keep
    temp = "%s.%d.tmp" % (path, os.getpid())
    try:
        folder.mkdir(parents=True, exist_ok=True)
        with open(temp, "wb") as handle:
            marshal.dump(data, handle)
        for old in folder.glob("%s-*.map" % world_id):
            old.unlink()
        os.replace(temp, path)
    except (OSError, ValueError):    # a full disk, a value marshal cannot hold
        try:
            os.unlink(temp)
        except OSError:
            pass
    return data
