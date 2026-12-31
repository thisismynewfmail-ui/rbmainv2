"""Prop Panic: prop hunt in a rotation of places full of things.

Each round one team hides as the furniture -- a teapot, a teddy bear, a
cereal box, a suit of armour -- and the other team seeks with poppers that
punish a wrong guess.  The teams swap every round, so everybody hides and
seeks in every place.  Each place has a twist of its own: Grandma's cat,
the toy shop's power cuts, the supermarket's flash sales and the museum's
searchlight.  The rules are in app/game/worlds/prop_panic.py.

The first twelve places are written up here.  Every place built since brings
a card of its own instead (app/models/world_areas/prop_panic/<place>.py), and
nothing in this module has to change for it: the counts and the texts below
work themselves out from the cards.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from .. import world_areas

# the places built since the first twelve, in the order the world page lists
# them, and how many disguises of their own they bring
NEWER: List[Dict[str, Any]] = world_areas.entries("prop_panic")
NEWER_DISGUISES = sum(int(getattr(card, "DISGUISES", 0) or 0)
                      for card in world_areas.modules("prop_panic"))

WORLD: Dict[str, Any] = {
    "id": "prop_panic",
    # the day it opened (the home page's "Newest added")
    "added": "2026-10-23",
    "prefix": "pp",
    "name": "Prop Panic",
    "genre": "Prop Hunt",
    "tagline": "Be the teapot. Fool the hunters. Don't move when the cat is looking.",
    "description": (
        "Half the server are furniture and the other half are trying to work out "
        "which furniture. Hiders look at anything in the room -- a teapot, a teddy "
        "bear, a cereal box, a suit of armour -- and press E to become it, then find "
        "somewhere it belongs and keep very, very still. Seekers wait in the pen "
        "with their eyes shut, then come out with prop poppers: pop a hider and you "
        "heal, pop a real lamp and it hurts. Hiders can taunt for points, leave "
        "decoys and scurry when they are rumbled; seekers sniff, glitter-bomb and "
        "listen. The teams swap every round, and there are %(n)s places to play: "
        "%(places)s."),
    "max_players": 16,
    "team_count": 2,
    "mode": "prop_hunt",
    "round_label": "Hide and seek",
    "colors": ["#e85a7a", "#3a8ad8", "#f2c230"],
    "thumb": "prop_panic",
    # the places' shared moving scenery first, then the plugin; a place with
    # a script of its own (static/js/worlds/prop_panic/<area>.js) is loaded
    # after these (event_worlds.world_defs)
    "game_scripts": ["/static/js/worlds/prop_panic_rigs.js", "/static/js/worlds/prop_panic.js"],
    "features": ["16 players", "Prop hunt", "Swap sides every round", "%(kinds)d disguises",
                 "Taunts, decoys and glitter", "%(count)d rotating places", "A twist in every place"],
    "areas": [
        {"id": "grandma", "name": "Grandma's Cottage",
         "blurb": "Two floors of armchairs, teapots and grandfather clocks, a garden "
                  "full of gnomes and a treehouse. Grandma's cat Mittens wanders about "
                  "and stops to stare at anything that is not what it seems."},
        {"id": "toyshop", "name": "Tinker's Toy Emporium",
         "blurb": "A two-floor toy shop of teddy bears, building blocks and rocking "
                  "horses, with a train set, a ball pit and a stockroom. Every so often "
                  "the power goes and the seekers have only their torches."},
        {"id": "megamart", "name": "MegaMart",
         "blurb": "Aisles of cereal boxes and giant sodas, a produce hall, a garden "
                  "centre and a car park of trolleys. The tannoy calls flash sales, and "
                  "everything of that kind gets a price tag over it."},
        {"id": "museum", "name": "The Museum After Dark",
         "blurb": "A T. rex under a glass lantern, mummies and a pyramid, armour, "
                  "rockets, vases and clocks on two floors round the great hall, and a "
                  "hedge maze outside. The night watchman's searchlight sweeps the "
                  "great hall: move in its beam and the alarm goes off."},
        {"id": "academy", "name": "Hollowmere Academy",
         "script": "/static/js/worlds/prop_panic/academy.js",
         "blurb": "A school of wizardry in a grey castle on a crag over a misty loch: "
                  "cauldrons in the potions room, floating candles over the great hall's "
                  "house tables, owls in the owlery, a chess lawn and a broom pitch. When "
                  "the bell tolls, the headmaster's spell turns every hider into the same "
                  "thing -- be somewhere it belongs."},
        {"id": "chef", "name": "Le Grand Chef",
         "script": "/static/js/worlds/prop_panic/chef.js",
         "blurb": "A three-star restaurant in a Paris townhouse on a wet evening: copper "
                  "pans on the line, a pastry kitchen of macarons and gateaux, a wine cellar "
                  "under the terrace, a roof garden of beehives, the market hall and the "
                  "quay below, with a barge at its moorings. The health inspector calls "
                  "unannounced -- and writes up anything in a room that doesn't belong there."},
        {"id": "firehouse", "name": "Fire Station No. 9",
         "script": "/static/js/worlds/prop_panic/firehouse.js",
         "blurb": "An old brick firehouse half-way up a steep city hill above the bay: three "
                  "engines in the bay, poles down from the bunk room, chili on the stove, a "
                  "hose tower and a drill tower, painted houses climbing the hill and a cable "
                  "car clanking up it. When the bell goes down the engine rolls out and down "
                  "the hill -- anything standing in its way is knocked flying."},
        {"id": "orbital", "name": "The Starlight Orbital",
         "script": "/static/js/worlds/prop_panic/orbital.js",
         "blurb": "A space-age luxury hotel in orbit, the Earth turning below the windows: a "
                  "zero-g pool under a glass roof, an atrium with a fountain and an orrery, the "
                  "bridge, a reactor in its pit, hydroponics, an arcade, a casino, a cinema, "
                  "cabins and suites, a crawlway down the hull. When the gravity plates fail, "
                  "any hider with nothing over it floats up for all to see."},
        {"id": "lanes", "name": "Lucky Strike Lanes",
         "script": "/static/js/worlds/prop_panic/lanes.js",
         "blurb": "A 1950s bowling alley out on the desert highway at night: ten lanes under a "
                  "boomerang roof, the pinsetters behind the masking, the shoe counter and the "
                  "snack bar, the Atomic Lounge upstairs, Lucky's Diner next door, tail-finned "
                  "cars, a starburst sign and crazy golf round a dinosaur. Now and then the "
                  "blacklights come on -- and a hider that moves leaves glowing footprints."},
        {"id": "curio", "name": "Tock & Sons Curiosities",
         "script": "/static/js/worlds/prop_panic/curio.js",
         "blurb": "A Victorian clockmaker's and curiosity shop on a foggy London street: glass "
                  "cases and grandfather clocks, the workshop, a cellar of oddities, the Tocks' "
                  "parlour and study upstairs, an attic behind the tower clock, the Crooked Spoon "
                  "over the cobbles. When the cuckoo clocks strike, each cuckoo points out the "
                  "nearest hider."},
        {"id": "theatre", "name": "The Theatre Royal",
         "script": "/static/js/worlds/prop_panic/theatre.js",
         "blurb": "An old variety theatre on the first night of Hamlet: the battlements of "
                  "Elsinore on the stage, the wings and the star trap, the fly galleries, the "
                  "orchestra pit and the dark under the stage, raked stalls, the dress circle "
                  "and the boxes, the foyer bars and the box office, the dressing rooms and the "
                  "wardrobe. At every scene change each hider must change costume before the "
                  "curtain rises."},
        {"id": "farm", "name": "The Big Red Barn",
         "script": "/static/js/worlds/prop_panic/farm.js",
         "blurb": "A prairie farmstead at harvest time with a storm rolling in: the big red barn "
                  "and its hayloft stacked with bales, the silo, the farmhouse and its storm "
                  "cellar, the chicken coop on stilts, the pigsty, the windmill, the duck pond, "
                  "the tractor shed, a cornfield maze with a crop circle, the pumpkin patch and the "
                  "orchard. Now and then a twister crosses the farm and throws any hider caught "
                  "in the open."},
    ] + NEWER,
    "areas_note": "Two rounds in each place -- one hiding, one seeking -- then the server "
                  "moves on somewhere else.",
    "howto": [
        {"title": "Hiders: become the furniture",
         "text": "Look at anything in the room and press E to turn into it. R turns you a "
                 "quarter. Small things are hard to spot but break easily; big things "
                 "take more hits. Find somewhere you belong and stay still."},
        {"title": "Taunt, decoy, scurry",
         "text": "Your taunt is worth points -- more the closer the seekers are -- but "
                 "they hear it. A decoy leaves a copy of you behind. Scurry is a burst of "
                 "speed for when you are rumbled."},
        {"title": "Seekers: pop the right prop",
         "text": "You start in the pen with your eyes shut. Your popper heals you when it "
                 "hits a hider and hurts you when it hits a real prop. The sniffer makes "
                 "the nearest hider squeak (once every 30 seconds); a glitter bomb shows who "
                 "is not what they seem."},
        {"title": "Every place has a twist",
         "text": "Mittens the cat stares at hiders in Grandma's Cottage; the toy shop's "
                 "power cuts out; MegaMart's flash sales put price tags on one kind of "
                 "thing; the museum's searchlight sets off the alarm on anything moving; "
                 "when Hollowmere Academy's bell tolls, every hider becomes the same thing; Le Grand "
                 "Chef's health inspector writes up anything in a room that doesn't belong "
                 "there; Fire Station No. 9's engine knocks flying anything in its lane when "
                 "it rolls out on a call; when the Starlight Orbital's gravity fails, any hider "
                 "with nothing over it floats up; under Lucky Strike Lanes' blacklights a hider "
                 "that moves leaves glowing footprints; at Tock & Sons the cuckoo clocks point "
                 "out whoever is nearest when they strike; at the Theatre Royal's scene changes every "
                 "hider must become something else before the curtain goes up; and at the Big Red "
                 "Barn a twister throws anything caught in the open.%(newer)s"},
    ],
    "howto_note": "Seekers win by finding every hider before the clock runs out. One hider "
                  "left standing wins it for the hiders. In the last minute the house "
                  "creaks and every hider squeaks.",
    "team_names": {"red": "Dust Bunnies", "blue": "Feather Dusters"},
}

# The first twelve places as the texts name them, what to mind there and what
# happens there (the description and the language model's prompt are built
# from this).  The places built since are counted after them rather than
# told one by one: each says what its twist is in its own blurb and when
# somebody arrives, and a paragraph can only hold so many
MINDS = {
    "grandma": ("Grandma's Cottage", "mind the cat", "her cat Mittens stares at hiders"),
    "toyshop": ("Tinker's Toy Emporium", "mind the power cuts", "the power cuts out"),
    "megamart": ("the MegaMart", "mind the flash sales", "flash sales tag hiders"),
    "museum": ("the Museum after dark", "mind the searchlight",
               "a searchlight sets off the alarm"),
    "academy": ("Hollowmere Academy", "mind the bell",
                "the headmaster's spell turns every hider into the same thing"),
    "chef": ("Le Grand Chef", "mind the inspector",
             "the health inspector writes up anything in a room that doesn't belong there"),
    "firehouse": ("Fire Station No. 9", "mind the engine",
                  "the fire engine rolls out on a call and knocks flying anything in its way"),
    "orbital": ("The Starlight Orbital", "stay under something",
                "the gravity fails and any hider with nothing over it floats up"),
    "lanes": ("Lucky Strike Lanes", "freeze when the lights go",
              "the blacklights come on and a hider that moves leaves glowing footprints"),
    "curio": ("Tock & Sons Curiosities", "keep clear of the clocks",
              "the cuckoo clocks strike and each cuckoo points out the nearest hider"),
    "theatre": ("The Theatre Royal", "change costume at the call",
                "the stage manager calls a scene change: any hider still in the same costume "
                "when the curtain rises is shown up"),
    "farm": ("The Big Red Barn", "get under a roof when the siren goes",
             "a twister crosses the farm and throws any hider in the open in its path"),
}
_WORDS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
          "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
          "eighteen", "nineteen")
_TENS = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")


def _number(n: int) -> str:
    """A count in words, as the texts write one: "twelve", "twenty-seven"."""
    if n < len(_WORDS):
        return _WORDS[n]
    if n > 99:
        return str(n)
    return _TENS[n // 10] + ("-" + _WORDS[n % 10] if n % 10 else "")


def _places(which: str) -> str:
    names = []
    for area in WORLD["areas"]:
        if area["id"] not in MINDS:
            continue
        name, mind, says = MINDS[area["id"]]
        names.append("%s (%s)" % (name, mind if which == "description" else says))
    if NEWER:
        return "%s and %s more, each with a surprise of its own" % (", ".join(names),
                                                                    _number(len(NEWER)))
    return ", ".join(names[:-1]) + " and " + names[-1]


def _newer_tricks() -> str:
    """The how-to's last word on the twists: that the places built since the
    first twelve have theirs too."""
    if not NEWER:
        return ""
    if len(NEWER) == 1:
        return " The newest place has a trick of its own: you are told what to mind when you arrive."
    return " The %s newer places have tricks of their own: you are told what to mind when you " \
           "arrive." % _number(len(NEWER))


# how many things a hider can be across the places: the shared catalogue's
# (app/game/maps/events/prop_panic/catalogue.py; kept here as a number, so the
# web side never imports game code -- tools/eventtests.py's selftest checks
# it) and what each newer place's card says it brings
SHARED_DISGUISES = 220
DISGUISES = SHARED_DISGUISES + NEWER_DISGUISES


def _kinds() -> int:
    return DISGUISES


WORLD["description"] = WORLD["description"] % {"n": _number(len(WORLD["areas"])),
                                               "places": _places("description")}
for _step in WORLD["howto"]:
    if "%(newer)s" in _step["text"]:
        _step["text"] = _step["text"] % {"newer": _newer_tricks()}
WORLD["features"] = [f % {"kinds": _kinds(), "count": len(WORLD["areas"])} if "%" in f else f
                     for f in WORLD["features"]]
# the Every Room badge's ladder: the first four places as before, then on to
# the twelve there were when it reached six rungs, which is as many as a badge
# has.  It stays there however many places open after them, so nobody who holds
# a rung of it ever has it put out of reach
ROOM_STEPS = [1, 2, 3, 4, 8, len(MINDS)]

FAMILY = ("mask", {
    "mesh": "mask", "face": "#2a163a", "ribbon": "#e85a7a", "wing": "#f2c230",
    "wing_mesh": "wing", "plate_size": [1.34, 1.0, 0.9], "plate_y": -0.06, "face_r": 0.27,
    "face_y": 0.04, "stripes": [],
})

BADGES: List[Tuple[Any, ...]] = [
    ("pp_house_rules", "House Rules", "pp_wins", [1, 5, 15, 40, 100, 250],
     ["Houseguest", "Lodger", "Tenant", "Landlord", "Lord of the Manor", "Master of the House"],
     "Won rounds of Prop Panic with your team, hiding or seeking.", "em_pp_house", "rounds won"),
    ("pp_still_life", "Still Life", "pp_survived", [1, 5, 20, 50, 120, 300],
     ["Ornament", "Fixture", "Furniture", "Heirloom", "Antique", "Part of the House"],
     "Hid it out to the end of a round without being found.", "em_pp_still", "rounds survived"),
    ("pp_eagle_eye", "Eagle Eye", "pp_found", [1, 10, 40, 120, 300, 800],
     ["Looker", "Spotter", "Sharp Eye", "Hawk", "Eagle Eye", "All-Seeing"],
     "Found hiders as a seeker.", "em_pp_eye", "hiders found"),
    ("pp_show_off", "Show-Off", "pp_taunts", [5, 40, 150, 400, 1000, 2500],
     ["Squeaker", "Whistler", "Show-Off", "Loudmouth", "Diva", "Headliner"],
     "Taunted the seekers while you were hiding.", "em_pp_horn", "taunts"),
    ("pp_daredevil", "Daredevil", "pp_daredevil", [1, 10, 40, 100, 250],
     ["Bold", "Cheeky", "Daredevil", "Fearless", "Untouchable"],
     "Taunted with a seeker close enough to touch you.", "em_pp_dare", "close taunts"),
    ("pp_decoy_duck", "Decoy Duck", "pp_decoys", [1, 10, 40, 100, 250],
     ["Trickster", "Double", "Decoy Duck", "Illusionist", "Hall of Mirrors"],
     "A seeker wasted a shot (or a walk) on one of your decoys.", "em_pp_duck",
     "seekers fooled"),
    ("pp_last_standing", "Last Prop Standing", "pp_last_stand", [1, 3, 10, 25],
     ["Survivor", "Holdout", "Last One Out", "The Last Teapot"],
     "Were the last hider left -- and lasted to the end.", "em_pp_last", "last stands"),
    ("pp_clean_sweep", "Clean Sweep", "pp_sweep", [1, 5, 20, 60],
     ["Tidy", "Spring Clean", "Clean Sweep", "Spotless"],
     "Seekers found every hider with a minute or more to spare.", "em_pp_broom",
     "clean sweeps"),
    ("pp_master_disguise", "Master of Disguise", "pp_disguises", [10, 100, 400, 1200, 3000],
     ["Dresser-Up", "Quick Change", "Chameleon", "Shapeshifter", "Thousand Faces"],
     "Changed what you were disguised as.", "em_pp_mask", "disguises"),
    ("pp_cat_whisperer", "Cat Whisperer", "pp_cat", [1, 5, 15, 40, 100],
     ["Cat Person", "Cat Whisperer", "Mittens' Friend", "Crazy Cat Seeker", "Cat Lord"],
     "In Grandma's Cottage, found a hider Mittens was staring at.", "em_pp_cat",
     "cat finds"),
    ("pp_night_owl", "Night Owl", "pp_dark", [1, 5, 15, 40, 100],
     ["Torchbearer", "Night Owl", "Bat Eyes", "Lights Out", "Owl of the Emporium"],
     "Found a hider in the Toy Emporium while the power was out.", "em_pp_owl",
     "finds in the dark"),
    ("pp_bargain_hunter", "Bargain Hunter", "pp_sale", [1, 5, 15, 40, 100],
     ["Shopper", "Bargain Hunter", "Deal Finder", "Clearance King", "Black Friday"],
     "In MegaMart, found a hider with a flash-sale price tag on it.", "em_pp_tag",
     "bargains"),
    ("pp_alarm_bells", "Alarm Bells", "pp_alarm", [1, 5, 15, 40, 100],
     ["Night Guard", "Alarm Bells", "Security", "Head of Security", "The Curator"],
     "In the museum, found a hider who set off the searchlight alarm.", "em_pp_alarm",
     "alarms answered"),
    ("pp_spellbound", "Spellbound", "pp_transfig", [1, 5, 15, 40, 100],
     ["Apprentice", "Spellbound", "Transfigurer", "Archmage", "Headmaster"],
     "In Hollowmere Academy, found a hider while the transfiguration held it.", "em_pp_wand",
     "spellbound finds"),
    ("pp_code_violation", "Code Violation", "pp_inspector", [1, 5, 15, 40, 100],
     ["Hygiene Officer", "Code Violation", "Closed for Business", "Michelin Inspector",
      "The Critic"],
     "In Le Grand Chef, found a hider the health inspector had written up.", "em_pp_clipboard",
     "violations"),
    ("pp_call_out", "Call Out", "pp_engine", [1, 5, 15, 40, 100],
     ["Probie", "Call Out", "Engine Company", "Lieutenant", "Fire Chief"],
     "In Fire Station No. 9, found a hider the fire engine had knocked flying.", "em_pp_helmet",
     "call outs"),
    ("pp_zero_g", "Zero-G", "pp_gravity", [1, 5, 15, 40, 100],
     ["Space Cadet", "Zero-G", "Spacewalker", "Orbiter", "Mission Commander"],
     "In the Starlight Orbital, found a hider who floated up when the gravity failed.",
     "em_pp_astronaut", "floaters"),
    ("pp_black_light", "Black Light", "pp_cosmic", [1, 5, 15, 40, 100],
     ["Gutter Ball", "Spare", "Strike", "Turkey", "Perfect Game"],
     "At Lucky Strike Lanes, found a hider by its glowing trail when the blacklights came on.",
     "em_pp_bowling", "trails followed"),
    ("pp_cuckoo_call", "Cuckoo", "pp_cuckoo", [1, 5, 15, 40, 100],
     ["Tick", "Tock", "Quarter Past", "Half Past", "Thirteen O'Clock"],
     "At Tock & Sons Curiosities, found a hider a cuckoo pointed out.", "em_pp_cuckoo", "cuckoo calls"),
    ("pp_quick_change", "Quick Change", "pp_scene", [1, 5, 15, 40, 100],
     ["Understudy", "Chorus", "Lead", "Star", "Legend of the Stage"],
     "At the Theatre Royal, found a hider caught in the same costume at a scene change.",
     "em_pp_masks", "costumes caught"),
    ("pp_storm_chaser", "Storm Chaser", "pp_twister", [1, 5, 15, 40, 100],
     ["Breeze", "Gale", "Twister", "Cyclone", "Wizard of Oz"],
     "At the Big Red Barn, found a hider the twister had thrown.", "em_pp_tornado", "twister finds"),
    # one badge for all the places built since: a find any of their twists
    # gave away counts towards it (NEWER_STAT)
    ("pp_house_tricks", "Up to Its Tricks", "pp_tricks", [1, 5, 20, 60, 150, 400],
     ["Newcomer", "Once Bitten", "Wise to It", "Up to Every Trick", "House Detective",
      "The House Always Loses"],
     "In one of Prop Panic's newer places, found a hider its twist had given away.",
     "em_pp_tricks", "tricks turned"),
    ("pp_every_room", "Every Room", "pp_areas", ROOM_STEPS,
     ["Visitor", "Regular", "Know Every Room", "Owns the Place", "Keeper of Keys",
      "Every Room in Every House"][:len(ROOM_STEPS)],
     ("Won a round in each of Prop Panic's %s places." if not NEWER else
      "Won a round in %s different places of Prop Panic's.") % _number(ROOM_STEPS[-1]), "em_pp_map",
     "places"),
]

DERIVED = {"pp_areas": "pp_area_"}

# the stats the newer places' twists keep (a find the twist gave away)
TWIST_STATS = ["pp_transfig", "pp_inspector", "pp_engine", "pp_gravity", "pp_cosmic", "pp_cuckoo", "pp_scene", "pp_twister"]
# and the one every place built since those keeps, whatever its twist is
NEWER_STAT = "pp_tricks"

# ------------------------------------------------------------------- speech
SPEECH: List[Tuple[str, str, int, str]] = [
    ("pp_release", "Seekers released", 25,
     "The countdown ends and the seekers come out of the pen."),
    ("pp_found", "Hider found", 45,
     "A seeker pops a hider: it is out."),
    ("pp_taunt", "Cheeky taunt", 35,
     "A hider taunts with a seeker right next to it."),
    ("pp_decoy", "Fooled by a decoy", 40,
     "A seeker shoots (or walks into) a hider's decoy."),
    ("pp_last", "Last hider", 50,
     "Only one hider is left."),
    ("pp_cat", "The cat stares", 35,
     "Grandma's Cottage: Mittens stops and stares at a hider."),
    ("pp_dark", "Lights out", 35,
     "The Toy Emporium: the power cuts out."),
    ("pp_sale", "Flash sale", 35,
     "MegaMart: a flash sale tags every hider disguised as one kind of thing."),
    ("pp_alarm", "Alarm", 40,
     "The museum: a hider moved in the searchlight and set off the alarm."),
    ("pp_transfig", "Transfiguration", 35,
     "Hollowmere Academy: the bell tolls and the headmaster's spell turns every hider into "
     "the same thing."),
    ("pp_inspector", "Health inspector", 35,
     "Le Grand Chef: the health inspector tours the restaurant and writes up anything out of "
     "place."),
    ("pp_engine", "Call out", 35,
     "Fire Station No. 9: the bell goes down and the engine rolls out, knocking flying any "
     "hider in its way."),
    ("pp_gravity", "Gravity failure", 35,
     "The Starlight Orbital: the gravity plates fail and every hider with nothing over it "
     "floats up."),
    ("pp_cosmic", "Cosmic bowling", 35,
     "Lucky Strike Lanes: the blacklights come on and a hider that moves leaves a glowing "
     "trail of footprints."),
    ("pp_twister", "Twister", 35,
     "The Big Red Barn: a tornado crosses the farm and throws any hider in the open in its path."),
    ("pp_scene", "Scene change", 35,
     "The Theatre Royal: a scene change -- every hider must change costume before the curtain "
     "rises."),
    ("pp_cuckoo", "The clocks strike", 35,
     "Tock & Sons Curiosities: every cuckoo clock strikes and each cuckoo points out the nearest "
     "hider."),
] + world_areas.speech("prop_panic")


def _side(event: Dict[str, Any], name: str, team: str) -> Tuple[bool, bool, bool]:
    """(the bot did it, its team did it, the bot's team is hiding)."""
    by = str(event.get("by") or "")
    me = bool(by) and by == name
    mine = bool(team) and str(event.get("by_team") or "") == team
    hiding = bool(team) and str(event.get("hiders") or "") != "" and \
        str(event.get("team") or "") == team
    return me, mine, hiding


def describe(kind: str, event: Dict[str, Any], name: str, team: str
             ) -> Optional[Tuple[str, str]]:
    """How a Prop Panic event reads from one bot's side."""
    me, mine, _ = _side(event, name, team)
    by = str(event.get("by") or "somebody")
    where = str(event.get("where") or event.get("what") or "")
    if kind == "pp_release":
        if str(event.get("team") or "") == team:
            return ("The countdown is over and your team is out of the pen: go and find "
                    "the hiders.", "actor")
        return ("The seekers are out of the pen. Stay very still.", "victim")
    if kind == "pp_found":
        victim = str(event.get("victim") or "a hider")
        what = str(event.get("what") or "a prop")
        if me:
            return ("You just found %s, disguised as %s%s." % (
                victim, what.lower(), (" in " + where) if event.get("where") else ""), "actor")
        if victim == name:
            return ("%s found you -- you were a %s. You are out until the next round." % (
                by, what.lower()), "victim")
        if mine:
            return ("Your teammate %s found %s (a %s)." % (by, victim, what.lower()), "ally")
        return ("%s found %s, who was hiding as a %s." % (by, victim, what.lower()), "victim")
    if kind == "pp_taunt":
        if me:
            return ("You taunted right under a seeker's nose near %s." % (where or "here"),
                    "actor")
        if mine:
            return ("%s just taunted right next to a seeker. Bold." % by, "ally")
        return ("A hider just taunted right next to you near %s -- it is close!" % (
            where or "here"), "victim")
    if kind == "pp_decoy":
        owner = str(event.get("owner") or "a hider")
        if me:
            return ("You popped a decoy near %s. It was a fake." % (where or "here"), "victim")
        if owner == name:
            return ("%s fell for your decoy." % by, "actor")
        if mine:
            return ("%s got fooled by a decoy." % by, "victim")
        return ("%s fell for %s's decoy." % (by, owner), "ally")
    if kind == "pp_last":
        if me:
            return ("You are the last hider left. Everyone is looking for you now.", "actor")
        if str(event.get("by_team") or "") == team:
            return ("%s is your team's last hider." % by, "ally")
        return ("Only one hider is left: %s. Find them!" % by, "ally")
    if kind == "pp_cat":
        if me:
            return ("Grandma's cat is staring right at you near %s." % (where or "here"),
                    "victim")
        if mine:
            return ("The cat is staring at your teammate %s." % by, "victim")
        return ("Mittens the cat is staring at something near %s -- that is a hider." % (
            where or "here"), "ally")
    if kind == "pp_dark":
        return ("The lights just went out in the toy shop.", "neutral")
    if kind == "pp_sale":
        what = str(event.get("what") or "something")
        return ("Flash sale: every %s in the store has a price tag on it now." % what.lower(),
                "neutral")
    if kind == "pp_alarm":
        if me:
            return ("You moved in the searchlight and set off the alarm.", "victim")
        if mine:
            return ("%s set off the museum alarm near %s." % (by, where or "here"), "victim")
        return ("The alarm went off near %s: a hider moved in the searchlight." % (
            where or "here"), "ally")
    if kind == "pp_transfig":
        what = str(event.get("what") or "something").lower()
        if str(event.get("team") or "") == team:
            return ("The bell tolled: every hider is about to be turned into a %s. Look for "
                    "the one where no %s belongs." % (what, what), "ally")
        return ("The headmaster's spell is about to turn you and every hider into a %s -- "
                "get to where they belong." % what, "victim")
    if kind == "pp_inspector":
        rooms = str(event.get("what") or "the restaurant")
        if str(event.get("team") or "") == team:
            return ("The health inspector is touring %s: watch what he writes up." % rooms,
                    "ally")
        return ("The health inspector is coming through %s -- be something the room "
                "really has." % rooms, "victim")
    if kind == "pp_engine":
        if str(event.get("team") or "") == team:
            return ("The station bell went down: the engine is rolling out. Watch its lane for "
                    "anything that gets knocked flying.", "ally")
        return ("The station bell went down: the engine is about to roll out and down the "
                "hill -- get out of its lane.", "victim")
    if kind == "pp_gravity":
        if str(event.get("team") or "") == team:
            return ("The klaxon: the gravity plates are failing. Anything that floats up is a "
                    "hider.", "ally")
        return ("The klaxon: the gravity plates are failing -- get under something or float "
                "up for everyone to see.", "victim")
    if kind == "pp_cosmic":
        if str(event.get("team") or "") == team:
            return ("Cosmic bowling: the blacklights are coming on. Follow any glowing "
                    "footprints.", "ally")
        return ("Cosmic bowling: the blacklights are coming on -- freeze, or leave a glowing "
                "trail.", "victim")
    if kind == "pp_twister":
        if str(event.get("team") or "") == team:
            return ("Tornado! Watch its track: anything it throws out of the open is a hider.",
                    "ally")
        return ("Tornado! Get under a roof before the twister crosses the farm.", "victim")
    if kind == "pp_scene":
        if str(event.get("team") or "") == team:
            return ("Scene change! Anything still in the same costume when the curtain rises is "
                    "a hider.", "ally")
        return ("Scene change! Change your disguise before the curtain goes up.", "victim")
    if kind == "pp_cuckoo":
        if str(event.get("team") or "") == team:
            return ("The clocks are about to strike: every cuckoo will point at the nearest "
                    "hider.", "ally")
        return ("The clocks are about to strike -- get away from them before the cuckoos come "
                "out.", "victim")
    # a newer place's own events read the way its card says
    return world_areas.describe("prop_panic", kind, event, name, team)


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("pp_release", "actor"): ["ready or not", "here we come", "lets find them", "spread out"],
    ("pp_release", "victim"): ["shh", "dont move", "they're out", "stay still"],
    ("pp_found", "actor"): ["found one", "gotcha", "got the teapot lol", "ez", "one down"],
    ("pp_found", "victim"): ["noo", "how", "i was a lamp", "gg", "rip"],
    ("pp_found", "ally"): ["nice find", "gj", "keep going", "how many left"],
    ("pp_taunt", "actor"): ["lol", "catch me", "right here", "too slow"],
    ("pp_taunt", "ally"): ["bold", "lol", "dont get caught"],
    ("pp_taunt", "victim"): ["its close", "i heard that", "where", "its right here"],
    ("pp_decoy", "actor"): ["lol fake", "got em", "decoy"],
    ("pp_decoy", "victim"): ["fake", "decoy lol", "ugh", "rigged"],
    ("pp_decoy", "ally"): ["lol", "nice decoy"],
    ("pp_last", "actor"): ["just me", "1v8", "dont find me", "pray for me"],
    ("pp_last", "ally"): ["one left", "find the last one", "check upstairs", "last one"],
    ("pp_cat", "victim"): ["shoo", "go away cat", "bad kitty", "stop staring"],
    ("pp_cat", "ally"): ["follow the cat", "cat found one", "good kitty", "the cat knows"],
    ("pp_dark", "neutral"): ["lights", "cant see", "torches on", "spooky"],
    ("pp_sale", "neutral"): ["sale lol", "check the tags", "change change", "bargain"],
    ("pp_alarm", "victim"): ["oops", "ALARM", "run"],
    ("pp_alarm", "ally"): ["alarm!", "over there", "follow the alarm"],
    ("pp_transfig", "ally"): ["transfiguration!", "look for the odd one out", "everyones a cauldron lol",
                              "check where they dont belong"],
    ("pp_transfig", "victim"): ["noo", "where do these go", "run to the potions room", "not again"],
    ("pp_inspector", "ally"): ["inspector!", "follow the inspector", "he found one", "violation lol"],
    ("pp_inspector", "victim"): ["act natural", "quick, be a whisk", "shh inspector", "uh oh"],
    ("pp_engine", "ally"): ["call out!", "watch the lane", "the engine got one", "nee naw"],
    ("pp_engine", "victim"): ["move move", "out of the road", "not the engine", "aaa"],
    ("pp_gravity", "ally"): ["zero g!", "look up", "floaters!", "wheee"],
    ("pp_gravity", "victim"): ["under the table", "hold on", "noooo", "im floating lol"],
    ("pp_cosmic", "ally"): ["cosmic!", "look for footprints", "follow the glow", "strike!"],
    ("pp_cosmic", "victim"): ["dont move", "freeze", "shhh", "nobody move"],
    ("pp_cuckoo", "ally"): ["cuckoo!", "watch the clocks", "follow the birds", "tick tock"],
    ("pp_scene", "ally"): ["scene change!", "watch who changes", "curtain up", "places please"],
    ("pp_twister", "ally"): ["tornado!", "watch the twister", "flying props", "theres no place like home"],
    ("pp_twister", "victim"): ["get inside", "storm cellar", "hold on to something", "toto"],
    ("pp_scene", "victim"): ["change change change", "new costume", "quick change", "break a leg"],
    ("pp_cuckoo", "victim"): ["away from the clocks", "run", "not the cuckoo", "tick tock"],
}
CANNED.update(world_areas.canned("prop_panic"))

