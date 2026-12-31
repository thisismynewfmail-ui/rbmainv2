"""Rail Rivals: a payload race on two crossing railroads.

Two companies -- the Crimson Line and the Bluebird Express -- each push an
ore cart along their own track from one end of an area to the other, and
the first to the terminus wins.  The tracks cross in the middle, so the race
always comes to blows there.  Brake levers, coal, depots and each line's own
twist (a signal tower, snowdrifts, lift bridges, firedamp) are the rules in
app/game/worlds/rail_rivals.py.

The first seventeen railroads are listed here.  Every one built since brings
a card of its own (app/models/world_areas/rail_rivals/<line>.py: its entry,
its speech events and their words), and nothing in this module has to change
for it.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from .. import world_areas

WORLD: Dict[str, Any] = {
    "id": "rail_rivals",
    # the day it opened (the home page's "Newest added")
    "added": "2026-10-23",
    "prefix": "rr",
    "name": "Rail Rivals",
    "genre": "Payload Race",
    "tagline": "Two railroads. One gold rush. First cart to the end of the line wins.",
    "description": (
        "The Crimson Line and the Bluebird Express both want the gold, and "
        "there is only one way to settle it: race your company's ore cart "
        "down its own line to the terminus before the other lot get theirs "
        "there. Stand by your cart to push it -- the more of you, the faster "
        "it rolls -- and stand by theirs to stop it dead. The two lines cross "
        "in the middle, so every race turns into a brawl at the junction. "
        "Pull the brake levers by the other team's track, shovel coal into "
        "your own firebox, and keep your cart moving past the depots so you "
        "come back further up the line. A rotation of railroads, two races "
        "on each (you swap tracks for the second), and every line has a "
        "twist of its own: the signal tower over Dustbowl Gulch, snowdrifts "
        "on Silverpine Pass, the lift bridges over Redrock Mesa's gorge, the "
        "firedamp in Lantern Deep, the unfinished rails of Golden Spike "
        "Summit, the through freight at Thunder Junction, the zig-zag points "
        "of Cloud Tea Zigzag, the bushfires of the Red Centre, the chain ferries "
        "of Bayou Fifolet, Fire Mountain's lava diverter, the Neon Night Market's dragon dance, the Highland "
        "coos on the line at Glenmorrow Viaduct and more."),
    "max_players": 16,
    "team_count": 2,
    "mode": "payload_race",
    "round_label": "Race to the terminus",
    "colors": ["#c4281c", "#2f6aa8", "#e8b23a"],
    "thumb": "rail_rivals",
    # the newer lines' twists and arrival scenes live in a second script
    "game_scripts": ["/static/js/worlds/rail_rivals_rigs.js", "/static/js/worlds/rail_rivals.js",
                     "/static/js/worlds/rail_rivals_lines.js"],
    "features": ["16 players", "Payload race", "Brake levers", "Coal boosts",
                 "Depot respawns"],
    "areas": [
        {"id": "dustbowl", "name": "Dustbowl Gulch",
         "blurb": "A gold town at the mouth of a red canyon. The lines cross "
                  "on Junction Square under the signal tower: take its cabin "
                  "and the signal holds the other cart at the diamond."},
        {"id": "silverpine", "name": "Silverpine Pass",
         "blurb": "A snowbound summit. Both lines cross a frozen lake on "
                  "trestles and run through snow sheds; drifts come down on "
                  "the track and somebody has to dig the cart out."},
        {"id": "redrock", "name": "Redrock Mesa",
         "blurb": "Sundown on banded sandstone. The lines cross in a cavern "
                  "under a mesa, past a dinosaur dig, and over a river gorge "
                  "on lift bridges the other team can winch up."},
        {"id": "lantern", "name": "Lantern Deep",
         "blurb": "The lowest level of the mine: crystals, glowing "
                  "mushrooms, a lava chasm under the Devil's Bridge, and "
                  "firedamp that gathers in the hollows and goes up."},
        {"id": "goldspike", "name": "Golden Spike Summit",
         "blurb": "The last day of the race to finish the line, high on a "
                  "sage-and-juniper pass. Neither line is finished: carry "
                  "rails from the stacks and lay your own across the gulch "
                  "trestle and through the Summit Cut -- and pull theirs up "
                  "before their cart gets there. The rails meet at the "
                  "ceremony ground, golden spike and all."},
        {"id": "union", "name": "Union Terminal",
         "blurb": "The city's great station at dusk. Race out of the freight "
                  "yards, past Upper Town on its terrace and Gasworks Hill, "
                  "through the throat under the signal gantries and into the "
                  "train shed. Take the cabin on Union Tower and their cart is "
                  "held at the Grand Diamond."},
        {"id": "thunder", "name": "Thunder Junction",
         "blurb": "A prairie division point with a storm coming in. Both lines cross the "
                  "transcontinental main line at the Star Diamond, and every minute or so a "
                  "through freight comes down it: the gates drop, the bells ring, and any "
                  "cart short of the crossing waits. Call the freight down from the depot's "
                  "telegraph or the tower's telephone -- on their cart, if you time it -- and "
                  "keep off the main line when it comes."},
        {"id": "sidewinder", "name": "Sidewinder Dunes",
         "blurb": "A borax line across a sea of sand with a sandstorm on the horizon. The "
                  "lines cut through barchan dunes, past the borax works and its twenty-mule "
                  "team, the oasis and the Army's camels, a ghost town half under a dune and a "
                  "schooner stranded on the Great Dune. The wind lays sand drifts across the "
                  "track: dig your cart out before theirs gets away."},
        {"id": "gusher", "name": "Gusher Flats",
         "blurb": "An oil boomtown at sunset: derricks thick as trees on Spindle Hill, the tank "
                  "farm, the refinery's flare, tent saloons on a river of mud, pumpjacks nodding "
                  "and a pipeline catwalk over both lines. The wells beside the tracks blow out "
                  "-- open a valve beside their line to set their track on fire in front of their "
                  "cart, and shut the one hissing beside yours."},
        {"id": "pelican", "name": "Pelican Wharf",
         "blurb": "A bright fishing town on a bay: the harbour gardens and their floral clock, "
                  "the pleasure pier and its carousel, Cannery Row, pastel cottages climbing "
                  "Chapel Hill and a lighthouse on the point. Both lines cross the Cut on swing "
                  "bridges right out of the yards, worked from the clock-towered control house "
                  "between them -- swing theirs open in their faces while a tug steams through. "
                  "Fall in and the harbour has you."},
        {"id": "longhorn", "name": "Longhorn Stockyards",
         "blurb": "A cow town at the end of the cattle trail at sundown: the stockyard pens "
                  "under the Longhorn Arch and the catwalk over them, the auction barn, Main "
                  "Street's saloon and bank, the rodeo, Boot Hill. Every minute or so the herd "
                  "breaks and stampedes down the trail across both lines -- the stock gates "
                  "swing shut and your cart waits. Open a corral gate to turn the herd loose on "
                  "their cart, and keep off the trail when it comes."},
        {"id": "zigzag", "name": "Cloud Tea Zigzag",
         "script": "/static/js/worlds/rail_rivals/zigzag.js",
         "blurb": "A hill railway climbing out of the tea gardens into the clouds at dawn, the snows "
                  "blushing pink over the monastery. Each line climbs its spur by a zig-zag: at every "
                  "reversal your cart waits in the headshunt until somebody throws the points -- and "
                  "the other company can throw them back. The lines cross in the bazaar town under "
                  "the clock tower, then race for Sunrise Point and Monastery Hill."},
        {"id": "redcentre", "name": "Red Centre",
         "script": "/static/js/worlds/rail_rivals/redcentre.js",
         "blurb": "The outback at the end of a scorching afternoon: red earth and spinifex, ghost gums "
                  "and termite towers, a pub and the Big Galah where the lines cross, the opal dugouts "
                  "in the white-capped breakaways -- and the great rock going crimson on the horizon. "
                  "The scrub is tinder-dry: fire fronts run right across both lines and your cart waits "
                  "short of the flames. Drench your firebreak before the front gets there, or light a "
                  "backburn ahead of theirs."},
        {"id": "bayou", "name": "Bayou Fifolet",
         "script": "/static/js/worlds/rail_rivals/bayou.js",
         "blurb": "A Cajun railroad town on its levee at blue hour: the moon coming up over the cypress, "
                  "fireflies, the band starting up at the dance hall, a showboat lit up on the lake. A deep "
                  "bayou full of gators lies between the town and the end of both lines, and the only way "
                  "over for a cart is the chain ferry -- wind yours over from the far bank, wind theirs back "
                  "from the near one, or cast it off before their cart gets to the slip."},
        {"id": "firemountain", "name": "Fire Mountain",
         "script": "/static/js/worlds/rail_rivals/firemountain.js",
         "blurb": "A sugar plantation railroad on the green skirts of an island volcano on a bright "
                  "trade-wind morning: cane fields rolling down to the surf, the mill's chimney smoking, a "
                  "luau on the beach -- and the mountain smoking too. Every minute or so it erupts and its "
                  "lava runs down to a diverter whose gate sends it across one line or the other. Hold E at "
                  "the diverter's wheel and keep it pointed at THEIR line."},
        {"id": "nightmarket", "name": "Neon Night Market",
         "script": "/static/js/worlds/rail_rivals/nightmarket.js",
         "blurb": "Two tramways through a hillside harbour city on the night of the dragon festival: neon "
                  "stacked up every tenement, food stalls steaming under red lanterns, the opera on its stage, "
                  "the pagoda lit up on Temple Hill. Down Dragon Avenue, across both lines, comes the dragon "
                  "dance -- drums, firecrackers and forty feet of dragon -- and the crossings shut while it "
                  "passes. Strike a festival gong to start the next dance down on THEIR cart."},
        {"id": "highland", "name": "Glenmorrow Viaduct",
         "script": "/static/js/worlds/rail_rivals/highland.js",
         "blurb": "A Highland railway on a soft wet afternoon: heather on the hills, mist on the bens, showers "
                  "blowing through and a rainbow after them, white cottages round the junction, a castle on its "
                  "island in the loch -- and at the end of both lines the glen, crossed on two great stone "
                  "viaducts with the river and the distillery far below. The Highland coos keep wandering onto "
                  "the line in front of the carts: shoo them off (hold E by them) and keep pushing."},
    ],
    "areas_note": "Two races on each line -- the teams swap tracks for the second -- "
                  "then the server moves on to another railroad.",
    "howto": [
        {"title": "Push your cart",
         "text": "Stand within a few steps of your own cart and it rolls. Two "
                 "pushers are faster than one, three faster still. Leave it "
                 "alone too long and it rolls back to the last depot."},
        {"title": "Stop theirs",
         "text": "Any enemy beside a cart stops it cold (contested). Hold E at "
                 "a brake lever by the other team's track to lock their cart "
                 "for a while -- they have to come and release it."},
        {"title": "Coal and depots",
         "text": "Hold E at a coal heap to pick up a sack, and E by your cart "
                 "to stoke it for a burst of speed. Every depot your cart "
                 "passes is where your team comes back from then on."},
        {"title": "Every line has a twist",
         "text": "Take Dustbowl's signal cabin to hold their cart at the "
                 "diamond; dig Silverpine's drifts off your track; winch "
                 "Redrock's lift bridges up in their faces; and get clear of "
                 "Lantern Deep's firedamp when the warning boards hiss."},
    ],
    "howto_note": "First cart to its terminus wins the race. If the clock runs out "
                  "first, the cart further along its line takes it.",
    "team_names": {"red": "Crimson Line", "blue": "Bluebird Express"},
}
# the lines listed above, and then every one built since
FIRST_LINES = len(WORLD["areas"])
NEWER: List[Dict[str, Any]] = world_areas.entries("rail_rivals")
WORLD["areas"] += NEWER
WORLD["features"] += ["%d rotating railroads" % len(WORLD["areas"]), "A twist on every line"]

FAMILY = ("horseshoe", {
    "mesh": "horseshoe", "face": "#3a2414", "ribbon": "#c4281c", "wing": "#e8d8b8",
    "wing_mesh": "wing", "plate_size": [1.12, 1.12, 0.9], "face_r": 0.3,
    "face_y": 0.04, "stripes": [],
})

# the Every Line ladder: the old badge's four rungs (one to four railroads),
# then half of them and all of them.  Six rungs is as many as a badge has, so
# it counts the lines listed above however many have opened since: half and
# all of a longer list would take a rank from everybody already up there.
_EVERY_LINE = [1, 2, 3, 4] + \
    ([int(round(FIRST_LINES / 2.0))] if FIRST_LINES > 8 else []) + \
    ([FIRST_LINES] if FIRST_LINES > 4 else [])

BADGES: List[Tuple[Any, ...]] = [
    ("rr_gold_rush", "Gold Rush", "rr_wins", [1, 5, 15, 40, 100, 250],
     ["Prospector", "Claim Holder", "Gold Digger", "Rail Baron", "Tycoon",
      "Gilded Legend"],
     "Won races in Rail Rivals with your company.", "em_rr_nugget", "races won"),
    ("rr_conductor", "Conductor", "rr_pushed", [200, 2000, 8000, 25000, 60000, 150000],
     ["Water Boy", "Fireman", "Engineer", "Conductor", "Superintendent", "Iron Horse"],
     "Counts every unit your own cart rolled while you were pushing it.",
     "em_rr_cart", "units pushed"),
    ("rr_saboteur", "Saboteur", "rr_levers", [1, 10, 30, 80, 200, 400],
     ["Tinkerer", "Wrecker", "Saboteur", "Train Robber", "Outlaw", "Most Wanted"],
     "Pulled a brake lever on the other team's cart and stopped it dead.",
     "em_rr_lever", "brakes pulled"),
    ("rr_brakeman", "Brakeman", "rr_releases", [1, 10, 30, 80, 200, 400],
     ["Hand", "Brakeman", "Yardman", "Section Boss", "Roadmaster", "Unstoppable"],
     "Released the brakes the other team pulled on your cart.",
     "em_rr_brake", "brakes released"),
    ("rr_stoker", "Stoker", "rr_coal", [1, 10, 40, 100, 250, 500],
     ["Shoveller", "Stoker", "Fireman", "Boilermaker", "Furnace", "Full Steam"],
     "Carried coal from a heap to your company's cart and stoked it.",
     "em_rr_shovel", "sacks of coal"),
    ("rr_lawman", "Lawman", "rr_guard", [5, 40, 150, 400, 1000, 2500],
     ["Deputy", "Marshal", "Sheriff", "Ranger", "Judge", "Law of the Line"],
     "Knocked out raiders who came within reach of your own cart.",
     "em_rr_star", "raiders stopped"),
    ("rr_photo_finish", "Photo Finish", "rr_photo", [1, 3, 10, 25],
     ["Close Call", "By a Nose", "Hair's Breadth", "Flashbulb"],
     "Won a race with the other cart nine tenths of the way down its own line.",
     "em_rr_camera", "photo finishes"),
    ("rr_signalman", "Signalman", "rr_signal", [1, 10, 30, 80, 200],
     ["Lamp Boy", "Signalman", "Towerman", "Dispatcher", "Master of the Diamond"],
     "Took a signal cabin -- Dustbowl Gulch's or Union Tower's -- and held the other cart at the diamond.",
     "em_rr_signal", "signals set"),
    ("rr_snowplow", "Snowplow", "rr_dig", [1, 10, 30, 80, 200],
     ["Shovel Hand", "Digger", "Snowplow", "Rotary", "Avalanche Breaker"],
     "Dug your cart out of a snowdrift on Silverpine Pass or a sand drift in Sidewinder Dunes.",
     "em_rr_drift", "drifts dug"),
    ("rr_bridgekeeper", "Bridgekeeper", "rr_winch", [1, 10, 30, 80, 200],
     ["Winch Hand", "Bridge Tender", "Keeper", "Lift Master", "Troll Under the Bridge"],
     "Opened a bridge in the other team's path -- Redrock's lift bridges, Pelican Wharf's swing "
     "bridges -- or closed one for your own.",
     "em_rr_bridge", "bridges worked"),
    ("rr_canary", "Canary", "rr_canary", [1, 5, 15, 40, 100],
     ["Sniffer", "Canary", "Gas Man", "Firedamp Dodger", "Lungs of Iron"],
     "Got out of a venting firedamp pocket in Lantern Deep before it went up.",
     "em_rr_canary", "close escapes"),
    ("rr_spike_driver", "Spike Driver", "rr_rails", [1, 10, 40, 100, 250],
     ["Tie Layer", "Rail Hand", "Track Boss", "Spike Driver", "Golden Spike"],
     "Carried rails to your own railhead on Golden Spike Summit and laid them.",
     "em_rr_spike", "rails laid"),
    ("rr_claim_jumper", "Claim Jumper", "rr_rails_pulled", [1, 10, 30, 80, 200],
     ["Pilferer", "Rail Thief", "Claim Jumper", "Track Bandit", "Iron Highwayman"],
     "Pulled the other company's rails back up before their cart got there.",
     "em_rr_claim", "rails pulled"),
    ("rr_train_orders", "Train Orders", "rr_freight_calls", [1, 5, 15, 40, 100],
     ["Call Boy", "Operator", "Train Dispatcher", "Chief Dispatcher", "Master of the Main Line"],
     "Called the through freight down at Thunder Junction -- and it held the other company's cart "
     "at the crossing.", "em_rr_freight", "freights called"),
    ("rr_beat_the_freight", "Beat the Freight", "rr_beat_freight", [1, 5, 15, 40, 100],
     ["Close Shave", "Daredevil", "Hair Trigger", "Thunder Runner", "Faster Than Freight"],
     "Pushed your company's cart over the crossing with the bells ringing and the freight coming.",
     "em_rr_bells", "crossings beaten"),
    ("rr_trail_boss", "Trail Boss", "rr_stampede_calls", [1, 5, 15, 40, 100],
     ["Greenhorn", "Drover", "Trail Boss", "Cattle Baron", "Stampede King"],
     "Turned the herd loose at Longhorn Stockyards -- and the stampede held the other company's "
     "cart short of the cattle trail.", "em_rr_longhorn", "stampedes turned loose"),
    ("rr_outrun_the_herd", "Outrun the Herd", "rr_beat_stampede", [1, 5, 15, 40, 100],
     ["Quick Step", "Fleet Foot", "Rodeo Clown", "Bronc Buster", "Faster Than Cattle"],
     "Pushed your company's cart over the cattle trail with the herd thundering down on it.",
     "em_rr_hoof", "trails beaten"),
    ("rr_wildcatter", "Wildcatter", "rr_gushers", [1, 5, 15, 40, 100],
     ["Roustabout", "Driller", "Wildcatter", "Oil Baron", "King of the Gushers"],
     "Opened a well's valve at Gusher Flats and set the other company's line on fire in "
     "front of their cart.", "em_rr_gusher", "lines set alight"),
    ("rr_roughneck", "Roughneck", "rr_capped", [1, 5, 15, 40, 100],
     ["Swamper", "Tool Dresser", "Roughneck", "Well Capper", "Hellfighter"],
     "Shut a hissing well's valve at Gusher Flats before it blew.", "em_rr_valve", "wells capped"),
    ("rr_pointsman", "Pointsman", "rr_points", [1, 5, 15, 40, 100],
     ["Lamp Boy", "Pointsman", "Switch Tender", "Ghat Master", "King of the Zig-Zag"],
     "Threw the points at a reversal on Cloud Tea Zigzag so your company's cart could back out "
     "up the hill.", "em_rr_points", "points thrown"),
    ("rr_wrong_road", "Wrong Road", "rr_points_back", [1, 5, 15, 40, 100],
     ["Meddler", "Switcher", "Wrong-Roader", "Points Thief", "Master of the Headshunt"],
     "Threw the other company's points back on Cloud Tea Zigzag -- and their cart sat in the "
     "headshunt waiting for them.", "em_rr_wrongroad", "carts sent the wrong road"),
    ("rr_fire_warden", "Fire Warden", "rr_firebreaks", [1, 5, 15, 40, 100],
     ["Bucket Boy", "Fire Watcher", "Fire Warden", "Fire Captain", "Master of the Firebreak"],
     "Drenched your company's firebreak on Red Centre -- and the fire front died on the wet ground "
     "in front of your cart.", "em_rr_firebreak", "fronts stopped"),
    ("rr_backburner", "Backburner", "rr_backburns", [1, 5, 15, 40, 100],
     ["Matchstick", "Firebug", "Backburner", "Firestarter", "Lord of the Burn"],
     "Lit a backburn with a drip torch on Red Centre -- and the fire held the other company's cart "
     "short of the flames.", "em_rr_backburn", "carts held by the fire"),
    ("rr_ferryman", "Ferryman", "rr_ferries", [1, 5, 15, 40, 100],
     ["Deckhand", "Ferryman", "Bosun", "Ferry Captain", "Master of the Crossing"],
     "Wound the winch on Bayou Fifolet that hauled your company's cart over the bayou on its ferry.",
     "em_rr_ferry", "carts hauled over"),
    ("rr_cast_off", "Cast Off", "rr_cast_offs", [1, 5, 15, 40, 100],
     ["Line Cutter", "Saboteur", "Shore Pirate", "Bayou Pirate", "Lafitte's Heir"],
     "Sent the other company's ferry off before their cart reached the slip, or wound their loaded "
     "ferry back across the bayou.", "em_rr_castoff", "ferries cast off"),
    ("rr_lava_master", "Lava Master", "rr_lava_hits", [1, 5, 15, 40, 100],
     ["Spark", "Firebrand", "Lava Master", "Volcano Tamer", "Voice of the Mountain"],
     "Swung the diverter on Fire Mountain so the lava ran across the other company's line in front of "
     "their cart.", "em_rr_lava", "lines cut with lava"),
    ("rr_lava_saver", "Lava Saver", "rr_lava_saves", [1, 5, 15, 40, 100],
     ["Quick Hands", "Gatekeeper", "Lava Saver", "Flow Turner", "Keeper of the Diverter"],
     "Swung the diverter on Fire Mountain to pull the lava off your own company's line while it ran.",
     "em_rr_diverter", "lava flows turned"),
    ("rr_dragon_master", "Dragon Master", "rr_dragon_calls", [1, 5, 15, 40, 100],
     ["Drum Boy", "Gong Striker", "Dragon Master", "Festival Lord", "Keeper of the Dragon"],
     "Struck the festival gong at the Neon Night Market -- and the dragon dance held the other "
     "company's cart short of Dragon Avenue.", "em_rr_dragon", "dragon dances called"),
    ("rr_outdance_the_dragon", "Outdance the Dragon", "rr_beat_dragon", [1, 5, 15, 40, 100],
     ["Nimble", "Light Foot", "Lion Dancer", "Firecracker", "Faster Than the Dragon"],
     "Pushed your company's cart over Dragon Avenue with the dragon dancing down on it.",
     "em_rr_firecracker", "dragons outdanced"),
    ("rr_drover", "Drover", "rr_coos", [1, 5, 15, 40, 100],
     ["Herd Laddie", "Drover", "Cattleman", "Coo Whisperer", "Laird of the Glen"],
     "Shooed a herd of Highland coos off your company's line at Glenmorrow Viaduct.",
     "em_rr_coo", "herds shooed"),
    # one for every line built since: whatever a newer line's twist asks of a
    # company counts towards it (rail_twists.FEAT)
    ("rr_end_of_track", "End of Track", "rr_feats", [1, 10, 30, 80, 200, 500],
     ["Tenderfoot", "Chain Man", "Tracklayer", "Line Boss", "Rail Pioneer", "Off the Map"],
     "Worked the twist on any of Rail Rivals' newest railroads -- for your own cart, or against "
     "theirs.", "em_rr_trail", "feats on the new lines"),
    # (the id is the old "Four Lines" badge's: it counts every railroad now,
    # keeping the four rungs it had so that nobody loses a rank)
    ("rr_four_lines", "Every Line", "rr_areas", _EVERY_LINE,
     ["Day Tripper", "Branch Liner", "Three-Line Hand", "Main Liner",
      "Trunk Liner"][:len(_EVERY_LINE) - 1] + ["Master of Every Line"],
     "Won a race on each of Rail Rivals' railroads." if not NEWER else
     "Won a race on %d different railroads of Rail Rivals'." % _EVERY_LINE[-1],
     "em_rr_map", "railroads"),
]

DERIVED = {"rr_areas": "rr_area_"}

# ------------------------------------------------------------------- speech
SPEECH: List[Tuple[str, str, int, str]] = [
    ("rr_depot", "Depot passed", 35,
     "A cart rolls past a depot: its team comes back from there now."),
    ("rr_brake", "Brakes pulled", 45,
     "Somebody pulls a brake lever and a cart stops dead."),
    ("rr_release", "Brakes released", 30,
     "A cart's own team gets to the lever and frees it."),
    ("rr_stoke", "Cart stoked", 25,
     "Coal goes into a cart's firebox and it picks up speed."),
    ("rr_contest", "Cart contested", 20,
     "Enemies are standing on a cart and it has stopped."),
    ("rr_close", "Neck and neck", 45,
     "Both carts are past the last depot and nothing between them."),
    ("rr_signal", "Signal taken", 40,
     "Dustbowl Gulch: a team takes the signal cabin and holds the other cart."),
    ("rr_drift", "Snowed in", 35,
     "Silverpine Pass: a cart runs into a drift and has to be dug out."),
    ("rr_bridge", "Bridge raised", 45,
     "Redrock Mesa: a lift bridge goes up in front of a cart."),
    ("rr_gas", "Firedamp!", 40,
     "Lantern Deep: a firedamp pocket starts venting near the bot."),
    ("rr_railhead", "Line through", 35,
     "Golden Spike Summit: a team lays the last rail across one of its gaps."),
    ("rr_rail_pulled", "Rails pulled", 35,
     "Golden Spike Summit: somebody pulls a rail back up off a railhead."),
    ("rr_freight_called", "Freight called", 40,
     "Thunder Junction: somebody calls the through freight down to shut the crossings."),
    ("rr_beat_freight", "Beat the freight", 35,
     "Thunder Junction: a cart is pushed over the crossing with the freight coming."),
    ("rr_stampede_called", "Stampede!", 40,
     "Longhorn Stockyards: somebody turns the herd loose down the cattle trail."),
    ("rr_beat_stampede", "Outran the herd", 35,
     "Longhorn Stockyards: a cart is pushed over the cattle trail with the herd coming."),
    ("rr_gusher_opened", "Well opened", 40,
     "Gusher Flats: somebody opens a well's valve and it starts hissing beside a line."),
    ("rr_gusher_capped", "Well capped", 35,
     "Gusher Flats: somebody shuts a hissing well's valve before it blows."),
    ("rr_points_set", "Points thrown", 35,
     "Cloud Tea Zigzag: a company throws the points at a reversal for its own cart."),
    ("rr_points_back", "Points thrown back", 40,
     "Cloud Tea Zigzag: somebody throws the other company's points back, so their cart will "
     "stop in the headshunt."),
    ("rr_bushfire", "Bushfire!", 40,
     "Red Centre: a fire front catches in one of the fire zones and starts running across the lines."),
    ("rr_backburn", "Backburn lit", 40,
     "Red Centre: somebody lights a backburn with a drip torch, ahead of the other company's cart."),
    ("rr_firebreak", "Firebreak drenched", 30,
     "Red Centre: a company hoses down its firebreak, so its crossing will not burn for a while."),
    ("rr_ferry_landed", "Across the bayou", 35,
     "Bayou Fifolet: a ferry docks at the far bank with a company's cart on it."),
    ("rr_ferry_away", "Ferry cast off", 40,
     "Bayou Fifolet: somebody winds the other company's empty ferry away from its slip before "
     "their cart gets there."),
    ("rr_coos", "Coos on the line", 35,
     "Glenmorrow Viaduct: a herd of Highland coos has wandered onto a line and stopped the cart; "
     "its company has to shoo them off."),
    ("rr_dragon_called", "Dragon dance!", 40,
     "Neon Night Market: somebody strikes a festival gong and the dragon dance starts down Dragon "
     "Avenue, shutting both crossings."),
    ("rr_beat_dragon", "Outdanced the dragon", 35,
     "Neon Night Market: a cart is pushed over Dragon Avenue with the dragon coming."),
    ("rr_eruption", "Eruption!", 40,
     "Fire Mountain: the volcano erupts and its lava starts down the channel to the diverter."),
    ("rr_lava_swing", "Diverter swung", 35,
     "Fire Mountain: somebody swings the diverter's gate while the volcano is erupting."),
    ("rr_lava_hit", "Lava on the line", 40,
     "Fire Mountain: the lava runs across a company's line in front of its cart."),
]
# and whatever the newer lines' twists raise (their cards' own SPEECH)
SPEECH += world_areas.speech("rail_rivals")


def _side(event: Dict[str, Any], name: str, team: str) -> Tuple[bool, bool, bool]:
    """(the bot did it, its team did it, it is the bot's own cart)."""
    by = str(event.get("by") or "")
    me = bool(by) and by == name
    mine = bool(team) and str(event.get("by_team") or "") == team
    cart = bool(team) and str(event.get("team") or "") == team
    return me, mine, cart


def describe(kind: str, event: Dict[str, Any], name: str, team: str
             ) -> Optional[Tuple[str, str]]:
    """How a Rail Rivals event reads from one bot's side."""
    me, mine, cart = _side(event, name, team)
    by = str(event.get("by") or "somebody")
    what = str(event.get("what") or "")
    company = str(event.get("company") or "the other company")
    if kind == "rr_depot":
        if cart:
            return ("Your company's cart just rolled past %s; your team respawns there now."
                    % (what or "a depot"), "ally")
        return ("%s's cart just passed %s, further down their line." % (company, what or "a depot"),
                "victim")
    if kind == "rr_brake":
        if me:
            return ("You just pulled the brake lever on %s's cart: it is stuck until "
                    "they come and release it." % company, "actor")
        if cart:
            return ("%s pulled the brakes on YOUR cart near %s. Someone has to go and "
                    "release the lever." % (by, what or "the track"), "victim")
        if mine:
            return ("Your teammate %s pulled the brakes on the other cart." % by, "ally")
        return ("%s pulled a brake lever." % by, "neutral")
    if kind == "rr_release":
        if me:
            return ("You just released the brakes on your own cart.", "actor")
        if cart:
            return ("%s released the brakes on your cart; it can roll again." % by, "ally")
        return ("%s got the brakes off their cart." % by, "victim")
    if kind == "rr_stoke":
        fuel = str(event.get("fuel") or "coal")          # (a newer line's carts may run on something else)
        if me:
            return ("You shovelled %s into your cart: it is running fast for a while." % fuel,
                    "actor")
        if cart:
            return ("%s stoked your cart with %s; push it while it is fast." % (by, fuel), "ally")
        return ("%s stoked the other cart with %s and it sped up." % (by, fuel), "victim")
    if kind == "rr_contest":
        if cart:
            return ("Enemies are standing on your cart and it has stopped; clear them off.",
                    "victim")
        return ("Your team is on the other cart and has it stopped.", "ally")
    if kind == "rr_close":
        return ("Both carts are past their last depot and the race is neck and neck.",
                "ally")
    if kind == "rr_signal":
        if me:
            return ("You took the signal cabin: the other cart is held at the diamond.",
                    "actor")
        if mine:
            return ("%s took the signal cabin for your team; their cart is held at the "
                    "diamond for a while." % by, "ally")
        return ("The other team took the signal cabin: your cart cannot cross the "
                "diamond until it clears or you take it back.", "victim")
    if kind == "rr_drift":
        sand = event.get("style") == "sand"
        if cart:
            return ("Your cart ran into a %s near %s; dig it out (hold E by the "
                    "drift)." % ("sand drift" if sand else "snowdrift", what or "the track"), "victim")
        return ("The other cart is %s in." % ("sanded" if sand else "snowed"), "ally")
    if kind == "rr_bridge":
        if me:
            return ("You opened the bridge in front of %s's cart." % company,
                    "actor")
        if cart:
            return ("%s opened the bridge on your line; your cart cannot cross until "
                    "it closes again." % by, "victim")
        return ("Your team opened the bridge on the other line.", "ally")
    if kind == "rr_gas":
        return ("Firedamp is venting near %s and about to go up -- get clear!"
                % (what or "you"), "victim")
    if kind == "rr_railhead":
        if me:
            return ("You laid the last rail across the gap near %s: your line is "
                    "through." % (what or "the railhead"), "actor")
        if cart:
            return ("%s laid the last rail near %s: your cart can roll on through."
                    % (by, what or "the railhead"), "ally")
        return ("%s's line is through the gap near %s now." % (company, what or "the railhead"),
                "victim")
    if kind == "rr_rail_pulled":
        if me:
            return ("You pulled a rail up off %s's railhead and walked off with it."
                    % company, "actor")
        if cart:
            return ("%s pulled a rail up off YOUR railhead -- somebody lay it again."
                    % by, "victim")
        if mine:
            return ("Your teammate %s pulled up one of the other line's rails." % by, "ally")
        return ("%s pulled up a rail." % by, "neutral")
    if kind == "rr_freight_called":
        if me:
            return ("You called the through freight down: both crossings are shut until it has "
                    "gone by, and %s's cart is short of theirs." % company, "actor")
        if cart:
            return ("%s called the through freight down: YOUR cart is held at the crossing until "
                    "it has gone by. Keep off the main line." % by, "victim")
        if mine:
            return ("Your teammate %s called the through freight down on the other cart." % by, "ally")
        return ("%s called the through freight down. Keep off the main line." % by, "neutral")
    if kind == "rr_beat_freight":
        if cart:
            return ("Your company's cart just got over the crossing with the freight coming -- "
                    "it is clear of the main line.", "ally")
        return ("%s pushed their cart over the crossing just ahead of the freight." % company,
                "victim")
    if kind == "rr_stampede_called":
        if me:
            return ("You turned the herd loose: it is stampeding down the cattle trail, both "
                    "crossings are shut until it has gone by, and %s's cart is short of theirs."
                    % company, "actor")
        if cart:
            return ("%s turned the herd loose: YOUR cart is held short of the cattle trail until "
                    "the stampede has gone by. Keep off the trail." % by, "victim")
        if mine:
            return ("Your teammate %s turned the herd loose on the other cart." % by, "ally")
        return ("%s turned the herd loose. Keep off the cattle trail." % by, "neutral")
    if kind == "rr_beat_stampede":
        if cart:
            return ("Your company's cart just got over the cattle trail with the herd coming -- "
                    "it is clear of the stampede.", "ally")
        return ("%s pushed their cart over the cattle trail just ahead of the herd." % company,
                "victim")
    if kind == "rr_gusher_opened":
        if me:
            return ("You opened the valve on a well beside %s's line: it blows in six "
                    "seconds and the oil will burn across their track." % company, "actor")
        if cart:
            return ("%s opened a well's valve beside YOUR line near %s: it blows in six seconds. "
                    "Shut it (hold E at the valve) or get clear." % (by, what or "the track"), "victim")
        if mine:
            return ("Your teammate %s opened a well beside the other line." % by, "ally")
        return ("%s opened a well's valve. Keep clear of it." % by, "neutral")
    if kind == "rr_gusher_capped":
        if me:
            return ("You shut the valve on a hissing well before it blew.", "actor")
        if mine:
            return ("%s shut a hissing well's valve in time." % by, "ally")
        return ("%s shut the valve on the well before it could blow." % by, "victim")
    if kind == "rr_points_set":
        if me:
            return ("You threw the points at %s for your company's cart: it can back out up "
                    "the next leg." % (what or "the reversal"), "actor")
        if cart:
            return ("%s threw the points at %s for your cart: it can back out up the hill now."
                    % (by, what or "the reversal"), "ally")
        return ("%s threw their points at %s -- throw them back before their cart gets there."
                % (company, what or "the reversal"), "victim")
    if kind == "rr_points_back":
        if me:
            return ("You threw %s's points back at %s: their cart will sit in the headshunt "
                    "until they throw them again." % (company, what or "the reversal"), "actor")
        if cart:
            return ("%s threw YOUR points back at %s: your cart will stop in the headshunt. "
                    "Somebody throw them again (hold E at the points lever)." % (by, what or "the reversal"),
                    "victim")
        if mine:
            return ("Your teammate %s threw the other company's points back." % by, "ally")
        return ("%s threw a set of points back." % by, "neutral")
    if kind == "rr_bushfire":
        return ("A bushfire front has caught in %s and is running across both lines. A cart short of "
                "a burning crossing waits; anyone in the flames burns. Drench your firebreak (hold E at "
                "the tank by your line) if your cart is heading that way." % (what or "the scrub"), "neutral")
    if kind == "rr_backburn":
        if me:
            return ("You lit a backburn in %s: the fire front is running at %s's crossing." % (
                what or "the scrub", company), "actor")
        if cart:
            return ("%s lit a backburn in %s ahead of YOUR cart. Drench your firebreak (hold E at the tank "
                    "by your line) before the front gets to the crossing." % (by, what or "the scrub"), "victim")
        if mine:
            return ("Your teammate %s lit a backburn ahead of the other cart." % by, "ally")
        return ("%s lit a backburn in %s. Keep out of the flames." % (by, what or "the scrub"), "neutral")
    if kind == "rr_firebreak":
        if me:
            return ("You drenched your company's firebreak at %s: your crossing will not burn for half a "
                    "minute." % (what or "the zone"), "actor")
        if cart:
            return ("%s drenched your firebreak at %s: the fire will not stop your cart there for a while."
                    % (by, what or "the zone"), "ally")
        return ("%s drenched their firebreak at %s." % (company, what or "the zone"), "victim")
    if kind == "rr_ferry_landed":
        if cart:
            return ("Your company's cart is across the bayou on %s: push it off the far slip." % (what or "the ferry"),
                    "ally")
        return ("%s's cart is across the bayou now." % company, "victim")
    if kind == "rr_ferry_away":
        if me:
            return ("You wound %s's empty ferry away from its slip: their cart will wait there until they wind "
                    "it back." % company, "actor")
        if cart:
            return ("%s sent YOUR ferry off across the bayou: your cart will wait at the slip. Somebody wind it "
                    "back (hold E at the near winch)." % by, "victim")
        if mine:
            return ("Your teammate %s cast the other company's ferry off." % by, "ally")
        return ("%s cast a ferry off." % by, "neutral")
    if kind == "rr_coos":
        if cart:
            return ("Highland coos have wandered onto your line near %s and your cart has stopped for "
                    "them; shoo them off (hold E by the coos)." % (what or "the track"), "victim")
        return ("The other cart has stopped for a herd of coos on its line.", "ally")
    if kind == "rr_dragon_called":
        if me:
            return ("You struck the gong: the dragon dance is coming down Dragon Avenue, both crossings "
                    "are shut until it has gone by, and %s's cart is short of theirs." % company, "actor")
        if cart:
            return ("%s struck the gong: YOUR cart is held short of Dragon Avenue until the dragon has "
                    "danced by. Keep off the avenue." % by, "victim")
        if mine:
            return ("Your teammate %s struck the gong on the other cart." % by, "ally")
        return ("%s struck the gong. Keep off Dragon Avenue." % by, "neutral")
    if kind == "rr_beat_dragon":
        if cart:
            return ("Your company's cart just got over Dragon Avenue with the dragon coming -- it is "
                    "clear of the dance.", "ally")
        return ("%s pushed their cart over Dragon Avenue just ahead of the dragon." % company, "victim")
    if kind == "rr_eruption":
        return ("The volcano is erupting: its lava is coming down to the diverter, which sends it across one "
                "line or the other. Hold E at the diverter's wheel to swing it away from your line.", "neutral")
    if kind == "rr_lava_swing":
        if me:
            return ("You swung the diverter: the lava goes at %s's line now." % company, "actor")
        if cart:
            return ("%s swung the diverter at YOUR line. Swing it back (hold E at the diverter's wheel)." % by,
                    "victim")
        if mine:
            return ("Your teammate %s swung the diverter at the other line." % by, "ally")
        return ("%s swung the diverter." % by, "neutral")
    if kind == "rr_lava_hit":
        if me:
            return ("Your lava is running across %s's line in front of their cart." % company, "actor")
        if cart:
            return ("Lava is running across YOUR line at %s: the cart waits until it crusts over. Keep out of it."
                    % (what or "the channel"), "victim")
        if mine:
            return ("%s's lava is across the other line." % by, "ally")
        return ("Lava is running across a line.", "neutral")
    if kind == "round_end" and event.get("world") == WORLD["id"]:
        return None
    # a newer line's own: its card tells it
    return world_areas.describe("rail_rivals", kind, event, name, team)


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("rr_depot", "ally"): ["depot!", "keep pushing", "nice push", "halfway", "go go"],
    ("rr_depot", "victim"): ["theyre ahead", "push ours", "they passed a depot", "hurry"],
    ("rr_brake", "actor"): ["brakes on lol", "got their brakes", "stuck now"],
    ("rr_brake", "victim"): ["BRAKES", "someone release it", "lever!!", "brakes on our cart"],
    ("rr_brake", "ally"): ["nice brake", "lol their cart", "gj"],
    ("rr_release", "actor"): ["brakes off", "go go go", "released"],
    ("rr_release", "ally"): ["ty", "nice", "push now"],
    ("rr_release", "victim"): ["they released it", "pull it again", "ugh"],
    ("rr_stoke", "actor"): ["coal in", "full steam", "go go"],
    ("rr_stoke", "ally"): ["fast cart", "nice coal", "push push"],
    ("rr_stoke", "victim"): ["their cart is fast", "stop it", "contest it"],
    ("rr_contest", "victim"): ["theyre on our cart", "clear the cart", "help at the cart"],
    ("rr_contest", "ally"): ["sit on it", "stay on their cart", "hold it"],
    ("rr_close", "ally"): ["so close", "its gonna be close", "push!!", "everyone on the cart"],
    ("rr_signal", "actor"): ["signal is ours", "hold the tower", "theyre stuck at the diamond"],
    ("rr_signal", "ally"): ["nice signal", "hold the tower", "push now"],
    ("rr_signal", "victim"): ["take the tower back", "signal!!", "tower"],
    ("rr_drift", "victim"): ["snowed in", "dig!!", "shovels out", "drift on our track"],
    ("rr_drift", "ally"): ["theyre stuck lol", "go go while theyre stuck"],
    ("rr_bridge", "actor"): ["bridge up lol", "no bridge for you", "raised it"],
    ("rr_bridge", "victim"): ["BRIDGE", "they raised the bridge", "lower it!!"],
    ("rr_bridge", "ally"): ["nice bridge", "lol", "theyre stuck"],
    ("rr_gas", "victim"): ["GAS", "get out", "run", "its gonna blow", "move"],
    ("rr_railhead", "actor"): ["line is through", "rails done", "go go go"],
    ("rr_railhead", "ally"): ["nice rails", "push now", "were through"],
    ("rr_railhead", "victim"): ["theyre through", "contest the cart", "hurry"],
    ("rr_rail_pulled", "actor"): ["stole a rail lol", "no rails for you", "got one"],
    ("rr_rail_pulled", "victim"): ["they took our rail", "more rails!!", "relay it"],
    ("rr_rail_pulled", "ally"): ["nice steal", "lol their rails"],
    ("rr_rail_pulled", "neutral"): ["rails"],
    ("rr_freight_called", "actor"): ["freight on them lol", "called it", "here comes the train"],
    ("rr_freight_called", "victim"): ["FREIGHT", "get off the tracks", "they called the train", "ugh the crossing"],
    ("rr_freight_called", "ally"): ["nice call", "theyre stuck at the crossing", "push now"],
    ("rr_freight_called", "neutral"): ["train!!", "off the main line"],
    ("rr_beat_freight", "ally"): ["made it", "beat the train", "close one", "go go"],
    ("rr_beat_freight", "victim"): ["they beat the train", "how", "contest it"],
    ("rr_stampede_called", "actor"): ["yeehaw", "stampede on them lol", "herd's loose"],
    ("rr_stampede_called", "victim"): ["STAMPEDE", "get off the trail", "they let the cows out", "ugh cows"],
    ("rr_stampede_called", "ally"): ["nice", "theyre stuck behind the herd", "push now"],
    ("rr_stampede_called", "neutral"): ["stampede!!", "off the trail"],
    ("rr_beat_stampede", "ally"): ["made it", "outran the herd", "close one", "go go"],
    ("rr_beat_stampede", "victim"): ["they beat the herd", "how", "contest it"],
    ("rr_gusher_opened", "actor"): ["gusher incoming lol", "opened it", "light em up"],
    ("rr_gusher_opened", "victim"): ["WELL", "shut the valve!!", "its gonna blow", "get away from the derrick"],
    ("rr_gusher_opened", "ally"): ["nice", "burn their track", "push now"],
    ("rr_gusher_opened", "neutral"): ["gusher!!", "move"],
    ("rr_gusher_capped", "actor"): ["capped it", "valve shut", "not today"],
    ("rr_gusher_capped", "ally"): ["nice save", "ty", "close one"],
    ("rr_gusher_capped", "victim"): ["they capped it", "ugh", "open another"],
    ("rr_points_set", "actor"): ["points thrown", "were through", "back her up"],
    ("rr_points_set", "ally"): ["nice points", "ty", "push push"],
    ("rr_points_set", "victim"): ["their points are set", "throw them back", "points!!"],
    ("rr_points_back", "actor"): ["wrong road lol", "threw their points", "enjoy the headshunt"],
    ("rr_points_back", "victim"): ["POINTS", "they threw our points", "someone throw the points", "lever!!"],
    ("rr_points_back", "ally"): ["nice", "theyre stuck in the headshunt", "push now"],
    ("rr_points_back", "neutral"): ["points", "zig zag lol"],
    ("rr_bushfire", "neutral"): ["FIRE", "fire front!!", "bushfire", "drench the firebreak", "its coming our way"],
    ("rr_backburn", "actor"): ["backburn lol", "fire in the hole", "enjoy the smoke"],
    ("rr_backburn", "victim"): ["they lit it", "FIRE", "hose the firebreak!!", "drench it", "fire on our line"],
    ("rr_backburn", "ally"): ["burn baby", "nice", "lol their cart"],
    ("rr_backburn", "neutral"): ["fire", "smoke"],
    ("rr_firebreak", "actor"): ["firebreak wet", "drenched", "hosed it"],
    ("rr_firebreak", "ally"): ["ty", "nice hose", "push through"],
    ("rr_firebreak", "victim"): ["they hosed it", "damn", "fire wont stop them"],
    ("rr_ferry_landed", "ally"): ["across!", "push her off", "nice winding"],
    ("rr_ferry_landed", "victim"): ["theyre across", "stop their cart", "ugh the ferry"],
    ("rr_ferry_away", "actor"): ["cast off lol", "enjoy the swim", "their ferry is gone"],
    ("rr_ferry_away", "victim"): ["FERRY", "they took our ferry", "wind it back!!", "near winch"],
    ("rr_ferry_away", "ally"): ["nice", "lol their ferry", "gj"],
    ("rr_ferry_away", "neutral"): ["ferry", "bayou lol"],
    ("rr_coos", "victim"): ["COOS", "shoo them", "moove", "coos on our track", "get the coos off"],
    ("rr_coos", "ally"): ["coos on their line lol", "good coos", "push while the coos have them"],
    ("rr_dragon_called", "actor"): ["dragon on them lol", "gong!", "here comes the dragon"],
    ("rr_dragon_called", "victim"): ["DRAGON", "get off the avenue", "they hit the gong", "ugh the parade"],
    ("rr_dragon_called", "ally"): ["nice", "theyre stuck behind the dragon", "push now"],
    ("rr_dragon_called", "neutral"): ["dragon!!", "off the avenue"],
    ("rr_beat_dragon", "ally"): ["made it", "outdanced it", "close one", "go go"],
    ("rr_beat_dragon", "victim"): ["they beat the dragon", "how", "contest it"],
    ("rr_eruption", "neutral"): ["ERUPTION", "lava!!", "diverter!", "get to the wheel", "volcano going off"],
    ("rr_lava_swing", "actor"): ["swung it", "lava's yours now", "enjoy the lava"],
    ("rr_lava_swing", "victim"): ["they swung it", "swing it back!!", "diverter!", "lava coming at us"],
    ("rr_lava_swing", "ally"): ["nice swing", "hold the wheel", "keep it there"],
    ("rr_lava_swing", "neutral"): ["diverter", "lava"],
    ("rr_lava_hit", "actor"): ["lava on their line lol", "melted", "gg"],
    ("rr_lava_hit", "victim"): ["LAVA", "our line is lava", "swing it", "ugh"],
    ("rr_lava_hit", "ally"): ["nice", "lava lol", "push push"],
}
CANNED.update(world_areas.canned("rail_rivals"))

