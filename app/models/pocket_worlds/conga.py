"""Conga!: grow a line of dancers, draw a ring round whatever you want.

A run is one song, two minutes or so, at one of sixteen parties held where no
party should be.  Everybody you dance up to drops in behind you; a ring drawn
with your own line takes everybody inside it; a ring round a dance floor cashes
the lot in.  The game is static/js/pocket/worlds/conga.js (its opening comment
is the guide to making another party); what the site needs to know is here.
"""
from __future__ import annotations

WORLD = {
    "id": "conga",
    "name": "Conga!",
    "genre": "Party Line",
    "added": "2026-12-27",
    "tagline": "If you want it, ring it.",
    "description": (
        "Put your thumb down and drag, and you are the front of a conga line. Everybody you dance up to drops in behind "
        "you with their hands on the shoulders in front: your friends first, then whoever this particular party has got, "
        "be it sheep, lost socks or dinosaurs. Draw a ring with your line and everyone inside it joins at once. Ring a "
        "rival's line and you take the lot, rival included. Ring a dance floor and your whole line pours onto it for "
        "points, and off you go to start again before the song runs out. Biting your own tail is the best move in the "
        "game. Sixteen songs, sixteen parties, each held somewhere that has no business having one."
    ),
    "colors": ["#ff2f7d", "#5b2bd6", "#ffd23f"],
    "features": ["16 parties", "One thumb", "Every run is a song", "Your friends in your line", "48 odd guests to find",
                 "A Golden Nooger at every party"],
    "howto": [
        {"title": "Drag to lead the line", "text": "Put your thumb down anywhere and drag the way you want to dance. "
                                                   "Run at people who are dancing and they join on behind you."},
        {"title": "Draw a ring", "text": "Circle round a group and meet your own line: everybody inside joins at once, "
                                         "and they are worth double. The shy ones with a drink only come this way."},
        {"title": "Ring the dance floor", "text": "Light every bulb round a dance floor and your line pours onto it for "
                                                  "points. Longer lines are worth many times more, and the gold floors in "
                                                  "a chorus pay double."},
        {"title": "Tap for a HEY!", "text": "A quick tap makes the whole line surge. Tap on the beat and it lasts "
                                            "longer."},
        {"title": "Mind the other lines", "text": "Run into a line of joined-up dancers and yours goes everywhere, but "
                                                  "you have a moment to gather them up again. Arms in the air at the back "
                                                  "of a line means they are anybody's."},
    ],
    "guide": {
        "intensity": "gentle", "kind": "Party line game",
        "note": "A cheerful drawing game set to music: one thumb, songs of about two minutes, and nobody is ever hurt or "
                "knocked out. There is a lot of dancing, no shouting, and the lights are kept gentle.",
    },
    "scripts": [
        "/static/js/pocket/worlds/conga/rules.js",
        "/static/js/pocket/worlds/conga/brains.js",
        "/static/js/pocket/worlds/conga/band.js",
        "/static/js/pocket/worlds/conga/people.js",
        "/static/js/pocket/worlds/conga/show.js",
        "/static/js/pocket/worlds/conga/book.js",
        "/static/js/pocket/worlds/conga.js",
        "/static/js/pocket/worlds/conga/maps_a.js",
        "/static/js/pocket/worlds/conga/maps_b.js",
        "/static/js/pocket/worlds/conga/maps_c.js",
    ],
    "score_rate": 900,
    "score_burst": 25000,
    "maps": [
        {"id": "nobodys_birthday", "name": "Nobody's Birthday",
         "blurb": "Cake, a bouncy castle, a present the size of a garden shed. The only thing missing is anybody whose "
                  "birthday it is. Ring the present to tear off a layer, and find out.",
         "twist": "Ring the giant parcel to tear off a layer", "difficulty": 1, "stars": [3000, 8500, 14500]},
        {"id": "ministry_of_queues", "name": "The Ministry of Queues",
         "blurb": "Eight counters, one working bell and a queue that started in 1974. When a number comes up, touch the "
                  "front of that queue and the whole lot comes with you.",
         "twist": "When a number is called, run past the front of that queue and take the lot", "difficulty": 1,
         "stars": [5000, 10500, 17000]},
        {"id": "tea_dance", "name": "The Sunny Meadows Tea Dance",
         "blurb": "Average age, eighty-four. When the caller shouts FIVES, ring exactly five. Do not underestimate the "
                  "ladies on the mobility scooters.",
         "twist": "Ring exactly the number called and everybody in it counts for three", "difficulty": 2,
         "stars": [2500, 7500, 15000]},
        {"id": "counting_sheep", "name": "Counting Sheep",
         "blurb": "You were told to count them, not dance with them. A patchwork county of quilts and pillows, a moon on "
                  "a string, and every single sheep in it wide awake.",
         "twist": "Sheep bolt if you run at them: herd them with your line, then ring the flock", "difficulty": 2,
         "stars": [2500, 6000, 14000]},
        {"id": "odd_sock_ball", "name": "The Odd Sock Ball",
         "blurb": "Ever wondered where the other one goes? Here. Every lost sock in the world, one all-night laundrette, "
                  "and only tonight to find a partner.",
         "twist": "Two of a pattern side by side make a pair, and a ring sorts the washing", "difficulty": 2,
         "stars": [4000, 10000, 19000]},
        {"id": "crop_circle_social", "name": "The Crop Circle Social",
         "blurb": "Three in the morning, two acres of wheat. Nobody ever found out who makes the crop circles, because "
                  "nobody ever thought to ask the conga line.",
         "twist": "Flattened wheat is fast, and every third crop circle brings the saucer", "difficulty": 3,
         "stars": [2500, 8000, 15000]},
        {"id": "on_the_pitch", "name": "Everybody on the Pitch",
         "blurb": "Final whistle, nil-nil, and a whole stadium with nowhere to put its feelings. Boot the giant ball into "
                  "either goal and that stand comes down to dance.",
         "twist": "Kick the giant ball into a goal and the whole stand runs on to join in", "difficulty": 3,
         "stars": [2750, 6500, 12000]},
        {"id": "double_maths", "name": "Double Maths",
         "blurb": "Last lesson of the last day, and the clock says 2:58. Run a ring round a classroom and the whole class "
                  "walks out behind you. Yes, the teacher too.",
         "twist": "Run a ring right round a room and everybody in it walks out", "difficulty": 3,
         "stars": [2750, 6000, 10000]},
        {"id": "thin_ice", "name": "Thin Ice",
         "blurb": "Every ring you close saws a hole in the lake. The penguins come up through it, delighted. Do try to "
                  "remember where you have been.",
         "twist": "Every ring cuts a hole: penguins pop out of it, and you can fall in", "difficulty": 3,
         "stars": [2500, 7500, 12500]},
        {"id": "the_big_one", "name": "The Big One",
         "blurb": "The last Saturday night of the Cretaceous. Something very large and very shiny is coming down out of "
                  "the sky, and nobody is leaving early because of it.",
         "twist": "The bigger the dinosaur, the bigger the ring it takes, and the more it is worth", "difficulty": 4,
         "stars": [3500, 7500, 12500]},
        {"id": "midnight_snack", "name": "Midnight Snack",
         "blurb": "What the food gets up to when the fridge door is shut. Hear footsteps? Thumb off. The light is about to "
                  "come on, and something peckish is coming in.",
         "twist": "When the fridge light comes on, thumb off, and nobody move", "difficulty": 4,
         "stars": [2500, 7500, 13000]},
        {"id": "open_wide", "name": "Open Wide",
         "blurb": "The Tooth Fairies' annual do, held in the mouth of a giant who nodded off at the dentist. Lovely "
                  "acoustics. Mind the toothbrush.",
         "twist": "The toothbrush sweeps everybody into one heap: be there to ring it", "difficulty": 4,
         "stars": [5000, 8000, 12500]},
        {"id": "going_up", "name": "Going Up",
         "blurb": "A lift the size of a ballroom, stopping at every party in the tower. Fill your line on the landing and "
                  "get it back inside before the doors close. ALL of it.",
         "twist": "Get your whole line back into the lift before the doors shut", "difficulty": 4,
         "stars": [2750, 6000, 9000]},
        {"id": "piece_of_cake", "name": "A Piece of Cake",
         "blurb": "A birthday cake the size of a village green, and you are dancing on the icing. Every so often somebody "
                  "cuts a slice. Try not to be standing on it.",
         "twist": "Slices get served, along with anybody standing on them", "difficulty": 4,
         "stars": [2750, 5500, 10500]},
        {"id": "mirror_room", "name": "The Mirror Room",
         "blurb": "After hours at Madame Pli\u00e9's Academy of Dance. Draw half a ring against the big mirror and your "
                  "reflection draws the other half. Then it climbs out and joins in.",
         "twist": "Half a ring against the mirror is a whole one, and the reflections join too", "difficulty": 5,
         "stars": [2500, 8000, 14000]},
        {"id": "return_invitation", "name": "The Return Invitation",
         "blurb": "The aliens liked your crop circles so much that they have thrown a party back, on the smallest planet "
                  "they own. They have read about parties. They got some of it right.",
         "twist": "The planet is tiny: run straight round it and catch your own tail", "difficulty": 5,
         "stars": [3000, 8000, 17000]},
    ],
}

