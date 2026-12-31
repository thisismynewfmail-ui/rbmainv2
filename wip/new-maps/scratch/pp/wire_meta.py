p='app/models/event_worlds/prop_panic.py'
s=open(p).read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:120])
    s = s.replace(old, new)

sub('''from typing import Any, Dict, List, Optional, Tuple

WORLD: Dict[str, Any] = {''','''from typing import Any, Dict, List, Optional, Tuple

from .. import areas as _areas

WORLD: Dict[str, Any] = {''')
sub('''                 "hider must become something else before the curtain goes up; and at the Big Red "
                 "Barn a twister throws anything caught in the open."},
''','''                 "hider must become something else before the curtain goes up; and at the Big Red "
                 "Barn a twister throws anything caught in the open."
                 + _areas.listed(_areas.happens("prop_panic"), " In the newest places, ", ".")},
''')
sub('''# Every place as the texts name it, what to mind there and what happens
# there (the description and the language model's prompt are built from
# this, so a new place needs a line here and its entry in WORLD["areas"])
MINDS = {''','''# the places that bring all their own files (app/models/areas/prop_panic/)
WORLD["areas"] += _areas.entries("prop_panic")

# Every place as the texts name it, what to mind there and what happens
# there (the description and the language model's prompt are built from
# this; the places with files of their own say it in their TWIST)
MINDS = {''')
sub('''_WORDS = {4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
          11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen"}
''','''MINDS.update({area_id: (name, tw["mind"], tw["says"])
              for area_id, name, tw in _areas.twists("prop_panic")})
''')
sub('''# how many things a hider can be across the places: len(catalogue.KINDS) in
# app/game/maps/events/prop_panic/catalogue.py (kept here as a number, so the
# web side never imports game code; tools/eventtests.py's selftest checks it)
DISGUISES = 220
''','''# how many things a hider can be across the places: the ones in
# app/game/maps/events/prop_panic/catalogue.py, and what each place with files
# of its own says it adds (``DISGUISES`` in its data module).  Kept as numbers,
# so the web side never imports game code; tools/eventtests.py's selftest
# checks them all
DISGUISES = 220 + sum(int(getattr(module, "DISGUISES", 0))
                      for _, module in _areas.modules("prop_panic"))
''')
sub('''WORLD["description"] = WORLD["description"] % {"n": _WORDS[len(WORLD["areas"])],
''','''WORLD["description"] = WORLD["description"] % {"n": _areas.spelled(len(WORLD["areas"])),
''')
sub('''     "At the Big Red Barn, found a hider the twister had thrown.", "em_pp_tornado", "twister finds"),
    ("pp_every_room"''','''     "At the Big Red Barn, found a hider the twister had thrown.", "em_pp_tornado", "twister finds"),
    *_areas.badges("prop_panic"),
    ("pp_every_room"''')
sub('''     "Won a round in each of Prop Panic's %s places." % _WORDS[len(WORLD["areas"])], "em_pp_map",
     "places"),
''','''     "Won a round in each of Prop Panic's %s places." % _areas.spelled(len(WORLD["areas"])),
     "em_pp_map", "places"),
''')
sub('''TWIST_STATS = ["pp_transfig", "pp_inspector", "pp_engine", "pp_gravity", "pp_cosmic", "pp_cuckoo", "pp_scene", "pp_twister"]
''','''TWIST_STATS = ["pp_transfig", "pp_inspector", "pp_engine", "pp_gravity", "pp_cosmic", "pp_cuckoo", "pp_scene", "pp_twister"] + \\
    [spec[2] for spec in _areas.badges("prop_panic")]
''')
sub('''     "Tock & Sons Curiosities: every cuckoo clock strikes and each cuckoo points out the nearest "
     "hider."),
]
''','''     "Tock & Sons Curiosities: every cuckoo clock strikes and each cuckoo points out the nearest "
     "hider."),
    ("pp_twist", "The place's twist", 35,
     "One of the newest places: its twist is starting."),
    *_areas.speech("prop_panic"),
]

# what a bot hears as the twist of one of the newest places starts: its line,
# and (``hide``, if it has one) the hiders' side of it
_TWISTS = {tw["kind"]: tw for _, _, tw in _areas.twists("prop_panic")}
''')
sub('''        return ("The clocks are about to strike -- get away from them before the cuckoos come "
                "out.", "victim")
    return None
''','''        return ("The clocks are about to strike -- get away from them before the cuckoos come "
                "out.", "victim")
    if kind == "pp_twist":
        twist = _TWISTS.get(str(event.get("twist") or "")) or {}
        line = str(twist.get("line") or "The place's twist is starting!")
        if str(event.get("team") or "") == team:
            return (line, "ally")
        return (str(twist.get("hide") or line), "victim")
    return _areas.describe("prop_panic", kind, event, name, team)
''')
sub('''    ("pp_cuckoo", "victim"): ["away from the clocks", "run", "not the cuckoo", "tick tock"],
}
''','''    ("pp_cuckoo", "victim"): ["away from the clocks", "run", "not the cuckoo", "tick tock"],
    ("pp_twist", "ally"): ["here we go", "watch for it", "eyes open", "one will slip now"],
    ("pp_twist", "victim"): ["uh oh", "not now", "shhh", "here it comes"],
    **_areas.canned("prop_panic"),
}
''')
sub('''          "throw glitter bombs. There are %(n)s places: %(places)s. Players talk in short bursts: 'found one', 'that lamp moved', "
''','''          "throw glitter bombs. There are %(n)s places: %(places)s. Players talk in short "
          "bursts: 'found one', 'that lamp moved', "
''')
sub('''              "n": _WORDS[len(WORLD["areas"])], "places": _places("prompt")}
''','''              "n": _areas.spelled(len(WORLD["areas"])), "places": _places("prompt")}
''')
open(p,'w').write(s)
