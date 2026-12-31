"""Sky Sprint: an obstacle-course race in one place after another in the sky.

Two teams race the same course from a start deck to a finish high above
it: checkpoints, jump pads, conveyors, swinging hammers, sweeping arms,
lasers, blinking and crumbling tiles, turntables, updrafts, bumpers,
rolling balls and logs and boulders, crushers and flame jets -- and, on the
newest courses, cannons that fire you, ziplines, swings and lifts that
carry you over, colour floors, punchers, portals, tides and ice -- and a fall
puts you back at your last checkpoint.  Every checkpoint and every place at
the finish scores for your team, and a bonk glove knocks rivals off the
course.  The rules are in app/game/worlds/sky_sprint.py (the newest
obstacles' motion in sky_obstacles.py) and the courses in
app/game/maps/events/sky_sprint/.

The first twenty courses are listed here.  Every course built since brings a
card of its own (app/models/world_areas/sky_sprint/<course>.py), and nothing
in here has to change for it: whatever counts the courses counts those too.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from .. import world_areas

# the courses built since, in the order the world page lists them
NEWER: List[Dict[str, Any]] = world_areas.entries("sky_sprint")
FIRST = 20                             # the courses below, each with a twist of its own
COURSES = FIRST + len(NEWER)


def _count(n: int) -> str:
    """A number of courses, in words ("twenty", "twenty-eight")."""
    ones = ("", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
            "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen")
    tens = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
    if n < 20:
        return ones[n]
    return tens[n // 10] + ("-" + ones[n % 10] if n % 10 else "") if n < 100 else str(n)


WORLD: Dict[str, Any] = {
    "id": "sky_sprint",
    # the day it opened (the home page's "Newest added")
    "added": "2026-10-29",
    "prefix": "ss",
    "name": "Sky Sprint",
    "genre": "Obstacle Race",
    "tagline": "Run it, jump it, bonk past it. The lava is not a suggestion.",
    "description": (
        "Two teams, one obstacle course hung in the sky, and a gate that drops at GO. "
        "Run the girders, ride the conveyors, time the hammers, hop the sweeping arms, "
        "jump the gaps and launch off the pads, climb into a cannon and get fired across, "
        "zipline down and ride the swings to the finish -- and when you fall (you "
        "will fall) you are back at your last checkpoint, not the start. Every checkpoint "
        "you reach scores for your team, the first racer to each one scores more, and the "
        "finish pays out by place. Everybody carries a bonk glove: no damage, just a "
        "shove, and a rival shoved off the course is two more points. Power-ups turn up "
        "along the way -- spring shoes, a rocket, a feather, a bubble. " +
        _count(COURSES).capitalize() + " courses, "
        "from an ironworks over molten iron to a pinball table, a clock tower at midnight, "
        "a balloon fiesta, a base on the Moon, a golden temple, a dragon's roost, an "
        "autumn gorge, a ski mountain, a fleet of airships, a music box the size of a "
        "cathedral, a haunted spire, an ice queen's palace, a giant beehive, a games "
        "table spread across the evening sky, a beanstalk up to a giant's castle and the "
        "factory where the weather is made -- and every "
        "course has its "
        "twist: the Foundry's conveyors run backwards, Candy Clouds goes on a sugar rush, "
        "Neon Grid's beat drops, a typhoon howls across the Jade Temple's bridges, the "
        "pinballs go multiball, the clock strikes midnight, the burners roar, gravity "
        "switches off, the sun goes out, the dragon wakes, the river floods, the mountain "
        "lets go an avalanche, the Black Squadron fires a broadside, the orchestra "
        "swells into a crescendo, the spire's clock strikes the witching hour, the ice "
        "queen breathes a deep freeze, the bees swarm, the dice roll, the giant wakes "
        "(fee-fi-fo-fum!) and the Weatherworks brews up a storm" +
        (" -- and the newest courses bring machinery nobody has raced before." if NEWER else ".")),
    "max_players": 16,
    "team_count": 2,
    "mode": "obby_race",
    "round_label": "One race",
    "colors": ["#e8503a", "#3a8ae8", "#f2c230"],
    "thumb": "sky_sprint",
    # the courses' moving scenery: Sky Sprint's own rigs and the ones it
    # borrows from Plunder Bay and Rail Rivals (rigs.js draws them all)
    "game_scripts": ["/static/js/worlds/rail_rivals_rigs.js", "/static/js/worlds/plunder_bay_rigs.js",
                     "/static/js/worlds/sky_sprint_rigs.js", "/static/js/worlds/sky_sprint.js"],
    "features": ["16 players", "Obstacle course", "Team race", "Bonk glove", "Power-ups",
                 "Checkpoints", "Cannons and ziplines", "%d twists" % COURSES,
                 "%d rotating courses" % COURSES],
    "areas": [
        {"id": "foundry", "name": "The Foundry",
         "blurb": "An ironworks over a lake of molten iron: I-beams, conveyors, the hammer "
                  "hall, piston steps, the gear room and its sweeping arm, crane girders, "
                  "crumbling grates and two blast pads up the great chimney. The conveyors "
                  "run backwards."},
        {"id": "candy", "name": "Candy Clouds",
         "blurb": "A sweet shop in the sky over a chocolate river: gumdrop stepping stones, "
                  "jelly that bounces you, taffy that holds you, biscuit bridges that crumble, "
                  "lollipop sweepers and the cake at the top. Sugar rush!"},
        {"id": "neon", "name": "Neon Grid",
         "blurb": "A synthwave city at night: speed strips, beat tiles that blink to the "
                  "music, sweeping lasers, spinning neon bars and a tower of pads to the "
                  "rooftop. When the beat drops, everything doubles."},
        {"id": "jade", "name": "Jade Temple",
         "blurb": "Floating islands round a mountain temple: rope bridges in the wind, "
                  "spinning bamboo, cloud platforms that drift in and out, lotus pads and the "
                  "great bell. A typhoon blows across every bridge."},
        {"id": "pinball", "name": "Pinball Palace",
         "blurb": "A pinball table in the stars, and you are the ball: the plunger lane, a "
                  "field of bumpers that fling you, the flipper, drop targets, the spinner and "
                  "the jackpot lane's rolling balls. Multiball!"},
        {"id": "clockwork", "name": "Clockwork Tower",
         "blurb": "Inside a great clock at dusk: gears that turn under your feet, pendulums "
                  "swinging across the walks, the escapement's cogs, the clock's own hands "
                  "and the hammers of the chime room. At midnight it all runs fast."},
        {"id": "balloons", "name": "Balloon Fiesta",
         "blurb": "Hot-air balloons over a canyon at sunrise: basket to basket, the burners' "
                  "updrafts lifting you to the next, rope bridges in the gusts and a basket "
                  "full of flame jets. Full burn: the burners roar."},
        {"id": "moonbase", "name": "Luna-7",
         "blurb": "A base on the Moon, the Earth in the sky: the laser corridor, crater rims "
                  "you float between in low gravity, the radar's sweeping boom, the rover "
                  "track and the rocket at the end. Then gravity switches off."},
        {"id": "suntemple", "name": "Sun Temple",
         "blurb": "A golden step-temple over the jungle: crusher heads on the causeway, "
                  "boulders bounding down the serpent stair, the hall where serpents breathe "
                  "fire, the turning sun disc and the great stair. Eclipse!"},
        {"id": "dragonroost", "name": "Dragon's Roost",
         "blurb": "A spire at dusk with a dragon asleep round its top: the bone bridge, the "
                  "skull, gold orbs rolling across the hoard, lava thermals, the sweeping "
                  "tail, the fire vents of the breath ledge. The dragon wakes..."},
        {"id": "timberfalls", "name": "Timber Falls",
         "blurb": "An autumn gorge on timber trestles: spinning logs, the flume against the "
                  "current, the sawmill's saws, logs tumbling down the chutes, crumbling "
                  "stumps and the stairs up the great falls. Flash flood!"},
        {"id": "snowball", "name": "Snowball Summit",
         "blurb": "A ski mountain: giant snowballs down the slope, ice floes that sink, the "
                  "wind ridge, the turning rink, the crevasse's falling blocks and two snow "
                  "cannons up to the summit cross. Avalanche!"},
        # the newest courses: each brings its own script (scene, scenery, picture)
        {"id": "airships", "name": "Airship Armada",
         "script": "/static/js/worlds/sky_sprint/airships.js",
         "blurb": "The Royal Sky Fleet at anchor over the clouds. Ride the cargo swing, climb "
                  "the rigging and zipline down to the frigate, then climb into her bow chaser "
                  "and get fired across to the flagship -- time it, or meet the clouds. "
                  "Broadside!"},
        {"id": "musicbox", "name": "Music Box Symphony",
         "script": "/static/js/worlds/sky_sprint/musicbox.js",
         "blurb": "A music box the size of a cathedral, open in the twilight. Leap the notes, "
                  "run the keyboard as the piano's hammers punch across it, ride the metronome "
                  "over the top, keep your feet on the turning cylinder and dance the note floor "
                  "-- stand on the called note or drop. Crescendo!"},
        {"id": "spookspire", "name": "Spook Spire",
         "script": "/static/js/worlds/sky_sprint/spookspire.js",
         "blurb": "A haunted tower in the clouds at midnight. Hop the pumpkins, dodge the coffin "
                  "lids in the crypt, cross the vault before the ectoplasm rises, wait out the "
                  "ghosts round the balconies, trust a mirror (not every one tells the truth) and "
                  "let the witch's cauldron fire you up to the belfry. The witching hour!"},
        {"id": "icepalace", "name": "Aurora Ice Palace",
         "script": "/static/js/worlds/sky_sprint/icepalace.js",
         "blurb": "An ice queen's palace of crystal under the northern lights. Skate the "
                  "ballroom's polished ice round the sculptures (mind the holes), swing the great "
                  "hall on its chandeliers, ride the luge down round the crystal tower and keep "
                  "your feet on the black ice to the throne. Deep freeze!"},
        {"id": "honeycomb", "name": "Honeycomb Meadow",
         "script": "/static/js/worlds/sky_sprint/honeycomb.js",
         "blurb": "A summer meadow in the sky under a giant beehive. Bounce off the great bloom, "
                  "stand on the cell the queen's lamp calls as the rest of the comb drops out, "
                  "wade the honey vat between the rises and catch the bee taxi up to the "
                  "queen. The swarm!"},
        {"id": "gamenight", "name": "Game Night",
         "script": "/static/js/worlds/sky_sprint/gamenight.js",
         "blurb": "A games table spread across the evening sky. Climb the domino stair, slip "
                  "between the rooks as they charge across the chessboard, take the ladder square "
                  "(not the snake!), jump the spinner's arrow and let the dice cup throw you onto "
                  "the castle of cards. The dice roll!"},
        {"id": "beanstalk", "name": "The Giant's Beanstalk",
         "script": "/static/js/worlds/sky_sprint/beanstalk.js",
         "blurb": "Up the beanstalk from Jack's garden to the giant's castle on the clouds. Climb "
                  "round the stalk on its leaves, swing across on a vine, let a pea pod flick you "
                  "into the clouds, dodge the giant's boots kicking out of their rack and climb his "
                  "chair onto the table to the golden goose. Fee-fi-fo-fum!"},
        {"id": "weatherworks", "name": "The Weatherworks",
         "script": "/static/js/worlds/sky_sprint/weatherworks.js",
         "blurb": "The factory in the clouds where the weather is made. Ride a cloud lift up to the "
                  "rain hall, wade the rain tank between its fillings, skate the frost room round its "
                  "drains, climb the weather tower and slide down the rainbow to the sun machine. "
                  "The storm!"},
    ] + NEWER,
    "areas_note": "Two races on each course, then everybody moves on to another one.",
    "howto": [
        {"title": "Race the course",
         "text": "The gate drops at GO. Run, jump and ride the machinery past every "
                 "checkpoint to the finish. Fall off and you are back at your last checkpoint."},
        {"title": "Score for your team",
         "text": "Every checkpoint you reach is a point for your team; the first racer to "
                 "each one gets three more; the finish pays 12, 9, 7, 5, 4, 3, 2 and 1 by place."},
        {"title": "Bonk your rivals",
         "text": "Your glove (click) shoves a rival -- no damage. Knock one off the course "
                 "and that is two points. A bubble power-up makes you unbonkable. Home "
                 "already? Bonk the rivals home too off the finish -- just for fun."},
        {"title": "Grab the power-ups",
         "text": "Spring shoes jump higher, a feather falls slowly, a bubble shrugs off "
                 "everything, and a rocket (press E) is a dash when you need one."},
        {"title": "Ride the machinery",
         "text": "Step into a cannon's breech and you are fired across -- one on a swivel "
                 "fires where it points, so get in on your moment. Walk into a zipline's "
                 "grab and ride it down. Stand at the edge and a swing or a lift picks you "
                 "up when it docks. Jump to let go of a zipline or a swing."},
        {"title": "Read the floor and the walls",
         "text": "When a colour floor calls a colour, get onto that colour: every other tile "
                 "drops away until the call is over. A puncher pulls back before it punches "
                 "out of its wall -- go just after it fires, or keep out of its reach. On ice "
                 "you slide: steer early and let it carry you. A tide "
                 "(water, ectoplasm, honey) washes you back if it rises over you: cross while "
                 "it is down."},
        {"title": "Step through a portal",
         "text": "Walk into a portal and you come out at the other end. Some lie part of the "
                 "time and send you back the way you came: an honest one glows blue, a lying "
                 "one flickers red as it turns."},
    ],
    "howto_note": "Hammers, sweepers, lasers, crushers, flame jets and rollers run on a "
                  "clock: watch one go round once before you go. Blinking tiles flash before "
                  "they vanish, a crusher's eyes light before it drops, and embers glow in a "
                  "grate before it fires. A swivel cannon's aim is drawn as a dotted arc, "
                  "and a swing's or a lift's lamp turns green when it is docked for you. A "
                  "colour floor flashes the called colour before the rest drops.",
    "team_names": {"red": "Red Rockets", "blue": "Blue Comets"},
}

# struck on a cloud, the enamel in the middle of it
FAMILY = ("skycloud", {
    "mesh": "skycloud", "face": "#1a3a6a", "ribbon": "#e8503a", "wing": "#f2f6ff",
    "wing_mesh": "wing", "plate_size": [1.2, 1.2, 1.4], "face_r": 0.33, "face_y": 0.0,
    "stripes": [],
})

BADGES: List[Tuple[Any, ...]] = [
    ("ss_sky_high", "Sky High", "ss_wins", [1, 5, 15, 40, 100, 250],
     ["Hopper", "Climber", "Skywalker", "High Flyer", "Cloud Runner", "Sky Legend"],
     "Won races of Sky Sprint with your team.", "em_ss_trophy", "races won"),
    ("ss_over_the_line", "Over the Line", "ss_finishes", [1, 10, 40, 120, 300, 800],
     ["Finisher", "Regular", "Seasoned", "Marathoner", "Iron Legs", "Unstoppable"],
     "Crossed the finish line of a course.", "em_ss_flag", "finishes"),
    ("ss_first_across", "First Across", "ss_first_place", [1, 5, 20, 60, 150],
     ["Quick", "Swift", "Lightning", "Untouchable", "Speed Demon"],
     "Finished a race in first place.", "em_ss_first", "wins of the race"),
    ("ss_podium", "Podium", "ss_podium", [1, 5, 20, 60, 150],
     ["Third", "Contender", "Medallist", "Champion", "Podium Regular"],
     "Finished a race in the top three.", "em_ss_podium", "podiums"),
    ("ss_waypoints", "Waypoints", "ss_checkpoints", [5, 50, 200, 600, 1500, 4000],
     ["Tourist", "Wanderer", "Navigator", "Pathfinder", "Wayfarer", "Mapmaker"],
     "Reached checkpoints on the courses.", "em_ss_arch", "checkpoints"),
    ("ss_trailblazer", "Trailblazer", "ss_firsts", [1, 10, 40, 120, 300],
     ["Out Front", "Pacesetter", "Trailblazer", "Front Runner", "Pathbreaker"],
     "Were the first racer to reach a checkpoint.", "em_ss_boot", "first arrivals"),
    ("ss_flawless", "Flawless", "ss_clean_run", [1, 5, 20, 60],
     ["Steady", "Sure-Footed", "Flawless", "Perfectionist"],
     "Finished a race without falling off once.", "em_ss_feather", "clean runs"),
    ("ss_bonk", "Bonk!", "ss_bonks", [1, 25, 100, 300, 800],
     ["Poker", "Pusher", "Bonker", "Bruiser", "Bonk Master"],
     "Landed the bonk glove on a rival.", "em_ss_glove", "bonks"),
    ("ss_ring_out", "Ring Out", "ss_ring_outs", [1, 10, 40, 120, 300],
     ["Nudge", "Shover", "Bouncer", "Ring Master", "Gravity's Friend"],
     "Bonked a rival who then fell off the course.", "em_ss_ringout", "ring-outs"),
    ("ss_power_up", "Power Up", "ss_powers", [1, 20, 80, 250, 600],
     ["Collector", "Gatherer", "Hoarder", "Supercharged", "Overclocked"],
     "Picked up power-ups on the course.", "em_ss_power", "power-ups"),
    ("ss_rocketeer", "Rocketeer", "ss_rockets", [1, 10, 40, 120],
     ["Ignition", "Lift-Off", "Rocketeer", "Afterburner"],
     "Lit a rocket on the course.", "em_ss_rocket", "rockets"),
    # one for every course built since the first twenty: whatever machinery of
    # its own a newer course brings counts towards it (feat in the rules)
    ("ss_contraptions", "Contraptions", "ss_feats", [1, 25, 100, 300, 800, 2000],
     ["Test Dummy", "Stowaway", "Daredevil", "Stunt Racer", "Machine Whisperer", "Ghost in the Gears"],
     "Rode or beat the strange machinery of Sky Sprint's newest courses.",
     "em_ss_contraption", "machines mastered"),
    # (the five rungs it always had stay where they are, so nobody's rank
    # moves; every course there is, once there are more than twenty of them,
    # is a sixth on top)
    ("ss_every_course", "Every Course", "ss_areas", [1, 3, 6, 12, FIRST] + ([COURSES] if NEWER else []),
     ["Visitor", "Traveller", "Globetrotter", "Sky Nomad", "Every Course"] +
     (["The Whole Sky"] if NEWER else []),
     "Won a race on each of Sky Sprint's %s courses." % _count(COURSES) if not NEWER else
     "Won races on Sky Sprint's courses: twenty of them make Every Course, and all %s the whole "
     "sky." % _count(COURSES), "em_ss_map", "courses"),
]

DERIVED = {"ss_areas": "ss_area_"}

# ------------------------------------------------------------------- speech
SPEECH: List[Tuple[str, str, int, str]] = [
    ("ss_first_cp", "First to a checkpoint", 35,
     "A racer reached a checkpoint before anybody else."),
    ("ss_finish", "Across the line", 55,
     "A racer crossed the finish line."),
    ("ss_ring_out", "Ring out", 45,
     "A racer bonked a rival off the course."),
    ("ss_twist", "The twist", 35,
     "The course's twist started: the belts reverse, a sugar rush, the beat drops, a typhoon, "
     "multiball, midnight, full burn, gravity off, an eclipse, the dragon wakes, a flash flood, "
     "an avalanche, a broadside, a crescendo, the witching hour, a deep freeze, the swarm, "
     "the dice roll, fee-fi-fo-fum, the storm" + (", or a newer course's own." if NEWER else ".")),
    ("ss_hurry", "Hurry up", 30,
     "Half the field is home: the rest have a few seconds left."),
]
# and whatever the newer courses raise themselves (their cards' own SPEECH)
SPEECH += world_areas.speech("sky_sprint")

_TWISTS = {"reverse": "The conveyors are running backwards!",
           "sugar_rush": "Sugar rush -- everybody is fast!",
           "drop": "The beat dropped -- the tiles are blinking double time!",
           "typhoon": "A typhoon is blowing across the bridges!",
           "multiball": "Multiball -- the balls are coming twice as fast!",
           "midnight": "Midnight! The clockwork is running fast!",
           "full_burn": "Full burn -- the burners are roaring!",
           "gravity_off": "Gravity's off -- everybody floats!",
           "eclipse": "The sun's gone dark -- the temple's waking up!",
           "dragon_wakes": "The dragon's awake -- every vent is firing!",
           "flash_flood": "Flash flood! The river's rising!",
           "avalanche": "Avalanche! The snowballs are coming!",
           "broadside": "Broadside! Cannonballs across the decks!",
           "crescendo": "Crescendo! The orchestra's racing -- watch the notes!",
           "witching_hour": "The witching hour! Ghosts on the bridges -- and don't trust the mirrors!",
           "deep_freeze": "Deep freeze! Every floor's turned to ice!",
           "swarm": "The swarm! Bees everywhere -- jump them!",
           "dice_roll": "The dice are rolling -- jump them, and watch those rooks!",
           "fee_fi_fo_fum": "Fee-fi-fo-fum! The giant's awake -- mind his boots!",
           "storm": "Storm's coming! Hail on the decks -- jump it!"}
# a newer course's twist is told by its card: TWISTS = {"its kind": "the line"}
for _card in world_areas.modules("sky_sprint"):
    _TWISTS.update(getattr(_card, "TWISTS", None) or {})


def describe(kind: str, event: Dict[str, Any], name: str, team: str
             ) -> Optional[Tuple[str, str]]:
    """How a Sky Sprint event reads from one bot's side."""
    by = str(event.get("by") or "somebody")
    me = bool(event.get("by")) and by == name
    ours = bool(team) and event.get("team") == team
    if kind == "ss_first_cp":
        n = int(event.get("n") or 1)
        if me:
            return ("You were first to checkpoint %d." % n, "actor")
        return ("%s was first to checkpoint %d%s." % (by, n, " -- one of ours" if ours else ""),
                "ally" if ours else "enemy")
    if kind == "ss_finish":
        place = int(event.get("place") or 1)
        nth = {1: "first", 2: "second", 3: "third"}.get(place, "%dth" % place)
        if me:
            return ("You finished %s." % nth, "actor")
        return ("%s finished %s%s." % (by, nth, " for us" if ours else ""),
                "ally" if ours else "enemy")
    if kind == "ss_ring_out":
        victim = str(event.get("victim") or "somebody")
        if me:
            return ("You bonked %s right off the course." % victim, "actor")
        if victim == name:
            return ("%s bonked you off the course." % by, "victim")
        return ("%s bonked %s off the course." % (by, victim), "ally" if ours else "enemy")
    if kind == "ss_twist":
        return (_TWISTS.get(str(event.get("twist") or ""), "The course changed!"), "neutral")
    if kind == "ss_hurry":
        return ("Half the field is home: hurry!", "neutral")
    # a newer course's own: its card tells it
    return world_areas.describe("sky_sprint", kind, event, name, team)


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("ss_first_cp", "actor"): ["first!", "ez", "catch me", "lead", "gotta go fast"],
    ("ss_first_cp", "ally"): ["nice", "go go", "lead!", "keep going"],
    ("ss_first_cp", "enemy"): ["they're fast", "catch them", "how", "we're behind"],
    ("ss_finish", "actor"): ["done!", "gg", "first try", "ez", "made it"],
    ("ss_finish", "ally"): ["nice!", "gg", "go team", "keep going"],
    ("ss_finish", "enemy"): ["hurry", "they finished", "go go go", "aaah"],
    ("ss_ring_out", "actor"): ["bonk", "byeee", "see ya", "get bonked", "lol"],
    ("ss_ring_out", "victim"): ["HEY", "rude", "why", "noooo", "i'll get you"],
    ("ss_ring_out", "ally"): ["lol nice", "bonked", "ouch", "get them"],
    ("ss_ring_out", "enemy"): ["rip", "unlucky", "careful", "watch the edges"],
    ("ss_twist", "neutral"): ["uh oh", "here we go", "chaos", "noooo", "lets go"],
    ("ss_hurry", "neutral"): ["hurry!", "go go go", "almost", "come on"],
}
CANNED.update(world_areas.canned("sky_sprint"))