# ----------------------------------------------------------------- the bots
BOT_SECTION = ("prop_panic", "Prop Panic",
               "How bots hide and seek: disguises, stillness, taunts, guesses and each "
               "place's twist.", "\U0001FAD6")
BOT_INTRO = ("In Prop Panic a hiding bot picks a spot, turns into something that belongs "
             "there and keeps still -- or taunts, runs and drops decoys, by its personas. "
             "A seeking bot searches room by room, follows taunts, sniffs, guesses at "
             "suspicious props and plays each place's twist.")
BOT_FIELDS: List[Tuple[Any, ...]] = [
    ("enabled", "Play hide and seek", "bool", True,
     "Bots hide as props and seek with poppers. Off: they wander and shoot as in any "
     "world (hiders are still props).", {"toggle": True}),
    ("stillness", "Keep still", "pct", 75,
     "How still a hiding bot stays once it has picked a spot, and how readily it stays "
     "put when shot at; patient and veteran personas most.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("hide_smart", "Hide where it fits", "pct", 70,
     "How much a hiding bot picks a disguise that belongs in its room (and fits the "
     "spot); chaotic personas pick silly ones anyway.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("taunt", "Taunt", "pct", 35,
     "How often a hiding bot taunts; trash talkers and kids most, and the brave ones "
     "with a seeker right beside them.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("decoys", "Drop decoys", "pct", 50,
     "Chance a hiding bot leaves a decoy behind when it moves on or runs.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("eyes", "Seekers' eyes", "pct", 50,
     "How sharp a seeking bot's eyes are: the chance it notices a prop that moved, a "
     "prop that does not belong, or one being revealed.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("guess", "Guess at props", "pct", 40,
     "How readily a seeking bot shoots suspicious-looking props (a wrong guess costs it "
     "health); fraggers and chaotic personas most.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("sniffer", "Use the sniffer", "pct", 60,
     "How often a seeking bot uses its sniffer when it has nothing else to go on; "
     "support personas most.", {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("twist", "Play the place's twist", "pct", 70,
     "How much bots work each place's twist: follow the cat, the price tags and the "
     "alarm; dodge flash sales; listen harder in the dark.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("callouts", "Callouts", "bool", True,
     "Bots shout the round's moments in quick chat: found one, it's close, follow the "
     "cat, sale! The language model's own reactions come from the speech events."),
]
PERSONA_TIES: List[Tuple[str, str]] = [
    ("Veteran, Patient, Sniper main",
     "Hide still and in character; as seekers, watch for anything that moved."),
    ("Chaotic, Kid, Trash talker",
     "Taunt from the silliest disguises, right under the seekers' noses."),
    ("Fragger, Shotgun rusher", "Sweep a room by popping everything that looks off."),
    ("Helpful, Wholesome, Support", "Use the sniffer and call out where the squeaks came from."),
    ("Explorer, Jumpy", "Hide in the far corners -- the treehouse, the stockroom, the "
     "loading dock -- and move on when the coast is clear."),
    ("Prop master", "Knows every room's props; picks a disguise that belongs, and plays "
     "the place's twist."),
]
PERSONA_TAG = {"id": "prop_master", "label": "Prop master",
               "prompt": "Loves Prop Panic; has hidden as every teapot in Grandma's Cottage "
                         "and knows which props in each place are really people.",
               "weight": 0.9, "fx": {"w_prop_panic": 2.4, "objective": 0.05}}
PROMPT = ("Prop Panic is prop hunt on BLOCKHAVEN: each round one team hides by turning into "
          "props (a teapot, a teddy bear, a cereal box, a suit of armour) and the other "
          "team seeks with prop poppers -- popping a real prop by mistake hurts the seeker. "
          "The teams are the Dust Bunnies (red) and the Feather Dusters (blue) and they "
          "swap every round. Hiders taunt, leave decoys and scurry; seekers sniff and "
          "throw glitter bombs. There are %(n)s places: %(places)s. Players talk in short bursts: 'found one', 'that lamp moved', "
          "'sus teapot', 'its close', 'follow the cat', 'one left'.") % {
              "n": _number(len(WORLD["areas"])), "places": _places("prompt")}
HISTORY = {"kills": 0.5, "deaths": 0.45, "round_minutes": 4.5, "win": 0.5}


def history_badges(history: Dict[str, Any], traits: Dict[str, float], rng
                   ) -> List[Tuple[str, int, str]]:
    """The badge stats a new bot's made-up Prop Panic history earned."""
    rounds = int(history.get("rounds", 0) or 0)
    wins = int(history.get("wins", 0) or 0)
    if rounds <= 0:
        return []
    chaos = float(traits.get("chaos", 0.2))
    skill = float(traits.get("skill", 0.5))
    patience = 1.0 - float(traits.get("jumpy", 0.2))
    hid = rounds // 2
    out = [("pp_wins", wins, "add"),
           ("pp_survived", int(hid * rng.uniform(0.15, 0.5) * (0.5 + patience)), "add"),
           ("pp_found", int(int(history.get("kills", 0) or 0) * rng.uniform(0.6, 1.0)), "add"),
           ("pp_taunts", int(hid * rng.uniform(0.5, 3.0) * (0.3 + chaos)), "add"),
           ("pp_daredevil", int(hid * rng.uniform(0.0, 0.4) * (0.2 + chaos)), "add"),
           ("pp_decoys", int(hid * rng.uniform(0.0, 0.5) * (0.3 + skill)), "add"),
           ("pp_last_stand", int(hid * rng.uniform(0.0, 0.05) * (0.3 + skill)), "add"),
           ("pp_sweep", int((rounds - hid) * rng.uniform(0.0, 0.08) * (0.3 + skill)), "add"),
           ("pp_disguises", int(hid * rng.uniform(2.0, 6.0)), "add"),
           ("pp_cat", int(rounds / 8.0 * rng.uniform(0.0, 0.8)), "add"),
           ("pp_dark", int(rounds / 8.0 * rng.uniform(0.0, 0.6)), "add"),
           ("pp_sale", int(rounds / 8.0 * rng.uniform(0.0, 0.7)), "add"),
           ("pp_alarm", int(rounds / 8.0 * rng.uniform(0.0, 0.7)), "add")]
    # the newer places' twists: a find or two now and then in each
    for stat in TWIST_STATS:
        out.append((stat, int(rounds / 16.0 * rng.uniform(0.0, 0.7)), "add"))
    areas = [a["id"] for a in WORLD["areas"]]
    rng.shuffle(areas)
    for area in areas[:min(len(areas), wins // 3)]:
        out.append(("pp_area_" + area, 1, "max"))
    if NEWER:
        out.append((NEWER_STAT, int(rounds / 16.0 * rng.uniform(0.0, 0.7) * min(4, len(NEWER))), "add"))
    return out


# a round is four and a half minutes and an area has two: the tests need
# this long to see the server move on
TEST_SECONDS = 1250.0

DORMANT = {"round_seconds": 250.0, "rounds_per_area": 2, "intermission": 14.0,
           "teams": ["red", "blue"], "kills": 0.5, "deaths": 0.45, "swap": False}
