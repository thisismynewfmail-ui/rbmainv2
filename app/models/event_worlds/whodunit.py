"""Whodunit: a murder mystery in grand old places, each with a twist.

Every guest arrives the same, and the roles are dealt in secret: a murderer
with a hidden knife, a detective with a revolver, and everybody else
innocent.  The murderer wins by leaving nobody standing; the detective wins
by shooting the murderer (and loses everything by shooting anybody else);
the innocents win by living out the clock and picking up the clues that
build the case file.  The rules are in app/game/worlds/whodunit.py and the
places in app/game/maps/events/whodunit/.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from .. import world_areas

# the first twelve places and their twists, each in a phrase: the world's
# description and the language model's picture of it are built from these.
# Every place built since brings a card of its own instead
# (app/models/world_areas/whodunit/<place>.py: NEWER, below), and nothing in
# this module has to change for it
PLACES: List[Tuple[str, str]] = [
    ("the storm puts the manor's lights out",
     "Blackwood Manor (a storm puts the lights out)"),
    ("the train goes through tunnels",
     "the Midnight Express (a sleeper train that goes through tunnels)"),
    ("the hotel's masked ball hides every face",
     "the Grand Meridian (a hotel's masked ball)"),
    ("the liner sails into the fog",
     "the SS Aurora (an ocean liner in the fog)"),
    ("the opera goes dark for the overture, a follow spot picking out one guest after "
     "another",
     "the Paragon Opera House (at the overture the house goes dark and a follow spot picks "
     "guests out: a murder in its light is seen by everybody)"),
    ("the airship lurches through rough air over the Alps",
     "the LZ Aurelia (a luxury airship over the Alps: in rough air the ship lurches and throws "
     "everybody about -- out on the catwalks and the top of the hull, over the rail)"),
    ("the cops raid the speakeasy",
     "the Blue Parrot (a 1920s speakeasy under a Chicago barber shop: in a police raid the "
     "cops' flashlights sweep the club and the gaming parlor, and anyone caught in a beam goes "
     "in the paddy wagon until it is over)"),
    ("the bell tolls the statues' hour, when whoever moves is seen",
     "Villa Luminosa (a sculptor's villa on Lake Como: when the tower bell tolls the statues' hour the "
     "lights go out and everybody must stand still -- whoever moves glows for all to see)"),
    ("a seaquake shakes the station on the sea floor",
     "Thalassa Deep (an undersea research station in 1964: in a seaquake the station lurches and out on "
     "the seabed the current sweeps you towards the trench)"),
    ("the mariachis strike up and every face is the same painted skull",
     "the Hacienda de las Calaveras (an old tequila hacienda in Jalisco on the Day of the Dead, 1895: "
     "when the mariachis strike up everybody puts on a calavera -- the same painted skull on every "
     "face, and no names)"),
    ("a sandstorm blows in off the desert and blinds the medina",
     "Dar Zellij (a riad in the medina of Marrakech in 1942: in a sandstorm nobody sees past arm's length, and "
     "out in the lanes, the square and on the roofs the wind drives everyone before it)"),
    ("the pharaoh's curse puts the lamps out",
     "the Tomb of Amenkhet (an excavation in the Valley of the Kings in 1922: when the pharaoh's curse stirs "
     "the lamps gutter out in the tomb and the camp and nobody can see who is who)"),
]


def _said(items: List[str]) -> str:
    return ", ".join(items[:-1]) + " and " + items[-1] if len(items) > 1 else "".join(items)


# the places built since, in the order the world page lists them
NEWER: List[Dict[str, Any]] = world_areas.entries("whodunit")
HOW_MANY = len(PLACES) + len(NEWER)
_COUNTS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
           "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
           "eighteen", "nineteen", "twenty")


def _twists() -> str:
    """Every place's twist, for the description: the first twelve told, the
    newer ones counted (each tells its own in its blurb, a little further
    down the same page)."""
    said = [twist for twist, _ in PLACES]
    if not NEWER:
        return _said(said)
    n = len(NEWER)
    return ", ".join(said) + " -- and %s more besides" % (_COUNTS[n] if n < len(_COUNTS) else str(n))


WORLD: Dict[str, Any] = {
    "id": "whodunit",
    # the day it opened (the home page's "Newest added")
    "added": "2026-10-24",
    "prefix": "wd",
    "name": "Whodunit",
    "genre": "Murder Mystery",
    "tagline": "Somebody here is the murderer. Nobody here will tell you.",
    "description": (
        "Everybody arrives a guest; nobody leaves the same. At the start of every round "
        "the roles are dealt in secret -- one murderer with a knife up their sleeve, one "
        "detective with a revolver and a single bullet in it at a time, and everybody else "
        "innocent. The murderer keeps the knife hidden until the moment they draw it, kills "
        "with one stab or throws it across a room, and wins by leaving nobody else standing. "
        "The detective wins by shooting the murderer -- and is disgraced on the spot for "
        "shooting anybody else, dropping the revolver for any innocent brave enough to pick "
        "it up. The innocents win by living out the clock, and by picking up the clues that "
        "turn up round the place: every clue goes in the shared case file, and the file "
        "gives up a hint -- where the murderer was seen, their footprints, three suspects, "
        "a glimpse -- each sharper than the last. The dead talk only to the dead. And each "
        "place has its twist: " + _twists() + "."),
    "max_players": 16,
    "team_count": 0,
    "mode": "murder_mystery",
    "round_label": "One case",
    "colors": ["#c83a3a", "#3a7ac8", "#e8c860"],
    "thumb": "whodunit",
    # the plugin and the old places' scenes; the moving scenery every place
    # can use; the newer twists' client halves (each place built since
    # brings a script of its own, added after these by world_defs())
    "game_scripts": ["/static/js/worlds/whodunit.js", "/static/js/worlds/whodunit_rigs.js",
                     "/static/js/worlds/whodunit_twists.js"],
    "features": ["16 players", "Murder mystery", "Secret roles", "Hidden knife",
                 "Clues and hints", "%d twists" % HOW_MANY, "%d rotating places" % HOW_MANY],
    "areas": [
        {"id": "manor", "name": "Blackwood Manor",
         "blurb": "A country house on a stormy night: a library with a secret door, a "
                  "grand hall, a hedge maze, a chapel and its crypt, and a tunnel from the "
                  "wine cellar to it. The storm puts the lights out."},
        {"id": "express", "name": "The Midnight Express",
         "blurb": "A sleeper train on the mountain line: the observation car, two sleeping "
                  "cars, the lounge, the dining car, the baggage car, the coal tender and the "
                  "engine -- and the roof, until the tunnel comes."},
        {"id": "hotel", "name": "The Grand Meridian",
         "blurb": "A city hotel holding a masked ball: the lobby and its grand stair, the "
                  "ballroom and its balcony, the bar, the kitchens, the guest rooms, the roof "
                  "garden under the great sign, and the fire escape down to the alley."},
        {"id": "liner", "name": "The SS Aurora",
         "blurb": "An ocean liner among the ice: the engine room, the swimming bath, the "
                  "staterooms, the dining saloon, the palm court, the boat deck and the "
                  "bridge -- and nothing but sea over the rail. Fog banks roll in."},
        {"id": "opera", "name": "The Paragon Opera House",
         "blurb": "A gilded opera house on a snowy night: the raked stalls and the orchestra "
                  "pit, eight boxes (Box Five is always kept empty), the dress circle and the "
                  "gods, the grand staircase, the dressing rooms, the fly galleries, and a lake "
                  "in the cellar under the stage. At the overture the house goes dark and the "
                  "follow spot picks out one guest after another.",
         "script": "/static/js/worlds/whodunit/opera.js"},
        {"id": "airship", "name": "The LZ Aurelia",
         "blurb": "A luxury airship crossing the Alps at sunset: the dining salon and the "
                  "lounge with its aluminium piano along the leaning windows of the "
                  "promenades, the cabins (the Bridal Suite's wardrobe goes somewhere), the "
                  "smoking room behind its airlock, the keel corridor end to end, girder "
                  "towers up through the gas cells to the top of the hull, the control car "
                  "slung under the bow and engine cars out on open catwalks. In rough air the "
                  "ship lurches and throws everybody about.",
         "script": "/static/js/worlds/whodunit/airship.js"},
        {"id": "speakeasy", "name": "The Blue Parrot",
         "blurb": "Chicago, 1927, a wet night on Halsted Street: through Sal's barber shop, the "
                  "back room and the broom closet that is a stair down, to the Blue Parrot -- "
                  "the band, the dance floor under the mirror ball, the long bar and the "
                  "balcony round it, the kitchen, the wine cellar and the tunnel to the Chinese "
                  "laundry's cellar next door. Upstairs the gaming parlor, Big Lou's office and "
                  "the counting room, the lookout, the bathtub gin, the singer's room; the roof, "
                  "the fire escape, the alley and the L. Then somebody blows a whistle: a raid, "
                  "flashlights sweeping the club, and anyone caught goes in the paddy wagon.",
         "script": "/static/js/worlds/whodunit/speakeasy.js"},
        {"id": "villa", "name": "Villa Luminosa",
         "blurb": "A sculptor's villa on Lake Como on a summer evening in 1912: the sculpture "
                  "gallery, the hall's stair up through the house to the belvedere and its bell, "
                  "the dining room, the library (one bookcase is a door), the studio, the music "
                  "room; the terrace and its loggia, the grotto under it, the lower garden and its "
                  "fountain, the limonaia, the quay, the boathouse and the jetty, the shallows; the "
                  "upper garden with its cypress walk, its maze and its little temple. When the "
                  "bell tolls the statues' hour, nobody moves -- whoever does is seen.",
         "script": "/static/js/worlds/whodunit/villa.js"},
        {"id": "station", "name": "Thalassa Deep",
         "blurb": "An undersea research station on the floor of the Caribbean, 1964: the hub's mess, "
                  "control room and observation dome, the marine lab, the crew's quarters, the moon pool "
                  "with its mini-sub, engineering and its reactor, hydroponics -- and out on the seabed "
                  "the coral, the kelp, the wreck of the Corazon, the old diving bell and the lip of the "
                  "trench. In a seaquake the station lurches, and outside the current takes you.",
         "script": "/static/js/worlds/whodunit/station.js"},
        {"id": "hacienda", "name": "Hacienda de las Calaveras",
         "blurb": "An old tequila hacienda in the agave country of Jalisco on the Day of the Dead, "
                  "1895: the patio and its fountain, the arcade and the gallery over it, the sala, the "
                  "room of the ofrenda, the kitchen, the study (one saint in it is a door), the company "
                  "store, the bedrooms, the azotea on the roof; the chapel and its bell gable, the "
                  "cemetery where the families keep their vigil, the distillery, the tahona's pit, the "
                  "stables and the hayloft, the corral, the agave fields and the dry arroyo. When the "
                  "mariachis strike up everybody puts on a calavera -- the same skull, no names.",
         "script": "/static/js/worlds/whodunit/hacienda.js"},
        {"id": "riad", "name": "Dar Zellij",
         "blurb": "A riad in the medina of Marrakech, 1942, full of people waiting on exit visas: the "
                  "courtyard and its fountain, the salon, the hammam, the tea room, the radio room upstairs, "
                  "the Club Sirocco on the roof -- and under the courtyard the old cistern, where the "
                  "refugees hide. Outside, the souk, the square with its storyteller and snake charmer, the "
                  "garden and its pool. When the chergui blows, a sandstorm blinds the medina and the wind "
                  "takes anyone caught in the open.",
         "script": "/static/js/worlds/whodunit/riad.js"},
        {"id": "tomb", "name": "The Tomb of Amenkhet",
         "blurb": "An excavation in the Valley of the Kings, November 1922: sixteen steps down from the "
                  "valley floor to the sealed door, the corridor, the antechamber crammed with gilded "
                  "couches and chariots, the burial chamber and its golden shrine, the annex, the treasury "
                  "and its Anubis -- and a robbers' tunnel, freshly dug, up into the dig house. Above, the "
                  "camp: tents, the sorting tent, the generator, the spoil heaps. When the pharaoh's curse "
                  "stirs, the lamps gutter out and nobody can see who is who.",
         "script": "/static/js/worlds/whodunit/tomb.js"},
    ] + NEWER,
    "areas_note": "Two cases in each place, then the party moves on somewhere else.",
    "howto": [
        {"title": "Find out what you are",
         "text": "The roles are dealt in secret when the round starts: murderer, detective "
                 "or innocent. Only you know yours (a murderer in a big party knows their "
                 "partner)."},
        {"title": "The murderer",
         "text": "Your knife stays hidden until you draw it -- and a guest holding a knife "
                 "is a murderer, so pick your moment. One stab kills; R throws it across a "
                 "room, on a cooldown. Leave nobody else standing. Pick up a clue and you "
                 "burn it."},
        {"title": "The detective",
         "text": "One revolver, one shot, a slow reload. Shoot the murderer and the case is "
                 "closed. Shoot anybody else and you are disgraced -- out of the round, the "
                 "revolver on the floor for an innocent to pick up as the hero. The guests can "
                 "see you carry it; the murderer cannot, until you fire."},
        {"title": "The innocents",
         "text": "Live out the clock. Pick up clues: every one goes in the shared case file, "
                 "and enough of them give up a hint -- where the murderer was seen, their "
                 "glowing footprints, three suspects, a glimpse of them. Stick together; "
                 "a crowd is hard to murder."},
    ],
    "howto_note": "The kill feed never names the murderer, and the dead talk only to the "
                  "dead -- so watch who leaves the room, and who comes back alone.",
    "team_names": {},
}

def _every_place(n: int) -> List[int]:
    """The Every Scene ladder for ``n`` places: the four rungs it always had
    (one, two, three and four places -- nobody who earned one loses it),
    then half of them and all of them (1, 2, 3, 4, 6, 12 for twelve).  Six
    rungs is as many as a badge has, so however many places have opened
    since, the top one stays at twelve: nobody who holds Every Scene loses
    that either."""
    n = min(n, len(PLACES))
    steps = [1, 2, 3, 4]
    half = int(round(n / 2.0))
    if n > 8 and half > 4:
        steps.append(half)
    if n > 4:
        steps.append(n)
    return steps


def _every_place_ranks(k: int) -> List[str]:
    """A name for each of the ladder's ``k`` rungs, Every Scene at the top."""
    return ["Visitor", "Traveller", "Globetrotter", "Seasoned Sleuth", "Old Hand"][:k - 1] + \
        ["Every Scene"]