# ----------------------------------------------------------------- the bots
BOT_SECTION = ("sky_sprint", "Sky Sprint",
               "How bots run the obstacle course: how sure-footed they are, how patiently "
               "they wait out a hammer, how keen they are on the glove and the power-ups.",
               "\U0001F3C3")
BOT_INTRO = ("In Sky Sprint a bot runs the course's line: it jumps the gaps, rides the "
             "pads, belts, turntables and updrafts, waits for a hammer to swing past, a "
             "crusher to lift, a flame jet to die down or a tile to come back, hops a "
             "sweeping arm or a rolling ball, grabs a power-up near its way, lights a rocket "
             "on a straight, and bonks a rival who gets too close to an edge.")
BOT_FIELDS: List[Tuple[Any, ...]] = [
    ("enabled", "Race the course", "bool", True,
     "Bots race the course's line to the finish. Off: they wander as in any world.",
     {"toggle": True}),
    ("skill", "Sure-footedness", "pct", 60,
     "How rarely a bot misjudges a jump and falls short; veteran and tryhard personas most.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("patience", "Patience", "pct", 60,
     "How long a bot will wait for a hammer, a sweeper, a laser or a blinking tile before it "
     "risks it anyway; patient personas most.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("bonk", "Bonk-happiness", "pct", 40,
     "How readily a bot swings the glove at a rival near it; fraggers and chaotic personas "
     "most.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("powerups", "Power-up hunting", "pct", 60,
     "How far off the line a bot goes for a power-up, and how soon it lights a rocket.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("callouts", "Callouts", "bool", True,
     "Bots shout in quick chat as they race: bonk, byeee, nooo, missed it, that jump. The "
     "language model's own reactions come from the speech events."),
]
PERSONA_TIES: List[Tuple[str, str]] = [
    ("Veteran, Tryhard, Speedrunner",
     "Sure-footed: rarely miss a jump, never waste a rocket."),
    ("Patient, Sniper main",
     "Wait for the hammer to swing past every time; slow and steady."),
    ("Fragger, Chaotic, Toxic",
     "Bonk everything that moves; win some, fall off chasing others."),
    ("Kid, Jumpy", "Run at everything, miss half the jumps and laugh about it."),
    ("Explorer, Collector", "Go out of their way for every power-up on the course."),
    ("Helpful, Wholesome", "Cheer the team on and wait up for the stragglers."),
]
PERSONA_TAG = {"id": "speedrunner", "label": "Speedrunner",
               "prompt": "Loves Sky Sprint; knows every jump on every course, times the "
                         "hammers in their sleep, and chases a personal best every race.",
               "weight": 0.9, "fx": {"w_sky_sprint": 2.4, "objective": 0.05}}
