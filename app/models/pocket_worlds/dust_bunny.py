"""Dust Bunny: roll up the map, from a crumb to a house.

You are a pinch of fluff with two floppy ears and your own avatar running on
top.  The whole screen is the ball: rub it to roll, flick it to dash, rest
your thumb to freeze.  Anything your size or smaller sticks, and every time
the ring on the floor closes you are exactly twice as big.  Something
enormous hunts every map until the moment you outgrow it.

The game is static/js/pocket/worlds/dust_bunny.js and the folder beside it;
the guide for whoever builds one of its maps is at the top of that file.
"""

_JS = "/static/js/pocket/worlds/"

WORLD = {
    "id": "dust_bunny",
    "name": "Dust Bunny",
    "genre": "Roll-'Em-Up",
    "added": "2026-12-27",
    "tagline": "Start as fluff. End up wearing the house. Do not tell the vacuum cleaner.",
    "description": (
        "You are a dust bunny: a pinch of fluff with two floppy ears and your own avatar running on top. "
        "The whole screen is a trackball. Rub it to roll, flick it to dash, rest your thumb to freeze like a "
        "rabbit. Anything smaller than you sticks, and every time the ring fills you double in size: crumb, toy "
        "brick, armchair, house. Something enormous hunts you on every map, until you outgrow it, and then it "
        "runs and its trick becomes yours. Sixteen maps, from under the bed to the whole entire universe: a ball "
        "pit with a toddler in it, a claw machine from the inside, an elephant who is allergic to you, a clock "
        "you can eat. Find the lost socks. Wear the bed. Leave nothing behind."),
    "colors": ["#8f7fd8", "#ff8fc0", "#ffcf4a"],
    "features": ["16 maps", "Thumb trackball", "16 hunters to outgrow", "Your friends stick to you",
                 "Lost socks to wear", "A new deal every day"],
    "howto": [
        {"title": "Rub to roll", "text": "Brush the screen as if the ball were under your thumb. Hold, and it keeps rolling."},
        {"title": "Smaller sticks", "text": "Anything your size or smaller sticks to you. Fill the ring and you double."},
        {"title": "Flick to topple", "text": "When your ears are up, flick: you dash, and knock over things one size too big."},
        {"title": "Rest to freeze", "text": "Something is hunting you. Rest your thumb and hold still, and it cannot see you."},
    ],
    "guide": {
        "intensity": "gentle",
        "kind": "Rolling and growing",
        "note": ("A rolling-ball game about growing from a crumb to a house. Nobody can be hurt and nothing can be "
                 "lost; a run is two to three minutes."),
    },
    "scripts": [
        _JS + "dust_bunny.js",
        _JS + "dust_bunny/things.js",
        _JS + "dust_bunny/roll.js",
        _JS + "dust_bunny/bunny.js",
        _JS + "dust_bunny/hunter.js",
        _JS + "dust_bunny/finale.js",
        _JS + "dust_bunny/closet.js",
        _JS + "dust_bunny/bot.js",
        _JS + "dust_bunny/maps_a.js",
        _JS + "dust_bunny/maps_b.js",
        _JS + "dust_bunny/maps_c.js",
    ],
    # the best run there is makes about 2,000 a second over its length, and
    # the Big Tidy lands some 20,000 of it at once
    "score_rate": 2200,
    "score_burst": 30000,
    "maps": [
        {"id": "underbed", "name": "Under the Bed",
         "blurb": ("It is dark, it is warm, and somebody has left half a biscuit. Start as a pinch of fluff among the "
                   "lost marbles. Finish by wearing the bed. Then swallow the house."),
         "twist": "Hide under anything low, until the day you no longer fit.",
         "difficulty": 1, "stars": [10000, 38000, 73000]},
        {"id": "soft_play", "name": "Soft Play Sunday",
         "blurb": ("Nobody knows what lives at the bottom of the ball pit. (It is you.) Plough up lost shoes, sandwiches "
                   "and somebody's uncle, and do not let the toddler cuddle you."),
         "twist": "Plough up fresh balls and the pit coughs out what is buried, one size too big.",
         "difficulty": 1, "stars": [8000, 38000, 72000]},
        {"id": "sofa", "name": "Down the Back of the Sofa",
         "blurb": ("A canyon of cushions with a fortune in lost coins, popcorn older than you are, and a giant foam finger "
                   "feeling about for the remote. Somebody is going to sit down."),
         "twist": "When somebody sits, the crease shuts. Ride the squeeze, feast when they get up.",
         "difficulty": 2, "stars": [7500, 36000, 74000]},
        {"id": "claw", "name": "The Claw Machine",
         "blurb": ("You are a prize now. When the coin drops, hold still, smile and look like a cheap teddy. When it "
                   "stops, eat the teddies. The big one costs a million tickets."),
         "twist": "When the coin drops, freeze like a teddy. Or let the claw give you a lift.",
         "difficulty": 2, "stars": [7000, 38000, 81000]},
        {"id": "cheese_roll", "name": "The Great Cheese Roll",
         "blurb": ("Once a year they roll a cheese down a very steep hill and forty people fall down after it. You are the "
                   "only one going up. Mind the Big Cheese. The cow would quite like a lift."),
         "twist": "Everything on this hill is coming down. Go up through it, then sweep the lane below.",
         "difficulty": 2, "stars": [8000, 38000, 86000]},
        {"id": "power_cut", "name": "The Power Cut",
         "blurb": ("7.42 on a Tuesday and every light in Candlewick Close goes out. Roll up candles, torches and fairy "
                   "lights, be the brightest thing in the street, and mind Maureen. Maureen is a moth."),
         "twist": "You can only see as far as your own light shines. The moth can see it too.",
         "difficulty": 2, "stars": [7500, 40000, 89000]},
        {"id": "two_by_two", "name": "Two by Two Removals",
         "blurb": ("The zoo is moving house in the rain and the animals are queueing, politely, in pairs. You are not "
                   "polite. Duchess the elephant is allergic to you. Ah... AH... take cover."),
         "twist": "Everything comes in twos. Find the other half in time and both count double.",
         "difficulty": 3, "stars": [7500, 40000, 89000]},
        {"id": "just_add_water", "name": "Just Add Water",
         "blurb": ("The shop is called EVERYTHING MUST GO. Quite right. But there is a leak in the stockroom, four hundred "
                   "grow-your-own dinosaurs, and Keith has not read the bit about 'up to 600%'."),
         "twist": "Every time the pipe goes GLUG, everything standing in the puddle doubles in size.",
         "difficulty": 3, "stars": [7000, 38000, 85000]},
        {"id": "spookwash", "name": "The Haunted Car Wash",
         "blurb": ("Get soaked and you shrink. Get blow-dried and you go FOOMP. The ghosts are only foam, the skeletons "
                   "are paid by the hour and the hearse would like the deluxe wax."),
         "twist": "Water shrinks you, hot air puffs you up. Be small to sneak and big to eat.",
         "difficulty": 3, "stars": [6500, 38000, 77000]},
        {"id": "fun_run", "name": "The Fun Run",
         "blurb": ("Forty runners, one rhinoceros, a man in a diving suit, and you. You start last. Roll them up from the "
                   "back: 40th, 39th, 38th... Do not let the broom wagon catch you up."),
         "twist": "It is a race, and you are last. Roll up the runners in order: 40th, 39th, 38th...",
         "difficulty": 3, "stars": [8000, 40000, 86000]},
        {"id": "three_wibbles", "name": "The Three Wibbles",
         "blurb": ("Over Wibble has a model village: Middle Wibble. Middle Wibble has one too: Nether Wibble. You begin in "
                   "the smallest. PLEASE DO NOT TOUCH, says the sign. Ha."),
         "twist": "The same village three times, each eight times bigger. Do it again, in the same order.",
         "difficulty": 3, "stars": [7000, 45000, 92000]},
        {"id": "magnet_yard", "name": "Heavy Metal Monday",
         "blurb": ("Metal makes you grow twice as fast. It also makes the enormous flying magnet love you twice as much. "
                   "Wear rubber. Swallow a bus. A normal Monday at the scrapyard."),
         "twist": "Metal feeds you double, and the magnet comes for whoever is wearing it.",
         "difficulty": 4, "stars": [5000, 38000, 85000]},
        {"id": "wobble_buffet", "name": "The All-You-Can-Eat Storm",
         "blurb": ("The ship is rolling, the trifle is on the move and the pudding trolley has slipped its brake. Hold still "
                   "and dinner comes to you. Unfortunately, so does the trolley."),
         "twist": "The whole floor tips. Hold still on the low side and dinner slides into you.",
         "difficulty": 4, "stars": [5500, 38000, 85000]},
        {"id": "monster_movie", "name": "Attack of the Fluff",
         "blurb": ("Congratulations, you are the monster. Flatten the cardboard city while the red light is on, get your "
                   "breath back when it is not, and mind Gary. Gary is a serious actor."),
         "twist": "Triple points in the shot while the red light is on. On CUT, the city is rebuilt.",
         "difficulty": 4, "stars": [6000, 45000, 107000]},
        {"id": "unfinished", "name": "The Unfinished Map",
         "blurb": ("Somebody went to lunch halfway through building this. Nothing is bolted down: not the trees, not the "
                   "floor, not even the clock. Do not let the giant arrow select you."),
         "twist": "Roll up the floor you are standing on, and the clock, for ten more seconds a digit.",
         "difficulty": 4, "stars": [5000, 40000, 91000]},
        {"id": "everything", "name": "Everything",
         "blurb": ("Start as a speck of stardust. Eat a comet, a moon, a sun, some galaxies. There is a teapot in orbit and "
                   "nobody believes it. When you have had the lot, see where you are."),
         "twist": "Everything has gravity. Ride it round a planet and eat the whole ring.",
         "difficulty": 5, "stars": [7500, 38000, 84000]},
    ],
}

