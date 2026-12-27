"""Fair Share: draw a line, let go, and see how fair you were.

Two twins are watching, and so is a goat who eats whatever was unfair.  One
line across a dish of studded bricks cuts it exactly where it was drawn, the
halves go on a pair of scales, and the scales say 49.6 | 50.4.  The game is
static/js/pocket/worlds/fair_share.js (its opening comment is the guide to
laying another table); what the site needs to know is here.
"""
from __future__ import annotations

WORLD = {
    "id": "fair_share",
    "name": "Fair Share",
    "genre": "Slice and Weigh",
    "added": "2026-12-27",
    "tagline": "Cut it exactly in half. They are watching. So is the goat.",
    "description": (
        "Two very competitive twins want exactly the same amount of whale pie, and you are holding the pizza wheel. "
        "Press beside the dish, swing the string until it feels level, and let go. It splits precisely where you "
        "drew, the halves thump on to a great brass scale, the beam trembles, and it says 49.6 | 50.4. Whatever was "
        "unfair goes to Remainder, a goat with a belt that is already on its last hole. Sixteen occasions, sixteen "
        "pairs of twins, and at every table the knife is something else: a clock's hands, a railway car, a beam of "
        "light, a pair of scissors. Everybody can cut. The whole game is in the last half centimetre before you let go."
    ),
    "colors": ["#F28A1E", "#2F7FE0", "#FFD95E"],
    "features": ["16 maps", "144 dishes to frame", "Fractions by feel", "Friends at the table", "One hungry goat",
                 "One thumb, any way up"],
    "howto": [
        {"title": "Press, swing, let go", "text": "Press beside the dish and a string snaps out from your thumb. Swing "
                                                  "it until both sides look the same, then lift. It cuts exactly where "
                                                  "the string was."},
        {"title": "Level is fair", "text": "The closer you were, the longer the scales make you wait. Level always "
                                           "means right, whether they asked for halves, thirds or a fifth."},
        {"title": "Mind the goat", "text": "He eats whatever was unfair, and he nibbles the dish if you dither. Fill "
                                           "him up and his belt goes ping. Perfect cuts make him thinner."},
        {"title": "Be fair in a row", "text": "Every fair cut warms the twins up, from back to back to best friends, "
                                              "and every cut is worth more."},
        {"title": "If it looks like string, snip it", "text": "Tap anything in the scenery that looks like string. "
                                                              "Drag the sky to look around. Something golden is hiding."},
    ],
    "guide": {
        "intensity": "gentle", "kind": "Slicing and sharing",
        "note": "A calm, funny game about cutting things fairly. It quietly practises fractions, area, symmetry and "
                "estimating, and nobody is ever told they are wrong.",
    },
    "scripts": [
        "/static/js/pocket/worlds/fair_share.js",
        "/static/js/pocket/worlds/fair_share/knife.js",
        "/static/js/pocket/worlds/fair_share/sounds.js",
        "/static/js/pocket/worlds/fair_share/cast.js",
        "/static/js/pocket/worlds/fair_share/book.js",
        "/static/js/pocket/worlds/fair_share/maps_a.js",
        "/static/js/pocket/worlds/fair_share/maps_b.js",
        "/static/js/pocket/worlds/fair_share/maps_c.js",
    ],
    # the richest single cut there is: dead even, at once, best twins, in a finale, on the map that pays double
    "score_rate": 3500,
    "score_burst": 24000,
    "maps": [
        {"id": "tape_line", "name": "The Line Down the Middle",
         "blurb": "One bedroom, two twins, one roll of masking tape. It goes up the wall, over the ceiling, across the "
                  "cat and out of the window. Nobody may cross it. Except you.",
         "twist": "The tape moves. Pay back last time's unfairness with your next cut.",
         "difficulty": 1, "stars": [18500, 31000, 45000]},
        {"id": "midnight", "name": "One Minute to Midnight",
         "blurb": "Eve was born at 11.59 on New Year's Eve. Jan was born two minutes later, next year. Eve has brought "
                  "it up every day since. Tonight the town clock cuts their cakes.",
         "twist": "The clock's hands are the knife. Swing the minute hand to cut a slice of time.",
         "difficulty": 1, "stars": [20000, 37000, 47000]},
        {"id": "cutting_teeth", "name": "Cutting Teeth",
         "blurb": "The Tooth Exchange, just under your pillow. Tooth fairies Enna and Mel weigh everything twice, "
                  "because some of these sweets have gold fillings, and gold is heavy.",
         "twist": "One gold brick weighs as much as three. Share the weight, not the size.",
         "difficulty": 2, "stars": [10000, 21000, 39000]},
        {"id": "counting_sheep", "name": "The Night Shift",
         "blurb": "When you count sheep, this is where they come from. They clock in at nine, they wear hi-vis, and Nap "
                  "and Kip each want exactly the same number of them.",
         "twist": "Sheep hop away from your string. Same grass AND the same number of sheep each.",
         "difficulty": 2, "stars": [9500, 21000, 39000]},
        {"id": "crop_circle", "name": "Crop Circle",
         "blurb": "Io likes her corn squashed flat. Oi likes his standing up. Hold your finger down to grow the beam "
                  "and let go when there is the same of each. The farmer has seen worse.",
         "twist": "Hold to grow the beam. Inside is flat, outside stands: let go when they match.",
         "difficulty": 2, "stars": [11000, 25000, 38000]},
        {"id": "packed_lunch", "name": "Packed Lunch",
         "blurb": "Mum packed one lunch for two people, and a note that says SHARE NICELY. Every sandwich needs fair "
                  "bread AND a fair filling, and you only get one cut.",
         "twist": "One cut has to halve the bread AND the filling.",
         "difficulty": 3, "stars": [10000, 23000, 38000]},
        {"id": "odd_socks", "name": "Where Odd Socks Go",
         "blurb": "It was never the washing machine. It was always the tumble dryer. Down here there is only one of "
                  "everything, except Lefty and Righty, who are a pair and never stop arguing.",
         "twist": "Everything spins under a still string. Wash, rinse, SPIN: pick your moment.",
         "difficulty": 3, "stars": [12000, 22000, 39000]},
        {"id": "halfway_halt", "name": "Halfway Halt",
         "blurb": "The steepest railway in the world has two cars, and they pass each other exactly half way. So do the "
                  "drivers, who have been having one argument, four seconds at a time, since 1987.",
         "twist": "The train is the knife. Slide the cake across the rails before it comes.",
         "difficulty": 3, "stars": [15000, 28000, 43000]},
        {"id": "snowmen_abroad", "name": "The Snowmen's Summer Holiday",
         "blurb": "Two weeks, all inclusive, at the Hotel Thermostat, which is built out of fridges. Everything on the "
                  "menu is melting. So, very slightly, are the guests.",
         "twist": "The sunny side is melting. Wet bricks won't reach the scales: share the dry part.",
         "difficulty": 3, "stars": [8500, 19000, 38000]},
        {"id": "long_queue", "name": "The Very Long Queue",
         "blurb": "It has been here since 1904. It goes through a car wash, a wedding and the sea, and nobody in it "
                  "knows what it is for. Nex and Plees only want half of it each.",
         "twist": "It is longer than your screen. Scroll it, find the middle, drop the rope.",
         "difficulty": 3, "stars": [12500, 28000, 50000]},
        {"id": "two_heads", "name": "Two Heads, One Tummy",
         "blurb": "Grub and Nosh are two heads on one giant. It all goes to the same place in the end. They would still "
                  "like it to be exactly half, and they would like it thrown.",
         "twist": "Breakfast is tossed! Hold to slow time and slice it in the air, half per mouth.",
         "difficulty": 4, "stars": [10500, 20000, 38000]},
        {"id": "moth_ball", "name": "The Moth Ball",
         "blurb": "The grandest ball of the season is held in a wardrobe. Flit and Flutter must match exactly, so "
                  "tonight you do not cut things in half. You fold them.",
         "twist": "Fold, don't cut. Find the line where one side lands exactly on the other.",
         "difficulty": 4, "stars": [11000, 26000, 39000]},
        {"id": "bedtime_line", "name": "The Edge of Bedtime",
         "blurb": "On this side of the tree it is breakfast. On that side it is bedtime. Dawn only wants the day and "
                  "Dusk only wants the night, so for once everybody can win.",
         "twist": "Dawn wants only yellow, Dusk only blue. Both can get far more than half!",
         "difficulty": 4, "stars": [11500, 27000, 41000]},
        {"id": "no_two_alike", "name": "No Two Alike",
         "blurb": "Every snowflake is cut out by hand at the Department of No Two Alike, and checked by two inspectors, "
                  "Same and Likewise, who are identical.",
         "twist": "Snip the folded paper, then unfold it. Half must be flake, half must be scraps.",
         "difficulty": 4, "stars": [6500, 16000, 27000]},
        {"id": "double_wedding", "name": "The Double Wedding",
         "blurb": "Twin sisters are marrying twin brothers on a ship where everything comes in twos. Two funnels, two "
                  "captains, two anchors. One cake. Also, a storm.",
         "twist": "The tiers slide about. When their middles line up, one cut does all of them.",
         "difficulty": 5, "stars": [6500, 15000, 27000]},
        {"id": "petri", "name": "Where Twins Come From",
         "blurb": "Once upon a time there was one small blob. Cut it exactly in half. Now cut both halves. Now all "
                  "four. Somebody very familiar is about to be born. Twice.",
         "twist": "Every half needs halving: 1, 2, 4, 8. Line them up and cut several at once.",
         "difficulty": 5, "stars": [12000, 23000, 48000]},
    ],
}