PROMPT = ("Sky Sprint is an obstacle-course race on BLOCKHAVEN for two teams, the Red "
          "Rockets and the Blue Comets: run, jump and ride a course in the sky from the start "
          "gate to the finish; checkpoints score for your team (the first racer to each scores "
          "more), the finish pays out by place, and falling sends you back to your last "
          "checkpoint. Everybody has a bonk glove to shove rivals off the course, and "
          "power-ups turn up: spring shoes, a rocket, a feather, a bubble. The courses are "
          "the Foundry (lava, hammers, conveyors that reverse), Candy Clouds (jelly, taffy, "
          "biscuits that crumble, a sugar rush), Neon Grid (blinking beat tiles, lasers, the "
          "beat drops), the Jade Temple (wind on the bridges, a typhoon), Pinball Palace "
          "(bumpers, flippers, multiball), Clockwork Tower (gears, pendulums, midnight), "
          "Balloon Fiesta (baskets, burner updrafts, full burn), Luna-7 (low gravity, lasers, "
          "gravity off), the Sun Temple (crushers, boulders, fire, an eclipse), Dragon's Roost "
          "(fire vents, a dragon's tail, gold orbs, the dragon wakes), Timber Falls (spinning "
          "logs, the flume, saws, a flash flood), Snowball Summit (giant snowballs, ice "
          "floes, the wind ridge, an avalanche) and Airship Armada (ship to ship: the cargo "
          "swing, a zipline, a cannon that fires you across, a broadside) and Music Box "
          "Symphony (piano hammers, the metronome swing, the note floor, a crescendo) and Spook "
          "Spire (coffins, the ectoplasm vault, ghosts, lying mirrors, a witch's cauldron, the "
          "witching hour) and the Aurora Ice Palace (an ice ballroom, chandelier swings, a "
          "luge, black ice, a deep freeze) and Honeycomb Meadow (the comb floor, the honey vat, "
          "the bee taxi, the swarm) and Game Night (the dominoes, the rooks, snakes and "
          "ladders, the spinner, the dice cup, the castle of cards, the dice roll) and the "
          "Giant's Beanstalk (the leaves, the vine swing, the pea pod, the boot rack, the "
          "giant's table, fee-fi-fo-fum) and the Weatherworks (the cloud lift, the rain tank, "
          "the frost room, the rainbow slide, the sun machine, the storm)" +
          ("; the newer courses are %s" % ", ".join(area["name"] for area in NEWER) if NEWER else "") + ". "
          "Players talk in "
          "short bursts: 'go go go', "
          "'that hammer', 'bonk', 'nooo', 'so close', 'gg'.")