# struck on a magnifying glass, the enamel in its lens and the handle
# running off to the bottom right
FAMILY = ("magnifier", {
    "mesh": "magnifier", "face": "#2a1a12", "ribbon": "#c83a3a", "wing": "#e8c860",
    "wing_mesh": "wing", "plate_size": [1.0, 1.0, 1.0], "plate_anchor": [0, 0, 0],
    "face_r": 0.36, "face_y": 0.0, "stripes": [],
})

BADGES: List[Tuple[Any, ...]] = [
    ("wd_case_closed", "Case Closed", "wd_wins", [1, 5, 15, 40, 100, 250],
     ["Guest", "Witness", "Sleuth", "Inspector", "Chief Inspector", "Great Detective"],
     "Were on the winning side of a case -- murderer or innocent.", "em_wd_glass",
     "cases won"),
    ("wd_cold_blooded", "Cold Blooded", "wd_kills", [1, 10, 40, 120, 300],
     ["Suspicious", "Sinister", "Cold Blooded", "Fiend", "Moriarty"],
     "Killed guests as the murderer.", "em_wd_knife", "murders"),
    ("wd_in_the_shadows", "In the Shadows", "wd_shadow", [1, 5, 20, 60, 150],
     ["Lurker", "Shade", "Phantom", "Unseen", "The Shadow"],
     "Struck while a place's twist was on: the lights out, a tunnel, a mask, the fog, the "
     "dark of the overture...",
     "em_wd_shadow", "murders in the dark"),
    ("wd_knife_thrower", "Knife Thrower", "wd_throws", [1, 5, 20, 60, 150],
     ["Lucky Toss", "Dead Eye", "Knife Thrower", "Circus Act", "Never Misses"],
     "Killed a guest with a thrown knife.", "em_wd_throw", "throws"),
    ("wd_not_a_witness_left", "No Witnesses", "wd_spotless", [1, 3, 10, 25],
     ["Thorough", "Ruthless", "No Witnesses", "Perfect Crime"],
     "Won as the murderer after four kills or more.", "em_wd_spotless", "perfect crimes"),
    ("wd_elementary", "Elementary", "wd_solved", [1, 5, 20, 60, 150],
     ["Hunch", "Deduction", "Elementary", "Brilliant", "Master Detective"],
     "Shot the murderer.", "em_wd_revolver", "murderers caught"),
    ("wd_unlikely_hero", "Unlikely Hero", "wd_hero", [1, 3, 10, 25, 60],
     ["Bystander", "Brave Soul", "Unlikely Hero", "Avenger", "Legend"],
     "Picked up the dropped revolver and caught the murderer with it.", "em_wd_hero",
     "hero catches"),
    ("wd_last_minute", "Last Minute", "wd_close", [1, 3, 10, 25],
     ["Close Call", "Just in Time", "Last Minute", "Nerves of Steel"],
     "Caught the murderer with under ten seconds left on the clock.", "em_wd_clock",
     "last-minute catches"),
    ("wd_wrong_man", "The Wrong Man", "wd_wrong_man", [1, 3, 10, 25],
     ["Oops", "Trigger Happy", "The Wrong Man", "Disgraced"],
     "Shot an innocent as the detective. It happens.", "em_wd_oops", "wrong men"),
    ("wd_sharp_eyes", "Sharp Eyes", "wd_clues", [1, 10, 40, 120, 300, 800],
     ["Noticer", "Observer", "Sharp Eyes", "Bloodhound", "Eagle Eye", "All-Seeing"],
     "Picked up clues for the case file.", "em_wd_clue", "clues"),
    ("wd_still_breathing", "Still Breathing", "wd_survived", [1, 10, 40, 120, 300],
     ["Lucky", "Wary", "Still Breathing", "Unkillable", "Survivor"],
     "Lived out the clock as an innocent or the detective.", "em_wd_candle", "nights survived"),
    # the newer places' twists, a badge for each
    ("wd_curtain_call", "Curtain Call", "wd_curtain", [1, 3, 10, 25],
     ["Understudy", "Leading Role", "Curtain Call", "Standing Ovation"],
     "Caught the murderer while the house lights were down for the overture.", "em_wd_curtain",
     "overture catches"),
    ("wd_steady_hand", "Steady Hand", "wd_steady", [1, 3, 10, 25],
     ["Sea Legs", "Sky Legs", "Steady Hand", "Ice in the Veins"],
     "Caught the murderer while the airship was lurching through rough air.", "em_wd_steady",
     "turbulence catches"),
    ("wd_untouchable", "The Untouchables", "wd_raid", [1, 3, 10, 25],
     ["Wise Guy", "Fixer", "Untouchable", "Public Enemy No. 1"],
     "Caught the murderer in the middle of a police raid.", "em_wd_raid", "raid catches"),
    ("wd_still_life", "Nobody Move", "wd_statues", [1, 3, 10, 25],
     ["Statue", "Caryatid", "Still Life", "Carved in Marble"],
     "Caught the murderer in the statues' hour, when nobody dares move.", "em_wd_statues",
     "statues' hour catches"),
    ("wd_deep_calm", "Deep Calm", "wd_quake", [1, 3, 10, 25],
     ["Steady Diver", "Aquanaut", "Deep Calm", "Leviathan"],
     "Caught the murderer in the middle of a seaquake.", "em_wd_quake", "seaquake catches"),
    ("wd_sandblind", "Sandblind", "wd_sandstorm", [1, 3, 10, 25],
     ["Sand in the Eyes", "Dune Walker", "Sandblind", "Lord of the Chergui"],
     "Caught the murderer in the middle of a sandstorm.", "em_wd_sandstorm", "sandstorm catches"),
    # and one for all the places since: whatever a newer place does to its
    # guests counts towards this (``feat`` in app/game/worlds/areas/whodunit/)
    ("wd_plot_twist", "Plot Twist", "wd_twists", [1, 3, 10, 25, 60],
     ["Red Herring", "Cliffhanger", "Plot Twist", "Page Turner", "Nobody Saw It Coming"],
     "Caught the murderer while one of Whodunit's newer places was up to its tricks.", "em_wd_plot",
     "twist catches"),
    ("wd_every_scene", "Every Scene", "wd_areas", _every_place(len(WORLD["areas"])),
     _every_place_ranks(len(_every_place(len(WORLD["areas"])))),
     "Won a case in every one of Whodunit's places." if not NEWER else
     "Won a case in twelve different places of Whodunit's.", "em_wd_map", "places"),
]