#: The pan of a pair of scales: brass, with deep blue in it.
FAMILY = ("pk_fair_share", {"mesh": "disc", "plate_size": [1.1, 1.1, 0.8], "face": "#1d3f7d", "face_r": 0.40,
                            "ribbon": "#f28a1e", "wing": "#fff1d6", "wing_mesh": "wing"})

BADGES = [
    ("fs_even", "Splitting Hairs", "fs_even", [1, 5, 20, 60, 150, 400],
     ["Lucky Snip", "Sharp Eye", "Hair Splitter", "Fine Liner", "Atom Botherer", "Dead Even"],
     "Cut something exactly 50.0 | 50.0.", "em_fs_even", "dead even cuts"),
    ("fs_perfect", "Bang On", "fs_perfect", [10, 60, 250, 800, 2500, 7000],
     ["Fair Enough", "Good Eye", "Straight Edge", "Level Head", "True Hand", "Human Ruler"],
     "Perfect cuts, all of them, for ever.", "em_fs_perfect", "perfect cuts"),
    ("fs_quick", "Quick Hands", "fs_quick", [1, 10, 40, 120, 350, 1000],
     ["Snappy", "Nippy", "Zippy", "Whippy", "Blink", "Already Done"],
     "A perfect cut before anybody had time to argue.", "em_fs_quick", "quick perfect cuts"),
    ("fs_hungry", "Sorry, Remainder", "fs_hungry", [1, 5, 20, 60, 150, 400],
     ["Peckish Goat", "Rumbling Goat", "Reproachful Goat", "Thin Goat", "Goat on a Diet",
      "Goat Writes to the Papers"],
     "Leave the goat with nothing to eat.", "em_fs_hungry", "hungry goats"),
    ("fs_guests", "Everybody's Here", "fs_guests", [12, 80, 300, 1000, 3000, 9000],
     ["Host", "Good Host", "Party Giver", "Feast Maker", "Friend of All", "The More the Merrier"],
     "Slices given to friends at the end of a sitting.", "em_fs_guests", "slices given"),
    ("fs_gold", "Gold Frame", "fs_gold", [3, 15, 40, 75, 110, 144],
     ["Snapper", "Collector", "Exhibitor", "Curator", "Gallery Owner", "The Whole Collection"],
     "Frame every dish in the Fair Book in gold.", "em_fs_gold", "gold frames", {"mode": "max"}),
    ("fs_pairs", "Peacemaker", "fs_pairs", [1, 3, 6, 9, 12, 16],
     ["Go-Between", "Referee", "Diplomat", "Ambassador", "Treaty Writer", "World Peace"],
     "Sixteen pairs of twins, made up for good.", "em_fs_pairs", "pairs made up", {"mode": "max"}),
    ("fs_strings", "If It Looks Like String", "fs_strings", [4, 12, 24, 40, 52, 64],
     ["Fidget", "Fiddler", "Meddler", "Tangle Tidier", "Loose End", "Nothing Left Hanging"],
     "Snip every string in all sixteen places.", "em_fs_strings", "different strings", {"mode": "max"}),
]

DERIVED = {}
