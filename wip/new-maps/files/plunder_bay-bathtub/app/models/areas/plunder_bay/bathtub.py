"""Rub-a-Dub Bay (Plunder Bay) -- what the website and the bots' chat know of it.

The place: app/game/maps/events/plunder_bay/bathtub.py; its twist, the
bubbles: app/game/worlds/area_rules/plunder_bay/bathtub.py; what the client
draws of both: static/js/worlds/plunder_bay/bathtub.js.
"""
from __future__ import annotations

AREA = {
    "name": "Rub-a-Dub Bay",
    "blurb": "The seven seas in somebody's bathtub: a giant rubber duck run aground with an engine room in its "
             "belly and the idol on its head, hills of soap, a sponge full of caves, a storybook propped open on "
             "two enormous knees -- walk across the pages, there is an X on the map. Then the tap runs, the bath "
             "foams up, and great bubbles rise: step into one and float home over everybody's heads, until "
             "somebody bursts it.",
}

TWIST = {
    "kind": "bubbles",
    "line": "The tap's running -- bubbles! Step into one and ride it home, and burst theirs!",
    "mind": "mind the bubbles",
    "says": "the tap runs in Rub-a-Dub Bay and the crews float home in bubbles",
    "place": "a bathtub with somebody enormous in it, two toy galleons, a giant rubber duck and islands of soap and sponge",
}

BADGES = [
    ("pb_rub_a_dub", "Rub-a-Dub-Dub", "pb_bubbles", [1, 5, 15, 40, 100],
     ["Soap Dodger", "Bath Toy", "Bubble Rider", "Suds Captain", "Admiral of the Tub"],
     "Rode a bubble with treasure in your arms and brought it home to your crew's hold, in Rub-a-Dub Bay.",
     "em_pb_bubble", "loads floated home"),
    ("pb_burst", "Burst Your Bubble", "pb_pops", [1, 10, 40, 120, 300],
     ["Pin", "Prickly", "Party Pooper", "Pop Star", "Sharp Practice"],
     "Burst the bubbles with treasure in them -- or with a rival in them -- in Rub-a-Dub Bay.",
     "em_pb_pop", "bubbles burst"),
]