DERIVED = {"wd_areas": "wd_area_"}

# ------------------------------------------------------------------- speech
SPEECH: List[Tuple[str, str, int, str]] = [
    ("wd_body", "A body", 45,
     "Somebody was found murdered."),
    ("wd_caught", "Caught", 60,
     "The detective (or a hero) shot the murderer."),
    ("wd_misfire", "Wrong man", 60,
     "The detective shot an innocent and was disgraced."),
    ("wd_gun", "The revolver", 35,
     "The revolver was dropped, or picked up by an innocent."),
    ("wd_hint", "A hint", 35,
     "The case file gave up a hint about the murderer."),
    ("wd_escape", "Got away with it", 55,
     "The murderer won: nobody was left to stop them."),
]
# and whatever the newer places' twists raise (their cards' own SPEECH)
SPEECH += world_areas.speech("whodunit")


def describe(kind: str, event: Dict[str, Any], name: str, team: str
             ) -> Optional[Tuple[str, str]]:
    """How a Whodunit event reads from one bot's side (nobody has a team)."""
    by = str(event.get("by") or "somebody")
    me = bool(event.get("by")) and by == name
    del team
    if kind == "wd_body":
        victim = str(event.get("victim") or "somebody")
        where = str(event.get("where") or "")
        if victim == name:
            return ("You were murdered%s. You can only talk to the dead now." % (
                " in " + where if where else ""), "victim")
        return ("%s was found dead%s. The murderer is still among you." % (
            victim, " in " + where if where else ""), "neutral")
    if kind == "wd_caught":
        who = str(event.get("who") or "the murderer")
        if me:
            return ("You shot %s -- and they were the murderer. Case closed." % who, "actor")
        if who == name:
            return ("%s shot you. They had you." % by, "victim")
        return ("%s shot %s, and %s was the murderer." % (by, who, who), "neutral")
    if kind == "wd_misfire":
        victim = str(event.get("victim") or "somebody")
        if me:
            return ("You shot %s, and they were innocent. You are disgraced." % victim, "victim")
        if victim == name:
            return ("The detective %s shot you by mistake." % by, "victim")
        return ("The detective %s shot %s, who was innocent. The revolver is on the floor."
                % (by, victim), "neutral")
    if kind == "wd_gun":
        if event.get("dropped"):
            where = str(event.get("where") or "")
            return ("The revolver is on the floor%s. Somebody brave should pick it up." % (
                " in " + where if where else ""), "neutral")
        if me:
            return ("You picked up the revolver. You are the hero now.", "actor")
        return ("%s picked up the revolver." % by, "neutral")
    if kind == "wd_hint":
        hint = str(event.get("hint") or "")
        text = {"seen": "The case file says where the murderer was just seen.",
                "trail": "The murderer's footprints are glowing.",
                "suspects": "The case file names three suspects.",
                "glimpse": "The murderer stands out for a moment."}.get(hint, "A new hint.")
        return (text, "neutral")
    if kind == "wd_escape":
        who = str(event.get("who") or "the murderer")
        if who == name or name in who.split(" and "):
            return ("You got away with it.", "actor")
        return ("%s got away with it." % who, "victim")
    # a newer place's own: its card tells it
    return world_areas.describe("whodunit", kind, event, name, "")


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("wd_body", "neutral"): ["a body!", "who did that", "stick together", "nobody move",
                             "where was everyone", "it wasnt me"],
    ("wd_body", "victim"): ["rip", "didnt even see them", "how", "i trusted you", "noo"],
    ("wd_caught", "actor"): ["got them", "case closed", "elementary", "knew it", "gg"],
    ("wd_caught", "victim"): ["how did you know", "gg", "unlucky", "nice shot"],
    ("wd_caught", "neutral"): ["nice shot!", "called it", "finally", "gg", "knew it was them"],
    ("wd_misfire", "victim"): ["oops", "WHY", "it wasnt them??", "my bad", "rip"],
    ("wd_misfire", "neutral"): ["wrong guy lol", "unlucky", "the gun!", "who grabs it",
                                "detective down"],
    ("wd_gun", "actor"): ["got the gun", "im the hero", "nobody move"],
    ("wd_gun", "neutral"): ["gun's down", "grab it", "who has the gun"],
    ("wd_hint", "neutral"): ["new hint", "check the case file", "suspects!", "follow the trail",
                             "theres the footprints"],
    ("wd_escape", "actor"): ["ez", "nobody saw a thing", "gg", "too easy"],
    ("wd_escape", "victim"): ["gg", "how did nobody catch them", "it was them all along",
                              "next time"],
}
CANNED.update(world_areas.canned("whodunit"))

