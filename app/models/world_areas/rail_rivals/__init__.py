"""Rail Rivals's newer maps, in the order the world page lists them (see the
package above).  Append only."""
from __future__ import annotations

from typing import Any, Callable, Dict, Mapping, Optional, Tuple, Union

ORDER = [
]


# ------------------------------------------------------- for the cards here
# What each side of an event is to a bot hearing of it, and the relation it
# usually has to it (app/bots/speech.py picks its stock lines by relation):
# it did it, it was done to the bot's own cart, a teammate did it, neither.
SIDES = (("me", "actor"), ("cart", "victim"), ("mine", "ally"), ("other", "neutral"))

Words = Mapping[str, Union[str, Tuple[str, str]]]


def telling(table: Mapping[str, Words]
            ) -> Callable[[str, Dict[str, Any], str, str], Optional[Tuple[str, str]]]:
    """A card's ``describe``, from a table of what each kind of event reads
    like from each side::

        describe = telling({
            "rr_sluice": {
                "me": "You opened the sluice on %(company)s's line.",
                "cart": "%(by)s opened the sluice on YOUR line: the cart waits.",
                "mine": "Your teammate %(by)s opened the sluice on the other line.",
                "other": "%(by)s opened a sluice."}})

    ``cart`` is told when the event's ``team`` is the bot's own (it happened
    to its cart) and ``mine`` when somebody on its side did it; a side left
    out hears ``other``, which every event needs.  Where the usual relation
    is wrong -- a cart that got safely over is good news -- a side is
    ``(text, relation)``.  The words may use ``%(by)s``, ``%(what)s`` (the
    place) and ``%(company)s`` (whose cart it is about)."""
    def describe(kind: str, event: Dict[str, Any], name: str, team: str
                 ) -> Optional[Tuple[str, str]]:
        words = table.get(kind)
        if words is None:
            return None
        by = str(event.get("by") or "")
        is_so = {"me": bool(by) and by == name,
                 "cart": bool(team) and str(event.get("team") or "") == team,
                 "mine": bool(team) and str(event.get("by_team") or "") == team,
                 "other": True}
        fields = {"by": by or "somebody", "what": str(event.get("what") or "the track"),
                  "company": str(event.get("company") or "the other company")}
        for side, relation in SIDES:
            said = words.get(side)
            if said is None or not is_so[side]:
                continue
            text, relation = said if isinstance(said, tuple) else (said, relation)
            return text % fields, relation
        return None
    return describe
