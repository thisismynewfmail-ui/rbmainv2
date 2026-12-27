"""Tall Order: sixteen restaurants, one tray.

A balancing act for one thumb.  The waiter walks by himself; the player slides
his feet left and right under a stack of plates that leans, whips and topples
like the real thing, and flicks up to toss the whole of it over whatever is in
the way.  Everything earned is multiplied by how many plates are being
carried, so the question at every table is the same: take more, or serve some?

The rules are ``static/js/pocket/worlds/tall_order/rules.js``, the game around
them ``static/js/pocket/worlds/tall_order.js`` (which opens with the guide for
whoever builds a map), and the maps ``maps_a.js``, ``maps_b.js``, ``maps_c.js``.

The stars were measured by letting the autopilot play every map with its eyes
spoiled to four levels of skill (``tall_order/bot.js``): one star is a
newcomer's decent second go, two a player who has understood the floor, three
a proud one."""
from __future__ import annotations

from typing import Any, Dict, List

WORLD: Dict[str, Any] = {
    "id": "tall_order",
    "name": "Tall Order",
    "genre": "Balancing Act",
    "added": "2026-12-27",
    "tagline": "Carry forty plates. Mind the dog. Do not drop the jelly.",
    "description": (
        "You are the waiter with the tallest stack of plates in the world, walking through a restaurant that will not "
        "keep still. One thumb slides your feet left and right under a tower that leans, whips and wobbles like the real "
        "thing, with a small pink jelly called Wibble on top, looking the way it is about to go. Every table asks the "
        "same question: take more plates, because everything you earn is multiplied by how many you are carrying, or "
        "serve some, because you would like to live? Sixteen restaurants, sixteen ideas about standing still: a tortoise "
        "that walks, a whale under the floorboards, customers who are penguins, and a waiter eighty studs tall who is you. "
        "When it goes, it goes gloriously."
    ),
    "colors": ["#ff7a59", "#ffd23a", "#3aa0e8"],
    "features": ["16 restaurants", "One thumb", "64 odd plates to collect", "Hats for a jelly", "Race a friend's best tower", "Runs of two minutes"],
    "howto": [
        {"title": "Go under it", "text": "Slide your thumb anywhere. The stack leans right, you slide right."},
        {"title": "Take and serve", "text": "Gold mats give you plates, green mats take them. What you earn is multiplied by what you carry."},
        {"title": "Flick up: Hup!", "text": "Toss the whole stack in the air to hop over things. While it is up there it cannot fall, so get under it."},
        {"title": "Nearly is worth more", "text": "Hang on past the tipping point and bring it back. The closer it was, the more it pays."},
    ],
    "guide": {
        "intensity": "gentle",
        "kind": "Balancing game",
        "note": "Gentle, silly slapstick played with one thumb. Runs last about two minutes; crockery is harmed, nobody else is.",
    },
    "scripts": [
        "/static/js/pocket/worlds/tall_order/rules.js",
        "/static/js/pocket/worlds/tall_order/bot.js",
        "/static/js/pocket/worlds/tall_order/crockery.js",
        "/static/js/pocket/worlds/tall_order/people.js",
        "/static/js/pocket/worlds/tall_order/things.js",
        "/static/js/pocket/worlds/tall_order/cupboard.js",
        "/static/js/pocket/worlds/tall_order.js",
        "/static/js/pocket/worlds/tall_order/maps_a.js",
        "/static/js/pocket/worlds/tall_order/maps_b.js",
        "/static/js/pocket/worlds/tall_order/maps_c.js",
    ],
    "needs": [],
    # The last table pays by the square of the stack: ninety plates after a
    # third double shift are 82,000 in one go.
    "score_rate": 3000,
    "score_burst": 100000,
    "maps": [
        {"id": "nans", "name": "Nan's Front Room", "difficulty": 1, "stars": [7500, 16500, 28000],
         "twist": "Nans do not take no for an answer: walk within reach and up it goes.",
         "blurb": "It was only going to be a small extension. Four hundred metres of carpet later, every nan in town has moved in, "
                  "and not one of them believes you have eaten."},
        {"id": "slow_food", "name": "Slow Food", "difficulty": 1, "stars": [6500, 12500, 18000],
         "twist": "The floor is walking: left foot, right foot. He stops to smell the flowers.",
         "blurb": "A restaurant on the back of the biggest tortoise in the world. He set off for the seaside in 1904. "
                  "Your table will be ready shortly."},
        {"id": "bouncy_castle", "name": "The King's Bouncy Castle", "difficulty": 2, "stars": [5000, 13000, 17500],
         "twist": "At the top of every bounce the plates weigh nothing. Move then.",
         "blurb": "The King asked for a castle for his birthday. He did not say what kind. One royal banquet, forty knights "
                  "in full armour, shoes off please."},
        {"id": "moving_house", "name": "Moving House", "difficulty": 2, "stars": [5000, 9000, 15000],
         "twist": "Lean the way it is flashing. The driver changes his mind.",
         "blurb": "The restaurant is moving today. Nobody has told the customers. Somebody should also have mentioned that it "
                  "is the driver's first lesson."},
        {"id": "penguins", "name": "Table for Forty", "difficulty": 2, "stars": [6500, 11500, 17000],
         "twist": "You carry the customers, and the whole tower leans towards fish.",
         "blurb": "At the South Pole the customers will not walk to their tables. It is cold, they are short, and you have a tray."},
        {"id": "butterflies", "name": "The Butterfly House", "difficulty": 2, "stars": [13000, 26000, 35000],
         "twist": "Keep still and butterflies land on you. Each one multiplies everything.",
         "blurb": "Butterflies will settle on anything that keeps still. Nobody has ever kept this still with this many plates."},
        {"id": "whale", "name": "Something Under the Floor", "difficulty": 3, "stars": [6500, 15000, 19500],
         "twist": "The floor has a lump in it, and it swims. Ride it.",
         "blurb": "A charming floating restaurant on a quiet blue bay. The locals say there is a whale. The floorboards say so too."},
        {"id": "canteen", "name": "Fish Finger Friday", "difficulty": 3, "stars": [6500, 15500, 20000],
         "twist": "What hits your stack sticks, and weighs. Serve or hop to shake it off.",
         "blurb": "Fish Finger Friday. It took eleven seconds for somebody to throw a pea."},
        {"id": "socks_only", "name": "Socks Only", "difficulty": 3, "stars": [5500, 11000, 15000],
         "twist": "Polish slides, rugs grip. Decide early, then trust it.",
         "blurb": "The palace floors were waxed this morning. Shoes are forbidden. Running is forbidden. Stopping is, "
                  "regrettably, out of the question."},
        {"id": "lazy_susan", "name": "The World's Laziest Susan", "difficulty": 3, "stars": [6000, 10000, 13000],
         "twist": "The table turns, and up is not up. Watch the cat's paw.",
         "blurb": "One round table for five hundred. The only way to serve the middle is to walk on it. Please do not turn the "
                  "table while the waiter is-- oh."},
        {"id": "belfry", "name": "The Belfry", "difficulty": 3, "stars": [6500, 13500, 17500],
         "twist": "The tables are on the ceiling. Be tall, and lean your top to them.",
         "blurb": "Fine dining for bats. The tables are on the ceiling, the soup is on the ceiling, and tall waiters are "
                  "strongly preferred."},
        {"id": "bottle", "name": "Dusting Day", "difficulty": 4, "stars": [6000, 10500, 19500],
         "twist": "The bottle tips towards the eye. Downhill you run, uphill you crawl.",
         "blurb": "The SS Souffl\u00e9 is the finest ship ever built in a bottle. Nothing has gone wrong on board in ninety years. "
                  "But today somebody is dusting."},
        {"id": "peak_time", "name": "Peak Time", "difficulty": 4, "stars": [7000, 13500, 17500],
         "twist": "It tips towards you, and towards whoever you have fed. Serve both sides.",
         "blurb": "The highest restaurant in the Alps, and it stands on the point. Do tell us which side you would like to sit "
                  "on. Then please do not move."},
        {"id": "gravity_meter", "name": "Gravity on the Meter", "difficulty": 4, "stars": [7000, 13000, 26000],
         "twist": "Three beeps and nothing weighs anything. Be still, then be underneath.",
         "blurb": "The last diner before nowhere. Good pie, great view, and the gravity is on a coin meter. When it starts to "
                  "beep, stay very, very still."},
        {"id": "blackout", "name": "Dinner in the Dark", "difficulty": 5, "stars": [5000, 11000, 14500],
         "twist": "You can only see by the light of a wobbling plate.",
         "blurb": "Pitch black, by popular demand. The food is wonderful. Probably. That was a chair."},
        {"id": "bigger_waiter", "name": "The Bigger Waiter", "difficulty": 5, "stars": [7000, 11500, 17000],
         "twist": "The waiter carrying you copies every step you take, a second late.",
         "blurb": "You are carrying forty plates across a restaurant. The restaurant is on a tray. You should really see who is "
                  "carrying the tray."},
    ],
}