# ----------------------------------------------------------------- the bots
BOT_SECTION = ("whodunit", "Whodunit",
               "How bots play the murder mystery: how the murderer hunts, how the detective "
               "decides, what witnesses see and say.", "\U0001F50E")
BOT_INTRO = ("In Whodunit a bot plays the role it is dealt. A murderer picks off guests who "
             "are on their own, keeps the knife hidden until the moment, throws it when "
             "nobody is looking and burns the clues; a detective follows the case file and "
             "the witnesses and shoots when it is sure enough; an innocent collects clues, "
             "keeps to a crowd, runs from anybody it has seen with a knife and grabs a "
             "dropped revolver if it is brave enough.")
BOT_FIELDS: List[Tuple[Any, ...]] = [
    ("enabled", "Play the mystery", "bool", True,
     "Bots play their roles: murderers hunt, detectives hunt the murderer, innocents "
     "collect clues and keep together. Off: they wander as in any world.", {"toggle": True}),
    ("trigger", "Detective's trigger", "pct", 45,
     "How sure a bot detective must be before it shoots. Higher shoots sooner -- and gets "
     "the wrong man more often.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("eyes", "Witness eyes", "pct", 60,
     "How far away a bot can see a murder (or a drawn knife) and know who did it; "
     "observant and veteran personas most.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("stealth", "Murderer's patience", "pct", 55,
     "How long a bot murderer waits for a guest to be alone before it strikes; patient and "
     "sniper personas most.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("throw", "Knife throws", "pct", 50,
     "How often a bot murderer throws the knife from across a room instead of walking up.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("bravery", "Bravery", "pct", 40,
     "How readily an innocent bot goes for a dropped revolver, and stays with a friend "
     "instead of running.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("trust", "Trust", "pct", 50,
     "How much a bot believes another guest who names the murderer in chat.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("callouts", "Callouts", "bool", True,
     "Bots shout what they see in quick chat: its them, a mask did it, body -- run, stick "
     "together, getting the gun, a detective's don't move, and a cornered murderer's not me. "
     "The language model's own reactions come from the speech events."),
]
PERSONA_TIES: List[Tuple[str, str]] = [
    ("Veteran, Sniper main, Patient",
     "Patient murderers who wait for a guest to be alone; careful detectives who rarely "
     "shoot the wrong man."),
    ("Fragger, Shotgun rusher, Jumpy",
     "Quick to draw and quick to shoot: bold murderers, trigger-happy detectives."),
    ("Helpful, Wholesome, Support",
     "Stick to the crowd, collect clues for the case file, and call out what they see."),
    ("Kid, Chaotic", "Panic, run and accuse everybody; easy marks for a murderer."),
    ("Explorer", "Roam the whole place for clues -- and end up alone in the cellar."),
    ("Armchair detective", "Loves Whodunit: reads the hints, trusts nobody, and is right "
     "more often than not."),
]
PERSONA_TAG = {"id": "armchair_detective", "label": "Armchair detective",
               "prompt": "Loves Whodunit; reads every clue, trusts nobody, and is right about "
                         "the murderer more often than not.",
               "weight": 0.9, "fx": {"w_whodunit": 2.4, "objective": 0.05}}