#: Struck on a tambourine: a round plate with its jingles round the rim.
FAMILY = ("pk_conga", {"mesh": "cog", "plate_size": [1.1, 1.1, 0.8], "face": "#5b2bd6", "face_r": 0.36, "ribbon": "#ff2f7d",
                       "wing": "#ffe08a", "wing_mesh": "wing"})

BADGES = [
    ("cg_line_leader", "Line Leader", "cg_banked", [30, 300, 1500, 5000, 15000, 50000],
     ["Plus One", "Toe Tapper", "Crowd Puller", "Street Party", "Carnival", "Public Holiday"],
     "Danced people home to the dance floor.", "em_cg_line", "dancers banked"),
    ("cg_ringmaster", "Ringmaster", "cg_ringed", [10, 150, 800, 3000, 10000, 30000],
     ["Doodler", "Lasso", "Merry-Go-Round", "Roundabout", "Ringmaster", "Saturn"],
     "Drew rings round people until they joined in.", "em_cg_ring", "people ringed"),
    ("cg_fire_hazard", "Fire Hazard", "cg_longest", [10, 16, 22, 28, 34, 40],
     ["Small Gathering", "Proper Do", "Bit of a Scene", "Tailback", "Fire Hazard", "Full Line"],
     "Led a line far longer than was sensible.", "em_cg_long", "dancers in one line", {"mode": "max"}),
    ("cg_cutting_in", "Cutting In", "cg_cut", [1, 40, 200, 800, 2500, 8000],
     ["Excuse Me", "Cheeky", "Light Fingers", "Gatecrasher", "Tail Thief", "Daylight Robbery"],
     "Helped themselves to the back of somebody else's line.", "em_cg_cut", "dancers borrowed"),
    ("cg_mind_out", "Mind Out", "cg_pileups", [1, 10, 50, 200, 600, 2000],
     ["Speed Bump", "Traffic Cone", "Brick Wall", "Level Crossing", "Pile-Up", "Act of God"],
     "Was exactly where a rival was not looking.", "em_cg_crash", "pile-ups"),
    ("cg_on_the_chorus", "Right on the Chorus", "cg_chorus_banks", [1, 10, 50, 200, 600, 2000],
     ["Hummer", "Foot Tapper", "Good Ear", "Perfect Timing", "Metronome", "The Drop"],
     "Saved it for the best bit.", "em_cg_chorus", "chorus banks"),
    ("cg_guest_book", "Guest Book", "cg_vips", [1, 6, 14, 26, 38, 48],
     ["Nice to Meet You", "Name Dropper", "Well Connected", "Social Butterfly", "Everybody's Friend", "Knows Everyone"],
     "Got the oddest guests at the party to sign.", "em_cg_book", "guests signed"),
    ("cg_never_goes_home", "Never Goes Home", "cg_stars", [1, 8, 16, 28, 40, 48],
     ["Dropped In", "Stayed Late", "Life of the Party", "Slept on the Sofa", "Last to Leave", "Has a Key"],
     "Collected stars at parties that should not be happening.", "em_cg_stars", "party stars"),
]

#: The different guests and the stars are counted from a mark each.
DERIVED = {"cg_vips": "cg_vip_", "cg_stars": "cg_star_"}