# ----------------------------------------------------------------- the bots
BOT_SECTION = ("rail_rivals", "Rail Rivals",
               "How bots race the carts: pushing, raiding, brakes, coal and each line's twist.",
               "⌂")
BOT_INTRO = ("In Rail Rivals every bot takes a job for the race -- pusher, raider, "
             "guard or sniper -- by its personas and how the race is going, and "
             "changes it when the race turns: everybody back to the cart when it "
             "stops, raiders onto the rival cart when it is ahead.")
BOT_FIELDS: List[Tuple[Any, ...]] = [
    ("enabled", "Race the carts", "bool", True,
     "Bots push their own cart, raid the other team's and work the levers, coal "
     "and twists. Off: they just fight round the tracks.", {"toggle": True}),
    ("pushers", "Pushers", "pct", 55,
     "The share of each team that stays with its own cart; objective players, "
     "team players and payload fans most, fraggers least.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("raiders", "Raiders", "pct", 25,
     "The share that goes after the other team's cart to stop it, sit on it and "
     "fight round it; fraggers and trash talkers most.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("min_pushers", "Never leave the cart", "int", 1,
     "However the personas fall, at least this many bots of a team stay on its "
     "cart (while the team has that many bots).",
     {"min": 0, "max": 4, "step": 1, "unit": "bots"}),
    ("sabotage", "Pull the brakes", "pct", 60,
     "How keen a raider is to run to a brake lever when the other cart is about "
     "to pass it; chaotic personas pull them for fun.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("release", "Release the brakes", "pct", 85,
     "How quickly a bot whose cart has been braked goes to free it; support "
     "personas first.", {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("coal", "Fetch coal", "pct", 40,
     "Chance a pusher with nothing to fight goes for a sack of coal and stokes "
     "the cart with it.", {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("twist", "Play the line's twist", "pct", 70,
     "How much bots work each line's twist: take the signal cabin, dig the drifts, "
     "winch the lift bridges, keep clear of firedamp.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("snipers", "Snipers on the perches", "pct", 30,
     "How much sniper mains and veterans hold the high places over the line: "
     "water towers, the tipple, the mesa top, the scaffold decks.",
     {"min": 0, "max": 100, "step": 1, "unit": "%", "scope": "base"}),
    ("callouts", "Callouts", "bool", True,
     "Bots shout the race's moments in quick chat: brakes on, snowed in, bridge "
     "up, gas. The language model's own reactions come from the speech events."),
]
PERSONA_TIES: List[Tuple[str, str]] = [
    ("Objective player, Team player, Payload enjoyer",
     "Stay on their own cart and push; stand on it when the other side contests it."),
    ("Fragger, Shotgun rusher, Trash talker",
     "Raid the rival cart, sit on it and fight round it; first to its brake levers."),
    ("Sniper main, Veteran", "Hold the perches over the line: water towers, the tipple, "
     "the mesa top, the scaffold decks."),
    ("Helpful, Wholesome, Support", "Fetch coal for the cart and run to release the brakes."),
    ("Explorer, Chaotic, Kid", "Wander off to the sights, ride the lift bridges, pull a "
     "lever just to see what happens."),
    ("Rail fan", "Knows every lever and depot; plays the line's twist first and calls it."),
]
PERSONA_TAG = {"id": "rail_fan", "label": "Rail fan",
               "prompt": "Loves Rail Rivals and anything with rails; knows every lever, "
                         "depot and twist on every line.",
               "weight": 0.9, "fx": {"w_rail_rivals": 2.4, "objective": 0.06}}
PROMPT = ("Rail Rivals is a payload race on BLOCKHAVEN: two railroad companies, the "
          "Crimson Line (red team) and the Bluebird Express (blue team), each push an "
          "ore cart along their own track to the far terminus, and the first cart "
          "there wins. Standing next to your cart pushes it; an enemy next to it stops "
          "it (contested). Brake levers beside the tracks lock a cart until its own "
          "team releases them; coal from the heaps makes a cart run fast; every depot "
          "a cart passes moves its team's respawn up the line. There are " +
          str(len(WORLD["areas"])) + " railroads and each has a twist: Dustbowl Gulch's signal tower, Silverpine "
          "Pass's snowdrifts, Redrock Mesa's lift bridges over the gorge, Lantern "
          "Deep's firedamp, the freight, the stampede, the gushers, the unfinished rails, "
          "Cloud Tea Zigzag's points, thrown at the zig-zags (or thrown back on the "
          "other lot), Red Centre's bushfires, fought with firebreak tanks and drip "
          "torches, Bayou Fifolet's chain ferries, wound across from the winch houses, "
          "Fire Mountain's lava, sent across one line or the other at the diverter, and the Neon Night "
          "Market's dragon dance, started down Dragon Avenue with a festival gong, and Glenmorrow Viaduct's Highland coos, shooed off the line. " +
          ("The newest lines: %s. " % ", ".join(a["name"] for a in NEWER) if NEWER else "") +
          "Players talk in short bursts: 'push', 'on the cart', "
          "'contest', 'brakes!', 'release it', 'coal', 'bridge up', 'gas'.")
HISTORY = {"kills": 0.85, "deaths": 0.85, "round_minutes": 5.5, "win": 0.48}


def history_badges(history: Dict[str, Any], traits: Dict[str, float], rng
                   ) -> List[Tuple[str, int, str]]:
    """The badge stats a new bot's made-up Rail Rivals history earned."""
    rounds = int(history.get("rounds", 0) or 0)
    wins = int(history.get("wins", 0) or 0)
    if rounds <= 0:
        return []
    objective = float(traits.get("objective", 0.6))
    chaos = float(traits.get("chaos", 0.2))
    support = float(traits.get("support", 0.2))
    skill = float(traits.get("skill", 0.5))
    out = [("rr_wins", wins, "add"),
           ("rr_pushed", int(rounds * rng.uniform(60, 240) * (0.3 + objective)), "add"),
           ("rr_levers", int(rounds * rng.uniform(0.0, 0.6) * (0.3 + chaos)), "add"),
           ("rr_releases", int(rounds * rng.uniform(0.0, 0.5) * (0.3 + support)), "add"),
           ("rr_coal", int(rounds * rng.uniform(0.0, 0.7) * (0.3 + support)), "add"),
           ("rr_guard", int(int(history.get("kills", 0) or 0) * rng.uniform(0.15, 0.4)), "add"),
           ("rr_photo", int(wins * rng.uniform(0.0, 0.08)), "add"),
           ("rr_signal", int(rounds / 4.0 * rng.uniform(0.0, 0.5) * (0.4 + objective)), "add"),
           ("rr_dig", int(rounds / 4.0 * rng.uniform(0.0, 1.2) * (0.4 + objective)), "add"),
           ("rr_winch", int(rounds / 4.0 * rng.uniform(0.0, 0.7) * (0.4 + chaos)), "add"),
           ("rr_canary", int(rounds / 4.0 * rng.uniform(0.0, 0.6) * (0.4 + skill)), "add"),
           ("rr_rails", int(rounds / 6.0 * rng.uniform(0.0, 2.0) * (0.4 + objective)), "add"),
           ("rr_rails_pulled", int(rounds / 6.0 * rng.uniform(0.0, 0.8) * (0.4 + chaos)), "add"),
           ("rr_freight_calls", int(rounds / 6.0 * rng.uniform(0.0, 0.6) * (0.4 + chaos)), "add"),
           ("rr_beat_freight", int(rounds / 6.0 * rng.uniform(0.0, 0.6) * (0.4 + skill)), "add"),
           ("rr_stampede_calls", int(rounds / 6.0 * rng.uniform(0.0, 0.6) * (0.4 + chaos)), "add"),
           ("rr_beat_stampede", int(rounds / 6.0 * rng.uniform(0.0, 0.6) * (0.4 + skill)), "add"),
           ("rr_gushers", int(rounds / 6.0 * rng.uniform(0.0, 0.6) * (0.4 + chaos)), "add"),
           ("rr_capped", int(rounds / 6.0 * rng.uniform(0.0, 0.5) * (0.4 + support)), "add"),
           ("rr_points", int(rounds / 8.0 * rng.uniform(0.0, 1.4) * (0.4 + objective)), "add"),
           ("rr_points_back", int(rounds / 8.0 * rng.uniform(0.0, 0.6) * (0.4 + chaos)), "add"),
           ("rr_firebreaks", int(rounds / 8.0 * rng.uniform(0.0, 0.8) * (0.4 + support)), "add"),
           ("rr_backburns", int(rounds / 8.0 * rng.uniform(0.0, 0.6) * (0.4 + chaos)), "add"),
           ("rr_ferries", int(rounds / 8.0 * rng.uniform(0.0, 1.0) * (0.4 + objective)), "add"),
           ("rr_cast_offs", int(rounds / 8.0 * rng.uniform(0.0, 0.6) * (0.4 + chaos)), "add"),
           ("rr_coos", int(rounds / 8.0 * rng.uniform(0.0, 1.0) * (0.4 + objective)), "add"),
           ("rr_dragon_calls", int(rounds / 8.0 * rng.uniform(0.0, 0.6) * (0.4 + chaos)), "add"),
           ("rr_beat_dragon", int(rounds / 8.0 * rng.uniform(0.0, 0.6) * (0.4 + skill)), "add"),
           ("rr_lava_hits", int(rounds / 8.0 * rng.uniform(0.0, 0.7) * (0.4 + chaos)), "add"),
           ("rr_lava_saves", int(rounds / 8.0 * rng.uniform(0.0, 0.7) * (0.4 + support)), "add")]
    if NEWER:
        out.append(("rr_feats", int(rounds / 3.0 * rng.uniform(0.0, 1.0) * (0.4 + objective)), "add"))
    areas = [a["id"] for a in WORLD["areas"]]
    rng.shuffle(areas)
    for area in areas[:min(len(areas), wins // 3)]:
        out.append(("rr_area_" + area, 1, "max"))
    return out


# a race runs three to five minutes: the tests need this long to see three
TEST_SECONDS = 1000.0

DORMANT = {"round_seconds": 300.0, "rounds_per_area": 2, "intermission": 15.0,
           "teams": ["red", "blue"], "kills": 0.85, "deaths": 0.85, "swap": False}