PROMPT = ("Whodunit is a murder mystery on BLOCKHAVEN: every player is a guest, and the roles "
          "are dealt in secret -- one murderer with a hidden knife (they can throw it too), "
          "one detective with a revolver, everyone else innocent. The murderer wins by "
          "killing everybody; the detective wins by shooting the murderer but is disgraced "
          "for shooting an innocent (an innocent can pick the revolver up and be the hero); "
          "the innocents win by surviving the clock. Clues build a shared case file that "
          "gives hints. The places are " + _said([place for _, place in PLACES] +
                                                 [area["name"] for area in NEWER]) + ". The dead "
          "talk only to the dead. Players talk in short bursts: 'sus', 'its them', 'who has "
          "the gun', 'stick together', 'not me', 'i saw nothing', 'case closed'.")
HISTORY = {"kills": 0.4, "deaths": 0.7, "round_minutes": 3.2, "win": 0.55}


def history_badges(history: Dict[str, Any], traits: Dict[str, float], rng
                   ) -> List[Tuple[str, int, str]]:
    """The badge stats a new bot's made-up Whodunit history earned."""
    rounds = int(history.get("rounds", 0) or 0)
    wins = int(history.get("wins", 0) or 0)
    if rounds <= 0:
        return []
    skill = float(traits.get("skill", 0.5))
    aggro = float(traits.get("aggression", 0.5))
    support = float(traits.get("support", 0.2))
    # one round in eight a murderer, one in eight a detective, the rest innocent
    murders = int(rounds / 8.0 * rng.uniform(0.8, 2.6) * (0.5 + skill))
    caught = int(rounds / 8.0 * rng.uniform(0.15, 0.55) * (0.5 + skill))
    out = [("wd_wins", wins, "add"),
           ("wd_kills", murders, "add"),
           ("wd_shadow", int(murders * rng.uniform(0.1, 0.35)), "add"),
           ("wd_throws", int(murders * rng.uniform(0.05, 0.25) * (0.5 + aggro)), "add"),
           ("wd_spotless", int(rounds / 8.0 * rng.uniform(0.0, 0.15) * (0.4 + skill)), "add"),
           ("wd_solved", caught, "add"),
           ("wd_hero", int(rounds * rng.uniform(0.0, 0.02) * (0.4 + skill)), "add"),
           ("wd_close", int(caught * rng.uniform(0.0, 0.15)), "add"),
           ("wd_wrong_man", int(rounds / 8.0 * rng.uniform(0.05, 0.3) * (0.5 + aggro)), "add"),
           ("wd_clues", int(rounds * rng.uniform(0.4, 2.2) * (0.5 + support)), "add"),
           ("wd_survived", int(rounds * 0.75 * rng.uniform(0.25, 0.55) * (0.6 + skill * 0.6)),
            "add")]
    areas = [a["id"] for a in WORLD["areas"]]
    rng.shuffle(areas)
    for area in areas[:min(len(areas), wins // 3)]:
        out.append(("wd_area_" + area, 1, "max"))
    return out


# a case runs about three minutes and a place has two: the tests need this
# long to see the party move on
TEST_SECONDS = 480.0

DORMANT = {"round_seconds": 190.0, "rounds_per_area": 2, "intermission": 16.0,
           "teams": ["ffa"], "kills": 0.4, "deaths": 0.7, "swap": False}