#: Struck on a cloud of fluff.
FAMILY = ("pk_dust_bunny", {"mesh": "cloud", "plate_size": [1.34, 1.16, 0.9], "face_r": 0.32, "face": "#3b2a63",
                            "ribbon": "#ff8fc0", "wing": "#e6dcff", "wing_mesh": "wing"})

BADGES = [
    ("db_fluffed_up", "Fluffed Up", "db_things", [300, 3000, 12000, 40000, 120000, 350000],
     ["Speck", "Pinch", "Handful", "Heap", "Avalanche", "Act of Nature"],
     "Things rolled up, from a crumb to a cathedral.", "em_db_ball", "things"),
    ("db_turnabout", "Turnabout", "db_hunters", [1, 10, 40, 120, 350, 1000],
     ["Nervous", "Brave", "Hungry", "Fearsome", "Top of the Food Chain", "The Thing Under the Bed"],
     "Swallowed whatever was hunting you.", "em_db_turnabout", "hunters"),
    ("db_spotless", "Spotless", "db_tidies", [1, 8, 30, 90, 250, 700],
     ["Tidy", "Neat", "Sparkling", "Immaculate", "Marvellous", "Nothing Left"],
     "Left a map with nothing on it at all.", "em_db_spotless", "maps tidied"),
    ("db_on_a_roll", "On a Roll", "db_chain", [15, 35, 60, 90, 130, 180],
     ["Rolling", "Humming", "Whistling", "Singing", "Symphonic", "Perpetual Motion"],
     "Your longest chain without stopping for breath.", "em_db_chain", "in a row", {"mode": "max"}),
    ("db_statue", "Not Moving", "db_froze", [1, 10, 40, 120, 300, 800],
     ["Twitchy", "Still", "Very Still", "Statue", "Furniture", "Not Even Here"],
     "Held still until it went away.", "em_db_statue", "times unseen"),
    ("db_timber", "Timber!", "db_topples", [3, 30, 120, 400, 1200, 3500],
     ["Nudge", "Shove", "Shoulder", "Lumberjack", "Wrecking Ball", "Demolition Bunny"],
     "Knocked over things too big to eat.", "em_db_timber", "things toppled"),
    ("db_all_aboard", "All Aboard", "db_riders", [5, 60, 250, 800, 2500, 7000],
     ["Taxi", "Minibus", "Coach", "Ferry", "Carnival", "Everybody"],
     "Passengers carried all the way to the end.", "em_db_aboard", "passengers"),
    ("db_odd_socks", "Odd Socks", "db_pairs", [1, 3, 6, 9, 12, 16],
     ["Barefoot", "One Warm Foot", "Half a Drawer", "Well Shod", "Sock Collector", "Keeper of the Lost Socks"],
     "Matched the lost pair on each map.", "em_db_socks", "pairs"),
]

#: a pair is a mark for its map; the badge counts the maps
DERIVED = {"db_pairs": "db_pair_"}