#: Struck on a round plate with a cherry-red rim.
FAMILY = ("pk_tall_order", {"mesh": "disc", "face": "#fff7e6", "ribbon": "#d8293f", "wing": "#e8eef5", "wing_mesh": "wing"})

BADGES: List[tuple] = [
    ("to_served", "Silver Service", "to_served", [50, 300, 1200, 4000, 12000, 40000],
     ["Washer-Up", "Trainee", "Waiter", "Head Waiter", "Legend of the Lunch Rush", "Fed the World"],
     "Plates that got there.", "em_to_cloche", "plates served"),
    ("to_tall", "Head for Heights", "to_tall", [9, 18, 32, 47, 53, 67],
     ["Taller Than My Pet", "Taller Than Me", "Taller Than a Lamp Post", "Taller Than a Bus", "Taller Than a Giraffe",
      "Taller Than a House"],
     "The tallest you have ever stood under.", "em_to_tower", "plates tall"),
    ("to_saves", "Nerves of Jelly", "to_saves", [10, 60, 250, 1000, 3500, 10000],
     ["Wobbler", "Swayer", "Leaner", "Teeterer", "Unspillable", "Wibble's Hero"],
     "It was going. You went under it.", "em_to_wibble", "saves"),
    ("to_miracle", "Plucked From the Air", "to_miracle", [1, 8, 30, 100, 300, 1000],
     ["Phew", "Lucky", "Really Lucky", "Not Luck", "Definitely Not Luck", "How"],
     "Saved when it could not be.", "em_to_hand", "miracles"),
    ("to_bells", "Ring for Service", "to_bells", [3, 20, 80, 250, 800, 2500],
     ["Ding", "Ding Ding", "Bell Hop", "Chimer", "Carillon", "The Whole Cathedral"],
     "Five bells, one stack, no hands.", "em_to_bell", "sets of bells"),
    ("to_clean", "Not a Chip", "to_clean", [1, 5, 20, 60, 150, 400],
     ["Careful", "Tidy", "Spotless", "Immaculate", "Unbreakable", "Fine Bone China"],
     "Everything you took out, you brought in.", "em_to_plate", "clean shifts"),
    ("to_cupboard", "The Good China", "to_cupboard", [4, 12, 24, 40, 56, 64],
     ["A Side Plate", "A Shelf", "A Dresser", "A Cabinet", "A Whole Kitchen", "The Set"],
     "Odd plates with a good home.", "em_to_cupboard", "odd plates"),
    ("to_smash", "Opa!", "to_smash", [50, 300, 1500, 5000, 15000, 50000],
     ["Oops", "Butterfingers", "Crash Course", "Whole Dresser", "Bull (in a Shop)", "Force of Nature"],
     "Everybody drops a few. Some of us have a gift.", "em_to_smash", "plates dropped"),
]

DERIVED: Dict[str, str] = {}