HISTORY = {"kills": 0.0, "deaths": 0.0, "round_minutes": 3.0, "win": 0.5}


def history_badges(history: Dict[str, Any], traits: Dict[str, float], rng
                   ) -> List[Tuple[str, int, str]]:
    """The badge stats a new bot's made-up Sky Sprint history earned."""
    rounds = int(history.get("rounds", 0) or 0)
    wins = int(history.get("wins", 0) or 0)
    if rounds <= 0:
        return []
    skill = float(traits.get("skill", 0.5))
    aggro = float(traits.get("aggression", 0.5))
    finishes = int(rounds * rng.uniform(0.45, 0.9) * (0.5 + skill * 0.6))
    out = [("ss_wins", wins, "add"),
           ("ss_finishes", finishes, "add"),
           ("ss_first_place", int(finishes * rng.uniform(0.02, 0.14) * (0.4 + skill)), "add"),
           ("ss_podium", int(finishes * rng.uniform(0.1, 0.35) * (0.4 + skill)), "add"),
           ("ss_checkpoints", int(rounds * rng.uniform(2.0, 4.0)), "add"),
           ("ss_firsts", int(rounds * rng.uniform(0.05, 0.5) * (0.4 + skill)), "add"),
           ("ss_clean_run", int(finishes * rng.uniform(0.0, 0.2) * (0.3 + skill)), "add"),
           ("ss_bonks", int(rounds * rng.uniform(0.5, 4.0) * (0.4 + aggro)), "add"),
           ("ss_ring_outs", int(rounds * rng.uniform(0.0, 0.6) * (0.4 + aggro)), "add"),
           ("ss_powers", int(rounds * rng.uniform(0.3, 1.6)), "add"),
           ("ss_rockets", int(rounds * rng.uniform(0.0, 0.5)), "add")]
    if NEWER:
        out.append(("ss_feats", int(rounds * rng.uniform(1.0, 5.0) * len(NEWER) / float(COURSES) * (0.4 + skill)), "add"))
    areas = [a["id"] for a in WORLD["areas"]]
    rng.shuffle(areas)
    for area in areas[:min(len(areas), wins // 3)]:
        out.append(("ss_area_" + area, 1, "max"))
    return out


# a race runs up to three minutes and a course has two: the tests need this
# long to see the field move on
TEST_SECONDS = 480.0

DORMANT = {"round_seconds": 160.0, "rounds_per_area": 2, "intermission": 15.0,
           "teams": ["red", "blue"], "kills": 0.0, "deaths": 0.0, "swap": False}
