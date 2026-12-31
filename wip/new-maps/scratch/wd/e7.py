edits = [
('''from typing import Any, Dict, List, Optional, Tuple

# every place and its twist in a phrase: the world's description and the
# language model's picture of it are built from these, so a new place is
# one line here (and its entry in WORLD["areas"])
PLACES: List[Tuple[str, str]] = [
''',
'''from typing import Any, Dict, List, Optional, Tuple

from .. import areas as _areas

# every place and its twist in a phrase: the world's description and the
# language model's picture of it are built from these, so a new place is
# one line here (and its entry in WORLD["areas"]) -- or its TWIST, for one
# that brings files of its own
PLACES: List[Tuple[str, str]] = [
'''),
('''     "the lamps gutter out in the tomb and the camp and nobody can see who is who)"),
]


def _said(items: List[str]) -> str:
''',
'''     "the lamps gutter out in the tomb and the camp and nobody can see who is who)"),
]
# the places that bring all their own files (app/models/areas/whodunit/)
PLACES += list(zip(_areas.happens("whodunit"), _areas.said("whodunit")))


def _said(items: List[str]) -> str:
'''),
('''         "script": "/static/js/worlds/whodunit/tomb.js"},
    ],
    "areas_note": "Two cases in each place, then the party moves on somewhere else.",
''',
'''         "script": "/static/js/worlds/whodunit/tomb.js"},
    ] + _areas.entries("whodunit"),
    "areas_note": "Two cases in each place, then the party moves on somewhere else.",
'''),
('''     "Caught the murderer in the middle of a sandstorm.", "em_wd_sandstorm", "sandstorm catches"),
    ("wd_every_scene", "Every Scene", "wd_areas", _every_place(len(WORLD["areas"])),
''',
'''     "Caught the murderer in the middle of a sandstorm.", "em_wd_sandstorm", "sandstorm catches"),
    *_areas.badges("whodunit"),
    ("wd_every_scene", "Every Scene", "wd_areas", _every_place(len(WORLD["areas"])),
'''),
('''    ("wd_escape", "Got away with it", 55,
     "The murderer won: nobody was left to stop them."),
]
''',
'''    ("wd_escape", "Got away with it", 55,
     "The murderer won: nobody was left to stop them."),
    *_areas.speech("whodunit"),
]
'''),
('''        if who == name or name in who.split(" and "):
            return ("You got away with it.", "actor")
        return ("%s got away with it." % who, "victim")
    return None
''',
'''        if who == name or name in who.split(" and "):
            return ("You got away with it.", "actor")
        return ("%s got away with it." % who, "victim")
    return _areas.describe("whodunit", kind, event, name, team)
'''),
('''    by = str(event.get("by") or "somebody")
    me = bool(event.get("by")) and by == name
    del team
    if kind == "wd_body":
''',
'''    by = str(event.get("by") or "somebody")
    me = bool(event.get("by")) and by == name
    if kind == "wd_body":
'''),
('''    ("wd_escape", "victim"): ["gg", "how did nobody catch them", "it was them all along",
                              "next time"],
}
''',
'''    ("wd_escape", "victim"): ["gg", "how did nobody catch them", "it was them all along",
                              "next time"],
    **_areas.canned("whodunit"),
}
'''),
]
