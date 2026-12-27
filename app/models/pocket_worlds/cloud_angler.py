"""Cloud Angler: you sit on a cloud with a fishing rod, and the bait is a very
small you.

One run is three small games.  Going down, touch nothing; coming up, touch
everything; and at the top the knot gives and the whole catch has to be netted
out of the sky.  Sixteen places to fish, each with a rule of its own.

The game is static/js/pocket/worlds/cloud_angler.js (its opening comment is
the guide for its maps) with the maps and the rest of it in the folder beside
it.  A map's stars live here and nowhere else: they were measured on the
finished maps with the autopilot at three levels of skill and of tackle, and
only ever move down.
"""
from __future__ import annotations

_JS = "/static/js/pocket/worlds/cloud_angler"


def _map(map_id, name, difficulty, stars, twist, blurb):
    return {"id": map_id, "name": name, "difficulty": difficulty, "stars": list(stars),
            "twist": twist, "blurb": blurb}


WORLD = {
    "id": "cloud_angler",
    "name": "Cloud Angler",
    "genre": "Sky Fishing",
    "added": "2026-12-27",
    "tagline": "Sit on a cloud. Dangle yourself down a chimney. Come back up with the mayor's wig.",
    "description": (
        "You sit on a cloud with a fishing rod, and the bait is a very small you. Lower Little You past the kites "
        "and the washing, down the right chimney, through somebody's front room and into the cellars, touching "
        "nothing. When the line runs out everything turns round: now grab the lot -- bowler hats, a cross kettle, a "
        "sleeping cat, Uncle Bert in his armchair -- and swing it all home on one wobbling string. At the top, "
        "heave, and slash your net through a sky full of falling belongings before any of it gets away. Sixteen "
        "places to fish, from Puddle Street to the middle of the world, 192 lost things for the logbook, and "
        "sixteen odd socks. Nothing is stolen: it all goes home by parachute."),
    "colors": ["#4FA3F0", "#FFC845", "#E8503A"],
    "features": ["16 places", "192 lost things", "Your avatar is the bait", "One thumb", "Odd socks", "Ghosts"],
    "howto": [
        {"title": "Flick down to cast", "text": "Little You goes over the edge, head first and grinning."},
        {"title": "Down: touch nothing", "text": "Drag to steer. Find the way down, and skim past things for more line."},
        {"title": "Up: touch everything", "text": "Drag to grab, and swing your tail. Three the same tie themselves together."},
        {"title": "Heave, then net it", "text": "Flick up at the top, then slash your net through the lot before it gets away."},
    ],
    "guide": {
        "intensity": "gentle",
        "kind": "Fishing game",
        "note": ("A cheerful fishing game about returning lost property; nobody is hurt and nothing is for sale. "
                 "Runs last about a minute and stopping costs nothing."),
    },
    "scripts": [
        _JS + ".js",
        _JS + "/things.js",
        _JS + "/place.js",
        _JS + "/cloud.js",
        _JS + "/book.js",
        _JS + "/bot.js",
        _JS + "/maps_a.js",
        _JS + "/maps_b.js",
        _JS + "/maps_c.js",
    ],
    "score_rate": 500,
    "score_burst": 20000,
    "maps": [
        _map("puddle_street", "Washing Day on Puddle Street", 1, (1450, 5000, 9750),
             "Washing lines throw you back up; on the way home, strip them bare.",
             "A windy Monday and the whole street's washing is out. Boing off the clotheslines, post yourself down the "
             "right chimney, and mind the cat. The mayor says the wig is not his."),
        _map("prize_allotments", "Prize Day at the Allotments", 1, (1400, 4500, 8250),
             "The ground is solid. Pull up a vegetable and jump down its hole.",
             "Judging is at noon and the marrows are the size of buses. Yank up a carrot, jump down the hole it leaves, "
             "and mind the moles: their trains are never, ever late."),
        _map("seven_baths", "The Seven-Storey Bathhouse", 2, (1950, 6100, 9000),
             "Every bath has a plug. Pull it and ride the water down, line-free.",
             "Seven baths, stacked one above the other, and every one of them has a plug. Go on. Pull it. Whoosh down "
             "with the ducks, and try not to wake the walrus."),
        _map("school_roof", "Everything on the School Roof", 2, (1450, 4700, 9000),
             "Lessons are quiet, break is chaos -- and you can ring the bell yourself.",
             "Forty years of footballs, frisbees and one teacher's lunch. Slip down through the classrooms while it's "
             "quiet. Then the bell goes, and it is not quiet."),
        _map("loch_nothing", "Loch Nothing", 2, (2000, 4500, 7250),
             "Somebody is fishing UP. Take their sandwich for a free ride down.",
             "There is no monster here. There is a gift shop about the monster. Mind the sandwiches: somebody at the "
             "bottom is fishing UP."),
        _map("carousel_nine", "Carousel Nine", 3, (1300, 4200, 8500),
             "Everything is shut in suitcases. The X-ray shows you once: remember.",
             "Under this airport is every suitcase that ever went to the wrong city. The X-ray shows you what's inside "
             "for one second. Remember it on the way back up."),
        _map("noisy_neighbours", "Noisy Neighbours", 3, (1550, 5500, 10000),
             "Rugs open on the beat, and every flat you drop through joins the band.",
             "One block of flats, ten musicians, no curtains. Every rug is a trapdoor that opens on the beat, and "
             "everyone you drop in on joins the band."),
        _map("fridge_light", "The Back of the Fridge", 3, (1350, 4700, 9000),
             "Door open: nobody moves. Door shut: everybody dances.",
             "Does the light stay on when the door shuts? You are about to find out. Going down, nobody moves. Coming "
             "up, the leftovers are having a party."),
        _map("whole_week", "Down Through the Week", 3, (1450, 4900, 9500),
             "Seven floors, seven days, and every day has rules of its own.",
             "Monday is heavy, nobody remembers Tuesday, Friday is worth double and Sunday goes very slowly. Something "
             "large and grey is asleep at the bottom: next Monday."),
        _map("big_morris", "Big Morris", 3, (1800, 5700, 11000),
             "No holes: dig your own, then beat the settling snow back up.",
             "The village built the biggest snowman in the world and then lost things in him. He is solid snow all the "
             "way down: dig your own way in, and be out before he settles."),
        _map("giants_pocket", "The Hole in the Giant's Pocket", 4, (1350, 4600, 9000),
             "The gaps open when he breathes in and shut when he breathes out.",
             "He nodded off standing up. There is a hole in his pocket, and everything he ever lost is in his left "
             "boot. Go in when he breathes in. Not when he breathes out."),
        _map("where_balloons_go", "Where Balloons Go", 3, (1550, 4400, 8750),
             "Cast UP. Balloons only bounce you, and light things get away first.",
             "Every balloon anybody ever let go of ends up here, bumping softly on the ceiling of the sky. So this time "
             "you cast UP. One of them is yours."),
        _map("two_twinings", "The Two Twinings", 4, (1550, 5700, 8250),
             "Two lines at once, mirrored. Bring home both halves of a pair.",
             "Two identical villages that have not spoken since the argument about the gate. You have two lines now. "
             "Drag one way and they go both ways. Good luck, both of you."),
        _map("blink_on_sea", "Blink-on-Sea", 4, (1000, 3200, 7000),
             "The town is only there where the lighthouse looks. In the dark, fall through.",
             "A town that is only there when the lighthouse looks at it. In the dark you fall straight through the "
             "roofs. In the light you had better be standing on one."),
        _map("careful_wishing", "Be Careful What You Fish For", 4, (1500, 4900, 9500),
             "The penny you brush past comes true, all the way down.",
             "Three pennies are falling down the wishing well: CATS, CAKE and FAMOUS. Whichever one you brush past "
             "comes true, all the way down. You did say cats."),
        _map("straight_through", "Straight Through to the Other Side", 5, (1450, 5100, 7750),
             "Past the middle of the world you fall UP, and speed is your line.",
             "Somebody at number 12 dug a hole and did not stop. Fall through the middle of the world, come out upside "
             "down, and say hello to whoever is fishing from the other end."),
    ],
}

