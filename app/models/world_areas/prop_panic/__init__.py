"""Prop Panic's newer maps, in the order the world page lists them (see the
package above).  Append only.

Besides what every world's cards carry (``AREA``, ``SPEECH``, ``CANNED``,
``describe``), a card here says

``DISGUISES``   how many disguises of its own the place brings (what its map
                module draws with ``catalogue.kinds_of``), so the world page
                can count every one without reading any game code

and :func:`two_sides` writes its ``describe`` for it.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, Optional, Sequence, Tuple

ORDER = [
]


def two_sides(told: Dict[str, Sequence[str]]) -> Callable[..., Optional[Tuple[str, str]]]:
    """A card's ``describe``, from how each of the place's events reads to
    the seekers and how it reads to the hiders -- and, third, to the hider
    it is about, when it is about one::

        describe = two_sides({"pp_bakery": (
            "The ovens are open: anything that has gone cold is a hider.",
            "The ovens are open -- get next to something warm.")})

    ``{what}``, ``{by}`` and ``{where}`` in a line are the event's own (the
    rules' ``event(what=...)``)."""
    def describe(kind: str, event: Dict[str, Any], name: str, team: str
                 ) -> Optional[Tuple[str, str]]:
        lines = told.get(kind)
        if lines is None:
            return None
        by = str(event.get("by") or "")
        if len(lines) > 2 and by and by == name:
            line, relation = lines[2], "victim"
        elif str(event.get("team") or "") == team:       # (the seekers' team)
            line, relation = lines[0], "ally"
        else:
            line, relation = lines[1], "victim"
        for key, nobody in (("what", "something"), ("by", "somebody"), ("where", "somewhere")):
            line = line.replace("{%s}" % key, str(event.get(key) or nobody))
        return line, relation
    return describe