#: Its badges are struck on a cloud.
FAMILY = ("pk_cloud_angler", {"mesh": "cloud", "face": "#2F6FB8", "ribbon": "#FFC845", "wing": "#F2F6FF",
                              "wing_mesh": "wing"})

BADGES = [
    ("ca_deep", "The Deep End", "ca_metres", [250, 5000, 25000, 100000, 300000, 1000000],
     ["Paddler", "Dangler", "Potholer", "Cellar Legend", "Under the Under", "Middle of the Earth"],
     "How far down your line has gone, all told.", "em_ca_line", "metres"),
    ("ca_returned", "Lost and Found", "ca_bagged", [5, 150, 1000, 4000, 12000, 35000],
     ["Finder", "Keeper", "Giver-Back", "Head of Lost Property", "Nothing Is Lost", "The Big Cupboard"],
     "Lost things netted and sent home by parachute.", "em_ca_parachute", "things"),
    ("ca_book", "By the Book", "ca_kinds", [3, 24, 60, 110, 160, 192],
     ["Blank Page", "Scribbler", "Cataloguer", "Librarian", "Encyclopaedia", "Every Last Thing"],
     "Different lost things in your logbook.", "em_ca_book", "different things", {"mode": "max"}),
    ("ca_socks", "Odd Socks", "ca_socks", [1, 3, 6, 10, 13, 16],
     ["One Cold Foot", "Still Odd", "Sock Drawer", "Matchmaker", "Nearly Even", "Eight Warm Pairs"],
     "Odd socks found, one to a map, sixteen in the world.", "em_ca_sock", "socks", {"mode": "max"}),
    ("ca_skims", "Close Shave", "ca_skims", [5, 150, 1000, 4000, 12000, 30000],
     ["Near Miss", "Whisker", "Hair's Breadth", "Needle-Threader", "Butter Wouldn't", "Untouched"],
     "Things you passed close enough to make them blink.", "em_ca_whisker", "skims"),
    ("ca_sweeps", "Clean Sweep", "ca_sweeps", [1, 15, 75, 250, 700, 1500],
     ["Safe Hands", "Sure Net", "Steady", "Sky Sweeper", "Nothing Drops", "Not One Sock"],
     "Whole hauls netted with nothing getting away.", "em_ca_net", "clean sweeps"),
    ("ca_big", "The Big Ones", "ca_bigs", [1, 10, 50, 200, 600, 1500],
     ["Heave", "Ho", "Heavy Lifter", "Removal Firm", "Dockside Crane", "Shifted a Monday"],
     "Armchairs, buses, grand pianos: the Big Ones you have landed.", "em_ca_armchair", "Big Ones"),
    ("ca_stars", "Silver Linings", "ca_stars", [1, 8, 16, 26, 38, 48],
     ["Drizzle", "Bright Spells", "Fair", "Set Fair", "Blue Sky", "Not a Cloud in It"],
     "Stars earned across all sixteen places.", "em_ca_lining", "stars", {"mode": "max"}),
]

DERIVED = {}
