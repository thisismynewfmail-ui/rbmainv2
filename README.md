# BLOCKHAVEN

A complete block-world game platform written in **pure Python 3 (standard
library only)** and **vanilla JavaScript**. It has two halves:

* **The UI** — the website: accounts, profiles with a live 3D character and
  a row of 3D badges, an avatar editor with two body types, a market built
  round **crates and keys** (with a full-screen opening show and limited-time
  events), an inventory bound to your account,
  friends/followers/posts/comments/messages, a world browser and an
  administrator dashboard. It has a hand-built dark theme and a phone layout,
  because the site half is meant to work from a pocket even though the game
  half is not. A second interface, **Modern** (the **M** beside the day/night
  switch), restyles all of it — the site, the store, the family pages, the
  parents' landing page and the game's HUD — while the classic look stays
  exactly as it was. See [The modern interface](#the-modern-interface).
* **The Game View** — press **Load** on a world and you drop into a first- or
  third-person block shooter running in your browser, served from the same
  port on its own sub-page (`/blackout_relay`, `/last_light`).
* **Family accounts.** A parent signs up from their own landing page and
  creates up to four child accounts. They watch over them from a dashboard
  (play time, friends, messages, Safe Chat alerts) and set the
  rules, which the servers enforce. See [Family accounts](#family-accounts).

Around both runs an optional population of **synthetic players** — accounts
with personas that log in on a daily curve, make friends, comment, answer
messages and play the worlds alongside real people, written by any
OpenAI-compatible language model, and cheap enough to keep a hundred thousand
of them online: a round with nobody real in it costs nothing. See
[Bots](#bots).

No frameworks, no build step, no `pip install`, no asset files. Every texture,
sound, mesh and map is generated at runtime.

```
./run.sh
```

Then open **http://<your-ip>/** on any machine on your network — it serves on
port 80, so there is no port to type. Install a certificate and the same
command serves **HTTPS on 443** with port 80 redirecting to it, reading the
site's name out of the certificate — no flags, see
[HTTPS](#https). The site works on a phone; the Game View needs a desktop
browser (pointer lock, a keyboard and a mouse), so its Load buttons are hidden
on small screens.

---

## Quick start

```bash
./run.sh                        # website + all three game hosts, HTTPS if a
                                #   certificate is installed, else port 80
./run.sh --tls-check            # which certificate is in use, and why not
./run.sh --domain example.com   # name the site explicitly
./run.sh --self-signed          # HTTPS with a throwaway certificate
./run.sh --no-https             # plain HTTP only
./run.sh --port 8972 --no-https # unprivileged: no sudo needed
./run.sh --no-games             # website only
./run.sh --no-bots              # leave the synthetic players offline
./run.sh --reset                # wipe the database and re-seed
./run.sh --debug                # verbose tracebacks, no static caching
./run.sh --status-interval 8    # slow the terminal read-out down (0 = off)

python3 tools/install_cert.py mysite-ssl-bundle.zip   # install a certificate
```

80 and 443 are privileged, so `run.sh` re-runs itself under sudo when it needs
to and then drops back to your account once the sockets are bound.

`run.sh` is a thin wrapper around `python3 main.py`; every flag works either
way. It leaves a live status block in the terminal, refreshed **every four
seconds**, carrying everything the admin dashboard does — traffic, accounts,
presence, the catalogue, the friend graph, the economy down to the ledger
transaction count and the number of market purchases, what each world is
carrying and whether the host processes are healthy.

It is drawn for a terminal rather than transcribed from the browser: numbers
that move get a sparkline of the last two minutes, counters that only climb
get a change arrow, anything with a ceiling gets a meter, and a braille wheel
in the title turns once per refresh so a glance says whether the read-out is
still live. It is **redrawn in place**: the cursor walks back up over the
previous copy instead of reprinting it, so the numbers change where they stand
and the start-up banner stays put above them. Sixteen-odd lines, so it fits a
portrait monitor or a phone-shaped SSH window whole, and it re-flows for the
width it is given — the sparklines, the meters and the softer words drop out
before anything carrying a number does. A terminal that cannot render the
block glyphs gets an ASCII understudy for each of them.

Requirements: Python 3.9+ and a browser with WebGL. That is the whole list.

### Accounts created on first run

| Account | Password | Notes |
| --- | --- | --- |
| `admin_system` | see `app/config.py` | Administrator. Can open `/admin-dashboard`. Owns two Unusual hats. |
| `admin_test` | see `app/config.py` | Ordinary player used to demonstrate the Unusual system (Unusual Propeller Beanie + Unusual Mohawk Spikes). |
| `builderman_x`, `RetroKid2007`, `BlockSmith`, `NoobSlayer99`, `PixelPatty`, `CartPusher`, `FlagRunner`, `GrillMaster` | see `app/bootstrap.py` | Demo players so the social features have something to show. |

Everyone else who registers starts with **2,000 Noogets**, a Basic Pistol, a
Basic Shotgun and a Basic Stick.

---

## The worlds

| World | URL | Mode | Round size |
| --- | --- | --- | --- |
| **Blackout Relay** | `/blackout_relay` | Capture the flag across a rotation of twenty-four maps, a new one rolled every round: deploy waves, outpost lockdown, tunnels, overtime | 24 |
| **Last Light** | `/last_light` | Co-op zombie survival: endless waves, a Tank every fifth, three tries at an area before the server shuffles to another | 24 |
| **Rail Rivals** | `/rail_rivals` | Payload race: two companies push their own ore carts down two crossing railroads; brakes, coal, depots and a twist on every line | 16 |
| **Prop Panic** | `/prop_panic` | Prop hunt: hiders turn into the furniture, seekers pop the props that are not what they seem; sides swap every round, a twist in every place | 16 |
| **Whodunit** | `/whodunit` | Murder mystery: secret roles -- a murderer with a hidden knife, a detective with a revolver, everybody else innocent; clues fill a case file that gives up hints, and a twist in every place | 16 |
| **Sky Sprint** | `/sky_sprint` | Obstacle-course race in the sky on twenty courses: two teams race pads, belts, hammers, sweepers, lasers, blinking tiles, turntables, updrafts, bumpers, rolling balls, crushers, flame jets, cannons, ziplines, swings and lifts, portals, colour floors, punchers, ice and tides past checkpoints to the finish, a bonk glove to shove rivals off, power-ups and a twist on every course | 16 |
| **Plunder Bay** | `/plunder_bay` | Treasure haul: two pirate crews race to carry an island's treasure into their own ship's hold -- loose gold, chests dug up where X marks the spot, the cursed idol -- with your own weapons and the ship's cannon, tosses and raids, and a twist on every island | 16 |

When a world's instance fills up the host opens another one, so the browser can
legitimately read "2 instances — 30 players" for a world whose round size is
24.

**Hidden worlds.** Burger Tycoon, Capture The Flag, Fortress Team 2 and the
event world Calamity Coast are still in the code but switched off:
`"hidden": True` in `app/models/worlds.py` (Calamity Coast's is in its own
entry, `app/models/event_worlds/calamity_coast.py`, and its subtab is left off
the Bots Zone). A hidden world has no game host (none is started),
does not appear in the world browser, the home page, the help page or the
status API, its pages are treated as missing (they send you to the home page)
and its join endpoint refuses, and bots never pick it
(the director's world weights and warm joins skip it). Players' old stats for
those worlds stay in the database. Delete the flag to bring one back. Their
sections below describe them as they were.

### Burger Tycoon
Claim one of eight plots, then grow a flat plate into a burger empire: floor,
grill, counter, walls, fry station, roof, neon sign, second grill, seating,
drive-thru, walk-in freezer, second floor, rooftop garden and finally the
Golden Arches. Idle machines drip coins into your plot's bank; the fry station
and freezer are hands-on (stand there and press **E**). Walk over the green
collector pad to bank the coins. Plot coins are a scratch currency that never
touches your site Noogets. When the last member of a crew leaves, the plot
resets to bare ground and the next player to arrive starts fresh.

### Capture The Flag
Crossroads-style: two stone forts across a green valley, a central arch, four
hill outposts and two wooden bridges. Grab the enemy flag, run it back to your
own (which must be at home), first to three wins. Killing a carrier drops the
flag; touching your own dropped flag returns it.

### Fortress Team 2
Dustworks: a desert payload map. Blue pushes the bomb cart along the rails
toward Red's pit; stand near it to move it, stand near it as Red to block it.
Three checkpoints add time and lock the cart's rollback. Teams swap ends after
each round, and the match ends at three round wins.

### Blackout Relay
Ironvale Relay: a capture-the-flag valley at dusk, built around the concrete
relay station in the middle of it. It is a long map -- 904 by 400 units, with
roughly two hundred units of open country between the Relay and each keep --
and a flag run end to end takes about thirty-five seconds at a dead sprint.
First to five captures, or thirty minutes.

Both teams deploy from muster halls bolted onto the Relay -- red out of the
west doors, blue out of the east -- with a door onto your own half and a back
door into the atrium, so the middle of the building is the shortest way across
and the busiest room on the map. Between the Relay and each keep the road runs
through a town: a freight yard, a cutting spanned by a bridge you can fight on
top of or under, a fuel depot, pillboxes and bunkers covering the lanes, and
tree cover on the flanks for anyone going round. Each compound has three ways
in: the gate off the road, a sally port on each flank, and the postern at the
back that the lane outside the wall leads to. A hatch behind each keep drops
into a tunnel that runs the length of the valley to the undercroft below the
Relay, surfacing inside all four bunkers, both pump houses and both cisterns on
the way.

Four rules of its own on top of ordinary capture the flag:

* **Muster waves.** The dead come back together on a five-second wave rather
  than trickling in one at a time (never sooner than two seconds after dying).
* **Outpost lockdown.** While your own flag is off its pedestal your team
  stops spawning at the Relay and spawns in the two bunkers on your half --
  right across the carrier's way home. Losing your flag moves you into the
  way rather than burying you; the counter is to take the bunkers first.
* **Overtime.** The clock cannot end a round while a flag is away from home.
* **Sudden death.** Level when the clock finally stops: both flags reset and
  the next capture wins, or three minutes later it is honours even.

A dropped flag falls where the carrier did -- the pole topples, the cloth
settles, and a disc on the ground drains over the forty-five seconds you have
to reach it before it goes home by itself. Only your own team's health shows
above their heads here; an enemy's name tag is a name and a colour, nothing
more.

Points go to the escort as well as the runner -- staying within thirty units
of your own carrier pays, as does killing an attacker near your own flag.

**The rotation.** Ironvale is one of twenty-four maps. When a round ends
the server rolls another at random and everybody goes there for the next, with
that map's own arrival sequence (`static/js/worlds/blackout_relay.js`, or the
map's own script in `static/js/worlds/blackout_relay/`) and its own card on
the world page (`app/models/worlds.py`, `RELAY_AREAS`). The twenty-three
others are shorter and steeper -- first to three captures, or fifteen
minutes -- and every one keeps the rules above: a relay in the middle that
both teams deploy from, a flag at each end, outposts to fall back to, a way
round underneath, and red's half the mirror image of blue's. They are built
1,600 units apart along one axis of one map (`app/game/maps/relay/`) and a
client is only sent the one being played.

* **Substation Nine** -- a city in a blackout, in the rain: terraces up to the
  office towers, and the dead subway line under it all.
* **Thimble Acre** -- a back garden, toy-sized: a flowerpot to muster in,
  brick castles, the garden hose to run inside or on top of, and a cat who
  chases the butterflies, watches whoever has a flag, and naps in the sun.
* **The Orrery** -- a clockwork garden: the planets turn on nested arms over
  the plaza, the gear train runs, the cuckoo comes out on the hour and the
  glasshouses hold the flags.
* **Saltglass Flats** -- a salt lake under a lightning storm, Tesla coils on
  Capacitor Hall and dry washes under arches of crust.
* **Drawdown** -- a drowned village back out of a drained reservoir: silted
  streets, chapels on the hills and a culvert into the crypt.
* **Lantern Terraces** -- a tea estate on the night of the lantern festival:
  koi streams, bamboo, terraces of tea and a cellar through the hill.
* **Meteora** -- monasteries on rock pillars in the mist, a switchback, a
  rope bridge and a chimney inside the rock.
* **Circuit City** -- a motherboard at transistor scale: the heatsink's fins
  under its fan, copper traces, capacitor towers and cable trenches.
* **Snowglobe Hollow** -- an alpine village inside a snow globe that somebody
  keeps shaking: a carousel, a toy train, skaters and ice tunnels.
* **Big Ear Array** -- a radio telescope field where every dish turns to
  follow the flag carriers.
* **Polderhaven** -- dikes, canals and tulips: a steam pumping station, a
  drawbridge and great windmills with a drain from the sluice.
* **Leviathan Quarry** -- a sea monster's bones in a sandstone quarry: muster
  in its skull, climb its ribs, run its spine.
* **The Grand Stacks** -- a library the size of a cathedral: library steps up
  onto the shelves, books that fly and a dead librarian who hates gunfire.
* **Steamworks Caldera** -- a geothermal station in a volcano: geysers in the
  hot lake, a pipe bridge over everything and a steam tunnel to each flag.
* **Saddleback Observatory** -- twin summits under the aurora: domes that open
  and turn, cable cars overhead, cliff bands that only give at the trails,
  and something on the saddle watching you back.
* **Patang Stepwells** -- kite day over a desert town of blue houses: the
  Palace of Winds to muster in, a bazaar and its flat roofs, and the flags on
  islands at the bottom of the great stepwells' criss-cross steps.
* **Shellback** -- a fishing town on the back of a sea turtle the size of a
  mountain, swimming the open ocean; its head comes up past the rim to watch
  whoever has a flag, and the Hollow runs inside the shell.
* **Corniche Grand Prix** -- race day on the Riviera: cars screaming round
  the mountain and over the bridge, pit garages, pastel streets, yachts, and
  the flags in the ballrooms of the headland hotels.
* **Sainte-Lavande** -- Provence at the end of a summer's day: lavender rows,
  sunflowers taller than you, a distillery, a perched village, a Roman
  aqueduct over it all and a crypt under the abbey.
* **The Clay Legion** -- dawn in the dig hall over a buried terracotta army:
  trenches between the ranks, the generals' chariots, a tomb drain -- and one
  of the soldiers is watching you.
* **The Tomorrow Fair** -- a 1964 world's fair of the future at night: a
  flying saucer to muster under, the monorail overhead, fireworks over the
  lagoon and a robot who salutes every capture.
* **Kapok Canopy** -- a rainforest at dawn: rope walkways eighteen up, a river
  and a waterfall with a cave behind it, the flag in a treehouse lodge inside a
  hollow giant, and a jaguar on the bough watching the carriers.
* **Breaker's Beach** -- a shipbreaking beach at sunset: muster in the cut
  ends of a supertanker, cross the dunes and the plate yard while the torches
  spark, and take the flag from a beached freighter's bow; the goats in the
  shanty town's alley bleat at whoever passes.

**Living props.** Anything that moves on these maps -- the cat, the planets,
the dishes, the windmill sails, the bascule bridge, the cable cars, the
geysers -- is a rig: the map lists it (`markers.extra.rigs`) and
`static/js/game/rigs.js` draws it every frame from the wall clock, so every
client sees the same thing at the same moment. Rigs hear the game: a flag
taken, a capture, a return, a shot, and look at, follow or flee from players.
They are scenery only -- nothing they do collides -- and the parts the map
collides with never move.

### Last Light
Co-operative zombie survival for up to twenty-four. Everybody is on one team
against the infected, wave after wave, in one of nineteen places; a round ends
when the last survivor falls, and the next round starts again from wave one.
Each place gets three tries: the end card shows three lamps and one blows out
per wipe, the next attempt starts with the lights stuttering back on, and the
third wipe spins a reel of the areas that lands on the next one at random.
Arriving somewhere new plays that place's own arrival sequence over the game
(`static/js/game/area_intro.js`, about seven seconds, Space skips it): the
church bell swinging and the streetlights stuttering on down Harrow Main
Street as the Bijou's marquee drops in; red and blue over St. Agnes, hazard
tape snapping across and a QUARANTINE stamp over a heartbeat that goes flat;
the Blackwater lighthouse sweeping the fog until it reads the name off a
container; and the camp sign swinging in over Cedar Lake at sunset, claw
marks and all. A server asleep keeps its count of tries too.

**The places.** Each is a complete, walled-in map of its own -- about 560 by
560 units -- with its own safe room (sixteen deploy pads, ammunition, a
first-aid cabinet), several more supply points, fuel barrels and one
noise-maker. They are built 2,400 units apart, nothing is drawn past 1,400,
and a client is only ever sent the bunker and the one being played, so no
area can be seen from another.

* **Harrow Main Street** -- dusk in a small town: the sheriff's office (the
  safe room, with a sandbagged roof), a bank with a roof stair, a diner, a
  pharmacy, the Bijou theatre, back yards and houses you can go into, a
  school and its gym, the square, a gas station, a rail yard of boxcars and
  St. Jude's, whose bell is the lure.
* **St. Agnes Medical** -- a hospital the army tried to quarantine: the
  checkpoint camp (safe room), wards, an ER bay of ambulances (their sirens
  are the lure), a four-level parking garage with a skybridge to the roof
  helipad, a hedge maze, a construction site with scaffolding and a crane.
* **Blackwater Docks** -- night and harbour fog: the harbourmaster's office
  (safe room, with a balcony), a container yard, a gantry crane, a cargo ship
  you can board (its horn is the lure), warehouses with mezzanines, a fish
  market, a bar, a pier, the breakwater and its lighthouse, and water deep
  enough to wade in -- the infected come out of it.
* **Cedar Pines Camp** -- a summer camp at sunset: the ranger station (safe
  room), a mess hall with a dinner bell (the lure), two circles of cabins, a
  fire lookout tower, a boathouse and dock, a raft and an island in the lake,
  and a terraced ridge with an old mine running under it.

Fifteen more places join the shuffle (`app/game/maps/lastlight/places.py`,
one module each), every one with its own arrival sequence, weather, moving
scenery (`static/js/worlds/last_light_rigs.js`), its infected in their own
clothes, a world-page picture and a lure that sends the horde somewhere:

* **Starlite Drive-In** -- the snack bar on its mound, the screen's scaffold;
  crank the movie's sound. They come out of the corn.
* **Harrow County Zoo** -- the vet hospital, the monorail on its stilts, the
  penguin gallery; the showtime jingle sends them into the sea lion arena.
* **Harrow Point Aquarium** -- the shark tunnel, the Great Hall under the
  whale; the dolphin show pulls them into the cliff-edge pool.
* **Silver Screen Studios** -- a western street of false fronts, the sound
  stages, the pirate ship in its tank; fire the war set's effects.
* **Harrow County Fair** -- the corn maze, the hay pyramid, the grain
  elevator; the demolition derby sends them into the mud pit.
* **Redwater Cranberry Bogs** -- flooded bogs red with berries between narrow
  dikes; open the floodgate.
* **Kettle Falls Mill** -- a gorge crossed by a dam, a covered bridge and a
  footbridge; blow the mill whistle.
* **Launch Complex 9** -- the blockhouse, the service structure, the moon
  rocket; resume the countdown and light the engines.
* **The Underneath** -- catwalks among the cistern's pillars, a swallowed
  subway platform; start the pumps.
* **Rooftops of Harrow Heights** -- planks across the alleys in the snow, a
  construction deck; light the billboard.
* **Glasshouse Gardens** -- the Palm House gallery, the treetop walkway, giant
  lily pads; open the corpse flower's vents.
* **Blackpowder Fireworks Co.** -- magazines in their mounds, the giant
  rocket's gantry; light the finale. Fuel drums everywhere.
* **St. Bride's Mount** -- a tidal abbey: the village in terraces, the
  ramparts, channels out on the sands; play the great organ.
* **Splash Kingdom** -- Fort Splashmore, the Kraken, the lazy river round
  Volcano Island, the drained dive pool; sound the wave horn.
* **Lumen Caverns** -- a show cave, all of it inside the rock: the Lost River,
  the rope bridge over the chasm, the Crystal Chamber's selenite, the lift
  stuck in its shaft; start the light show in the Cathedral Room.

**Waves.** Each wave is paced to last about four minutes: its infected arrive
in a steady stream over most of it (a couple at a time, every second or so,
up to seventy-two alive at once), from three to five of the area's spawn
points at the same time, picked to come at the survivors from different
sides and changed every twenty to thirty seconds (the treeline, the
graveyard, the water, the mine) -- out of every survivor's sight and at least
seventy units away whenever the area allows it. A wave ends when the last of them dies, and
twenty seconds later the next one starts. Every fifth wave brings a Tank (two
from the fifteenth). From the third wave on a wave can come with a twist:
*Rush Hour* (half of them run), *Horde Night* (half as many again, all at
once), *Elite Wave* (more specials, tougher) or *Fog Bank*.

**The infected.** Commons in whatever their area's people died in -- green
skin, two dot eyes, an open O of a mouth -- with Runners among them from the
third wave, and eleven specials: the **Bloater** (bursts into bile that
draws the horde), **Spitter** (acid that burns hotter the longer you stand
in it), **Leaper** (pounces and pins), **Bomber** (a dynamite vest; a clean
headshot defuses it), **Brute** (charges, stuns itself on walls),
**Screamer** (calls packs and enrages the rest), **Riot** (armoured from the
front), **Hive** (bursts into a swarm of mites), **Burrower** (digs under you
and comes up beneath), **Ronin** (turns bullets with his blade, then dashes
in) and the **Plague Captain** (poison bolts, and he raises the fallen).
Every one of them paths across the whole area -- one flow field from every
survivor still on their feet -- and climbs to anyone who tries to wait it out
on a rooftop or a car. Somebody already down is left where they lie: the
infected go for whoever is still standing.

**Down, not dead.** A survivor brought to nothing goes down: still shooting,
crawling, bleeding out over about a minute. Hold **E** on them for three
seconds to pick them up -- once somebody has started, the revive is theirs
and nobody else can take it over and reset the bar (the prompt says who is
on it). The third time in a life is death, and the dead
watch the living over the shoulder (click to switch who) until the next wave
begins, when everybody dead comes back in the safe room. Clearing a wave
picks up everybody still down. A first-aid cabinet heals and resets your
downs (three charges a wave each); ammunition crates refill everything, as
often as you like; barrels come back every wave.

**The holdout.** Anyone who joins while a wave is on waits in the bunker --
practice dummies, a board of what is out there, monitors -- and deploys with
the next wave (press **F** there to watch the survivors). Joining between
waves deploys at once.

**Anti-softlock.** An infected that no survivor has been able to see for
four minutes is removed, and one stuck out of sight is moved; a wave that
runs long hurries its stragglers on and brings any that are stuck somewhere
they can walk to the survivors from; and a wave still going after nine
minutes ends, so nobody unreachable can hold the server in one wave.

### The event worlds
The worlds below are *event worlds*: each is a server built the way Last
Light is -- one map holding four or more separate areas, one played at a
time, each with its own animated arrival sequence -- running a game mode of
its own. They share one engine (`app/game/worlds/arena.py`, the client half
in `static/js/game/arena.js`): rounds in three phases (the countdown, the
round, the results card) -- in the races, the murder mystery and the pirate
battle everybody stands still at their spawn through the countdown and goes
at **GO** (`FREEZE_COUNTDOWN`) -- a reel that lands on the next area when an area
has had its rounds, per-area and per-team spawns that move up as the front
moves, spectating for the fallen, a world's own kit, solids that switch on
and off, the bots' hooks and the sleeping rounds. Each world brings its own
badges (struck on a plate of its own), speech events, Bots Zone subtab,
persona tag and world-page thumbnails. `howto_readmes/event_worlds.txt`
walks through how one is put together; `python3 tools/eventtests.py <id>`
tests one (catalogue, client, geometry, a round of bots, sleeping) and
`python3 tools/shots.py <id> <area>` renders an area, its thumbnails or its
arrival scenes with the game's own renderer.

### Rail Rivals
A payload race for up to sixteen. The **Crimson Line** (red) and the
**Bluebird Express** (blue) each push an ore cart -- a little steam dinky with
a bucket of gold -- along their own track from the west yards to the far
terminus, and the first cart there wins (when the clock runs out, the one
further down its line). The two tracks cross in the middle of every area, so
every race comes to blows at the junction. Each area runs two races and the
companies swap tracks for the second; then the reel lands on another
railroad.

**The cart** rolls while somebody of its own company stands within ten units
of it and nobody of the other does: one pusher at walking pace, two a
quarter faster, three or more half as fast again. An enemy beside it stops it
dead (*contested*). Left alone for twelve seconds it rolls back -- never
behind the last depot it passed. Every depot passed moves the company's
spawns up the line.

**Brake levers** stand beside every track. Hold **E** at one by the other
company's track and their cart is locked for nine seconds -- unless one of
them gets to the same lever and holds E to release it; a lever cools down
after. **Coal**: hold E at a heap for a sack (you carry it on your back,
a little slower), and E by your own cart to stoke it: half as fast again for
ten seconds, stacking up to twenty-four.

**The railroads**, each with a twist:

* **Dustbowl Gulch** -- a gold town at the mouth of a red canyon at sundown:
  Main Street with the Gilded Spur saloon, the bank and the hotel (stairs to
  their roofs), the Bonanza Mine and its stamp mill, Boot Hill, a boxcar
  siding and a timber siding, the Devil's Gate arch and a lookout butte.
  *The signal*: hold the signal cabin on the junction tower, with nobody of
  theirs in it, for three seconds and the junction signal is set against
  the other company for twenty-two -- their cart stops short of the diamond.
* **Silverpine Pass** -- a snowbound summit: both lines cross a frozen
  finger lake on timber trestles (the ice, seven units down, is walkable --
  a footbridge, dock stairs and an ice-fishing camp), meet at the summit
  station and plow shed, and run through snow sheds (a solid uphill wall
  with firing slits, a roof to fight on, a stair up) to the Silver Crown
  Mine and its smelter, or the Timberline sawmill and lodge. *Snowdrifts*
  come down on the track ahead of a cart; it stops at one until its own
  company digs it out (hold E by it; two diggers dig twice as fast).
* **Redrock Mesa** -- banded sandstone at sunset: a T. rex in the Bone Pit,
  the lines crossing in a lantern-lit cavern under a mesa (stairs inside and
  out to the ranch on top), and a river gorge cutting the area in two. *The
  lift bridges*: each line crosses the gorge on a vertical-lift bridge, and
  the other company can winch it up from its cabin on the east bank (a bell,
  two seconds to get off the deck, then the deck rides up its towers). The
  cart waits at the bank until it comes down -- by itself after eighteen
  seconds, or when its own company winches it. Fall in the river and it
  takes you.
* **Lantern Deep** -- the lowest level of the mine: a cavern lit by lanterns,
  crystal seams and glowing mushrooms, timbered galleries, the miners' camp,
  St. Barbara's chapel, the Foundry and the Old Workings, with a lava chasm
  under the Devil's Bridge where the lines cross. *Firedamp*: every forty
  seconds or so a gas pocket at one of the warning boards hisses for six
  seconds, then goes up -- deadly at its heart, a bad burn at its edge.

The railroads built since run over rolling land -- the lines climb and drop
with it, the cart pitched on the grade -- and each brings a twist of its own
(`app/game/worlds/rail_twists.py`, drawn by `static/js/worlds/rail_rivals_lines.js`):

* **Golden Spike Summit** -- high noon on a sage-and-juniper pass, the last
  day of the race to finish the line: the end-of-track camps and the
  commissary, Rattlesnake Gulch and its two trestles, the climb to the
  saddle where the lines cross on the ceremony ground (the grandstand, the
  two engines nose to nose, the photographer's stand, the golden spike on
  its table), the Summit Ridge with its two cuts and the surveyors' tower,
  the termini and the Summit Hotel. *The railhead*: neither line is
  finished. Each has a gap on its trestle and another in its cut, graded
  and bare; a cart stops where its rails stop. Hold **E** at a stack for a
  rail (carried on the shoulder, a little slower) and at your railhead to
  lay it, six units at a time -- before your cart gets there, if you are
  smart. The other company can pull the last rail back up while your cart
  is not on it, and walk off with it.
* **Union Terminal** -- the city's great station at dusk. Both companies
  start in the freight yards (the freight house's loft is a perch), cross
  a streetcar street with its stalled tram and crossing gates, meet at the
  Grand Diamond under Union Tower, run the throat under two signal
  gantries and race into the train shed -- glass and iron over seven
  platforms and the waiting coaches -- to the buffer stops at the
  concourse and its clock. The city stands on two levels: Upper Town six
  up on its retaining wall (the plaza with its fountain and the Baron's
  statue, the Grand Hotel, the Exchange's colonnade, a grand stair down),
  Gasworks Hill four up across the line (the gasholder, the retort house
  and its chimney), the covered market and the cab rank in the low town
  between, the Union Canal and its towpath under the quays, a footbridge
  over the shed approach. *The signal*, as at Dustbowl Gulch: hold the cabin on top of
  Union Tower and the junction signal is set against the other company.
* **Thunder Junction** -- a prairie division point with a thunderstorm
  rolling in (rain round you, lightning, a twister walking the horizon,
  and now and then a strike on the tall grain elevator's rod). Both lines
  start by the engine house and its turntable or the grain elevators, climb
  over the west swell past a homesteader's sod house, windpump and storm
  cellar, and come down into the Bottoms, where they cross each other *and*
  the transcontinental main line at once: the Star Diamond, with the depot
  and its operator's bay on one side and TJ Tower on the other. Then over
  the east swell past the ice house and its icing dock to the town's two
  stations. The main line runs north through Deadman's Cut (the county road
  crosses it on a bridge) and south over Buffalo Creek on the Big Fill,
  with a culvert under it and a hobo jungle in the coulee. *The through
  freight*: every minute or so a long freight comes down the main line out
  of one portal and into the other. From the moment it sets off until its
  caboose has cleared, the crossing gates are down and the bells ringing:
  a cart short of the crossing waits at its stop board, and a cart already
  on it goes over if its company pushes it and is rolled back off it if
  not -- or if the other lot are on it. Anybody on the main line when it
  comes is under it. Hold **E** at a call box -- the telegraph in the depot's
  bay or the telephone by the tower -- to call the next freight down now.
* **Sidewinder Dunes** -- a borax line across a sea of sand at noon, a
  haboob walking the horizon and dust on the wind. The land is barchan dunes
  marching east: long walkable backs, steep slip faces, horns trailing
  downwind, and the lines cut through them and run on banks across the
  troughs. The Borax line starts at the borax works (the refinery and its
  stack, the evaporating vats, the cottonball heaps, the twenty-mule team at
  the dock), the Oasis line at the oasis halt (the spring under the palms,
  the caravanserai and its roof walk, the U.S. Camel Corps). Between them:
  the Sidewinder, the engine lost in the storm of '82, found in a hollow
  with the vultures over it; Dry Wells, a ghost town the dunes are burying
  from the west -- walk up the sand into the saloon's and the hotel's upper
  floors (the last customer is still at his table); the salt pan and its
  mirage; the Boneyard, a sea serpent's skeleton breaking out of the rock;
  the Desert Queen, a schooner stranded on the back of the Great Dune; and
  Furnace Springs, the old mission between the two stations. Sidewinder
  rattlesnakes loop across the sand. *Sand drifts*, as in Silverpine Pass:
  the wind lays a drift across the track ahead of a cart and its company
  digs it out.
* **Gusher Flats** -- an oil boomtown at sunset. The Discovery line starts
  at the tank farm (four company tanks in their berms, a stair up the first
  to its roof), the Sour Creek line at the refinery (stills over glowing
  fireboxes, the cracking tower's platforms, the flare stack burning). Main
  Street is a river of mud under strings of coloured lights: the red
  Gusher Hotel and its balcony, the Gazette, the lease office, two striped
  tent saloons, Doc Pettibone's medicine-show wagon and a tank wagon sunk
  to its hubs. Spindle Hill is a dome thick with derricks and the gilded
  discovery well on its crown; Sour Creek runs with oil sheen past the
  wildcatters' camp (its cable-tool rig's walking beam thumping) and a
  bubbling slick; pumpjacks nod all over the field, and a pipeline catwalk
  carries you over both lines. *The gushers*: six wells stand beside the
  tracks, three on each line's outer side. Every so often one blows out by
  itself -- six seconds of hissing and spitting oil, then a column of oil
  and fire, deadly at the wellhead and a burn round it -- and the oil it
  throws burns across its line for a while, holding any cart short of the
  flames. Hold **E** at a quiet well's valve to set it blowing (beside the
  other line, just ahead of their cart), or at a hissing one to shut it.
* **Pelican Wharf** -- a bright fishing town on a bay. The Shore line and
  the Cannery line leave their yards on the west bank of the Cut, a ship
  channel from the bay to the boatyard basin, and cross it at once on two
  red swing bridges; two tall footbridges carry people over when the
  bridges are open. The west bank is the harbour front: the Cut control
  house on the quay (cream and navy, a clock tower with a face to every
  quarter telling the real time, a cockerel on top), narrowboats moored
  along the promenade with flowers on their roofs and their stoves
  smoking, the harbour gardens climbing a knoll behind (the bandstand on
  top under strings of lights, rings of bedding plants, a floral clock and
  a pelican clipped out of box hedge), crazy golf with a turning windmill,
  a boating pond of swan pedalos, a row of tall painted harbour houses,
  the lifeboat station with its slipway and the coastguard's lookout,
  upturned boats as fishermen's sheds, a whelk stall, the cannery stores,
  nets drying and the kipper smokehouse. Over the Cut: the beach, the
  pleasure pier with a carousel turning on its end, the fishing piers, the
  fish market and the net lofts, Pelican Square round the pelican fountain,
  Cannery Row (the Pelican Brand Sardines works and the boatyard schooner),
  Chapel Hill's pastel cottages climbing to the chapel, a tower mill
  turning, washing lines and sheep, the Grand Pelican Hotel above Bayside,
  and a red-and-white lighthouse on the point sweeping its beam over the
  bay. Gulls wheel, pelicans sit on the pilings, sailboats tack across the
  bay. *Swing bridges*, as Redrock Mesa's lift bridges: both are worked
  from the control house, halfway between the lines -- hold **E** at the
  other company's wheel and their bridge swings open across the Cut (a
  bell, two seconds to get off it) while a tug steams through; their cart
  waits at the bank until it closes, by itself or when their own side gets
  to their wheel. Fall in and the harbour has you.
* **Longhorn Stockyards** -- a cow town at the end of the cattle trail,
  the sun going down gold over the red mesas. The Chisholm line and the
  Goodnight line leave their yards (the railroad's water tank on its legs,
  the cowhands' log bunkhouse) past the rodeo grounds -- a white-railed
  arena under two striped grandstands, the bucking chutes, the announcer's
  booth on stilts, a bronc bucking round with a cowboy hanging on -- and
  the trail crew's camp (chuckwagon, fire, tents, the remuda in its
  corral), cross at the diamond and run on over the cattle trail, a worn
  swathe of dirt from the gap in the north mesas to the gap in the south.
  Beside it: the stockyards, rows of pens full of milling longhorns under
  the Longhorn Arch (a pair of horns twenty units wide), a buyers' catwalk
  down the alley, chutes up into the stock cars on the siding and the
  Livestock Exchange with its clock; the auction barn and its sale ring;
  Boot Hill with its crosses, a dead tree and the vultures over it, the
  white church below; Main Street -- which is the trail -- with the Golden
  Steer saloon, the bank, the sheriff's office and jail, the general store,
  the barber's pole turning, the Drovers' Cottage, the livery and the
  smithy's forge, lanterns strung across the street; the emigrants' wagons
  drawn up in a ring; the branding pen; the cattle baron's teal mansion on
  its knoll; Cottonwood Creek with its mill wheel turning and the hide
  yard. *The stampede*, Thunder Junction's freight as a herd: every
  minute or so the herd breaks out of one gap and thunders down the trail
  and out of the other -- longhorns of every colour packed across the
  trail, drovers galloping at the flanks, dust boiling up behind -- and
  while it runs the stock gates swing across both lines and a cart short
  of the trail waits; anybody on the trail is trampled. Hold **E** at a
  corral gate -- the holding corral beside either crossing, the stockyard
  gate by the arch, the drovers' corral on Main Street -- to turn the herd
  loose now, on their cart if you time it.

**Badges** (struck on a horseshoe): Gold Rush (races won), Conductor (units
pushed), Saboteur (brakes pulled), Brakeman (brakes released), Stoker (coal
delivered), Lawman (raiders stopped by your cart), Photo Finish (won with
theirs nine tenths of the way), Signalman, Snowplow (snow or sand), Bridgekeeper, Canary
(out of a venting pocket in time), Spike Driver (rails laid), Claim Jumper
(their rails pulled up), Train Orders (a freight you called held their
cart), Beat the Freight (your cart over the crossing with the freight
coming), Trail Boss (a stampede you turned loose held their cart), Outrun
the Herd (your cart over the cattle trail with the herd coming), Wildcatter (a well you opened set their line alight), Roughneck
(a hissing well shut in time) and Four Lines (a race won on every
railroad).

**Bots** take a job for the race by persona and settings -- pusher, raider,
sniper on the water towers and decks, or a flexible hand who fetches coal
and works the twist -- and run errands to the end once they start one: a
lever ahead of the rival cart, the winch, the signal cabin, a drift, a heap.
The Bots Zone's **Rail Rivals** subtab sets how many push and raid, how keen
they are on the brakes, the coal and the twists, and how many always stay on
the cart.

### Prop Panic
Prop hunt for up to sixteen. Each round one team hides and the other seeks,
and the next round they swap, so in a place's two rounds everybody does both
(the **Dust Bunnies** and the **Feather Dusters**). The seekers win by
finding every hider before the clock runs out; one hider left standing wins
it for the hiders.

**Hiders** are props. Everyone starts as the place's humblest thing (a
flower pot, a toy block, a cereal box, a vase) and turns into anything in
the place by looking at it and pressing **E**; **R** gives a quarter turn.
The disguise is the place's own drawing of the thing, so a hider is exactly
as big as what it pretends to be: a teacup is hard to spot and breaks in a
hit or two, a wardrobe soaks shots. A hider sees itself from behind and its
name tag is hidden from the other team. The kit: a **taunt** (points --
more with a seeker close, three times as many for the last hider -- at the
price of a squeak, a honk or a kazoo), two **decoys** (a copy of your
disguise left behind; a seeker who shoots one is hurt) and a **scurry**
(three seconds at a sprint).

**Seekers** wait in the place's pen through the countdown, blindfolded and
stock still, then the door opens. The **popper** finds a hider in a few hits
and heals the seeker a little; a shot into a real prop is a wrong guess that
costs health. The **sniffer** makes the nearest hider squeak, once every
thirty seconds; the **glitter bomb** dusts everything where it lands and
shows who is not what they seem. In the last minute the house creaks and
every hider still standing squeaks on its own.

**The places**, each with a twist:

* **Grandma's Cottage** -- two storeys of armchairs, teapots and grandfather
  clocks, the garage, the front and back gardens (greenhouse, shed, pond,
  treehouse, hen house, orchard, a gazebo and a pool). *Mittens*, Grandma's
  cat, wanders the house and stops to stare at anything that is not what it
  seems; a taunt beside her sends her off with a hiss.
* **Tinker's Toy Emporium** -- two floors round an atrium with a giant toy
  rocket, the plush mountain, the ball pit, the block castle, Tinker's
  workshop and the stockroom, upstairs the games, music, space and party
  rooms, and the town square outside with its carousel and fountain. *The
  power* goes every so often: the lights flicker, then darkness and the
  seekers' torches.
* **MegaMart** -- seven aisles stocked to the ceiling, the produce hall, the
  bakery, the freezers, the checkouts, the warehouse and its forklift, the
  garden centre and a car park full of trolleys. *Flash sales*: the tannoy
  announces a sale on one kind of thing, and six seconds later everything of
  that kind has a price tag over it -- change, or be priced.
* **The Museum After Dark** -- a T. rex under a glass lantern in the great
  hall, the Egyptian room with its pyramid, the armoury and its castle, the
  fossil hall, the space gallery, the gift shop and the cafe downstairs; the
  sculpture hall, the vase room, the library, the portrait gallery (its
  balcony over the T. rex), the art gallery, the clock room and the gem vault
  upstairs; the plaza, the hedge maze and the dinosaur lawn outside. *The
  searchlight*: the night watchman's beam sweeps the great hall, and
  anything that moves in it sets off the alarm.

**Badges** (struck on a carnival mask): House Rules (rounds won), Still Life
(rounds survived hiding), Eagle Eye (hiders found), Show-Off (taunts),
Daredevil (a taunt with a seeker close enough to touch), Decoy Duck (seekers
fooled), Last Prop Standing, Clean Sweep (every hider found with a minute to
spare), Master of Disguise, Cat Whisperer, Night Owl, Bargain Hunter, Alarm
Bells (a find the searchlight gave away) and Every Room (a round won in every
place).

**A place built since** the first twelve brings its things to hide as and its
twist in files of its own. Its module adds its kinds to the catalogue
(`catalogue.extend`, checked as they go in), and a prop stood with `live=True`
is one the twist can pick up, move or wake: the client draws it where the rules
say it stands, and it collides there. Its twist is a class made from
`app/game/worlds/prop_twists.py` -- a clock (quiet, a warning, the thing itself)
or something always about, with hooks for every moment that can matter to it and
helpers that show a hider up, put somebody somewhere, throw them, carry them off,
turn them to stone, grow them or put a thing in their hand without the server,
the player's browser and the bots' brains ever disagreeing about where anybody
is. Its script registers how all that looks (`PPTwists.register`).

**Bots** hide by persona and settings -- still as a statue, a taunter who
loves an audience, or a runner who moves on when the coast is clear -- pick
a disguise that belongs in the room and fits the spot, give it a turn to
sit right, drop decoys, dodge a flash sale and scurry when rumbled (the
nervy ones bolt when a seeker brushes past). Seeking, they play like a team
of people rather than a herd: each takes a room nobody else is on and tours
it -- a few steps in, a look about, a shot at what looks off -- before
moving on, gives way to a teammate already working a spot, and calls it
(*ill check the kitchen*, *clear*); a noise brings one or two of them, not
everybody; anything that seemed to move is walked up to, circled and
tested. A sweeper shoots first and runs to every noise, a methodical seeker
takes its time, a sniffer works the sniffer, and the jumpy hop about. The
Bots Zone's **Prop Panic** subtab sets how still they
keep, how well they hide, how often they taunt, drop decoys, guess and sniff,
how sharp their eyes are and how hard they play each place's twist.

### Calamity Coast
*Hidden -- switched off with the other hidden worlds; this is how it played.*
Disaster survival for up to sixteen, in two rescue teams -- the
**Lifeguards** and the **Rangers**. Nobody can hurt anybody: the town does
all the hurting. A round is three disasters, one after another, the third
always the big one (a quarter worse and a little longer).

**The calm** before each disaster names it, with a hint (*"Get above the
second terrace!"*), and lasts sixteen seconds; the siren sounds for the last
seven and the sky starts to turn. In the calm, **supply crates** parachute
in (walk over one: a **life ring** floats you in water, a **hard hat**
stops one hit from above, a **raincoat** keeps the cold and the hail off,
**running shoes** make you quick for twenty-five seconds -- what drops leans
towards what is coming), and two or three **townsfolk** are stranded in the
worst places, waving for help. Hold **E** by one to put them over your
shoulders (you walk slower) and carry them to the **EVAC** point, a helipad,
for fifteen points of your own; a disaster that reaches them first takes
them.

**The disaster** then hits for most of a minute. Everyone still standing
when it passes scores ten for their team; the fallen watch, and come back at
the next calm. A roof is anything solid over your head; *in the lee* of a
wall is out of the wind. The disasters are all made of the same few parts --
water or lava **rising** to a height (below it you drown or burn), things
**falling** on warning circles and landing on the first thing they hit,
**gusts** that shove anyone in the open, a **tornado** walking a path, a
**cold** meter that fills in the open and empties indoors or by a fire,
**hail** on anyone not under a roof, a **quake** that brings parts of the
town down, an **avalanche** or **rockslide** sweeping its lanes, a **fire**
spreading from house to house and **sinkholes** cracking open under
whoever is standing there -- so that every town has four of its own:

* **Port Sunny** -- a seaside town on four terraces above the harbour, with
  a lighthouse, the coastguard tower, the church belfry, the water tower, a
  breakwater and two helipads. *Tsunami* (above the second terrace or
  drown), *lightning storm* (strikes on anyone in the open), *meteor shower*
  and a *tornado* down the high street throwing debris.
* **Summit Village** -- a ski village up a mountainside: the lodge and its
  fireplace, campfires and a hot spring, a rope bridge over the gorge, the
  mine and its scaffold, a frozen lake, avalanche fences, and a cable car to
  the peak, its station, the observatory and the helipad. *Avalanche* (five
  lanes down the slope; get behind something), *blizzard* (cold and wind:
  inside or by a fire), *earthquake* (the rope bridge and the scaffold give
  way) and *rockslide*.
* **Palm Key** -- a resort under a smoking volcano: the temple in the
  jungle, the hotel (an outside stair to its roof), bungalows on stilts, the
  beach, a pier and a seaplane. *Eruption* (lava down the north side and
  lava bombs), *hurricane* (gale-force gusts and coconuts), *tsunami* and
  *sinkholes* opening in the lawns.
* **Old Town** -- a river town of timbered houses round the market square,
  the cathedral under scaffolding, the town hall and its clock tower, the
  inn, the bakery, the smithy and the mill, a stone bridge and an old wooden
  one, and the castle on its hill with the helipad in the bailey.
  *Earthquake* (the old bridge, the scaffolding and the castle walk come
  down), *the great fire* (house to house; keep to the squares and the
  river), *flood* (up the castle hill) and a *hailstorm*.

**Badges** (struck on a life ring): Storm Chasers (rounds won), Still
Standing (disasters survived), High Water, Eye of the Storm, Cold Feet, On
Shaky Ground and Firewalker (each kind of disaster survived), Not a Scratch
(a disaster without losing any health), Last One Standing, Lightning Rod (a
strike taken on a hard hat), Lifesaver (rescues), Hero of the Hour (three
rescues in a round), Supply Run (crates) and Every Town (a round won in
every town).

**Bots** read the coming disaster and head for the right kind of place --
the high ground for water, a roof for anything falling, the open squares for
a quake, a fire in a blizzard -- spreading out rather than piling into one
spot, dodge the warning circles and run from the funnel, are carried by the
gales and the floods like anyone else, and by persona take a job for the
calm: rescuers fetch the stranded, scavengers race for the crates. They
shout it all in quick chat (*high ground!*, *incoming*, *got one, cover
me*). The Bots Zone's **Calamity Coast** subtab sets how many rescue and how
many scavenge, how brave a rescuer is mid-disaster, how sharp their dodging
is, and the callouts.

### Whodunit
A murder mystery for up to sixteen. Everybody arrives a guest, and at the
start of every case the roles are dealt in secret: one **murderer** (two in
a big party, who know each other), one **detective** (or two), and
everybody else **innocent**. Nobody is told who anybody else is.

**The murderer** wins by leaving nobody else standing. The knife stays out
of sight until it is drawn (**1**) -- and a guest holding a knife *is* the
murderer, so the moment matters. One stab kills; **R** throws it across a
room, on a cooldown, and it sticks where it lands. A murderer who picks up
a clue burns it.

**The detective** wins, with every innocent, by shooting the murderer: one
revolver, one shot, a slow reload. Shoot anybody else and the detective is
**disgraced** on the spot -- out of the case, the revolver left on the floor
for any innocent brave enough to pick it up and finish the job as the
**hero**. Every guest can see who carries the revolver -- except a
murderer, who never sees it, in a hand or on the floor (it hears it clatter
down, no more): the only way a murderer learns who is armed is to see it
fired.

**The innocents** win by living out the clock (or seeing the murderer shot).
**Clues** turn up round the place -- a sealed letter, a bloody glove, a
pocket watch, a torn photograph, a brass key -- each with a beam of light to
find it by, and every one an innocent or the detective picks up goes in the
shared **case file** along the top of the screen. Enough clues and the file
gives up a **hint**, four in all, each sharper than the last: where the
murderer was *seen* a moment ago, their *trail* of glowing footprints, three
*suspects* (one of them the murderer), and a *glimpse* -- the murderer
stands out for a few seconds. The kill feed names the detective's shots but
never the murderer's, and the dead talk only to the dead.

Each place has a twist that comes and goes through the case, with a
warning first:

* **Blackwood Manor** -- a country house on a stormy night: the grand hall
  and its stair, the library and its secret door, the drawing room, the
  billiard room, the conservatory, the bedrooms upstairs, the wine cellar
  and a tunnel from it to the chapel's crypt, the stables and a hedge maze.
  *The storm* puts the lights out, with lightning for a glimpse of who is
  where.
* **The Midnight Express** -- a sleeper train on the mountain line, the
  valley streaming past the windows: the observation car, two sleeping cars
  of compartments, the lounge, the dining car and its galley, the baggage
  car, the coal tender and a streamlined engine -- and the roof. *The
  tunnel*: pitch dark, and anybody still on the roof is swept off.
* **The Grand Meridian** -- a city hotel: the lobby under a glass atrium and
  its grand stair, the ballroom and its balcony, the bar, the switchboard,
  the kitchens, four guest rooms and the honeymoon suite, the roof garden
  under the neon sign and the water tower, and the fire escape down to the
  alley and the street. *The masquerade*: every guest in the same mask and
  cloak, and no names over anybody's head.
* **The SS Aurora** -- an ocean liner among the ice, five decks from the
  engine room to the bridge: the swimming bath, the staterooms, the dining
  saloon, the palm court and the grand staircase, the promenade, the boat
  deck with its funnels and lifeboats, and nothing but sea over the rail.
  *The fog*: you cannot see past arm's length.

**Badges** (struck on a magnifying glass): Case Closed (cases won, either
side), Cold Blooded (murders), In the Shadows (murders in the dark, the
tunnel, the masquerade or the fog), Knife Thrower (kills with a thrown
knife), No Witnesses (a murderer's win after four kills or more), Elementary
(murderers shot), Unlikely Hero (a murderer caught with a picked-up
revolver), Last Minute (caught with under ten seconds left), The Wrong Man
(an innocent shot as the detective -- it happens), Sharp Eyes (clues), Still
Breathing (cases lived through) and Every Scene (a case won in each of the
four places).

**Bots** play every role, and play it like guests rather than a herd. Each
innocent spends a case its own way, by persona: a sleuth after every clue in
the house, a collector, a buddy who sticks at one guest's shoulder (two to a
pair, never a crowd), a wallflower who keeps to a quiet room, a wanderer who
cannot keep still. They go room to room -- somewhere they have not been
lately and everybody else is not -- and stand about looking round at the
faces in it; each goes for a clue of its own, never one somebody nearer is
already after; a fresh body draws a curious one or two to look from a few
steps off before they want to be anywhere else, and the rest run -- away
from the danger, not past it, and not all to the same corner. They watch
who draws a knife, who was near whom, and what the hints say, and tell the
room (*its Sam!*, *Sam has a knife*, *im watching you Sam*) -- the bold keep
an eye on a suspect from across the room -- and a murderer named in front
of everybody protests (*not me!*). A detective weighs up its suspects,
shadows the doubtful from a distance and only fires when it is sure enough
-- and never through somebody else; at a body it looks, then searches the
rooms round it. One brave innocent at a time goes for a disgraced
detective's revolver. A murderer mingles, picks a victim who is alone (the
one it has seen fire the revolver, best of all, if it is not looking),
hangs back across the room while anybody is watching, and only draws the
knife at arm's length with nobody to see it -- bolder as the clock runs
down -- or throws it from across a room; it burns clues when it can, and
it runs from a gun it has seen. They use the stairs between floors and
decks like anyone else (and keep to the ones they can see the far end
of). The Bots Zone's
**Whodunit** subtab sets how sure a detective has to be before firing, how
sharp everybody's eyes are, how careful a murderer is about witnesses, how
often it throws, how brave an innocent is about the revolver, how much
they trust what they are told, and the callouts.


### Sky Sprint
An obstacle-course race for up to sixteen, in two teams -- the **Red
Rockets** and the **Blue Comets** -- on a course hung in the sky. Everybody
waits behind the gate on the start deck, held where they stand through the
countdown (nobody starts the race from the floor of the world); the gate
drops at **GO**, and the race is on: run the girders and the bridges, jump the gaps, ride the conveyors,
launch off the jump pads, bounce off the jelly, time the hammers, hop the
sweeping arms and the lasers, and get across the blinking tiles while they
are there -- and on the newer courses ride the turntables and the updrafts,
get flung by the bumpers, jump the balls, boulders, logs and snowballs
rolling at you, slip under the crushers between drops and through the
flame jets between bursts. Fall off (into the lava, the chocolate, the
grid, the river or the clouds) and you are back at the **last checkpoint
you reached**, not the start.

**The newest courses** add eight kinds of obstacle of their own. Climb into
a **cannon** and it fires you along an arc onto the next deck -- some
swivel, so time it. A **zipline** or a **slide** carries you down a cable
or a chute. **Swings, trapezes and lifts** -- a metronome, a chandelier, a
vine, a cloud, a bee -- dock on a clock and carry you across. A **portal**
takes you through, but some lie for part of every beat, and a lying one
sends you back. On a **colour floor** a colour is called and every tile of
the others drops out. **Punchers** shoot out of the walls after a little
pull-back you can see coming. **Ice** keeps your momentum, so steer early.
**Tides** -- water, honey, ectoplasm, rain -- rise and fall; wade across at
the low, or get washed back to your checkpoint. All of it runs on the same
clocks for everybody, bots included, and `tools/mapcheck.py` rides every
cannon, zipline, carrier and portal when it proves a course's route
(`app/game/worlds/sky_obstacles.py` holds the shared math).

**Machines** are kinds of obstacle that come as one piece each, for any
course to use or to bring one of its own: **movers** that really travel and
carry you (platforms, whales, falling feathers, jellies that bounce you),
**slats** of a floor that rise and fall in turn, **drawers** that slide out
of a wall as steps, **spouts** that throw you up, a **gaze** to stand stock
still under, **walls** that come at you with a hole to be in line with,
**orbs** in mid-air that fling you from one to the next (or magnets that
catch you, hold on, and throw you off when they turn), **currents** through
the air, **magnets** that push and pull on a beat, **strips** you run
straight up, **gliders** you take hold of and fly where you look, **memory
paths** that light once and then are dark, and **stamps**. Each is a class in
`app/game/worlds/sky_machines_stock.py` and its twin in
`static/js/worlds/sky_machines.js` -- where it is and what it does to a body,
worked out from the race's clocks -- so the server moves the bots, your
browser moves you and `tools/mapcheck.py` proves the course by the same sums.
The bots cross every one of them with a pilot of its own, and mapcheck flies
the same pilot from all through its cycle; `tools/eventtests.py sky_sprint`
asks the browser's scripts the same questions as the server's
(`tools/machinecheck.js`) and has a person's body repeat every step.

**Points** go to your team: one for every checkpoint you reach, three more
for the first racer to each one, and at the finish 12, 9, 7, 5, 4, 3, 2
and 1 by place. Once half the field is home a **hurry-up** gives the rest
25 seconds. The team with more when everybody is in (or the clock or the
hurry-up runs out) wins the race; two races on a course, then everybody
moves on.

**The bonk glove** is everybody's only kit -- a red boxing glove with a
white cuff and a blue rolled rim, a gold star on the back of the hand: a
shove, no damage, on a short cooldown. Bonk a rival off the course and that
is a **ring-out**, two more points. Home already, you can still swing it --
at rivals who are home too, for no points, a scuffle on the finish while the
rest come in (they land back on it). **Power-ups** turn up on their spots round the course: **spring
shoes** (higher jumps), a **feather** (you fall slowly), a **bubble**
(nothing bonks, knocks or zaps you) and a **rocket** (**E**: a dash the way
you are facing).

The hammers, sweepers, lasers, crushers, flame jets, rollers and wind run
on four clocks the server sends many times a second, so what you see swing
is what hits everybody -- bots included -- and all of it is solid, down to
the lollipop on the end of each Candy sweeper's arm (jump the stick near
the hub, or jump high for the candy). A tile about to blink out flashes red
first, and its ghost stays where it was; a tile never comes back on top of
anybody. A crusher's eyes light before it drops, embers glow in a grate
before it fires, and a roller is let go in a puff of dust (a gold orb in a
burst of coins). Each course has its own twist, with a warning first:

* **The Foundry** -- an ironworks over a lake of molten iron: I-beams and
  conveyors, the hammer hall, piston steps, the gear room and its sweeping
  arm, crane girders, crumbling grates and two blast pads up the great
  chimney to the finish. *Reverse*: the conveyors run backwards and the
  hammers swing faster.
* **Candy Clouds** -- a sweet shop in the sky over a chocolate river:
  gumdrop stepping stones, jelly that bounces you, taffy that holds you,
  biscuit bridges that crumble, lollipop sweepers, marshmallow towers and
  the cake at the top. *Sugar rush*: everybody runs faster and jumps
  higher.
* **Neon Grid** -- a synthwave city at night: speed strips down the
  highway, beat tiles that blink to the music, sweeping lasers, spinning
  neon bars and a stack of pads to the rooftop finish. *The drop*: the beat
  doubles and the lasers sweep faster.
* **Jade Temple** -- floating islands round a mountain temple: rope bridges
  in the wind, the spinning bamboo, cloud platforms that drift in and out,
  lotus pads and the temple bell at the top. *Typhoon*: a gale blows across
  every bridge without a break.
* **Pinball Palace** -- a pinball table in the stars, and you are the ball:
  the plunger lane and its pad, a field of bumpers that fling you, the
  flipper sweeping the lane, drop targets, the spinner, the jackpot lane's
  rolling balls and the kicker up to the backglass. *Multiball*: the balls
  come twice as often and the bumpers hit harder.
* **Clockwork Tower** -- inside a great clock at dusk: gears that turn under
  you, pendulums swinging across the walks, the escapement's cogs, the
  clock's own hands sweeping its dial, the hammers of the chime room and
  the mainspring's pads up to the great bell. *Midnight*: the clockwork runs
  nearly twice as fast.
* **Balloon Fiesta** -- hot-air balloons over a canyon at sunrise: basket to
  basket, the burners' updrafts lifting you to the next, rope bridges in the
  gusts and a basket full of flame jets, up to the grand balloon's crown.
  *Full burn*: the burners roar and lift harder.
* **Luna-7** -- a base on the Moon, the Earth hanging in the sky: the laser
  corridor, crater rims you float between in low gravity, the radar's
  sweeping boom, the rover track and its tank, the gantry and the rocket at
  the end. *Gravity off*: everybody floats, everywhere.
* **Sun Temple** -- a golden step-temple floating over the jungle: crusher
  heads on the causeway, boulders bounding down the serpent stair, the
  crumbling bridge, the hall where the serpents breathe fire, the turning
  sun disc, the sanctum's crushers and the great stair up to the sun altar.
  *Eclipse*: the sun goes out and the temple wakes -- the crushers and the
  boulders come faster.
* **Dragon's Roost** -- a spire of purple rock at dusk, a dragon asleep
  round its summit: the bone bridge's fire vents, in through the skull, gold
  orbs rolling across the hoard, crumbling gold, two lava thermals, the
  dragon's sweeping tail, the breath ledge's vents and a pad up onto the
  roost. *The dragon wakes*: every vent fires twice as often.
* **Timber Falls** -- an autumn gorge on timber trestles: spinning logs that
  try to roll you off, the flume run against the current with logs riding
  it at you, the sawmill's saws, logs tumbling off the loggers' landing,
  crumbling stumps and the spray stairs up beside the great falls. *Flash
  flood*: the flume and the logs run nearly twice as hard.
* **Snowball Summit** -- a ski mountain: giant snowballs down the slope in
  three lanes, ice floes that sink under you, the wind ridge's gusts, the
  rink's two turning discs, the crevasse's falling blocks of ice and two
  snow cannons up to the summit cross. *Avalanche*: the snowballs come twice
  as often.
* **Airship Armada** -- the Royal Sky Fleet at anchor over the clouds: the
  cargo swing off the first ship, the rigging, a zipline down to the frigate
  and her bow chaser -- a swivel cannon that fires you across to the
  flagship (time it, or meet the clouds) -- and the lift. *Broadside*: the
  Black Squadron opens fire and cannonballs roll across the decks.
* **Music Box Symphony** -- a music box the size of a cathedral, open in the
  twilight: the notes off the sheet music, a three-octave keyboard with the
  piano's hammers punching across it, the metronome that swings you over the
  top, the turning cylinder over a deep pit, the jewel tray, the note floor
  (stand on the note that is called, or drop), the ballerina's turning stage
  and the drums up to the bandstand. *Crescendo*: the orchestra races and the
  hammers come faster.
* **Spook Spire** -- a haunted tower in the clouds at midnight: the
  graveyard's pumpkins, coffin lids punching across the crypt, the vault the
  ectoplasm rises through, ghosts round the balconies, a mirror gallery where
  not every mirror tells the truth, and the witch's cauldron that fires you
  up to the belfry. *The witching hour*: ghosts on the bridges, and the
  mirrors lie.
* **Aurora Ice Palace** -- an ice queen's palace under the northern lights:
  crystal steps up a frozen waterfall, the ballroom's polished ice round the
  turning sculptures (mind the holes), chandeliers to swing the great hall
  on, the luge round the crystal tower and black ice up to the throne, with
  a penguin orchestra in the gallery and a yeti asleep under the floor.
  *Deep freeze*: the queen breathes and every floor turns to ice.
* **Honeycomb Meadow** -- a summer meadow under a giant beehive: daisies and
  the great bloom that bounces you, the comb floor where only the cell the
  queen's lamp calls stays up, the honey vat to wade between its rises and
  the bee taxi up to the queen's chamber. *The swarm*: bees everywhere --
  jump them.
* **Game Night** -- a games table spread across the evening sky: the domino
  stair, rooks charging across the chessboard, snakes and ladders (take the
  ladder square, not the snake), the spinner's arrow, the dice cup that
  throws you onto the castle of cards, and the King of Hearts at the finish.
  *The dice roll*: dice come tumbling across the board.
* **The Giant's Beanstalk** -- from Jack's garden to the giant's castle on
  the clouds: round the stalk on its leaves, a vine swing, a pea pod that
  flicks you into the clouds, his boots kicking out of their rack, his chair
  and his table (a rolling pea, a fork coming down) and the golden goose,
  who lays a golden egg for every racer home. *Fee-fi-fo-fum*: the giant
  wakes and his boots stomp down out of the sky.
* **The Weatherworks** -- the factory in the clouds where the weather is
  made: cloud puffs and a cloud lift up to the rain hall, the rain tank to
  wade between fillings, the frost room's ice round its drains, the weather
  tower and the rainbow slide down to the sun machine. *The storm*: hail
  rolls across the decks.

**Badges** (struck on a cloud): Sky High (races won), Over the Line
(finishes), First Across (first place), Podium (top three), Waypoints
(checkpoints), Trailblazer (first to a checkpoint), Flawless (a finish
without a fall), Bonk! (bonks), Ring Out (rivals bonked off), Power Up
(power-ups), Rocketeer (rockets lit) and Every Course (a race won on each of
the twenty).

**Bots** race the same course by the same rules: each course carries its
line, marked mark by mark (walk, jump or pad), and a bot follows it --
waiting at a mark for the hammer to pass, the arm to come round, the tile to
come back, the crusher to lift, the flames to die down, the ball to roll by
or the crumbled bridge to rebuild, then going, hopping the arms, beams and
rollers as they arrive. On the newest courses they step into a cannon when
it is aimed at the next mark, wait at the dock for the swing or the lift,
wait for a portal that will stay truthful, cross a colour floor only when it
will stay whole (and run for the called colour if they are caught), wait
for the punch lane to clear, slide on the ice like anybody and wade a tide
at the low. They lean into the wind, ride the belts, pads, turntables and
updrafts,
detour for a power-up, light a rocket on a long straight, bonk a rival near
an edge, and now and then misjudge a jump (the less skilled, more often) and
go back to their checkpoint like anybody. Home, they do not stand in a heap
on the finish: each finds a spot of its own and does what its persona
would -- watches the racers still coming, cheers its team in from the edge
(*come on Sam*, *GO GO GO*) and hops when one makes it, shows off with hops
and spins, squares up to a rival who is home too and bonks them off the
finish, or (a very few) runs the course backwards for fun and comes home
again. They shout it in quick chat (*bonk*, *outta my way*, *that hammer*,
*nooo*). The Bots Zone's **Sky
Sprint** subtab sets their skill, their patience at a hazard, how keen they
are to bonk, how far they will go for a power-up, and the callouts.


### Plunder Bay
A treasure haul for up to sixteen, in two pirate crews -- the **Scarlet
Corsairs** and the **Azure Buccaneers** -- whose galleons are moored at
either end of an island. Everybody starts aboard; at **GO** both crews go
ashore after the treasure, and every piece carried into your own ship's
**hold** (the hatch in the middle of the main deck) counts for your crew.
First to **300 doubloons**, or the richer crew when the five minutes are up,
wins the haul; then the crews sail on to another island.

**The treasure**: pouches of doubloons (2), gold bars (4) and jewels (6)
lying where they fell, coming back a while after they are taken; **chests**
(12), dug up where **X** marks the spot -- hold **E** on a live X -- with
a fresh X drawn somewhere else once one is dug; and, two minutes from the
end, the **cursed idol** (25), rising on its altar, and shining over
whoever carries it for everybody to chase. You carry one piece at a time:
walk over it to pick it up. A pouch, a bar or a jewel leaves your hands
free (a little slower); a chest or the idol takes **both hands** -- your
hotbar is put away until it goes -- and slows you right down. **R** tosses what you
carry where you look: a crewmate can catch it in the air (so can anybody
else), and treasure that lands on a hold's hatch is banked for that crew.
Whoever is cut down drops what they carry where they fall. A bold raider,
empty-handed in the other crew's hold, can hold **E** to steal a gold bar's
worth out of it -- if the crew coming back to life beside it lets them.

**Arms**: everybody fights with **their own hotbar** -- whatever weapons
they set on it -- against the other crew and against the island's own (the
redcoats and marines, the ghost crews, the kraken's tentacles), which take
a hit from anything: a blade,
a bullet, a rocket's blast. Your own crew's health shows under their names;
the other crew is only a name. Each ship has two deck **cannons**: stand at one of your own and a ring shows where
the shell would land, where you are looking within its arc; **E** fires it.
The shell lands a moment later, knocks everybody away and the treasure out
of their hands. Wading slows you, deeper water more.

Each island has its own twist, with a warning first:

Every island's ground -- turf, beach sand, wet sand, the seabed under the
water, trails and the black sand of Doubloon Isle -- has the classic
studded top, the same as the floors everywhere else.

* **Skull Cove** -- a horseshoe island round a lagoon under a rock shaped
  like a skull, a cave in its mouth and the idol in the cave: jungle, huts,
  lookout towers, a pirate camp, a rope bridge, a sandbar and a sunken
  sloop. *Low tide*: the sea falls in two steps, the lagoon floor is
  uncovered and treasure lies on it -- until the tide comes back and washes
  what is left away.
* **Coral Reef** -- an atoll of sandy islets on boardwalks over the
  shallows: stilt huts, giant clams with jewels in them, a lighthouse, and
  a great wreck run aground in the lagoon with the idol on its forecastle.
  *The kraken*: six tentacles rise round the wreck and slam down on whoever
  comes near (a ring shows where first); cut one down and it leaves a
  jewel.
* **Port Royale** -- a colonial harbour town: warehouses and cranes on the
  quays, a market square with its fountain, the tavern, the church, the
  governor's mansion and the fort on the hill with the idol in its yard and
  gold in its treasury. *The redcoats*: the garrison marches out on patrol
  and shoots any pirate it sees, carriers first; a downed redcoat drops his
  purse.
* **Doubloon Isle** -- a volcanic island of black sand: a river of lava
  with stone bridges over it, a moat round a stepped temple with the idol
  on top, the old gold mine, hot springs and jungle. The lava is death at
  any time. *The eruption*: lava bombs rain on the island (rings again) and
  the volcano spews gold all over it.
* **Whalebone Atoll** -- a ring of white sand round a turquoise lagoon and,
  lying across it, the bones of a whale bigger than any ship: its skull on
  the north shore, its spine a bridge of vertebrae over the lagoon, its ribs
  arching overhead, its flukes on the south strand; a whalers' station on
  either wing. *The maelstrom*: a whirlpool opens in the lagoon -- the
  current drags whoever is in the water round and in, its eye drowns them,
  and it throws the deep's treasure up onto the beaches round it.
* **Thunderhead Rock** -- black basalt under a purple sky: a sheer mesa
  with a lighthouse on top, a causeway of six-sided columns stepping down
  from its summit, a sea cave straight through its foot, a wreck broken in
  two on the strand and the wreckers' villages that put her there. *The
  storm*: lightning strikes again and again, and it seeks out metal --
  whoever is carrying gold is struck first (rings again).
* **Sulphur Springs** -- white travertine terraces brimming with turquoise
  pools climb to a ruined bathhouse; a great rainbow spring with a boardwalk
  across it, mud pots and fumaroles; a sulphur mine and powder works on
  either wing. *The geysers*: the springs blow in turn, throwing everybody
  on them into the air and the treasure out of their hands -- and throwing
  up treasure of their own.
* **Ghost Fleet Cove** -- a moonlit cove where a whole fleet went down:
  masts standing out of the black water, hulls rotting on the sand, the
  flagship sunk to her gunwales with the idol on her quarterdeck, a
  graveyard climbing to a crypt, drowned chapels and green lights drifting.
  *The ghosts*: the dead crews rise out of the wrecks and march their beats
  with pistols cocked, like redcoats; a skeleton cut down drops its purse.
* **Glowtide Lagoon** -- the blue hour over a lagoon that lights up wherever
  it is stirred: the stepped moon temple in the middle with causeways out
  to it, a mangrove boardwalk to a moon shrine, the pearl divers' stilt
  villages and a lantern festival on the strand. *Low tide*, in three
  steps: the lagoon drains and the treasure on its floor glows.
* **Frostfang Floe** -- the top of the world: a galleon frozen fast in the
  pack ice with the idol on her quarterdeck, breathing holes round her, a
  glacier of blue ice in three steps with a grotto in its foot, whalers'
  camps and penguins on the floes. *The frost kraken*: tougher tentacles
  burst up through the breathing holes and slam down on the ice.
* **Monsoon Bazaar** -- a canal port in the warm rain: the Company's white
  customs house and its clock tower, an avenue of shophouses down to a
  grand bazaar with the idol on its dais, humped bridges, dyers' yards,
  white stupas hung with prayer flags, tea gardens, a pagoda lighthouse,
  fishing piers with great cantilevered nets, and waterfalls pouring off
  the cliffs into the canals. *The marines*: the customs gong sounds and
  the Company's marines march their beats round the bazaar and over the
  bridge, shooting pirates on sight.
* **Jolly Roger Fair** -- the pirates' own funfair at dusk: a big top with
  the idol in the circus ring and a trapeze artist overhead, a midway of
  booths, a Ferris wheel and chair-o-planes on a terrace, a roller coaster
  along the cliffs under a great Jolly Roger, carousels, swinging galleons,
  helter-skelters, halls of mirrors, hedge mazes, a bandstand, and the
  boardwalk with its high strikers. *The fireworks*: somebody lights the
  barge in the bay and its whole show comes down on the fair -- rockets
  (rings again) and the prize gold with them.
* **Isla Rex** -- a lost world in the steam of a jungle afternoon: basalt
  cliffs with a waterfall pouring out in front of the Rex's bone-ringed
  lair, its river forking round the Altar of Teeth -- a stepped mesa with
  fangs at its corners and the idol on its crown -- and running out under
  the Fossil Arch; kapok lookouts, naturalists' camps, nests of giant eggs,
  sauropods browsing beyond the cliffs. *The T-Rex*: it bursts out through
  the falls and hunts along its trail, carriers first, running down whoever
  is close in the open -- the lookouts, the arch and the altar's crown are
  too high for it; bring it down and it coughs up what it swallowed.
* **Crab Cay** -- a coral cay at the golden hour: a rainforest plateau
  honeycombed with burrows, the Crab Road from pier to pier with crab
  fences, crab bridges and give-way signs, the Crab King's Shell -- a spiral
  shell as big as a house with the idol inside -- crabbers' stilt villages,
  tide pools and a shelf of blowholes. *The crab tide*: the migration pours
  off the plateau and sweeps the island to the sea, nipping and slowing
  whoever is on the ground, snatching what they carry and carrying loose
  treasure seaward; anything a step up is out of its way.
* **Monkey King's Temple** -- a lost temple city at dawn, mist in the jungle
  and light coming through it in shafts: the temple-mountain in its jade
  moat, banyan roots pouring over its terraces and the golden Monkey King on
  the crown with the idol at his feet; his fallen head, the Gallery of a
  Thousand Monkeys, face towers and lotus tanks. *The monkeys*: the King's
  troop snatches the treasure -- out of a carrier's hands or off the ground
  -- and runs it up to its hiding places; hit one and it drops what it has.
* **Siren's Reef** -- black basalt columns at the end of a storm: a
  merchantman broken in two with the Pearl Throne in the gap, the headland
  lighthouse, the drowned sailors' chapel, a sea arch out to the Pulpit
  where a sailor stands lashed to a mast -- and in each of four coves a
  siren on her rock. *The sirens' song*: whoever hears one is charmed and
  dragged to her rock, to be taken under and leave their loot at her feet;
  the song goes in straight lines, so rock, the wreck and the chapel throw
  shadows of silence, and a siren struck dives.
* **Typhoon Stilts** -- a fishing village on stilts in a lagoon with a
  typhoon coming in: the Wind Shrine with its great gong, plank-and-tin
  houses, rail-less boardwalks, the market deck, washing, fish racks and
  sampans. *The typhoon*: a gust from a quarter called just before shoves
  everybody in the open off the boardwalks, tears chests out of hands and
  skitters loose treasure downwind; the houses and the stalls are the lee.
* **Starfall Key** -- an island a star fell on, at night: a terraced crater
  round a black lake, the star on its islet still glowing in its cracks,
  the observatory on the rim, a henge, the star-miners' camps; the aurora is
  out and a comet hangs over the sea. *The meteor shower*: shooting stars
  come down in rings on whoever is in the open, each leaving a lump of
  star-gold -- treasure only while it is hot; left lying it cools into rock.
* **Waterspout Shoals** -- turquoise shoals at hazy noon ringed by
  thunderheads: the salvagers' platform at the lip of a blue hole with its
  derrick and diving bell, a capsized sloop you can climb into, a ship's
  stern made into a house among the mangroves; almost all of it is wading
  water. *The waterspouts*: funnels wander over the shoals, dragging at
  everybody near, flinging whoever they reach (and what they carry),
  throwing treasure about and bringing more up off the bottom; a cannonball
  through one breaks it.
* **Shipwright's Slip** -- a shipyard on launch day: sawdust terraces up the
  hill, the rope walk, the forge, bunting everywhere, and on the great slip
  down the middle the new hull on her cradle, dressed overall, the idol on
  the shipwrights' altar above her; the stands, the launch basin, the dry
  docks, the saluting battery. *The launch*: the mallets knock out the
  shores and she thunders down the slip -- whoever is on the ways is crushed
  and their treasure swept into the basin -- and the wave runs out over the
  low quays, knocking everybody off their feet; high ground is safe.

**Badges** (struck on a doubloon): Jolly Roger (hauls won), Plunderer
(doubloons banked), X Marks the Spot (chests dug up), Heavy Lifter (chests
banked), Cursed (the idol banked), Raider (raids), Swashbuckler (rival
pirates cut down up close), Dead Shot (rival pirates brought down from
range), Broadside (cannon hits), Good
Catch (catches), Old Salt (taking on the sea: sunken treasure, blows on the
kraken, redcoats, marines and ghosts downed, gold thrown up by the eruption,
the maelstrom, the geysers and the fireworks, the hoard the Rex coughs up,
the coins the crabs turn up, the loot knocked out of a thieving monkey, the
sirens struck silent, the chests the typhoon tears loose, star-gold picked up
while it is still hot, the treasure a waterspout throws about -- or the
waterspout itself, broken with a cannonball -- and the gold the launch sweeps
down the slip) and Every Port (a haul won on each of the twenty islands).

**Bots** are haulers, raiders or guards, and fight with their own hotbars
like everybody else. Haulers go for the best treasure
they can reach -- a live X, the idol, loot the twist brought -- without two
of them chasing the same piece, dig, and carry it home, tossing it to a
crewmate ahead of them when they are chased. Raiders hunt the other crew's
carriers (a chest or the idol from furthest off) and slip aboard to rob
their hold when it is not too well guarded. Guards stay by their ship,
repel boarders, go out to meet a crewmate being chased home, and man the
cannons, leading their target. Everybody steps out of a ring about to come
down, fights the tentacles, the redcoats and the ghosts, goes for the
sunken and erupted gold, keeps off the trench rims, and shouts it in quick chat
(*got a chest*, *cover me*, *raiders!*, *FIRE*, *yoink*). On the newer
islands they get up out of the Rex's reach and shoot it, climb out of the
crab tide, shoot the monkey running off with the gold, put rock between them
and a singing siren, get into the lee before a gust, dodge the meteor rings
and grab the star-gold while it is hot, keep clear of the waterspouts and
turn the cannons on them, and clear the ways when the launch is called. The
Bots Zone's **Plunder Bay** subtab sets how many haul, how many of the rest raid or
guard, how far they chase a carrier, how readily they fire the cannons, and
the callouts.

---

## Controls

| Key | Action |
| --- | --- |
| `W A S D` | Move |
| `Space` | Jump |
| `Shift` | Walk slowly |
| Mouse | Look; left button fires |
| Right mouse | Scope, or use the held item; anything else falls through to `E` |
| `1`–`5` | Hotbar slots |
| `R` | Reload |
| `E` | Interact (tycoon buttons, machines, plot claiming; in Last Light: revive, restock, first aid, the lure, and mash it to break a pin) |
| `F` | Last Light, in the holdout: watch the survivors |
| `G` | Toggle first / third person |
| `Y` | Chat &nbsp;&nbsp; `U` Team chat |
| `Tab` | Scoreboard |
| `Esc` | Pause menu → controls, display, quit |
| `` ` `` | **admin_system only:** take the [Admin Tools](#admin-tools) out, and put them away |

Every one of those keys is rebindable, from **Controls** in the pause menu:
click a key, press the one you want, and it takes effect immediately. A key
can only do one job, so taking it from something else leaves that action
unbound (and saying so, rather than showing a blank). `Esc` while a row is
listening cancels the rebind, and **Reset key bindings** puts the whole set
back without touching anything else.

**Key bindings and aim settings live on the account**, not in the browser:
sensitivity, field of view, invert-Y, raw input and every binding follow the
player to any machine they sign in from. The pause menu's other screen —
render scale, view distance, particles, names, volume — stays per-device,
because a phone and a gaming desktop have no business sharing a render scale.
The account copy is on the page before the first frame, `localStorage` shadows
it so a dropped connection never loses a binding, and the Controls header says
plainly whether the last change reached the account. That other screen also
holds **Interface → Modern HUD**, the same switch as the site's M button
([The modern interface](#the-modern-interface)), which is kept with the
account like the M.

Only what the player actually changed is stored, so a later change to a
default still reaches everybody who has never touched that particular row.
Everything posted back is validated server-side — unknown actions dropped, key
codes checked, numbers clamped to the range the sliders offer.

While the chat box is open every other binding is ignored so you can type
freely. **Double-click a name** in chat or on the scoreboard to open that
player's profile in a new tab.

**One `Esc` opens the pause menu**, and one closes it again. The browser owns
`Esc` while the pointer is locked — it eats the key and frees the mouse itself
— so the game reads the unlock as the key press rather than waiting for a
second one. Whether an unlock was `Esc` or a tab-away is settled a beat later
from the window's focus: still focused means `Esc` and pauses, focus gone means
the window went away and the round carries on. Resuming takes the mouse back
even though the browser refuses a fresh lock for about a second after `Esc`,
retrying until it lands and falling back to the "click to take the mouse back"
hint if it never does.

Loading a world takes the browser fullscreen and quitting hands it back exactly
as it was found. Alt-Tab, the Windows key and a click on another monitor
release the mouse without pausing the round — **only `Esc` pauses**. Quit
returns you to whichever page you launched from.

**One live game session per account.** Pressing Play in a second window pulls
the first one out of whatever it was in *before* the new connection is allowed
to join, so the same character can never be in two rounds at once. The web
server signals every host over a signed loopback control channel when it hands
out a join ticket, and the host the new socket lands on enforces the same rule
again locally, so a race between two windows pointed at the same world ends the
same way. The window that loses says so plainly rather than looking like a
dropped connection.

**The join ticket is compact.** It is signed by the web server and carried in
the game socket's URL, so it names what the avatar wears and holds by item id
(and the worn badge by id and level) rather than carrying their 3D models; the
host rebuilds the models from the same catalogue (`avatars.compact` /
`avatars.expand`). A full descriptor with a sculpted hat, wings and two event
weapons on the hotbar is past ten kilobytes, which once overran the host's
request-line limit, cut the ticket short and left the join hanging on "waiting
for the world".

---

## Architecture

```
main.py                    entry point: seeds the DB, starts the web server and
                           supervises one game-host process per world
app/
  config.py                ports, tunables, secrets
  security.py              PBKDF2 passwords, HMAC tickets, CSRF, input cleaning
  db.py                    SQLite (WAL) with a thread-local connection pool
  bootstrap.py             idempotent first-run seeding + catalogue sync
  webapp.py                routing, sessions, CSRF, websocket backend resolver
  console.py               the live terminal read-out (traffic, worlds, hosts)
  http/
    server.py              threaded HTTP/1.1 server + websocket reverse proxy
    router.py              Request/Response and the pattern router
    templating.py          a small compiling template engine
  models/
    catalog.py             THE item catalogue (hats, faces, clothing, weapons,
                           tiers and Unusual particle effects)
    users.py avatars.py inventory.py economy.py market.py worlds.py
    events.py              the weekly home-page spotlight rotation
  social/
    friends.py follows.py posts.py comments.py messages.py feed.py
  bots/                    the synthetic players (see "Bots" below)
    director.py            presence, world choice, sleeping rounds, the clock
    dormant.py             a sleeping round as a closed-form model
    personas.py            the tag catalogue and the traits tags produce
    factory.py             bot creation: names, personas, profiles, history
    chatter.py gamechat.py friends, wall comments, posts, DMs, in-game replies
    llm.py template.py     the language-model client and chat-template renderer
    prompts.py names.py    prompt builders and the fallback name generator
    config.py storage.py   every setting, and each bot's folder of logs
  views/                   one module per area of the site
  game/
    supervisor.py          spawns/restarts the per-world host processes
    host.py                a game host: accepts proxied websockets, runs ticks
    instance.py            the shared engine: players, movement validation,
                           hit detection, damage, chat, rounds, shuffle votes
    protocol.py            RFC 6455 websocket implementation
    registry.py            live host/instance stats for the website
    maps/                  builder.py + the four map generators
    bots/                  nav.py (nav grid, flow fields, A*), detour.py (the
                           grid with some of its doors shut, for one round),
                           brain.py (one bot's senses and choices), runner.py
                           (all bots in a round: detail levels, objectives,
                           chat)
    worlds/                capture_the_flag.py fortress_team2.py
                           burger_tycoon.py blackout_relay.py
static/
  js/engine/               WebGL renderer, geometry, textures, avatar rig,
                           particles, synthesised audio
  js/game/                 client, netcode, physics, HUD, settings
  js/ui/                   site behaviour, 3D thumbnails, per-page scripts
                           (modern.js: the modern interface)
  css/                     site.css (Web 1.0 chrome, light + dark palettes and
                           the phone layout) and game.css (HUD)
  css/modern/              the modern interface, one sheet per area (core,
                           pages, store, game, family, landing)
  img/                     the topbar logo and the favicon
templates/                 server-rendered pages
tools/                     dev server helper, bot client, test suites
```

### Static assets

Every `/static` URL is rendered with a `?v=` stamp taken from the file's mtime
and size, and a stamped URL is served with a year of `immutable` caching. A
bare `/static` URL revalidates on every request instead (the ETag makes that a
304 with no body). That split is the point: without it a browser holds an asset
for as long as its `max-age` says and never asks again, so a phone that already
had the previous `site.js` kept running it against freshly rendered HTML — new
markup, old handlers, and buttons that quietly did nothing on one device while
working on another.

The topbar logo (`static/img/logo.png`) is the brand artwork lifted off the
black background it was delivered on. Because that artwork was composited on
black, every edge pixel of it is `alpha * colour`: colour-keying the black
would have left the darkened ring the anti-aliasing baked in, and dropping
dark pixels would have eaten the navy outline the wordmark is drawn with. So
the backdrop was found by flooding in from the borders — which cannot reach
the dark navy inside the logo — and the whole edge band was un-matted against
the artwork it belongs to, taking alpha from how much of that colour survived
and colour from the artwork itself. It is delivered at 720px wide for a ~190px
slot, and the bar is sized by padding around it rather than by a fixed height.

**An area's own script.** A world's client scripts (`static/js/worlds/<world>.js`,
its `_rigs.js` and `_thumbs.js`) hold the areas it opened with. An area built
since brings everything the client needs for it in one script of its own,
`static/js/worlds/<world>/<area>.js`, named by the area's `script` in the world's
registry entry: its moving scenery (`Rigs.register`, every kind prefixed with the
area's id so two areas never clash), its arrival scene (`AreaIntro.register`),
its picture for the world page (`Thumbs.registerWorld`) and, in Last Light, what
its infected wear (`Zombies.wardrobe`), each section guarded so the script loads
anywhere. The Game View loads every area's script after the
world's own (`area_scripts()` in `app/models/worlds.py` adds them to
`game_scripts`, for Blackout Relay, Last Light and every event world alike); the
world page's locations gallery asks for an area's own script when it draws that
area's picture, so the page fetches only the pictures it shows. The tests
(`relaytests`, `lltests`, `eventtests`) and `tools/shots.py` read them the same
way.

**A map in files of its own.** The newest maps of every world bring *everything*
with them, in up to five files named after the map, and no shared file has to
change to add one but its line in `ORDER` (`app/models/areas/__init__.py`):

| File | Holds |
| --- | --- |
| `app/models/areas/<world>/<map>.py` | what the website and the bots' chat know: its name and blurb, its twist in words, its badges, its speech events and their stock lines |
| `app/game/maps/relay/`, `lastlight/` or `events/<world>/<map>.py` | the place itself |
| `app/game/worlds/area_rules/<world>/<map>.py` | the rules it brings: its twist, its obstacles, its creatures, and how bots play them |
| `static/js/worlds/<world>/<map>.js` | its moving scenery, sounds, arrival scene and world-page picture, and its twist as the Game View draws it |
| `tools/thumbstudio/sets/<world>/<map>.js` | its set for the thumbnail studio |

A map listed there whose files exist is in its world's rotation, its join shuffle,
its world page, its "won on every map" badge, its bots' talk and its tests; one
whose files are missing is simply not there yet. The twists plug into a registry
per world (`rail_twists.py`, `prop_twists.py`, `whodunit_twists.py`,
`sky_machines.py`, `plunder_twists.py`), each with a base class whose hooks do
nothing until a map overrides them. `howto_readmes/event_worlds.txt` has the
checklist.

**One map at a time.** `BLOCKHAVEN_ONLY_AREAS=<map>` builds only the maps it names,
standing where they stand on the whole map; `mapcheck.py --area`, `shots.py
<world> <map>` and the `--solo` modes of `relaytests.py`, `lltests.py` and
`eventtests.py` use it, so a map is checked in seconds rather than with its whole
world.

### Joining a server: the map shuffle

Load on a world card, Load and the instance Joins on a world page, the Joins
on the worlds list, the home page's Play, and a profile's *Now playing* Join
and favourites' Load all go through the join shuffle (`static/js/ui/shuffle.js`), as long
as the player is signed in. Each of these links carries `data-play`. Signed
out, they are plain links.

When the player presses one, the page posts to `/api/game/destination`. The
server picks the instance and the map that join will drop them into, the
same choice `/api/game/join` would make. It answers with:

- that instance and map
- how the round there stands
- the world's reel: its card and every map's picture
- a signed plan that holds for three minutes

While that request is in flight, the page plays a short slot-machine reel.
The reel starts on the server's own picture and spins through the maps. It
lands on the destination map, and its facts fill in: the map, the server,
the players and the round. Then the Game View opens with the plan. The join
honours the plan, so the player lands where the reel did. When there is no
round to join, a fresh one opens on that map.

The reel is styled for Modern and Classic, each in light and dark. Esc or
Cancel puts the stage back where it rose from. With reduced motion, the
spin becomes a brief fade.

The pictures are rendered offline by the thumbnail studio
(`tools/thumbstudio`; see its README). Each map is shot as a whole set built
round a moment of play. The studio packs the shots into
`static/img/thumbs/<world>/`, and every card, hero and gallery uses them. A
world or map without a picture falls back to its live diorama.

### Processes and ports

Everything the network sees is on **the two ports a browser tries by
itself** — 80 and 443. Internally:

```
browser ──HTTPS─▶ web server :443 (TLS terminated here)
        └─WSS───▶ web server ──raw TCP──▶ game host process (127.0.0.1:899x)
browser ──HTTP──▶ web server :80  ──301──▶ https://…
game host ─HTTP─▶ web server :80 /internal/… (loopback only)
Let's Encrypt ──▶ web server :80 /.well-known/acme-challenge/… (plain, by design)
```

TLS is terminated in the web server itself, in the connection's own thread
rather than in the accept loop, so a client that opens a socket and then says
nothing costs one thread instead of holding up every other connection. That
the site and the game share a listener is what makes `wss://` work with no
second port and no second certificate: the upgrade arrives already decrypted
on the same socket the pages came from.

The plain listener has three jobs once TLS is up. It redirects everything to
HTTPS, keeping the path and query. It answers `/.well-known/acme-challenge/`
itself, because HTTP-01 validation will not follow a redirect and there is no
certificate to redirect to the first time anyway. And it accepts `/internal/`
from the loopback, which is how the game hosts report in — they talk plain
HTTP to 127.0.0.1 and never leave the machine.

**Database connections are pooled.** A thread borrows a SQLite connection
when it first touches the database and a request hands it back once it is
answered, so a keep-alive socket waiting for its next request, or a websocket
proxied for as long as a player stays, holds no connection; a thread that ends
holding one has it taken back within seconds. At most 96 are open at once
(`db.MAX_OPEN`), because SQLite cannot really close a finished connection's
database file while any other connection in the process holds a lock on it --
it parks the descriptor for reuse -- so the descriptors it holds never fall
below the most connections ever open together. Connections owned for life by
every thread that had ever touched the database were what ran a long-running
server out of file descriptors ("unable to open database file", and then a
listener that could not accept). `main.py` also raises the process's soft
open-file limit to its hard limit (up to 65536) at start and says so if it is
still small; the console's web line shows the descriptors open (`fd`).

Cookies pick up `Secure` automatically as soon as TLS is listening, so the
session token cannot travel in clear. `Strict-Transport-Security` is opt-in
(`--hsts`): a browser that has seen it refuses plain HTTP for the whole
max-age, which is unpleasant if a certificate later lapses.

### HTTPS

There are two ways to have a certificate and the server takes either one
without being told which. Nothing needs a flag: `certs/` and
`/etc/letsencrypt/live/` are both searched on every start, and the name the
site answers to is read out of the certificate that wins, so `--domain` is a
convenience rather than a requirement.

**A. You already have one**, from your registrar or your host. Porkbun,
Namecheap, cPanel and ZeroSSL all hand out a zip; they all name the files
differently. Install it once:

```
python3 tools/install_cert.py ~/Downloads/example.com-ssl-bundle.zip
sudo ./run.sh
```

Copying the zip up to the server and installing it from where it landed works
the same way — `python3 tools/install_cert.py certs/mybundle.zip`. The archive
is read rather than moved, and leaving it in `certs/` afterwards does not
confuse the search: archives are skipped, so the certificate that gets served
is the installed one. It does still hold a copy of your private key, so delete
it once HTTPS is up.

The installer takes the zip, the folder it was unpacked into, or the files
themselves (`--cert`/`--key`). It works out which file is the certificate and
which is the private key by reading them rather than by their names — so
`public.key.pem`, which ships in most bundles and is not a private key, is not
mistaken for one — assembles the chain if the intermediates came in a separate
file, puts it leaf-first if the download did not, and refuses to install
anything expired, mismatched or issued for another name. The result lands in
`certs/` as `fullchain.pem` and `privkey.pem`, mode 600 on the key, with the
previous pair kept as `.1` so a bad renewal can be backed out.

**`certs/` is in `.gitignore` and must stay there.** A private key that has
ever been committed has to be reissued, even if the commit is deleted
afterwards.

**B. Let's Encrypt issues one here**, over port 80. The registrar does not
matter — only that the domain's A record points at the machine and that port
80 reaches it. Start the site, ask certbot while it runs, and restart:

```
sudo ./run.sh --domain example.com                  # :80 answers, no cert yet
sudo certbot certonly --webroot -w data/acme -d example.com
sudo ./run.sh                                       # now HTTPS on :443
```

The server serves the challenge from `data/acme` itself, so certbot needs no
web server of its own and renewals need nothing from you as long as port 80
stays open — the redirector answers `/.well-known/acme-challenge/` in plain
HTTP by design.

**When a browser still says "Not secure."** `./run.sh --tls-check` reads every
certificate it can find and says which one would be served, what each covers,
when it expires and why any of them were passed over. It binds nothing, so it
is safe to run against a live server:

```
$ ./run.sh --tls-check
Certificates found:
  certs/fullchain.pem
      source    bundle in certs
      covers    *.example.com, example.com
      expires   Dec 16 10:47:36 2026 GMT (88 days)
      chain     4 certificates
      verdict   usable

HTTPS will use certs/fullchain.pem
and the site will answer as https://example.com
```

The four things it catches are the four that are invisible until a visitor
hits them: a key that belongs to a different certificate, a chain that is
missing its intermediates or has them before the leaf (desktop browsers
paper over both by fetching the intermediate themselves — phones do not), a
certificate that has expired, and one that does not cover the name the site
is reached by. A wildcard is matched the way browsers match it, so
`*.example.com` covering `www` but not the apex is reported rather than
discovered in production.

`--self-signed` makes a throwaway certificate for local work, and `--no-https`
keeps the plain-HTTP behaviour.

**Privileges.** 80 and 443 need root to *bind*, not to serve. `run.sh`
re-runs itself under sudo when it has to, and then `--user` hands the server
back to the account that called sudo as soon as the sockets are open, so a bug
in a request handler is not a bug with root behind it. `--stay-root` turns that
off, and `--port 8972 --no-https` needs no privileges at all.

The web server validates your session, mints a short-lived HMAC-signed join
ticket containing your avatar, and then reverse-proxies the websocket byte for
byte into the world's host process. Each world therefore simulates on its own
CPU core, and a busy match cannot slow the website down. Hosts push a heartbeat
(instances, players, kills, visits) back to the web server every 2.5 seconds,
and the supervisor restarts any host that dies.

**Slow and quiet connections.** One thread ticks every round of a world, so
nothing on it may wait on a player's network. Sends are queued and a writer
thread per connection does the actual writing (`app/game/protocol.py`):
snapshots replace one still waiting rather than queue behind it, so a player
who hiccups gets the latest state rather than a backlog, and a connection that
stops reading altogether is let go once 4 MB or 15 seconds have piled up for
it -- without anybody else's game stopping while that happens. The host also
pings every connection at the websocket level every 10 seconds; the browser
answers those itself, so a player whose tab is in the background (where the
page's own pings are throttled to one a minute) is not dropped by the
45-second silence rule. `python3 tools/gametests.py stall` checks all of this
in-process, with no server running.

### Server authority

* **Noogets, items and inventory.** Clients send intents ("buy `hat_crown`"),
  never values. Prices come from the server-side catalogue, the Unusual roll
  happens on the server, and the charge plus the grant happen in one SQLite
  transaction with an append-only ledger.
* **Equipping.** Every slot change is checked against the inventory row's owner
  and the item's slot, so a forged request cannot wear something you do not
  own.
* **Movement.** The client simulates its own character for responsiveness, but
  the server caps distance per tick, rejects impossible climbs, snaps back
  players that never touch the ground, and its copy of your position is the one
  everybody else — and every hit test — sees.
* **Shooting.** Fire rate, ammunition, range, spread and line-of-sight are all
  resolved server-side from the server's own copy of the world.
* **Admin actions** run through exactly the same code paths (`economy.adjust`,
  `inventory.grant`) as normal play, so the dashboard cannot create state the
  game itself could not.

---

## Items, tiers and Unusuals

The catalogue lives in `app/models/catalog.py` and is mirrored into the
database on boot — adding a hat is one dict and a restart.

* **Normal** — yellow. Every item ships this way.
* **Unusual** — purple, with a permanent particle effect. Unusuals only come
  out of **crates** now (hats are no longer sold on the shelf): about 2% of
  hat pulls from the Blockhaven Hat Crate and 4% from an event crate. Each
  crate series has its own pool of effects, and events add their own: the
  Hallowed Harvest brought **Phantom Procession** (a ring of ghosts) and
  **Trick or Treat** (candy corn and wrapped sweets).

Effects render on the hat in every world and on every avatar preview across the
site. Each owned copy of an item is its own database row, so an Unusual is a
specific copy with a serial number — not a flag on an item type.

**How items are modelled.** Every hat, back item, crate, key and weapon is a
list of parts: a mesh, a centre, a size, a colour, and optionally a rotation,
material (`metal`, `glass`, `neon`), decal or alpha. Most meshes are
*sculpted* rather than boxes: `static/js/engine/shapes.js` builds lathed
crowns, bells and pumpkins, extruded stars, shields, wings, leaves and bats,
and swept tubes, all normalised to a unit box. `app/models/modeling.py`
mirrors their native sizes so `place()` can put a point on one shape at a
point on another (a horn's root on the skull). The items are authored in
`app/models/cosmetics.py`. A part with alpha `-1` is a **sticker**: only its
decal prints, which is how stencils, logos and emblems sit on a surface
without a visible card behind them.

**Hair** comes in thirteen styles built on skull-hugging shells (see
[Avatars](#avatars)), with a strand texture so it reads as hair rather than a
helmet.

## Crates, keys and events

Hats come out of **crates**. A crate and the **key** that opens it are both
ordinary items (500 Noogets each for the Blockhaven Hat Crate and its Crate
Key). Buying one puts it in your inventory, where crates and keys stack and
lead the "Everything" tab. Open one from the market's **Crate Hall** (the
stash bar's **Open now** appears whenever you hold a pair), or from the
inventory: click a **key**, carry it (it follows the cursor) to a crate it
opens, and click.

Opening is a full-screen show (`static/js/ui/crates.js`): the crate drops,
the key flies into the lock and turns, the crate rattles, the lid blows open
with a beam and a burst, and a reel of prizes spins past and hooks onto what
you won. It then shows the item turning on a stand, with **Wear it now** and
**Open another**. The result is rolled on the server before any of that
starts (`app/models/crates.py`, one transaction), and the reel is built
around it, so the show cannot change the outcome. Odds per grade and per
item are published in each crate's **What's inside?** panel.

* **Series** tie a crate to its key, loot, grade odds, Unusual chance and
  effects (`crates.SERIES`).
* **Events** are limited-time series. The first is the **Hallowed Harvest**
  (Oct 1 to Nov 8): the Hallowed Harvest Crate and the Hallowed Key, five
  cosmetics (Hexed Witch's Hat, Plague Doctor's Visage, Mummy's Wrappings,
  Boo the Tagalong Ghost, Nightwing Cloak), two Unusual effects, and two
  weapons:
  * **Hollow Harvester** (scythe). Every kill banks a soul, up to three.
    The next swing spends them all in a wider, longer reap that hits 16
    harder per soul and heals 9 per soul. A cold swing is a slow blade, so
    it rewards chaining kills, not opening fights.
  * **Jack-o'-Launcher**. Lobs pumpkins on a heavier arc than a rocket.
    Trick: they burst on whatever they hit and hurt every enemy nearby.
    Treat: the candy inside heals every teammate in the blast, the shooter
    included. It does no self-damage and gives no rocket jump.
  While an event runs the market leads with its hero (a countdown, the chase
  items, the Unusual tease) and an event aisle.
* **The archive.** Once an event is over, its crate, key and everything it
  held bar the hats stay on sale in its holiday's collection in the Crate
  Hall. Its weapons and held items also fill the **Event Armory**: their own
  aisle (and the end of the Gear aisle), newest event first, each card
  marked with its event and year. They cost a quarter more than they did
  while the event ran, rounded to a tidy 50 (`crates.ARMORY_PREMIUM`); the
  live event's own weapons keep their normal price. `crates.price_of` is
  the one price every shelf, the Crate Hall, search, `/api/catalog`, the
  till, the 40% sell-back and the bots read.
* **Bundles** (crate + key, five-packs) are priced under the singles.
* **The live drop feed** shows every opening; Unusual pulls also toast on the
  market and appear in the news ticker.
* **Admins** can **Drop A Crate** on any player (any series, any number, keys
  optional, with a note), and grant crates and keys from the item picker.
  The player gets a notification.
* **Bots** buy and open crates now and then at the same prices and odds.

Adding the next crate, key or event is mostly data. The full guide, with the
design rules for the opening, is
[`reference_images_to_start_with/CRATES_AND_KEYS.md`](reference_images_to_start_with/CRATES_AND_KEYS.md).
Set `BLOCKHAVEN_EVENTS=all` to keep every event running while you develop.

### Summoned helpers

The weapons that summon things (the Restless Dead, the Pecking Order's
chicks, the Clockwork Songbirds, Balloon Animals, the Gingerbread Brigade,
the Gravedigger's skeletons, the Admin Tools' Horde Horn) share one follower
AI in `app/game/gear.py`:

* **Following,** each one has a spot of its own round its owner: a loose fan
  trailing behind while they walk, a ring round them when they stop. Spots
  go round in the order the helpers already stand, so none has to cross the
  others, and a spot is always open floor the owner can see: never inside a
  wall, over a drop, on top of the owner or on another helper's spot.
* **Moving,** they keep their distance from each other and from people,
  turn at a limited rate so they curve rather than snap, and weave off a
  straight line on a smooth noise of their own (a stroll weaves more than a
  charge). Feelers turn them away from a wall before they bump it, low
  obstacles get hopped, and a blocked way is pathed round on the bots' nav
  grid. A straggler speeds up past a walk to catch up, and one left more
  than 110 studs behind, or stuck for four seconds well away from it, pops back beside its
  owner.
* **Fighting,** a pack takes a flank each round its target, fanning out from
  the side it came from, instead of piling onto one spot; the nearest enemy
  the rest aren't already on is the one picked. A ranged helper (a
  songbird) stands off at range and drifts round while it fires, and goes
  looking for a clear shot when a wall is in the way.
* **On screen,** the client eases each helper's heading round rather than
  snapping it to every update, leans small ones into their turns and tips
  them forward at a run.

`tools/geartests.py` has a followers group for all of this.

## Badges

Badges are 3D medals earned by playing. Each badge watches one stat (flags
captured, teammates revived, the best wave cleared, crates opened) and
**levels up** through Bronze, Silver, Gold, Platinum, Diamond and Mythic as
the count climbs. Every level adds metal and ornament: a rim, laurels,
ribbons and a gem, wings, then a crown and a ring of glowing beads.

* 9 for **Blackout Relay** (Flag Runner, Homeguard, Interceptor, Relay
  Frontline, Relay Champion, Bulwark, Overtime Clutch, Sudden Death,
  Cartographer -- a round won on every map of the rotation for its top rank),
  10 for
  **Last Light** (Holdout, Field Medic, Infected Slayer, Special Hunter, Tank
  Buster, Bomb Squad, Sharpshooter, Wave Breaker, Untouchable, Grand Tour),
  2 for crates and 1 for the Hallowed Harvest.
* The **profile** shows four. Hover one to see it turning on a stand (drag to
  turn it), with its one-line description, rank and progress.
* **Edit Profile → Badge showcase** lists every badge you have earned, with
  four slots for the profile.
* **Edit Avatar → Chest badge** pins one to your character's right chest. It
  shows everywhere your avatar does, in game included.
* Earning or levelling a badge sends a notification: a medal toast on the
  site, and in game a drop-in at the top of the screen plus a chat line.

Game hosts tally the stats and send them with the heartbeat, so a wave of
kills is one database write. How to add one:
[`howto_readmes/badge_creation_and_implimentation_and_ceration.txt`](howto_readmes/badge_creation_and_implimentation_and_ceration.txt).

## Avatars

Seven independently colourable body parts (head, torso, hips, both arms, both
legs), plus `face`, `hair`, `hat`, `shirt`, `pants`, `belt` and `back` cosmetic
slots and five **usable** hotbar slots. One rig drives the profile preview, the
editor, the market thumbnails and the game itself, so anything added to the
catalogue shows up everywhere at once.

**Held items.** A ranged weapon is aimed where its holder looks: the gun
arm points along the look and the weapon points exactly along it, level when
they look level, up or down with their look, so a player looking straight at
you is pointing the barrel at you. Two-handed, the trigger hand comes in to
just right of the chest's centre and the other hand reaches across to the
fore-end; when the look goes steeply up or down the arms ease out to run
parallel from the shoulders, so the hands never sink into the face or chest.
A melee weapon or a prop (a stick, a sword, a lantern) is carried lower in
front of the body instead, and empty hands hang at the sides and swing with
the walk.

**Colours come from the palette and nowhere else.** The Avatar Editor offers
the palette's swatches and no free colour picker, each part's pill names the
colour chosen ("Teal", "Hot pink") rather than a hex code, and the server
refuses any colour that is not one of the swatches (`catalog.PALETTE_HEX`), so
a hand-written request cannot get round it either. Edit Pet works the same
way, with one addition: a pet's own species colours, which **Reset** puts
back, are always allowed.

The **hips** are their own colour rather than borrowing the left leg's, which
is what they did before. Trousers still cover them exactly as they did, so the
colour is what shows when the trousers do not; an avatar saved before the hips
were colourable keeps the character it had, because a stored palette with no
hips entry falls back to its left leg on the way out.

**Hair** is the one cosmetic that has to fit the skull rather than sit on top
of it, and the two builds have different heads. So a style is authored in *head
units* — 1.0 is the head's own width, height and depth, the origin is the
middle of the head, +Z is the face — and the renderer scales it to whichever
head is wearing it. One style fits both builds with no per-type variant, and a
style added later needs no variant either. Thirteen ship, from a short crop
and a quiff to an afro, space buns, waves and a long bob, and anyone can wear
any of them.

A **belt** is a band round the waist with an optional buckle, so it is
described by colours and a width rather than by parts: the renderer sizes it
from whichever build is wearing it, the same way a shirt or a pair of trousers
is sized, which is what makes one belt fit both builds. It is drawn outside the
hips and rides the pelvis, so it sits over the trousers rather than instead of
them and turns and drops with the hips through the stride. `pouch` hangs two
pouches off the front of the band, `metal` and `glow` give the buckle its
material. Its market and inventory tiles draw the whole character but fit the
camera to the waist, which is what `frame` does in the thumbnail renderer.

Both builds are made the same way: rounded boxes rather than hard cubes — a
short neck, a tapered torso, softened limbs and feet — so a bare default
character has a silhouette instead of reading as a stack of blocks. The torso
segments overlap by more than their own bevels, which is what stops the joins
showing as grooves; the arms are rectangular in section rather than square
posts; and the head is wider than it is tall, sat down on the shoulders.

**Two body types** ship: `male`, the broader one, and `female`, the slighter
one — narrow shoulders, a real waist, hips back out to shoulder width and
slimmer, slightly longer limbs. The editor draws them as two buttons side by
side, each a figure at that build's proportions above its name.

**The female build has its own head**, in the same language as the male one —
a single rounded box, the same bevel in world units, the same flat face plate
— drawn to its own proportions: 1.34 across rather than 1.46, no wider than it
is deep, and slightly taller than it is wide (1.06:1 against 1.14:1), which is
most of what takes the blockiness out of it. Below 55% of its height the bake
pinches to 85% of its width, so the face narrows to a small round chin instead
of ending in the same square it started as.

That jaw is part of the head rather than a piece stuck under it: `roundedBox`
takes an optional taper and pinches the bake itself, so there is one surface,
one colour and one decal, with no seam across the chin. The pinch is confined
to the lower half, which leaves the crown — the part a hat actually sits on —
at full width. UVs stay on the undeformed grid, so a face decal still lands
square on the front and simply narrows with the surface it is printed on,
which is what a mouth on a tapered jaw should do; the normals are re-derived
from the pinch rather than estimated from the moved triangles, so the shading
across the jaw is exact.

The hat anchor at the top of the head, the eye height and the hitbox are
identical on both, which is what guarantees every hat, face, shirt, pair of
trousers and back item fits either with no per-type variant. Nothing in the
catalogue is tighter than 1.50 across, so every hat clears the narrower skull
too, and the face plate stays wide enough that the widest eyes in the
catalogue still sit on dead-flat, front-facing surface. Switching build in
the avatar editor never costs you an outfit. Cosmetics that colour the body —
shirt torsos and sleeves, trouser legs, cuffs and stripes — are driven from the
build's own measurements, so they follow whichever silhouette is in use.

**The female build walks differently.** On the male rig the limbs swing from a
trunk that stays put. On the female rig the pelvis is an animated part in its
own right: it slides across to sit over whichever leg is carrying the weight,
lifts on the side the swinging leg hangs from, and turns with the stride while
the shoulders turn against it. The feet track a little closer to the centre
line than the hips are wide and roll very slightly inwards; the arms swing less
and hang a touch further from the body; and the whole thing carries a smaller
vertical bounce. The idle is a held contrapposto that breathes rather than a
body swaying between two feet.

Every one of those is a small number on purpose. The gait was first authored
for a figure with a much wider hip than the build now uses, and at that size it
read as a catwalk rather than as walking; the pelvis channels are half what
they were, and the stance barely narrows at all, because these legs already
stand close together. Every field is an offset applied at build time, so
nothing about the geometry, the anchors or the hitbox moves and the same
animation runs safely on a character wearing anything in the catalogue.

`Avatar.pose` is a pure function of the animation state, so a character
changing state would otherwise snap from one pose to the next on a single
frame. Callers that can keep one object per character — the game client, for
every player it draws, and the live previews — run it through
`Avatar.smoothPose` instead. It is a cross-fade rather than a filter on the
output: while a change is in flight both states are evaluated at the live clock
and mixed over about a sixth of a second, so a steady walk or run comes through
exactly as authored — no lag, no damping — and only the crossing is smoothed.
Changing build resets it (`Avatar.resetPose`), because crossing between two
gaits on two different bodies is not a transition, it is a cut.

### Textures

Every texture in the project is drawn at runtime on a 2D canvas into one
2048×2048 atlas, so the platform ships without a single image asset. Cells
are painted on demand (a face when its wearer turns up, an area's signs when
the round gets there), and every paint is logged by cell, so a renderer sends
the GPU only the 128×128 cells painted since its last upload rather than the
whole 16 MB atlas each time. A decal
normally lands on a part's own +Z face in object space, which is what keeps a
face on the front of a head and a graphic on the front of a shirt however the
character turns.

A part can instead ask for the decal to be **wrapped**, and then it is printed
over the whole surface through the mesh's own UVs. That is what carries a
pattern all the way round a cone, a cap or a can rather than leaving it a
sticker on one side: the birthday cone's stars, the beanie's knit, the candy
stripes, the fur, the camo on a pair of trousers. Wrapped patterns are painted
on transparency rather than on a background, so the shader mixes them over the
part's own colour and one `knit` serves a blue beanie and a red one — an item
stays described by its colours. They also tile horizontally, because U runs
0..1 once around a mesh and anything crossing that edge has to be drawn again
on the other side or there is a seam down the back of the hat.

Garments name their cloth with `weave`, which is printed over the whole
garment — the sleeves and the legs too, not just the chest. A part carries one
decal, so on a shirt the segment a graphic is printed on keeps the graphic and
the rest of the shirt carries the weave.

## Pets

A pet is a little companion who follows her owner into every world: a chibi
girl about **half a player's height** (2.62 against 5.4), built in the same
rounded-block language as the avatar by her own rig,
`static/js/engine/pet.js`. Five ship on the market's **Pet Shop**
(`/market/pets`), one of each per account:

| Pet | Look | Signature |
| --- | --- | --- |
| **Fern** | the reference design: green bob, fringe, face-framing locks, green dress, black stockings | a sprout on her crown that perks up and wilts with her mood; she skips when happy |
| **Ember** | flame-red twin tails, hoodie, sneakers, a fang | tail tips that burn brighter as she gets fired up; she sneezes sparks |
| **Luna** | knee-length midnight hair, capelet, striped stockings | she floats instead of walking; a crescent in her hair glows |
| **Mochi** | a bunny hood, pompom tail, mary-janes | ears that perk, droop, twitch and flop over; she hops everywhere |
| **Pixel** | headphones, a tech dress, thigh boots | LED eyes, an antenna lit in her mood's colour, jet boots for catching up |

Every species shares one body -- big head, flared dress, stub arms, stockinged
legs -- so the **pet wardrobe** (hats, glasses & face, neckwear, pins, outfits,
back) fits all five; it is bought once and every pet you own can wear it.
Faces are pixel bitmaps laid on the face as tiny blocks rather than painted
textures, so eye colour is just a colour, blinks and glances animate, and no
atlas cell is spent however many pets are about.

**Edit Pet** (`/pet`, a button under *Edit my avatar* once you own a pet):
choose which pet follows you (or none), and give her a name, six colours
(hair, outfit, accent, eyes, legwear, skin), up to three of fourteen
**persona tags** and an outfit. Everything saves as it changes, and she
reacts to every change in the preview. The active pet rides in the avatar
descriptor, so she stands at her owner's side in the profile preview and in
every avatar thumbnail, with a nameplate whose tooltip shows her persona.

In a world, `static/js/game/pets.js` runs every pet on every client from what
the client already knows about her owner -- nothing about a pet goes over the
network. She perceives (moving, jumping, landing, hurt, healed, shooting,
scoring, dead, chatting; strangers, enemies, the horde, other pets), feels
(joy, energy, fear, anger, sadness, love, boredom, sleepiness, drifting back
to her persona's baseline), chooses a state (follow, catch up, settle, sit,
sleep, wander, play, greet, guard, hide, comfort, mourn, meet another pet)
and plays some fifty named actions on top. Persona tags are numbers, not
scripts -- Shy weighs hiding up and greeting down, Curious widens how far
she wanders, Sleepy shortens how long she waits before sitting down -- so
three tags make a character rather than three bolted-on behaviours. She
keeps a natural distance -- never settling nearer than 6 studs, most pets
7 to 10 back, further at a run -- steers round walls, hops up ledges, and
reappears at her owner's side when left far behind. She keeps out of the
line of fire while her owner is shooting (a shot in the last 2.5 seconds),
not whenever they happen to look her way with a gun in hand. *Show pets* in
the game settings turns them all off.

### The Pet Zone

**Pet Zone** (`/pet-zone`) is a virtual pet for the pets you own, and the tab
only appears once you own one (it replaced *People*; without a pet the page
sends you to the Pet Shop). It is her room -- wallpaper, rug and cushion in
her own colours, her bowl, her toy box, a window that shows the real time of
day and a shelf that gains a trophy at every bond milestone -- with a switcher
for your other pets and links to Edit Pet and the shop.

* **Four needs** -- fullness, happiness, energy, cleanliness, 0 to 100 --
  run down by the hour at rates her persona bends (Cheerful stays happy
  longer, Energetic tires and hungers faster, Clumsy gets grubby). Nothing
  runs in the background: a pet's needs are stored as they stood when last
  touched and worked out on every read (`app/models/pet_care.py`,
  `settle()`), so a pet nobody visits costs nothing.
* **Looking after her** is a big thumb-sized bar along the bottom: **pat**
  (or tap her; drag across her head to stroke it), **feed** (eight treats in a
  tray -- tap one or drag it to her mouth; every species has a favourite),
  **play** (toss a ball she chases down, a plushie she leaps for and cuddles,
  a feather wand she pounces on -- or drag the toy where it should land),
  **brush**, **tickle**, **cheer** and **nap** (the lights go down, she curls up
  on her cushion and wakes by herself when rested -- or when you wake her,
  a little cross if it was early). Each action has a short cooldown shown on
  its button; a stuffed, spotless, worn-out, wide-awake or sleeping pet says
  no, in her own way.
* **Who she is** shows: each persona tag loves some actions (more happiness,
  more bond) and dislikes others (Feisty would rather not be brushed, Shy
  hides from being cheered, Clumsy trips when tickled), and her idle moments
  follow her mood -- rubbing her tummy and begging at her bowl when hungry,
  nodding off on her feet, moping when sad, wandering over to the window or
  lounging on her cushion when all is well.
* **The bond** only grows: a point or three for every kindness (up to 60 a
  day), plus a **daily hello** that builds a streak, through nine milestones
  from *Just Met* to *Soulmates*.

The page is `templates/pet_zone.html` and `static/js/ui/pet_zone.js`, one
*directed* stage of the shared pet renderer (`PetStages` in
`static/js/ui/pets_shop.js`), so the room costs no second WebGL context.
Every action shows at once and is then corrected by `POST /api/pets/care`
(`{inv_id, action, item}`, CSRF-checked and limited to 60 a minute), whose
answer -- or refusal -- always carries her whole state; `GET
/api/pets/care?pet=` reads it. Rendering pauses on a hidden tab, and
prefers-reduced-motion calms the camera, the particles and the shakes.

## People on the maps

Everybody a map has standing about in it -- the drinkers on a pub's
verandah, a crowd cheering a regatta, campers round a fire, a swagman by
his billabong -- is a **mannequin**: one figure, drawn for every world by
`static/js/game/mannequin.js`. It is the avatar's own male build (the
rounded head on its short neck, the two-piece trunk, the hips, the softened
limbs and the feet, read from `static/js/engine/avatar.js` so it can never
drift from a player's size), faceless, and always in the mannequin's own
colours: tailor's beige for the head and arms, a brown top, charcoal
trousers and shoes -- the shop dummy a summoned helper is drawn as. Nobody
on a map has a face, a skin tone or an outfit of their own; what they are
doing is said with a hat, a little kit and how they stand and move.

* **Hats**: akubra, cork hat, cowboy, cap, sun visor, sun hat, bucket hat,
  beanie, headband, top hat, bowler, boater, hard hat, peaked cap (police,
  a ship's officer, a conductor), chef's toque, beret, bandana -- the
  catalogue's own shapes (`app/models/cosmetics.py`) with the trimmings
  left off, on the avatar's head.
* **Kit**: sunnies, a neckerchief, a scarf, an apron, a backpack, a swag, a
  satchel, a high-vis vest, a lanyard, a tie, an armband.
* **Props**: a schooner, a stubby, an enamel mug, a billy, a camera,
  binoculars, a phone, a shopping bag, a hand flag, a footy, a marshmallow
  on a stick. A prop is held in a level frame at the hand, so a glass stays
  upright as the arm swings and tips toward the face as it is drunk from.
* **Instruments**: a guitar, held where a straight arm from each shoulder
  lands on it -- the strumming hand over the sound hole, the other on the
  neck, moving from chord to chord.

**Poses.** The arms are one rigid piece each, as on the avatar, so a hand
is put somewhere by pointing the arm at it (`aimL` / `aimR`): a camera at
the eye, both hands on a boat's gunwales, a drink at the mouth. A bent knee
shows the leg in two, so a figure sits on a chair with its shins down or on
the ground with its legs out, and `sitK` blends sitting into standing, so
somebody gets up rather than snapping up -- the legs swing down only as fast
as the body rises, keeping the feet on the ground. `walk`, `run`, `idle`,
`cheer`, `clap`, `wave`, `sip` and `talk` give the motions everybody shares:
a stride that dips at the bottom of it so both feet stay down (stepped by
the ground covered, so feet never skate), a breath and a shift of weight, a
drink every few seconds on a beat of each drinker's own.

**Placing them.** A map gives each figure who stands somewhere a spot of
its own -- where, which way they face and what they are doing -- worked out
against what is built there: clear of doors, posts and telescopes, facing
what they are watching, and on terraced ground each on one terrace rather
than half over a step. Anything that moves through a scene is a pure
function of the wall clock (a boat's distance run is its speed integrated,
never speed times the clock), so it moves smoothly and every screen sees
the same thing.

Every world's people are drawn this way, on all six worlds' maps and the
hidden Calamity Coast's (its stranded townsfolk):

* **Rail Rivals.** Red Centre's pub drinkers with their schooners, the
  shopper stopping at the store window, the regatta's crews running their
  bottomless boats in step and wheeling them round at either end of the
  course (run where the creek bed is wide enough for that) and the crowd
  following the boats, campers round the fire (tea, a guitar, a
  marshmallow), the kids' footy (the drop punt, the leap for the mark), the
  tourists and the swagman; the Bayou's poler, its dance-hall band and
  two-step couples, the gazebo fiddler and the rocking-chair porch; Fire
  Mountain's paniolo spinning his lariat, the outrigger crew, the hula, the
  surfers and the ball game; the Highland pipers, the caber toss and the tug
  of war; the Night Market's dragon dance, wok cooks and opera; the Zigzag's
  horn-blowing monks and tea pickers; the brakeman on every caboose. The
  stampede's drovers and the rodeo bronc's rider sit their horses astride
  (`static/js/game/fauna.js`).
* **Blackout Relay.** Tomorrow's band and fairgoers, the Canopy zipline
  rider and the hammock researcher, Corniche's grandstand, pit crews and
  podium, the polder's cyclist and the boy with his finger in the dike, the
  peloton, the monks, the snake charmer, the torch cutters at the breakers.
* **Prop Panic.** The kitchen brigade and the diners, the market, the
  firehouse crews, the bowlers, the theatre's audience standing to applaud,
  the orbital hotel's guests floating in zero-G, Grandma in her rocker.
* **Whodunit.** The speakeasy's band and Charleston dancers, the opera's
  orchestra and ballet, the mariachis and the graveside vigil, the
  storyteller's circle and the Gnawa, the dinner party, the divers, the
  airship's crew, the coppers on a raid.
* **Plunder Bay.** The launch-day crowd and band at Shipwright's Slip and
  the yard's trades, the pirate band and the riders on every fairground
  ride, the redcoats (drawing only: the server still moves them), the divers
  and the astronomer.
* **Sky Sprint** and **Last Light.** The airship sailors and the admiral,
  the beekeeper, the skiers and skaters, the ice queen, the conductors, the
  witch on her broom, the giant; the jousting knights, the cave guide stuck
  in the lift, the ghostly waltzers, Captain Cosmo.

Each world keeps its own small helpers next to its people (`RelayFolk`,
`PPRigs.person`, the person in `whodunit_rigs.js`, `PBFolk`,
`SkySprintFolk`, `LastLightFolk`): the hats, props and instruments its trades
need, a stride stepped by the ground covered, a hand put on a point in the
world. A statue, a scarecrow, an animal, a ghost, a robot, the infected and
the players themselves are not people here; the arrival scenes and the
world-page pictures are drawings, and are left as they are.

    python3 tools/shots.py rail_rivals redcentre --cam="0,12,-52,0,8,-74.6,50"   # look at them

## Animals

The worlds' animals -- the sheep on the salt meadow, the longhorns in the
stockyard pens and the stampede, the horses, the goats on their ledges, the
zoo's elephants and giraffes, the crows on the scarecrow, the gulls, the
penguins -- are creatures rather than props, all drawn and driven by one
module, `static/js/game/fauna.js`.

**Bodies.** Every animal is built of blocks -- boxes and nothing rounder,
like everything else in the world. A four-legged animal is a jointed rig: a
barrel with its shoulders and haunches standing proud of it (a fleece of
woolly blocks on a sheep); two-bone legs of a thigh, a knee and a cannon on
a hoof, placed by inverse kinematics so hooves plant on the ground and lift
clear of it, knees bending forward and hocks back; a neck and a head of a
skull and a muzzle that look where the animal is looking; eyes that blink,
flat ears that flick, a jaw that chews, a tail that swishes, horns stepped
out of short blocks. Overlapping blocks never share a face, so nothing
shimmers where they meet. Kinds: sheep, goat, dairy cow, longhorn, bull, horse, pig, deer,
giraffe, elephant (trunk, fanning ears, tusks), lion, panda. A bird has an
arm and a hand to each wing that fold along its flank, primaries that
spread, a fanned tail, legs and feet, and where it needs one a long neck
in two bones: crow, gull, pigeon, budgie, parrot, chicken and rooster,
mallard, vulture, stork, heron, flamingo, swan, pelican, penguin. Coats are
printed all the way round -- wool, hair, dapples, patches, brindle, spots, a
giraffe's network, feathers -- and every animal of a kind is a little
different (size, coat, markings, horns).

**Gaits.** Walk, trot, canter and gallop, each with its own footfalls,
chosen by speed and stepped by the distance covered so feet never skate;
wings that drive down and recover, glides, soaring circles, a flare to land.

**Minds.** A herd's day is worked out from the wall clock, so every screen
sees the same sheep in the same place doing the same thing: short walks to
graze, standing and looking about, lying down to chew, now and then moving
on with the herd. Over that, each animal reacts: it looks up at whoever
comes close, edges off, then runs, and the panic spreads through its
neighbours; the infected scare it worse than people; a gunshot or a blast
sends the lot off; once it's quiet it walks back. Animals keep their own
space. A bull stands his ground and snorts and paws. Birds sit and forage,
take off at a shot or a step too close, wheel round and come back down;
gulls and vultures circle on the wind; ducks paddle and dabble.

`Fauna.Herd` and `Fauna.Flock` are rigs in their own right; a world's rig
kind usually just returns one. Something that moves its own animals (the
stampede, the pig races, the rodeo bronc, a heron's stalk) makes one with
`Fauna.quad()` / `Fauna.bird()`, animates it with `Fauna.drive()` or
`Fauna.place()` every frame and draws it with `Fauna.draw()`. Distant
animals are drawn with a dozen parts rather than forty.

The worlds' other creatures -- the garden cat over the Thimble Acre fence,
the bees, the butterflies, the snail, the goldfish, the aquarium's sharks
and jellyfish, the gators, the whale and the koi -- are rigs of their own
that say `blocks: true`, and the rigs' pen (`static/js/game/rigs.js`) draws
any sphere, cylinder, cone or rounded part they ask for as a box of about
the same bulk (a ring as a square frame of four).

    node tools/faunasheet.js --kinds sheep,horse --birds crow   # contact sheet

## Appearance and privacy

A dark theme ships alongside the light one. It is a second hand-built palette
rather than an inversion — the chrome keeps its bevels and gradient headers,
lit from a night sky instead of a white one.

The toggle is a sun that becomes a moon, and the moon shows **the phase
actually in the sky tonight** — a crescent on a crescent night, a full disc on
a full one. It is built the way the sky builds it: half the disc lit, half in
shadow, and an ellipse across the middle whose width is how far the terminator
has swung. Hovering it names the phase and how much of it is lit.

The choice is remembered in three independent places: on the account (so a
phone and a desktop signed in together agree), in a cookie (so the server can
stamp the right theme onto the first byte of HTML — no white flash — and so a
signed-out visitor keeps their choice) and in `localStorage` (so it survives a
browser that refuses cookies). Losing any one of them does not lose the
setting, and none of them lives in the server's memory, so restarting the
process changes nothing. `auto` follows the operating system, and choosing it
clears the cookie rather than pinning the browser to a stale choice.

**Edit Profile and Edit Avatar** (`/profile-editor`, `/avatar`) share one
layout: a title strip with your portrait, your name and the editor you are in;
a menu down the left listing every section of both editors (General, Badge
showcase, Pinned items and Privacy settings; Outfit, Body & colours, Chest
badge and Hotbar); and beside it the section picked, with its own heading, a
line or two about what it does, and its settings in labelled groups. A section
on the same page switches in place and puts its name in the address
(`/profile-editor#pins`, `/avatar#hotbar`), so Back, a reload and a shared
link all land on it, and the counts in the menu (badges shown, items pinned,
hotbar slots filled) follow along as they change. Edit Profile has one **Save
profile** for all four of its sections: it saves without leaving the page and
then shows what the server kept (a child's About Me with contact details
masked, say), turns amber while something is unsaved, saves on the way when
you pick a section of Edit Avatar, and asks before you leave any other way.
**Cancel** throws the changes away. Edit Avatar saves every click as it
happens, with the character beside every section. On a phone the menu folds
into a row of tabs that stays at the top of the screen. Without JavaScript the
sections stack and the form posts the old way. The menu is
`templates/partials/editor_menu.html` (its counts come from
`app/views/editor_nav.py`); the switching and the save are
`static/js/ui/editor.js`.

Edit Profile carries the description, three **pinned
items** that sit at the top of the profile, and per-field privacy: who can see
the friends list, the inventory, the deaths/K-D record, the server you are
currently in, when you are online, and who can leave profile comments. Every
setting is enforced on the server, including on the direct `/inventory/<name>`
URL.

Pinning is a drag: pull a piece out of your inventory into one of the three
slots, drop one on top of another to swap them, or drag a pinned item back down
to unpin it. It is driven by pointer events, so the identical gesture works
with a mouse, a trackpad and a finger, and a plain click still pins and unpins.

Pinned items are the one deliberate exception to the inventory privacy setting.
Pinning something is the owner saying "look at this", so the three pins stay on
the profile even when the rest of the collection is set to friends-only or
private — the strip, the counts and the `/inventory/<name>` page are still
gated. An Unusual in a pinned slot runs its effect live rather than as a still,
scaled to the piece it is sitting on. Hovering (or focusing, or tapping) a
pinned item opens the same pop-up a badge does: the piece turning on a stand,
draggable round, with its effect running, its tier, description, slot, serial
and rarity (`Badges.showItem` in `static/js/ui/badges.js`). On a profile the
pins sit above the badges, on a phone as well as on a desktop. Other item
tiles still open the item preview when clicked.

---

## The modern interface

A second interface for the whole platform, switched on with the small **M**
beside the day/night switch (in the top bar, and beside the switch in
Settings and Edit Profile). **Modern is the default**: a first visit to the
site opens in it, and a new account starts with its *Modern look* switch on
(`BLOCKHAVEN_DEFAULT_UI=classic` makes classic the default again). Anyone who
pressed the M keeps what they chose, and switching back puts
every page exactly as it was: every modern rule lives in its own stylesheets,
scoped to `html[data-ui="modern"]` and loaded after the classic ones, so the
classic look never sees them.

Modern is deep navy glass, soft gradients in the brand's blue and violet with
warm accents, rounded type, and motion wherever it helps: cards dealt in as
they scroll into view, numbers that count up, a header that tucks itself away
while you read. It is dark by default. With the day/night switch on auto or
dark it uses the **Midnight** palette, and set to light, **Daylight**. The
pages parents arrive at from an ad (the landing page, sign-up and sign-in)
stay in Midnight.

* **The shell.** A glass top bar and a row of pill tabs with icons, the coin
  balance, the M as a gradient chip, and new cards, buttons, fields, dialogs,
  toasts and messenger. On a phone a **bottom tab bar** — Home, Messages
  (with the unread count), Market, Inventory and More, which opens the rest
  of the menu (Worlds among it) in a sheet that slides up; signed out it is
  Home, Worlds, Market, Sign in and More. The top bar's menu button (where a
  classic phone has its burger) opens the same sheet, and the sheet's *Dark
  mode* row holds the day/night switch and the M, as the classic drawer does.
* **Messages on a phone** are a chat app (`static/js/ui/chat.js`, section
  12b of `pages.css`). The inbox opens with a row of your friends' faces —
  tap one to open your conversation with them (`/messages/with/<name>`), or
  a new message when there is none — a search over your chats, an
  Inbox / Sent switch, full-width rows with the unread count, and a
  **New chat** button in reach of the thumb. A conversation fills the screen:
  a header with who it is with (and whether they are online), bubbles that
  group when one person writes several in a row, and a reply bar pinned to
  the bottom that rides above the on-screen keyboard and sends in place;
  new messages from the other side arrive while it is open. The composer
  has the same row of faces and its Send button at the bottom. On a phone
  the floating bubble gives way to the Messages tab; a desktop keeps its
  bubble in the bottom corner.
* **The site pages.** Home as one grid under a welcome card, the weekly
  spotlight with a countdown whose digits flip, world cards that light up in
  their world's own colours (and carry their picture into the world page's
  banner as you open it), the kids' welcome page as a night stage (its four
  figures -- noogers, items owned, Unusuals pulled and players joined this
  week -- stand four across while each tile has room and two by two when it
  does not, each figure sized to fit its tile), the world
  browser's filters and sorts rearranging the cards in place, profiles under
  a cover band tinted from the player's own character, and the editors as a
  workbench with the character beside every section.
* **The store.** The market as a night showroom lit in the current event's
  colours; a cinematic crate opening (the letterbox closes in, light rays
  flare as the lid opens, the reel stops under a lens and the reveal lands on
  a ring in the grade's colour, with a full celebration for an Unusual); item
  tiles with rarity rims; the inventory's key mode; the Pet Shop, and the Pet
  Zone's actions as a bar of rounded keys.
* **The Game View.** A glass HUD: a status pill, the objective as lit score
  tiles either side of the clock, a kill feed, a chat with no background at
  all (type written onto the world, with a dark halo on every letter so it
  reads over a white wall; the newest lines brightest, the older ones
  fading back; typing is a scope label and a glowing underline),
  health with a pale trail showing what the last hit took, ammo that kicks
  with each shot, a dock for the hotbar, and the pause menu, settings,
  round-end card and loading screen to match. **Pause → Display & audio →
  Interface → Modern HUD** is the same switch as the M, so a player can flip
  it mid-round. A render scale under 75% swaps the live blur for plainer
  glass.
* **The family pages and the dome** have a modern telling too, with a
  landing page of their own: see [The landing page, sign-up and
  setup](#the-landing-page-sign-up-and-setup).

**The choice is remembered** the way the theme is: on the account
(`prefs.ui`), in a `bh_ui` cookie (so the server stamps the right look onto
the first byte of HTML, with no flash of the other one, and a signed-out
visitor keeps it) and in `localStorage`. The account wins over a cookie
another device left behind, and the twenty-second check every signed-in page
makes for new messages carries it too, so a desktop and a phone signed in
together agree. `POST /api/settings/ui` sets it, signed in or not; without
JavaScript the Settings page posts it as a plain form.

Where nobody chose, the site's default applies (`config.DEFAULT_UI`, from
`BLOCKHAVEN_DEFAULT_UI`: `modern` unless it says `classic`). The server
renders a first visit in it, and the page is told that nobody chose
(`BH.uiChosen` empty, `BH.uiDefault`), so a choice this browser kept only in
`localStorage` still wins before the first paint and is written back into the
cookie. A new account is saved with the device's choice if it made one, and
the default otherwise, so its switch in Settings matches what it sees. An
account that never chose follows the default too. Links to the parents' page
(the footer, the home page, the menu, sign-in and sign-up) go to the landing
in the interface the page is showing: `/parent_signup_l_m` in modern,
`/parent_signup_l` in classic.

**Switching** grows the new look out of the M button in a circle (the View
Transitions API, where the browser has it), and moving between pages
cross-fades. With `prefers-reduced-motion` nothing moves — everything is
simply there — and without JavaScript every page still reads top to bottom.

The stylesheets are one per area under `static/css/modern/`: `core.css` (the
tokens for both palettes, the shell and every shared component), `pages.css`,
`store.css`, `game.css`, `family.css` and `landing.css`. The behaviour is
`static/js/ui/modern.js` and the button is `templates/partials/ui_toggle.html`.
A script that needs to know reads `BHUI.get()` (`"modern"` or `"classic"`)
and listens for the `bh:uichange` event; `BHUI.set(ui)` and `BHUI.toggle()`
switch. The `ui:` checks in `tools/sitetests.py` and `tools/familytests.py
modern` hold the switch, the cookie, the account and the modern landing page
to all of this.

---

## The rest of the site

* **The friends panel on a profile** shows the first eight and folds the rest
  away behind one Expand button, which is centred on its own line so it lands
  under the thumb on a phone. The whole list is in the markup and the fold is
  only applied once the script has run, so a reader without JavaScript gets
  everything rather than a button that does nothing.
* **The hotbar is a drag**, the same gesture and the same ghost as the pinned
  items: pull an item out of the pool into one of the five seats, drop one seat
  on another to swap them, or drag a seat back down into the pool to empty it.
  Clicking still works exactly as it did. The Avatar Editor's cosmetic slots
  stay a click, because a hat either is or is not on your head and there is
  only one place it can go.
* **Home.** The weekly spotlight banner is a greeting rather than furniture: it
  is claimed once per sign-in and then stays gone until the next one, so
  reloading the page (or coming back to it from a profile) does not re-serve
  it. On a phone the side column runs profile → friend requests → who is
  online → an inbox button → your friends, because reaching people is what the
  phone layout is for.
* **Jump back in** has a **Sort by** menu at the top right of the panel:
  recently played (the default), most play time, newest added, most popular,
  top rated, playing now, favourites, or A to Z. The order is worked out per
  player from their own visits (`world_visits`) and play time, the cards
  slide into the new order without a reload, each card carries a small note
  for the sort in use ("Played 2 hours ago", "1h 20m played", "Added Oct 30"), and
  the choice is remembered in a cookie. Without JavaScript the menu is a
  plain form (`/?jump=playtime`) that does the same on the server.
* **The news strip** carries new sign-ups alongside the Unusual pulls and the
  notable finds, and scrolls slowly enough to read a headline on the way past.
  Hovering parks it.
* **There is no People tab any more**: the **Pet Zone** took its place in the
  navigation (for pet owners). Players are found with the header search;
  an empty search shows the newest arrivals, and old `/users` links land on
  it with their `?q=` intact.
* **The floating messenger** is two screens behind one bubble — the
  conversation list, and a direct-message view that slides in over it. Writing
  a note never costs you the page you were reading, and Back walks you straight
  out of the conversation. The "To" box has the same type-ahead the compose
  page does. A switch in `/settings` turns the whole bubble off; it is on by
  default. On a phone, opening a conversation raises the window — a list of
  names reads fine in a short box and a conversation does not — and closing it
  puts the box back. Both are capped by what is actually on screen rather than
  by `vh`, because a phone keyboard does not resize the window: it covers the
  bottom of it, and a `position: fixed` bubble stays happily underneath.
  `visualViewport` is the only thing that knows, so its height and its offset
  drive the panel's size and lift, and the conversation stays pinned to its
  last message as the keyboard comes and goes.
* **Character previews keep their own sky** in both themes — the profile
  preview, the welcome character and every avatar thumbnail in the friends,
  people and message lists. The rig is lit for a dark background, so an avatar
  that changed colour with the theme toggle read as a rendering fault rather
  than as a theme. It is a lifted slate rather than near-black, so a
  dark-haired or dark-clothed character still has something to stand against.
* **An ordinary item tile has a grey rim.** An Unusual announces itself with a
  purple edge and a glint, so a Normal needs an edge of its own — most visible
  in the light theme, where the old hairline all but disappeared.
* **Compose** (`/messages/compose`) remembers where you came from and sends you
  back there — the profile, the home page, the inbox, wherever it was.
* **Removing a friend** asks first, in the page's own dialog. Cancelling a
  request you sent still goes straight through, because that one has no cost.
* **The welcome screen** shows one character rather than a shelf of them, and
  that character is alive: it poses, it changes its whole outfit every few
  seconds (or on demand), and it can be dragged around. Every look is rolled
  out of the live catalogue with the same 3D rig the profile and the game use,
  so a hat added to the catalogue can turn up on the front page the same day.

## Family accounts

Parents get an account of their own, and up to **four child accounts** that
they create and watch over. The brand parents see is one setting
(`BLOCKHAVEN_BRAND`, default `NoogBlock`).

| Page | What it is |
| --- | --- |
| `/parent_signup_l` | The landing page for advertising (a Facebook ad, say). It opens in whichever interface the browser chose — classic for a first visit, whatever the site's default, so an ad can pick its look by its link (`/parent_signup_l_m` is the modern one). |
| `/parent_signup_l_m` | The same landing page told in the [modern interface](#the-modern-interface), for an ad that should open in it; the browser keeps that choice. The M on either page switches between the two, carrying the ad's campaign tags. |
| `/parent-signup` | Creating a parent account. This is the only way one is made. |
| `/parent-signin`, `/parent-signout` | A parent's own sign-in. The ordinary `/login` also accepts a parent's details and sends them to the right place. |
| `/parent-reset`, `/parent-reset/<token>` | A forgotten password ("Forgot your password?" on the sign-in page): the parent gives their username or email and gets a link by email that works once, within the hour, to choose a new password. See *Password reset email* below. |
| `/parent_<name>` | The family page: every child at a glance, things waiting for an OK, the account. |
| `/parent_<name>/setup` | Setting up a child's account, best done with the child sitting alongside. |
| `/parent_<name>/child/<username>` | One child's dashboard. |
| `/parent_<name>/membership` | The family's membership: choosing a plan, the order number, every payment, **Manage billing**. Only when memberships are on (see *Memberships* below). |
| `/parent-membership` | The neutral address Stripe sends parents back to; it forwards a signed-in parent to their own membership page. |

Every `/parent_<name>` page belongs to that parent alone. Anybody else, signed
in or not, is sent away from it, and none of the pages behind sign-in can be
indexed by search engines.

### Password reset email

The reset link is the one email the family side sends. It goes out through
any SMTP server, set up from the environment:

| Variable | What it is |
| --- | --- |
| `BLOCKHAVEN_SMTP_HOST` | The mail server. Unset: no email leaves the machine. |
| `BLOCKHAVEN_SMTP_PORT` | `587` by default (`465` for TLS from the start). |
| `BLOCKHAVEN_SMTP_SECURITY` | `starttls` (the default), `ssl` or `none`. |
| `BLOCKHAVEN_SMTP_USER`, `BLOCKHAVEN_SMTP_PASSWORD` | The mail server's sign-in, when it wants one. |
| `BLOCKHAVEN_MAIL_FROM` | The From line; by default the brand, from `no-reply@` the site's own domain. |
| `BLOCKHAVEN_PUBLIC_URL` | The site's address for the link, like `https://example.com`. By default the one saved in the admin's Payments tab, or `https://` + `BLOCKHAVEN_DOMAIN`. A link is never built from the request's Host header. |

Until both a mail server and the site's address are known (a development
machine), each message is written to `data/outbox/` as an `.eml` file and
noted on the server console, and the pages say plainly that the link went to
the server rather than to an inbox.

### Two kinds of account, one connection nobody can see

A parent account is not a player. It lives in its own table
(`family_parents`), signs in with its own cookie (`bh_family`) and its own
sessions, cannot play, and has no profile. Parent and player usernames share
one namespace, so nobody can take a parent's name as a player name, or a
player's name as a parent name.

A child account *is* an ordinary player, so everything on the site works for
it. Alongside it sits one private row (`family_children`): who the parent
is, the child's first name and birth year, and the rules. Nothing a stranger
can reach mentions that row:

* Child accounts are left out of every list a stranger browses: search, the
  username type-ahead, newest players, who's online, the activity feed and the
  world player lists. A child can still be found by their **exact** username,
  so a friend from school who knows it can send a request.
* When the rules stop something, the message never says the account is a
  child's: a stranger messaging a child is told it couldn't be delivered, the
  same words used for any other undeliverable message.
* A child can make their profile more private than the parent's rules, never
  less, and has no location line. Their About Me goes through Safe Chat.
  Their first name, birth year and parent are only ever shown on the parent's
  dashboard.
* Bots never message, befriend or comment on a child account.

The code keeps to the same separation: the server side is in `app/family/`,
the pages in `templates/family/`, the styles in `static/css/family/` and the
scripts in `static/js/family/`. The existing code calls into it at a handful
of points, each one a no-op for anyone who isn't a child:

| Module | Job |
| --- | --- |
| `app/family/store.py` | The tables. |
| `app/family/accounts.py` | Parent accounts, their sessions, the family's time zone. |
| `app/family/children.py` | Creating child accounts (four at most), their rules, approvals, pause, password, deletion; a 20-second cache so checks on everybody else cost one dictionary lookup. |
| `app/family/controls.py` | The rules, their defaults by age and the parent's guide to each world. |
| `app/family/guard.py` | Enforcement, called from messages, friends, profile comments, privacy, the market, world joins and the bots. |
| `app/family/shield.py` | Safe Chat (below). No site imports, because the game hosts run it too. |
| `app/family/activity.py` | Play time, metered from the game hosts' heartbeats; the warnings and the friendly kick. |
| `app/family/insights.py` | What the dashboards show. |
| `app/family/views.py` | The pages and `/api/family/*`. |
| `app/family/evidence.py` | What the landing page says about another platform: every quote and news story, each with its date, source and link. |

### The rules

A new child starts with no daily limits, quiet hours off and *they choose*
for new friends; Safe Chat, friends-only messages, the intense worlds off
for under 10s and crates off below 13 hold from the start. The parent can
change any of it during setup or later from the dashboard, and a change
applies straight away, even in the middle of a round.

* **Play time.** One daily limit for school days and another for weekends, by
  the family's own clock; *no limit* for both until the parent picks one.
  Five minutes and one minute before the end the child gets a warning in the
  game; at the end they are sent back to the lobby with a friendly card. Play
  time is what the game hosts report from inside a round, not time spent on
  the website.
* **Quiet hours.** No games at bedtime: from the time the parent sets until
  the morning. Off until the parent switches them on; the suggested times
  are earlier for younger children.
* **New friends.** *They choose* (the default) lets the child accept and send
  friend requests themselves. *I approve each one* holds every friendship,
  asked for or accepted, until the parent says yes on the dashboard; *no new
  friends* stops them altogether.
* **Private messages**: friends only (the default), off, or anyone. **In-game
  chat**: Safe Chat, or off. **Profile comments** and **who sees them online**
  can be set too.
* **Worlds.** Each world has a short parent's guide and an intensity (gentle,
  action, intense), and can be switched off one by one. Under 10s start with
  the intense ones off.
* **Spending and crates.** Noogets are play money, and nothing on the site
  costs real money. Spending can still be switched off, and so can crates
  (random rewards), which are off below 13.
* **Pause** signs the child out everywhere, including any game they're in,
  until the parent resumes the account.

### Safe Chat

`app/family/shield.py` checks every line that involves a child, in both
directions: private messages, profile comments, the about-me box and in-game
chat (where the host's own process runs it).

| It does | With |
| --- | --- |
| **Blocks**, and tells the parent | phone numbers (also written in words), email addresses (also "name at gmail dot com"), home addresses, links, invites to other apps ("add me on snap", spelled out or in leetspeak, or naming no app at all: "add me on my other app"), asking to meet up, asking to keep secrets, asking for photos, bullying |
| **Flags**, delivers and tells the parent | words that can be a sign of distress; questions about age |
| **Masks** | strong language |

A few phrases are judged by where they are said. "Are you alone?" and "meet
me at the flag" are everyday talk in a game round; "meet me at the park" is
stopped in a private message.

The child is told kindly why their line wasn't sent. The parent's alert
quotes it with the details themselves blanked out ("my number is ••• text
me"), so the dashboard shows what was tried without storing the number.
It's a pattern filter, not a person, and the pages say so. That's also why
parents can read their child's conversations.

### The dashboards

The **family page** shows each child's live status (playing which world, on
the site, or offline), today's play time against the limit, the last seven
days, friends, alerts and approvals waiting, with Pause and Open dashboard
buttons. Below that sit everything waiting for an OK across the family, and
the parent's own account settings. It refreshes itself every 15 seconds.

**A child's dashboard** opens like a profile page: their character (drag to
spin it), name, status and a few numbers, with today's play time on a classic
glossy progress meter, then a tab strip for its sections. Every meter in the
family pages (and the play-time strip a child sees on the site) is the same
bevelled bar: green while there's time left, amber near the limit.

* **Overview**: this week against the same point last week, the daily
  average, days played, friends, messages, how often Safe Chat stepped in; the
  last 14 days of play against each day's limit; the worlds they play; and a
  day-by-hour heat map of when they play.
* **Activity**: every game session (and whether a limit ended it), where they
  are signed in now, recent sign-ins, *sign out everywhere*.
* **Friends**: requests waiting for approval, friends (each with *remove*),
  requests sent and received.
* **Messages**: messages per day, every conversation (tap to read it), comments
  on their profile and comments they wrote.
* **Safety**: every alert, with the excerpt.
* **Achievements**: badges, rounds, wins and score.
* **Rules**: the editor, which saves as you go.
* **Account**: first name and birth year, a new password (children can't
  change their own), *sign them in on this device*, and deletion.

The charts follow the dataviz rules used across the dashboard. They are drawn
at the size of their box, so their text stays 11px on any screen. Every
column and cell has a tooltip for the mouse and the keyboard (on the heat map
the arrow keys move between hours and days), and every chart has a table view.

### The landing page, sign-up and setup

Every family page wears the site's own classic chrome (`static/css/site.css`
loads first, then `family.css`): the glossy blue top bar, the red tab strip,
gradient-headed panels on the light weave, bevelled buttons, the big glossy
green call to action, and Verdana. The public pages share one header
(`partials/pubbar.html`); the parent's own pages share another
(`partials/appbar.html`) with a tab for each child. In the [modern
interface](#the-modern-interface) they wear its look instead
(`static/css/modern/family.css`): a glass bar whose tabs show each child's
3D face, sign-up and sign-in carrying on from the landing page beside the
dome at dusk, the family page's children as live cards in their own colours,
each dashboard with a ring for today's play time and section tabs that stay
in view, and a set-up wizard that asks one big question at a time.

The landing page speaks to one parent above all: the one whose child loves
block games and who wants a safer place for them to play. It tells one story
in one scroll, a line or two at a time, and the red tab strip stays with the
reader, lighting the chapter being read, with a thin bar along its foot that
fills as they go:

* **The promise.** *Let them play. Know they're safe.* drops in block by
  block under a sky of drifting blocky clouds, beside the live dome turning
  messages away, each one becoming the note a parent would get.
* **Out there** (`#why`), in the rain, under *On Roblox, it's storming*:
  what its chief executive said when asked about putting betting inside the
  game, beside what Los Angeles County said when it sued, read word by word
  as the reader scrolls with the words that matter underlined; then *This
  year alone*: the government lawsuits against Roblox and the criminal cases
  that began on it, counted up, and a moving wall of the headlines, each a
  link to its source. Then *why it keeps happening*: the Arkansas Attorney
  General's "They engineered one." over four safety tools drawn as empty
  slots in a game's inventory (age checks, moderation, safety precautions,
  child-safety changes); as each comes into view its icon flickers out, a red
  cross strikes it and a stamp comes down (withheld, not effective, refused,
  avoided), over the words of the government whose lawsuit says so.
* **In here** (`#safety`): the storm clouds part on a sunrise, and the story
  follows one day under the shield, four hours each with a promise (friends
  you approve, Safe Chat both ways, no betting and no real money, bedtime)
  while the dome beside it is lit from dawn to night, a clock keeps the hour
  and the sky behind changes with it. The storm is still raging round the
  dome when it first comes into view, and stays outside. At the foot of the
  chapter the town's windows come on, house by house.
* **Try Safe Chat** (`#try`): be the stranger and see what gets through, on
  a phone that runs the real filter (`/api/family/safechat-demo`).
* **The dashboard** (`#dashboard`): three children's days at a glance,
  playing out by themselves until the reader picks one.
* **Their side**: the worlds, and a live 3D character.
* **How it works** (`#how`): three steps that a road joins up as the reader
  scrolls; then the questions, and the way in, where the last dome waits at
  dusk and sets off fireworks once the email address is right.
* **The community, live** (`#community`, between the steps and the price, in
  both tellings): three numbers counted from the site itself, a minute old at
  most (`app/family/community.py`) -- noogers (and how many joined this week:
  a bot counts from the day the Bots Zone made it, not the join date its
  profile shows, as it does in the home page's "players joined this week"),
  who is online right now and rounds played -- each counting up as it arrives.
  On a computer they stand in one row of equal tiles (as many columns as there
  are numbers); on a phone each is a full-width card. Every number is sized to
  its own tile, so a seven- or ten-digit count shrinks to fit rather than
  breaking. A one-liner under the hero's call to action carries who is online
  and the noogers once they are worth showing (3 online, 10 noogers). The bot
  population counts towards all three while `BLOCKHAVEN_COMMUNITY_BOTS` is on,
  the default (bots online come from the running bot director); set it to `0`
  to count people only. A test tool's `test_` account never counts, nothing is
  rounded up, and a number that is zero is left out.

Everything moves only while it is on screen. With `prefers-reduced-motion`
the page stands still and reads the same, and without JavaScript every
section still reads, top to bottom.

**The modern telling** (`/parent_signup_l_m`, `templates/family/landing_m.html`)
keeps the same promise, the same evidence under the same rules and the same
way in, told as one sky the reader scrolls through. It opens at night: the
dome glows in its bubble under three layers of stars and an aurora, the
headline rises word by word beside it, and every message the shield turns
away becomes a glass notification. *Out there* is a storm, with the quotes as
large cards lit word by word and the headlines as a moving belt that stops
under a finger; then, as the reader scrolls, the clouds part and the dawn
comes up. *In here* pins the dome while the day goes by: each hour fades the
sky into the next, moves a sun and then a moon across it, rolls the clock and
has the town act it out. On a phone the dome stays at the top and each hour's
card locks into a reading slot below it, so none slips past unread. In *Try
Safe Chat* each message flies into the phone and bounces off, lands with a
warning, lands blanked or lands with a tick, as the real filter decides; the
dashboard plays the three children's days with a play-time ring that fills;
and the page ends at dusk with lanterns and the email form. A floating glass
bar lights the chapter being read, with a line that fills as it goes, and
its sign-up button appears once the hero's has scrolled away — on a phone a
dock at the foot of the screen does that job — and both step aside whenever
another sign-up button is already on screen. `static/css/modern/landing.css`
dresses it and `static/js/family/landing_m.js` moves it; `tools/familytests.py
modern` holds it to the same rules of evidence as the classic page. Under
browser automation it shows everything at once, so a full-page capture reads
whole; add `?ml-watch` to play it as a reader sees it.

The page names one other platform, in that one chapter, and only with facts
a parent can check for themselves. Every quote is word for word from the
report linked beside it; every lawsuit is what the government that filed it
alleges, and the page says the company disputes them; every criminal case is
as reported by police, prosecutors or the press, and the page says anyone
charged is presumed innocent. *Where this comes from* opens every link. All
of it lives in `app/family/evidence.py`, each entry with its date, source
and link, and `tools/familytests.py evidence` holds the list to its rules:
every story from the year the wall speaks for, every source linked, the
underlined words in each quote word for word, every struck-out tool with its
stamp, quote, source and icon, and the page showing all of it. Once the year turns, the heading reads *In 2026 alone.* until the wall is
brought up to date. To add a story, see the notes at the top of
`evidence.py`: primary sources first, then established news outlets, and
nothing that could not be checked.

The live character dresses in a new look every few seconds, always in the
brand's own colours: a few close shades of the classic yellow for the skin
and blue for the body (`Thumbs.brandLook`), with hats, faces, back items and
Unusual effects on top but no shirt or trousers over the blue. The home
page's character keeps the full palette.

**The dome** is a live little world everywhere it appears: three times on
the landing page, on the sign-up page and in the set-up wizard
(`static/js/family/haven.js`). It is drawn by the game's own 3D engine
(`Renderer`, `Avatar`, `Particles`), so it looks like a place in the game: a
floating island of studded plastic parts laid out as a little town, all under
a glass shield. In the middle is a square with the fountain, a flag, lamps and
a little tree, with a road on every side of it: two long streets that run out
to the island's edge and two short ones that close the square in front and
behind. Every street has a sidewalk on both sides, and zebra crossings join
them beside each corner and halfway along. Round about are a house, a
lemonade stand, a pond with a dock and a build plate on one side; a
playground with swings, a slide, a seesaw, a trampoline, a sandbox, a bench
and a dance floor with a boombox on the other; a campfire in front; and a
glass tower, an apartment block or a lighthouse behind. The landing page
and the sign-up page get the whole town; the wizard's dome (and `mini`, the
small dome the old landing page's comparison card used) stays a single home
on a smaller island.

* **Who's there.** Blocky kids with the classic yellow skin, dressed from a
  small wardrobe of real catalogue faces, hats, hair, shirts and trousers
  (`views.HAVEN_WARDROBE`, sent with the page). They walk the sidewalks
  between spots and swing, slide, ride the seesaw (two rock it between them;
  one on their own bumps their end up off the ground), bounce on the
  trampoline, dig in the sandbox, fish off the dock, build towers on the
  plate, dance by the boombox, fly kites, play catch, sit round the campfire
  or on a bench, toss a coin in the fountain, visit the lemonade stand and
  wave. A dog trots the sidewalks, ducks paddle round the pond, a cat naps on
  the roof and two cars drive round the square, one each way.
* **Getting about.** Nobody walks through the fountain, a wall, a pond, a
  tree or a lamp post, and nobody steps into a road except on a zebra. Kids
  keep to the right of the sidewalk, so two coming the other way pass side
  by side; they step round anyone standing still on the side away from the
  road; and they wait at the curb, on the edge of the sidewalk, while a car
  is on the crossing or close to it. Called away to a party halfway to the
  swings, a kid goes back out the way it came in, and one pushed into a
  corner finds its way out round things. Each car slows and stops for anyone
  out on the road ahead of it, and only one car takes a corner at a time, so
  the two never meet. The dog keeps the same rules.
* **New every visit.** A fresh seed picks the house colours, the building at
  the back, the layout (mirrored or not), who is playing and what they wear.
* **The season and the light.** The season follows the real month:
  blossom and falling petals in spring, flowers and fireflies in summer, red
  and gold trees, falling leaves and pumpkins in autumn, snow and a snowman
  in winter. The landing page's hero is in daylight, the dome in its story
  is lit from dawn to night as the reader scrolls and the last one waits at
  dusk; the sign-up page is at golden hour, and the wizard's world goes from
  dawn to night, when the windows and lamps light up.
* **Events.** Fireworks, lanterns, balloons, soap bubbles, a dance party, a
  fish jumping and a storm outside the glass: the rain slides off the shield,
  the lightning hits it, and a rainbow follows.
* **What it stops.** Messages fly at the shield and bounce off. Each one fires
  a `haven:blocked` event, and the landing page turns it into the note a
  parent would get. In the small `mini` dome, the same three messages bounce
  off and a friend the parent approved gets through.
* **Its frame.** No box: wherever it appears, the world floats in a round
  bubble of sky (`.haven-bubble` in `haven.css`), framed to fit the circle,
  with a glassy ring that slowly brightens, a sheen, a gentle bob and a soft
  shadow under it. Only the 3D view is clipped to the circle, so the
  messages flying at the shield come in from outside the bubble, and the
  landing page's notes about what it stopped pop up over its edge.
* **Tapping it.** Drag to turn it. A tapped kid jumps and says hi, the grass
  grows a flower, and the open sky sets off a firework.
* **In the wizard** it builds itself step by step: a home, the child's
  username on a sign, the child in their chosen colours, a padlock, the
  shield rising, lights at night, and friends arriving to say hello.
* **In the modern interface** it is the same town retold as a night-lit
  hologram: a glass dome with a band of light sweeping over it and a
  luminous ring turning round its bubble, windows and lamps that glow, light
  trails behind the cars and crystals under the island, in five cinematic
  lights, with every message it stops landing on the glass as a card stamped
  *Blocked*. It follows the page's interface; `data-haven-style="modern"`
  (or `"classic"`) on a dome pins it.

The island and every prop that stays still are built once and reused. The
loop stops off screen and in a hidden tab, a slow device drops its
resolution, and `prefers-reduced-motion` gets one still frame. Until the
world is up, and without WebGL or JavaScript, the page shows a still picture
of it (`static/img/family/haven-hero.jpg`). To preview a season, a light or
a particular world, add `?haven-season=winter` (or `spring`, `summer`,
`autumn`), `?haven-light=night` (or `dawn`, `day`, `gold`, `dusk`) or
`?haven-seed=42` to the page address.

The copy only promises what the code does: no testimonials and no numbers that
aren't real, and it says plainly that other players see what a child types in
a game round's chat (through Safe Chat, unless the parent turns it off) and
that no filter is perfect.

UTM parameters from the ad ride through to sign-up and are kept on the parent
account. `BLOCKHAVEN_FB_PIXEL=<pixel id>` loads the Meta pixel, on the landing
and sign-up pages only, with automatic event collection off; without the
setting no tracking code is sent.

Setup opens by asking the parent to fetch their child: *"For this section,
you'll want your child. Talk to your child during setup for usernames, and
help with account setup. You can also complete this later"*, and *later* is a
button. It then walks through who the child is, a username (with suggestions,
and gentle warnings about real names, birth years and long numbers), their
character, a password the two of them can remember, the rules and a review.
The child's world builds itself in the background as each step is done.

### Memberships (Stripe)

Memberships are **off** until an administrator turns them on in the admin
dashboard's **Payments** tab, and while they are off every family page reads
exactly as described above. Switched on, a family pays for one plan that
covers all of its children:

| Plan | Price | Works out to |
| --- | --- | --- |
| **Yearly**, shown first as *Best value · save $54* | $149 a year | $12.42 a month, under $3 a week |
| **Monthly** | $16.99 a month | under $4 a week |

Both start with a **7-day free trial**, and the card is asked for up front.

**Why these prices.** The parents this is for, mostly mothers who find it on
Facebook and parenting sites, are choosing a safer place for their children on
purpose. They weigh it against the family subscriptions they already pay for
(streaming, kids' learning apps), mostly $8 to $20 a month.

* **$16.99 a month** sits inside the $14 to $19 a parent like this accepts
  without a second thought, stays under the $20 line, and doesn't look cheap
  next to what it promises, which is their child's safety.
* **$149 a year** is the plan most families should take, so it comes first and
  carries the badge. It saves $54 (26%), works out to $12.42 a month, and
  settles the question once instead of every month.
* **Seven days free** covers a full weekend of play with the child.
* **A card up front** means fewer parents start a trial, but far more of those
  who do become paying families. It can be switched off.
* **One price for up to four children, and nothing for children to buy.** The
  landing page's line, *One price. Nothing to sell your kids.*, is the whole
  case against "free" games that make their money from children.

Every number is a setting in the Payments tab. Changing one makes new Stripe
prices; families already paying keep the price they signed up at.

**What changes when memberships are on**

* The landing page gains a **Pricing** chapter (`#pricing`) and a Pricing tab,
  and its buttons become *Start my 7-day free trial*. The questions *What does
  it cost?*, *Why isn't it free, like other games?* and *Can I cancel?* replace
  *Is it really free?*. The sign-up page's steps read *You · Your plan · Your
  child*.
* A new family goes from sign-up to choosing a plan, then to Stripe's own
  checkout page. Card details are typed into Stripe, never into this site, and
  the renewal terms sit right above the pay button. They come back to *You're
  in*, with their order number, the day the trial ends and *Set up your child's
  account*.
* `/parent_<name>/membership` shows the plan, the next charge and every
  payment, all under one order number. **Manage billing** opens Stripe's
  customer portal to change the card, switch plan, download receipts or cancel.
* A family that needs a membership and has none can't add a child, and its
  children's games pause: *Games are paused for now. Ask your grown-up to check
  your family's membership.* A failed payment pauses nothing while Stripe
  retries the card; the games pause only if the subscription ends.
* Each family gets one free trial.
* The administrator chooses who needs a membership: families who sign up from
  now on (the ones already here stay free), or every family.

**Order numbers.** Every order has a number of the site's own, such as
`NB-2026-00042` (the prefix is a setting). It is stored in four places in
Stripe: on the Checkout Session (`client_reference_id` and metadata), on the
subscription, on the customer, and as a custom field on every invoice and
receipt. Either side can always find the other, and **Recent orders** in the
Payments tab links each order to Stripe.

#### Setting it up: Admin dashboard → Payments

The top of the tab holds the two switches, **Memberships** (on or off) and
**Mode** (test or live), and the live numbers: families on a free trial,
paying, past due and canceling, revenue a month, and any still choosing a
plan. Each step has a light (green done, amber still to do, red broken), and
the tab itself carries a dot of the same colour.

1. **Connect Stripe.** Paste the secret key from Stripe → Developers → API keys
   (`sk_test_…` to begin) and press **Check**. It shows whose account it is and
   whether that account can take payments yet.
2. **Your site's address.** The public address parents use (`https://` for live
   mode). Stripe sends parents back to it, and posts its events to
   `<address>/api/stripe/webhook`.
3. **Prices and free trial.** These are pre-filled with the prices above, and
   **Use the recommended pricing** puts them back. A preview shows what parents
   will read.
   The other settings here are:
   * a card to start the trial;
   * promo codes;
   * Stripe Tax;
   * an "I agree to the terms" box;
   * who needs a membership;
   * the order-number prefix.
4. **Create everything in Stripe.** One click creates:
   * the membership product;
   * both prices (lookup keys `bh_family_monthly` and `bh_family_annual`);
   * the webhook endpoint, with every event the site listens for (its signing
     secret is saved for you);
   * the customer-portal configuration.

   It is safe to run again. **Rather do it by hand?** takes the ids and the
   signing secret instead.
5. **Test it.**
   * **Send a test event** makes a harmless change to the product and times
     Stripe's webhook on its way back.
   * **Open a test checkout** opens the real Checkout in test mode. Pay with
     `4242 4242 4242 4242`, any future date and any CVC, and the order appears
     under Recent orders.
6. **Go live.**
   1. Activate payments on the Stripe account.
   2. With Memberships off, switch the mode to Live and paste the live key.
   3. Run step 4 again.
   4. Turn Memberships on.

   Test and live orders are never mixed.

**Webhook health** shows four things:

* the endpoint address;
* the last event received;
* any failures;
* the last test event's round trip.

The Stripe API version is pinned (`2024-06-20`).

The tab won't turn memberships on while a step is unfinished. If a setup later
falls short, the site behaves as if memberships were off, so a mistake in the
settings never locks a child out.

**Worth switching on in Stripe:** receipt emails, failed-payment emails and
trial-ending reminders. They are under Stripe's settings, in Customer emails and
in Billing → Subscriptions and emails. Leave Smart Retries on for failed cards.
Have the terms and refund policy checked before going live, and turn on Stripe
Tax wherever the business has to collect sales tax.

**What Stripe is told, and what it isn't**

* Stripe gets only the parent's email and the order number. It never gets a
  child's name, username or age.
* Stripe only ever sees the neutral `/parent-membership` addresses, never a
  family's `/parent_<name>` page. That address forwards a signed-in parent to
  their own membership page.
* The keys live in `data/billing.json`, with owner-only file permissions. They
  are never in the database or the repository, and the browser only ever sees
  masked hints such as `sk_test_…4abc`.
* Card details never reach this site.
* Each webhook goes through three checks:
  * its signature is checked, with five minutes' leeway;
  * events seen before are ignored;
  * the object is read back from Stripe before anything is written, so an event
    that arrives late, twice or out of order can't leave a family in the wrong
    state.
* Deleting a family account cancels its subscription first. Changing a
  parent's email updates their Stripe customer too.

**Testing without Stripe.** `tools/fakestripe.py` stands in for Stripe. It
covers enough of the API for this code, plus a checkout page with a Pay button,
a portal, events signed exactly as Stripe signs them, and helpers that move a
subscription along (end the trial, renew, fail a payment, cancel).
`python3 tools/billingtests.py` runs the whole path against it, with no keys
and no network. To point a dev server at it, run
`python3 tools/fakestripe.py --port 12111` and start the server with
`BLOCKHAVEN_STRIPE_API_BASE=http://127.0.0.1:12111`.

---

## The admin dashboard

`/admin-dashboard` has five tabs. **Overview** is the live numbers: worlds,
instances, host processes, player management, the Nooget ledger and the audit
log, refreshed every three seconds.

**Connections** is the same data drawn as a graph — every account as a node,
every friendship, pending request and follow as an edge. It is a plain 2D
canvas running a force-directed layout: connected nodes repel and their edges
pull like springs, while accounts with no connections at all are seated on a
slowly turning ring just outside the cluster. That last part matters — left in
the same simulation the unconnected accounts have nothing pulling them
anywhere, so they drift into a wide halo that the auto-fit then has to hold,
squeezing the part of the graph anybody reads into a corner.

**Auto-fit** keeps every node in frame as accounts arrive and links form: it
eases the view onto the graph's bounds, at the same pace whatever the frame
rate, and fits around the floating toolbar, key, totals and node card rather
than parking nodes underneath them. Panning or zooming switches it off (the
button dims with it); **Recentre** is a one-off glide back that leaves the
switch where you set it. Node size is the friend count and node colour is the
account's state (administrator, in a world, online, registered, unconnected);
clicking one pins it and lists who it reaches. It rides the dashboard's own
three-second heartbeat and merges each refresh into the layout already on
screen rather than restarting the simulation, and the key, the names and the
unconnected accounts can each be toggled off.

On a phone the Connections tab is a whole screen away from the numbers, so
**Show connection map** on the Overview panel folds the same live graph in at
the bottom of the dashboard instead. Bots are drawn in violet on the graph and
carry a violet **bot** pill in the player table; real people keep the usual
colours, and when the graph has to be trimmed people are kept first.

**Instances** lists every world and every round in it, live on a host or
asleep in the bot director, with a **Join** for the admin.

**Payments** sets up and runs family memberships through Stripe, in six
steps with a light on each. See *Memberships (Stripe)* under Family
accounts.

**Bots Zone** is the control room for the synthetic players, described next.

## Admin Tools

`admin_system` has a kit of its own in every world. Press `` ` `` (the key under
`Esc`) to swap the hotbar for it, and again to put it away; a gold
**ADMIN TOOLS** badge sits over the hotbar while it is out, and the ammo
counter reads ∞.

| Slot | Tool | What it does |
| --- | --- | --- |
| 1 | **Smite** | Kills whatever it hits outright, through shields, armour and health of any size: players, the infected, minions, barrels. One shot goes through a line of up to twelve. Hold to keep firing. |
| 2 | **Horde Horn** | In Last Light, a pack of twelve **Mannequins** where you aim, with a special every fourth blast: no cooldown and no wave needed, as fast as you can click or hold, up to a safety cap of 600 alive so the server keeps up. In any other world it raises eight Mannequins at a time that fight on your side (up to 48, twice a round's minion limit, the oldest making way). |
| 3 | **Titan Tonic** | 10,000 health, as often as you like. A medkit never pulls it back down; it lasts until you next die. The health bar turns gold and shows the real number. |
| 4 | **Blink Wand** | Teleports you to where you are looking. |
| 5 | **Purge** | Clears every infected and minion within 60 studs, quietly: a purged bomber takes nobody with it. |

**The Mannequins** are only ever the horn's: no wave calls them, and they are
not in the bestiary. They are shop-window dummies the infection got into. They
run at 40 studs a second, close to twice a survivor's 22 and well past a
Runner's 25. Each hit does 24 in Last Light, against a common's 5 (both scaled
up with the wave the same way), and 40 as minions elsewhere. To look at:

- porcelain, gloss black or tailor's beige
- jointed: a ball at each shoulder, elbow, hip and knee
- faceless, but for two dark hollows with a green pinprick in each, a thin
  painted mouth, and a crack from crown to jaw with the green showing along it
- eight looks in all: a suit, a knit sweater, a red evening dress, a tape
  measure round the neck, a SALE sash, one missing its left arm
- they move like stop-motion: upright and arms locked, the limbs jumping
  between held poses nine times a second while the body glides on, and the
  head snapping to a new angle now and then
- they sprint with their arms pinned at their sides, and chop with both arms
  at once

The look is `static/js/engine/zombies.js`. Their numbers are in
`app/game/worlds/infected.py` (`KINDS["mannequin"]`) and
`app/game/admin_tools.py` (`HORDE_PACK`, `HORN_KIND`, `ZOMBIE_MINION`).

The 600 cap holds because of a change to how the infected spread out. A crush
of hundreds round one survivor used to cost every one of them a look at every
other. Now each looks at an even spread of up to 48 neighbours, a different
spread each tick, and pushes as hard as the whole crowd would have
(`SEPARATE_SAMPLE`). An ordinary wave never gets that thick, so nothing changes
there. With 600 Mannequins on one survivor, a tick takes about 12 ms on the
dev machine, inside the 50 ms budget. Past 240 infected, the Game View draws
only the nearest 240 as full figures and the rest as silhouettes.

**None of it is in the store.** The tools are not catalogue items, so they
cannot appear in the market, a crate, an inventory, a trade, an outfit, a
bot's hotbar or a world's own kit, and the market refuses them by id. A player
gets the kit only when their signed join ticket says so, which
`app/views/worlds_view.py` writes for the administrator accounts named in
`config.ADMIN_TOOLS_USERS` — `admin_system`, unless `BLOCKHAVEN_ADMIN_TOOLS`
(a comma-separated list) says otherwise. The game server checks again on
every use, and never for a bot, so a modified client gets nowhere: asking for
the kit does nothing, and a tool forced onto an ordinary hotbar does nothing
either. The tools work through every world's own rules about when a player may
fire (a warm-up, a race, a hiding phase); each keeps its own rate on the server
whatever a client sends. Everyone else in the round sees them in the
administrator's hands.

**Off the record.** A session in which the kit came out books its play time
and nothing else: no kills, score, wins or badge progress, so a Smite spree
never tops a world's leaderboard or levels a badge. The code is
`app/game/admin_tools.py`, with what each
tool does in a world in `admin_smite`, `admin_horde` and `admin_purge`
(`app/game/instance.py`, Last Light's in `app/game/worlds/last_light.py`);
`tools/admintests.py` covers it without a server.

## Bots

BLOCKHAVEN can fill itself with synthetic players. A bot is a real account
(`users.is_bot = 1`, with a row in `bot_profiles`): it has a name, an about-me,
a join date, an avatar and an inventory, friends, a comment wall, game stats
and a presence, and everywhere a player can see it, it looks like anyone else.
Only the admin dashboard and the terminal tell them apart.

### How 100,000 bots cost almost nothing

The whole design rests on one observation: **a round nobody real is watching
does not need to be simulated, only to be believable when somebody arrives.**
So there are two tiers.

- **The director** (`app/bots/director.py`) runs in the web process, once a
  second, and holds every bot's presence in flat arrays — state, world,
  instance, next wake-up, a handful of trait floats — rather than objects. Bots
  are woken by a timing wheel keyed by second, so a tick touches only the bots
  whose moment has come. It keeps the online count on the peak curve, picks a
  world and an instance for bots that want to play, and sends them home when
  their session ends. Measured on a desktop-class CPU:

  | Bots | Load (background thread) | Held in memory | Tick, steady state | Snapshot |
  | --- | --- | --- | --- | --- |
  | 100,000 | ~3 s | ~34 MB | ~0.5–3 ms | 6 MB |
  | 200,000 | ~6 s | ~100 MB | ~7 ms, worst ~70 ms | 12 MB |

  The loop runs once a second, so even 200,000 bots use under 1% of a core;
  a Raspberry Pi 3 is several times slower per core and still mostly idle.
  The site serves normally while the director loads (see `bottests.py
  scale`).
- **Sleeping rounds.** An instance holding only bots never reaches a game
  host. It lives in the director as a closed-form model (`dormant.py`): the
  flag captures, the cart's progress and round wins, the Burger Tycoon plots'
  income and upgrades all advance from elapsed time when anyone looks, not
  tick by tick. It shows in every player count, the world list, "Now Playing"
  and the world page's player list exactly like a live round, and its numbers
  move when bots leave or arrive — it just costs nothing.
- **Waking mid-round.** When a real player presses Join, the director picks
  the instance (it pulls people towards populated rounds), and if that round
  is asleep it is **hydrated** on the game host: the score, the timer, a flag
  already out, the cart part-way up the track, restaurants already built, and
  the bots spread across the map rather than stacked on a spawn. Once the last
  real player leaves, the bots in it stand still -- nobody is there to see
  them, so they stop thinking, moving and fighting, and a round of bots costs
  next to nothing on the game host -- and after `Sleep after` seconds (30 by
  default) the round goes back to sleep, bots and score included. Either way
  it keeps counting as a full, running instance everywhere players look.
- **Live bots** (`app/game/bots/`) only exist in rounds with a real player.
  Each has a brain that perceives, keeps goals scored by utility and its
  persona, and moves on a nav grid built once per map (cached in
  `data/navcache/`) with flow fields to the objectives and a budgeted A* for
  everything else. Bots near a real player think at full rate and aim for
  real; bots far away think a few times a second and settle their fights by
  odds, so a busy round with 20 bots stays well inside the 20 Hz tick.
- **Weapons.** A bot fights with its own hotbar, laid out from its own
  inventory (`app/bots/arms.py`). It buys the shelf weapons its persona
  favours -- the Longshot for a sniper fan, a sword for someone who likes it
  close -- a hammer if it builds, a medkit if it plays support, and, if it is
  a veteran or a collector, a weapon or two from the Event Armory. The free
  three keep their places; what it bought fills the empty slots and then
  takes over from the free weapon that does the same job, and the pistol
  always stays. In a fight it picks the weapon that suits the range and,
  like anybody, reaches for one it bought before the free one that does the
  same job. Bots made before they had weapons of their own are armed when
  the director starts (paid for from their balance, in the background), and
  every bot's hotbar is laid out again from what it owns.
- **Hotbar changes.** Bots change up what they carry, the way players do.
  *Hotbar changes* under In-Game Behaviour in the Bots Zone sets the chance
  per minute (2% by default, 0 turns it off). Each bot's persona scales it:
  collectors and chaotic players change more, the most skilled stick with
  what works. Once a minute the director rolls it for every bot in a round,
  asleep or live; between games, bots plan their loadout instead (*Loadout
  planning*, under Dynamic Modifiers below). A bot that comes up gets a different pick and order, only
  ever from what is already in its own inventory (`arms.change_up`): nothing
  is bought or given, the pistol stays in slot 1, and a bot that owns only the
  free three keeps them. A bot in a live round is sent its new hotbar and
  swaps when it isn't fighting (or on its next life); everyone in the round
  sees the new weapons, and while a world's own kit is in its hands only the
  hotbar behind the kit changes. The Bot Stats counters include
  `hotbar_changes`.
- **Bodies.** A person's movement is simulated in their own browser
  (`static/js/game/physics.js`): their box is moved one axis at a time
  against the map's solid parts, stepping up low ledges, landing on floors and
  bumping heads on ceilings. A bot has no browser, so `app/game/bots/body.py`
  is that same routine on the server, fed the solids the server already keeps
  for hit detection, and split into sub-steps short enough that a 20 Hz tick
  cannot carry a body through a thin floor or wall. Bots jump for a ledge the
  way a player does -- up the side, then over -- and one that falls short
  twice gives up on that way round. The nav graph only links a jump or a drop
  when there is headroom above the lower spot, so no path asks a bot to jump
  through a roof; a path always starts from the floor the bot is standing on
  (never the walkway above it); a chase aims at where the other player is
  standing rather than where they are mid-jump; and a bot steps round the rim
  of a shaft its path brushes instead of walking off it. The browser physics
  sub-steps the same way on a slow frame, so a long fall during a stutter
  cannot skip a floor either, and a spawn point with no room for a body (two
  of Fortress Team 2's forward spawns were inside a staircase) is moved to the
  nearest clear spot in the same room.

Nothing is written to the database per tick. Presence is written when a bot
logs in or out; game stats are written when a bot leaves a round; the
director snapshots itself to `data/bots/state.json` every few minutes so a
restart comes back mid-game instead of everyone logging in at once, and bots
whose time away ran out while the server was down drift back over a quarter
of an hour rather than in one burst.

On disk a bot costs what a player costs — about 3.5 KB, most of it the items
in its inventory — so 100,000 bots add roughly 360 MB to the database and
200,000 about 725 MB.

### Presence and the peak curve

The **Presence & Schedule** tab sets a daily curve: the share online at the
peak (90% by default), the share at the quietest hour, the peak window, how
long the ramp in and out takes, and a weekend boost. Each bot's own schedule
shifts that curve — night owls come on later, early birds earlier — and the
controller wakes whichever bots suit the moment. A bot that goes offline stays
away for a time drawn from `Offline for` (1–48 h), comes back for a session
from `Online session`, and after logging in waits `Online delay` (1–4 min)
before it joins a world or answers anyone. Messages sent to an offline bot
wait until it is online and past that delay.

### Personas

Every bot draws one tag from each core group — schedule, skill, focus, social,
voice — and a few extras (temper, weapon, age, favourite worlds, interests,
and your own custom tags). The tags *are* the bot: they set its traits, which
set when it plays, which worlds it queues for, how it fights and whether it
plays the objective, how often it goes off on a tangent or gets tilted, who it
befriends, how it types, and each tag's line goes into the persona block the
language model sees. The Personas tab shows every tag with how many bots carry
it and lets you weight how often new bots draw it.

Settings carry a scope badge so it is clear how each is applied:

| Badge | Meaning |
| --- | --- |
| Universal | one value for the whole platform |
| Per-bot range | each bot draws its own value from the range, nudged by its persona |
| Base × persona | the value is a baseline that each bot's tags raise or lower |

### Social behaviour

- **Friends.** Two bots need `Friend depth` shared tags (2 by default) before
  either sends a request; each bot aims for a friend count inside
  `Max friends`, social butterflies near the top and loners near the bottom.
  Candidates come from an inverted tag index, so finding them does not scan
  the population.
- **Chatter.** Online bots comment on the walls of bots they share tags with,
  each at its own pace inside `Comment interval` (1–5 h by default), reply
  when someone writes on their own wall, post status updates and like
  friends' posts. A global per-minute budget keeps the model free for chat.
- **Direct messages.** A bot answers DMs once it is online, after a
  human-looking delay -- shorter once the two of them are actually talking
  (see Dynamic Modifiers below).
- **In-game chat.** Each live round has **one conversation**: a single
  transcript per instance, shared by every bot in it, holding what everyone
  said -- people and bots, in order -- with the kills, captures and other
  announcements the round made in between. Every bot that speaks reads that
  same transcript (the last `Chat lines of context`, 40 by default, within the
  context limit), so a bot answering a question knows what the other bots
  already said, and its own line goes into the transcript the moment it is
  written, before it has finished "typing", so the next bot does not say the
  same thing. The conversation starts when the first real player is in the
  round and is thrown away when the last one leaves; the next visitor starts
  a new one. Bots answer when they are spoken to or named, greet people who
  join, react to what happens in the round and to each other, now and then
  speak up on their own when the chat has gone quiet (`Bots speak up
  on their own`, every 30--90 s), answer team chat in team chat (the other
  team never sees it), and fire off quick reactions (a kill, a death)
  without the model. Every line they write has the round's state underneath
  it as background -- the score, where both flags are and who has them, the
  cart's progress and checkpoints, the clock, the restaurants, and the bot's
  own team, job and kills -- which it may bring up or not, the way a player
  knows the score without announcing it in every message. The Messages tab
  shows each live round's conversation as it happens.
- **Votes.** When a round ends in a team-scramble vote, most bots vote
  (`Vote after a round`, 85% × how social they are), each after its own pause
  (`Time before voting`, 2--12 s, longer for AFK types and newer players): the
  losing side leans towards a scramble and the winners against it, and now
  and then one says so in chat.

### Dynamic Modifiers

Short-lived boosts that start when a conversation (or a game) does and fade
once it goes quiet, each on its own switch on the **Dynamic Modifiers**
subtab, which also shows what is active right now.

| Modifier | What it does | Defaults |
| --- | --- | --- |
| Conversation momentum (DMs) | After two back-and-forths the bot's reply delay is cut by 30%, 10% more per further turn, never more than 70%. How quickly the person answered decides how much of it is left: straight back keeps all of it, a pause fades it, and after the decay time it is gone and the count starts again. A bot mid-conversation also puts off logging off. | 2 turns, 30% + 10%/turn, 70% max, 60 s decay |
| Chat heat (in-game) | Each of a player's recent lines adds 35% to the chance a bot answers them, fading over the decay time, up to +150%. The bot they were just talking with is favoured to answer again, and a hot chat can pull in a second voice. | +35%/line, +150% max, 60 s decay, 60% partner, 20% second voice |
| Bots answer each other | A bot's line can draw an answer from another bot (70% when it names them), each further bot-only line half as likely, and the exchange drops after three bot lines in a row until a real player speaks. | 22%, halving, 3 lines |
| Loadout planning (between games) | Away from a round, a bot looks through its inventory and chooses which weapons to take into its next game (`arms.plan`). Mostly it settles on its favourites; now and then (more for an explorer) it tries something different. Only ever items it already owns: nothing is bought or given, and the pistol stays in slot 1. *How often (loadout)* is the chance per hour, scaled by persona (collectors and chaotic players more, the most skilled less); *Just after a game* boosts it when a bot leaves a round, half as much again after a rough game (more deaths than kills), when it is also keener to try something new, and the boost fades over the decay time. *Offline bots too* lets bots that are offline sort theirs as well. In a round, *Hotbar changes* (In-Game Behaviour) takes over. Counted as `loadout_reviews` and `loadout_changes`. | 12%/hour, +200% after a game, 90 min decay, offline bots on |

### Speech Events

Things that happen in a round are reported by the game host (from rounds a
real player is in, over the channel its chat already uses) and give the bots
there something to say. Each bot is told what happened *from its own side* --
"an enemy, Fox, just grabbed YOUR team's flag" for one team, "your teammate
Fox just grabbed the enemy flag" for the other -- and the side decides who is
likeliest to speak. The chance for each event is a slider on the **Speech
Events** subtab, grouped by world:

| Worlds | Events |
| --- | --- |
| Every world | someone joins, a killing spree (3/5/8/12), a spree ended |
| Capture The Flag, Blackout Relay, Fortress Team 2 | new round, a minute left, round over |
| Capture The Flag, Blackout Relay | flag stolen, carrier down, flag returned, capture |
| Blackout Relay | lockdown, overtime, sudden death |
| Fortress Team 2 | gates open, checkpoint reached, the final stretch |
| Burger Tycoon | restaurant claimed, a purchase (dearer ones are bigger news), restaurant finished |
| Last Light | new area, wave incoming, wave cleared, Tank, Tank down, survivor down, revive, pinned, shoved off, lure rung, wiped, a special spotted (and where), somebody swarmed, the last one standing, the last few infected, a new best wave, going solo, a regroup, a squad on the high ground, out of ammo, a clutch revive, a barrel blast, covered in bile |

Up to two bots react to one event, the same kind of event then waits out a
cooldown in that round, several notifications about one moment (the flag is
taken *and* the team is locked down) get one reaction, and the round stays
"buzzing" for a while afterwards -- bots are likelier to answer each other and
the players, so an event turns into a conversation. When the language model
is switched off or down, events fall back to short stock lines ("they have
our flag", "nice cap"); when it is only busy, the moment goes unanswered
instead, as it would for a player who missed it.

### Bots in Last Light

In Last Light the bots are survivors with minds of their own
(`app/game/bots/survival.py`), not escorts for whoever is real. They team up
the way people in a co-op lobby do: two or three who drift together (each
bot's preferred size is its own, and three -- a real player counting as one
-- is the most there ever is), a couple who tag along with a real player for
a while, the odd one who wanders off alone and comes back when it gets
hairy. Squads form, close in on each other when a Tank arrives or half the
team is down (each still its own squad), change leader when the one in
front goes down, and lose members to tangents -- mostly between waves,
mostly the loners and explorers. Nobody follows a person for ever, and
somebody standing still -- above all in the safe room -- is boring company.

**The whole map.** Each area is known as a grid of places: one on the ground
in every 30-unit cell a body can reach and get back from, and one up on
whatever roof, deck or boxcar is there, each known for its height, how open
it is, how near the infected come out and what it is near. Every plan is a
place, scored against where the rest of the team is standing right now,
where another squad already said it is going, where nobody has been for a
while, and the way this squad set off from the safe room -- so squads fan out
across the area instead of milling about the spawn or the same few
landmarks, and a spot somebody fell off is never picked again. On a 300
second headless run with sixteen bots this took the share of bots near the
safe room from 55% to under 5%, the biggest clump from about seven to three,
and the cells walked from 79 to over 170.

Each squad, or a bot on its own, picks a plan by the personas in it and how
the round stands. Between waves: hang about in a ring facing each other,
explore the landmarks (the rail yard, the hedge maze, the island), wander the
streets, walk a patrol round one edge of the area, search a building spot by
spot, climb about on roofs and boxcars, keep watch from up high, stock up
before the wave, take a breather (a few seconds AFK at a time), mess about,
go and see what that bang or that bell was, or press the lure just to see
what it does. In a wave: hold a spot (each facing out, shuffling now and
then), take the high ground, roam with the fight, kite the horde round the
block, flank it, stand guard over a real player or a newbie who is out in
it, fall back when a spot is overrun, and hunt the last few. Each
area's places are known for what people do with them, so nobody sensible
holds the graveyard, the maze, the waterline or the mine while a wave is on.
A plan just tried is less likely next, so a wave is not spent on one roof.

Movement is a player's: a squad member keeps a loose place beside or behind
the one in front (re-picked every so often), reacts to it moving after a
beat (a slower beat for newbies and AFK-prone players), runs to catch up and
shift-walks to settle, looks out over the street while it waits, and a leader
who has left its squad behind stops and lets them catch up. Long calm walks
curve rather than run on rails, are walked (or jogged and walked by turns)
with a glance to the side now and then, and nobody stops on the exact patch
another did. Between waves bots stand about, hop on things, take out
another gun for a second and put it back, celebrate a cleared wave with a
hop, and go AFK by the usual rates; in a fight they back off a step or two
from one that gets too close while they shoot. Over all of
that come the emergencies: struggling free of a pin, crawling towards help
when downed, shooting a pinner off a teammate, getting out of acid, backing
off a Tank, picking people up (real players first, then the squad; one
revives, up to two stand over them facing out), restocking, patching up,
falling back when swamped, and ringing the area's bell, siren or horn when
the team is drowning.

| Persona | In Last Light |
| --- | --- |
| Loner, Shy | goes off alone far more; never tags along with real players |
| Social butterfly, Friendly, Newbie | joins squads and real players; newbies trail behind and sometimes get lost |
| Team player, Wholesome | tight squads, revives from further away, covers whoever is reviving |
| Explorer, Chaotic, Kid | wanders, searches and climbs between waves, goes to see every noise, hops about, presses the bell for fun |
| Chill, Adult | walks rather than runs, takes breathers |
| Sniper main, Veteran | heads for the high ground and keeps watch |
| Fragger, Shotgun rusher, Melee maniac | up front, roams, hunts the last infected |
| Tryhard, Competitive, Streamer wannabe | kites the horde round the block, flanks it |
| Zombie survivor, Objective player | knows the crates, stocks up before each wave, calls regroups, rings the lure at the right moment |
| Chatty, Trash talker | calls out specials ("bomber by the diner") and talks about the round more |

The **Last Light** submenu under In-Game Behaviour sets squads and callouts
on or off, squad size (two or three), lone wolves, cohesion, playing with
real players, how hard squads spread over the map, how varied their
breathers are, exploring between waves, the high ground, hunting stragglers, the
noise-maker, revive reach, regrouping, keeping clear of spawns and practice
in the holdout, and shows every Last Light round's squads and lone wolves
live. Bots waiting in the bunker put a few rounds into the practice dummies.

Detail follows attention here too, with one addition: a dead or waiting
player's spectator camera tells the server whose shoulder it is over, and the
bots near *that* survivor run at full detail, so a spectator never watches
fights settled by the odds. Trouble (somebody downed, pinned, a Tank) wakes
the bots close by straight away instead of on their next slow think. When the
language model writes a Last Light line it knows the bot's squad, what it is
doing, where it is, its health and ammunition, and how co-op players type
("rez me", "omw", "tank by the church").

### The language model

Everything a bot writes comes from an OpenAI-compatible endpoint, by default
`http://10.0.0.139:5000/v1` (LM Studio, llama.cpp, TabbyAPI,
text-generation-webui, KoboldCpp, Ollama and vLLM all work). On start and on
**Probe** it asks the server everything it will say — the loaded model and its
context length, the sampling settings in force, the chat template, and a
tokenizer it uses to calibrate token counting — and applies them: the sampling
settings are sent with every request unless you override one on the Language
Model tab, and in completion mode the server's own chat template is rendered
locally (a sandboxed Jinja subset) so the prompt is exactly what the model was
trained on.

Every request is built the same way: the **system message** for that kind of
interaction (comment, wall reply, DM, in-game chat, post, usernames, profile;
all editable on the Prompts tab), then the bot's **persona block**, then the
content — the comment section, the conversation or the chat so far. The
context is capped at `Context limit` (16,000 tokens by default, or less if the
server's context is smaller) and culled oldest-first, for chats and comment
sections alike. Requests go through a priority queue with a rate limit and a
circuit breaker: in-game chat first, usernames and profiles last, and when the
endpoint is down the bots simply stay quiet and the creation pipeline falls
back to its built-in generators.

**Reasoning models.** Models that think before they answer (Qwen3 and its
successors, GLM, DeepSeek R1, gpt-oss and the like) spend a reply's token
allowance on their notes first. `Reasoning effort` on the Language Model tab
sets how hard they think for every request: *Off* (the default -- in-game
chat stays fast), *Minimal*, *Low*, *Medium*, *High*, *Extra high*, or
*Model default* (nothing is sent). The effort goes out the standard way, as
the OpenAI `reasoning_effort` field (vLLM, SGLang, LM Studio, Ollama,
llama.cpp, text-generation-webui), and also as the chat template's own
variables, which reach the model through `chat_template_kwargs` (llama.cpp,
vLLM, SGLang) or `template_vars` (TabbyAPI), or are rendered straight into
the prompt in completion mode: `reasoning_effort` for models that read an
effort, `enable_thinking` for Qwen3 and GLM, `thinking` for DeepSeek V3.1 and
Granite. *Off* sends `reasoning_effort: none` and turns those switches off
(gpt-oss cannot stop thinking, so its template gets *low*), and a Qwen3 model
that is seen thinking anyway (LM Studio passes no template variables) also
gets its own `/no_think`. A server that refuses a field or a value -- vLLM
only takes low, medium and high -- is asked again without it and not sent it
again until the effort changes.

A model asked to think gets the `Thinking allowance` (1,024 tokens) on top of
every reply length, scaled by the effort: a quarter at Minimal, half at Low,
double at High, four times at Extra high. After every probe one small
request checks whether the model thinks even when asked not to; if it does
(or any reply turns out to be all notes, which is then asked again at once),
it gets the allowance too. The notes never reach a player: `<think>` blocks,
blocks the template opened itself, blocks cut off before they closed, the
separate `reasoning_content` field and gpt-oss's analysis channel are all
taken out. The Language Model tab shows the effort and what the model does
under **Thinking**, and **Recent requests** says why any reply came back
empty (all its tokens spent thinking, cut off before any text, the model
ending its turn at once) -- hover a row for its token count and finish reason.

**Empty replies.** Chat requests carry only the stop strings set on the
Language Model tab, never the ones the probe read from the server
(llama.cpp's `/props`, an Ollama Modelfile): the server applies its own
whenever a request names none, and echoing them back can stop a model whose
turn opens with one of those tokens before its first word. A reply that
still comes back with nothing at all -- no text, no notes, finished rather
than cut off -- is asked once more with nothing but the messages (no stop
strings, no reasoning fields, no `/no_think`); if that answers, the model is
asked that way from then on (until the effort changes or the endpoint is
probed again), and Recent requests says so. If it is empty both ways, the
note says so and lists what the first try sent, which points at the model
or the server's chat template rather than this client. Notes are read from
every field servers put them in -- `reasoning_content`, `reasoning`,
Ollama's `thinking`, OpenRouter's `reasoning_details` -- and content that
arrives as a list of parts (text and thinking) is read as such.

Each bot has its own folder, `data/bots/accounts/<shard>/<id>-<name>/`, with
`account.json` and a `logs/` directory holding one log per conversation —
`kikamu Comment Section`, `Chat Conversation With kikamu`,
`In-Game Chat In World Burger Tycoon`, `Status Posts` — and each request is
given the log for that bot and that conversation only. The dashboard's bot
drawer reads them.

### Profile settings

Each new bot is dealt its own privacy and account settings, the way real
players end up with a mix: the **Profile Settings** submenu under In-Game
Behaviour has one row for every privacy setting a profile has (friends list,
inventory, deaths and K/D, the server they are on, online status, who may
comment) with the chance of *Everyone*, *Friends only* and *Only me*, plus
the site theme and the floating message bubble. The chances in a row always
add up to 100%, and each setting is drawn on its own. The site then treats
the bot exactly as it treats a person with the same settings -- its profile
page, the market and other bots' comments all respect them. Bots that
already exist keep what they have; switched off, new bots keep the site
defaults.

### Creating bots

**Bot Creation** generates bots on demand (type a number, press Generate) or,
with its switch on, grows the population towards a target in the background.
Each bot is made in order: a name (the model is shown your example usernames
and asked for more; names that are taken are handed back to it as taken and
it is asked again, and after `Duplicate-name retries` the built-in generator
fills the gap rather than hang), then its persona and traits, a profile, an
inventory and outfit, a join date from the configured range, a play history in
proportion to its age, and friendships it would already have made. Each batch
is one database transaction.

**Pets for bots** (`app/bots/petgen.py`). *Arrive with a pet* (a slider, 0 to
100%, 25% to begin with) is the chance a new bot is created with a pet
following it about. Each one is designed from scratch and stored exactly as a
player's is -- her species item and outfit bought on the market and paid for
in the bot's ledger, her `pets` row, a `pet_care` row and `avatars.pet` -- so
she stands beside the bot in its profile preview and thumbnails, follows it
into every world (the pet AI in `static/js/game/pets.js`), and answers every
pet call a player's pet does. No two are alike:

* the species is weighted by what the bot could afford (an Epic pet costs
  more than twice a Fern) and by its persona (night owls lean to Luna, the
  chaotic to Ember, explorers to Pixel, the kind to Mochi)
* a name no pet on the site already has, from a long list of pet names, then
  with a title (*Captain Biscuit*), then with a little variation
* one of five colour schemes -- the species' own colours with a personal touch,
  analogous, contrasting, one family in two shades, or one bright colour against
  a neutral -- built only from the colours the pet editor offers, in a look no
  other bot's pet has (Pixel's LED eyes always a bright one)
* one to three persona tags that fit together (never Shy and a Show-off, never
  Sleepy and Energetic), nudged by the bot's own traits
* an outfit of none to four pieces of the pet wardrobe, more for a fashionable
  bot or a *Pet lover*, and a bond with her in proportion to how long it has
  had her

Pets draw from a random stream of their own, so the rest of every bot is drawn
exactly as before. **Shuffle pets**, under the slider, deals pets afresh to
the bots already there: every bot that is not in a live round loses the pet it
has (and her outfit), and at the slider's chance is given a brand-new one. It
runs as a background job like the loadout shuffles, with a live count beside
the button (*N of M bots have a pet*); players' pets are never touched. A
bot's drawer shows its pet: her name, species, persona, colours and outfit.

### Bots Zone

The admin tab has a live header (every count, a chart of online and in-world
bots against the target curve, and a master switch), then one subtab per
area. **Bot Stats** lists every bot with its tags, state, world and round,
friends against its target, latest comment, K/D and when it will next change
what it is doing; clicking one opens a drawer with its persona, traits,
schedule, friends, comments, stats and its conversation logs, and buttons to
bring it online, send it to a world or offline, or delete it. The other tabs
each open with the feature's own switch, followed by that feature's settings;
**Dynamic Modifiers** and **Speech Events** also show what is live right now
(conversations with momentum, rounds with chat heat, the latest events and
who reacted). Every change applies live, with no restart.

The terminal read-out splits people from bots too: meters show people as `█`
and bots as `▓`, counts read `people+bots`, and a `bots` line shows online,
in-world and sleeping-round totals and the model's queue.

## Development tools

```bash
tools/devserver.sh start --port 8972 --no-https   # start/stop/restart/log
tools/sitetests.py                      # HTTP-level tests for the website
tools/sitetests.py --https              # ...the same suite over TLS
tools/checkmaps.py                      # static map validation
tools/checkeffects.py                   # Unusual effects vs the shapes that exist
tools/simclient.py --world blackout_relay --bots 4 --seconds 20
tools/gametests.py                      # full gameplay test suite
BLOCKHAVEN_TLS=1 tools/gametests.py     # ...over HTTPS and wss://
tools/gametests.py ctf combat tycoon    # or a subset
tools/gametests.py survival             # Last Light: the area map, a wave, shooting it
tools/mapcheck.py                       # geometry QA for every map
tools/mapcheck.py ironvale              # ...or just one
tools/mapcheck.py lastlight             # each Last Light area on its own, routes from its safe room
tools/mapcheck.py plunder_bay --area shoals   # ...one map of a world, built alone (seconds)
tools/relaytests.py --solo stepwells    # Blackout Relay: one map, catalogue to bots
tools/lltests.py --solo tvstation       # Last Light: one place
tools/eventtests.py whodunit --solo riad   # an event world: one area
tools/shots.py last_light tvstation     # pictures of a map (--cam, --intros, --thumbs)
tools/roundshots.py prop_panic farm --when on+3 --as hider   # a round of bots as somebody in it sees it:
                                        # the real Game View, HUD and all, given what a server would send
tools/tlstests.py                       # certificate discovery and chain tests
tools/install_cert.py                   # with no arguments: check what is installed
tools/pettests.py                       # pets: shop rules, Edit Pet, the descriptor, Pet Zone care (no server)
tools/familytests.py                    # family accounts: rules, Safe Chat, privacy, metering, evidence, pages (no server)
tools/familytests.py modern             # ...just the modern landing page and the interface cookie
tools/billingtests.py                   # memberships end to end against a fake Stripe (no server, no keys)
tools/fakestripe.py --port 12111        # the fake Stripe on its own; start the site with BLOCKHAVEN_STRIPE_API_BASE pointing at it
tools/admintests.py                     # the Admin Tools: who gets them, each tool, never in the store (no server)
node tools/pettests.js                  # the pet rig, the follower AI and the Pet Zone's acts, headless
node tools/petsheet.js --scale          # render the pets to a contact sheet
node tools/haventests.js                # the dome's town: layout, walking, crossings, cars, headless
node tools/haventests.js 20 400         # ...more towns, run for longer
tools/bottests.py                       # bot unit tests, headless rounds, scale
tools/bottests.py pets                  # ...just the bots' pets: designs, creation, Shuffle pets
tools/bottests.py scale --bots 100000   # ...just the scale test, bigger
tools/mockllm.py --port 5055            # a stand-in language model endpoint
```

`bottests.py` needs no server and works in a throwaway data directory. The
unit group covers names, personas, the chat-template renderer and the
sleeping-round models; the chat group checks the one conversation per round
(lines past the host's own buffer, a bot's line in the transcript before it
is sent, team chat, the conversation ending with the last player), the
Dynamic Modifiers (momentum and its decay, chat heat, the bot-to-bot limit),
each speech event from both sides, the events and game state the host
reports, and the chat relay end to end with the language model stubbed out;
the live group plays every world headless on a simulated clock with bots and
a stand-in real player and checks that they move, fight, take objectives and
wake mid-round, that no bot is ever inside the map's geometry or needs
rescuing from the void, that ledge jumps land on the ledge, that bots vote
after a round with staggered delays, and that a round with no real player
stands still, and that Last Light bots form squads of no more than three,
play on their own, keep away from the spawn, walk most of the map, do all
sorts rather than only hold and hang out, get about the area, follow their personas, honour the Squads switch, put the
bots a spectator watches at full detail and practise in the bunker; the
profiles group checks the profile-setting chances and that
created bots carry them, that most new bots carry weapons they bought and
that the backfill arms older ones (once), that a hotbar change only ever uses
what is in the bot's inventory and that the minute's roll only picks bots in
a round, and that loadout planning only uses the inventory, never picks a bot
in a round, honours its switches and is likelier just after a game; the live group also checks that bots fight with the weapons they
bought rather than the free pistol, and that a bot in a round swaps to its
changed-up hotbar and everyone is told; the scale group creates thousands of bots, loads
them and times the director; the llm group runs the model client against the
stand-in server playing every kind of reasoning model, in chat and completion
mode, and checks that each chat line has an answer and none of the notes,
and that every reasoning effort reaches the server under each of its names.
`mockllm.py` answers like a llama.cpp server (model list, `/props` with a
chat template and sampling, `/tokenize`, chat and completions); point the
Language Model tab at `http://127.0.0.1:5055/v1` to work without a real
model, use `--dupes` to make it repeat taken usernames or `--fail` to make it
unreliable, `--think separate|inline|forced|forced-inline|harmony` to make it
behave like a reasoning model, `--strict` to make it refuse fields it does
not know, and `--efforts low,medium,high` to make it refuse other efforts the
way vLLM does.

`familytests.py` needs no server either. Its groups prove the rules rather
than assume them: Safe Chat against a list of lines it must stop and lines it
must let through; parent accounts, sessions and the shared username space;
friend approval in both directions; Safe Chat on messages and profile comments
both ways; child accounts missing from every stranger-facing list but
findable by exact username; daily limits, the warnings, the kick and quiet
hours from simulated heartbeats; the market and crate switches; bots never
reaching a child; in-game chat masking; the dashboard reports; every claim
the landing page makes about another platform (dated, from the year it says,
linked to its source, the quotes word for word); and every family page and
API over HTTP, including the CSRF check and the landing page showing every
source (`tools/familytests.py shield play` runs just those groups).

`haventests.js` needs no browser and no server: it loads the dome's script
with a seeded random number generator, so every run is the same run. For a
number of towns of each size (mirrored and not, every season), it checks the
layout as built:
* the sidewalks join up and keep clear of everything;
* every spot has a clear way in and out on its own side of the streets;
* every curb a kid waits at is on the sidewalk;
* both cars' loops stay on the road.

Then it runs each town and checks every frame:
* nobody walks into the fountain, a wall, a pond, a tree or a lamp;
* no car touches a kid, the dog or the other car;
* nobody gets stuck or waits at a curb for long;
* the seesaw moves under whoever rides it, and they stay on their seats;
* nobody leaves the island;
* two kids never stand in each other for more than a moment.

The wizard's dome and the comparison card are run too.

`gametests.py` asserts exact outcomes in empty rounds — a flag captured, a
cart pushed — so run it against a server started with `--no-bots` (or
`BLOCKHAVEN_BOTS=0`); with bots on, they share the round and are entitled to
take the flag first.

`tools/tlstests.py` needs no server: it mints throwaway certificates with
openssl into a temporary directory and points the discovery code at them, so
the bundle layouts, the chain assembly and the refusals above are proved
rather than assumed. The rest of the test tools follow `BLOCKHAVEN_PORT`, so
they and the server agree by default. Both suites can be pointed at the encrypted listener, which is how
the TLS path gets exercised rather than assumed: `--https` for the site tests,
`BLOCKHAVEN_TLS=1` for the gameplay ones, which then drive real `wss://`
sockets through the same listener the pages come from.

`BLOCKHAVEN_TYCOON_COINS=200000 python3 main.py` starts every Burger Tycoon
crew with a large float, which is handy when you want to look at a finished
restaurant without building one first.

`gametests.py` drives real websocket clients against the running servers and
asserts on what the servers broadcast: flag captures, damage and the kill feed,
fire-rate clamping, movement correction, cart pushing, tycoon buying and
income, instance overflow, visit accounting and the end-of-round shuffle vote,
and (`stall`, in-process) that a connection which stops reading never holds up
the tick.

`mapcheck.py` needs no server; it builds each map and audits the geometry:

| Check | Catches |
| --- | --- |
| z-fighting | two surfaces on one plane, facing the same way, overlapping |
| decor over a void | paint, paths or plates that run off an edge or across a stairwell |
| lights in the air | neon that is not fixed to a ceiling, a wall or a step |
| walk-through clutter | anything without collision standing where a player can walk |
| loose decor | a decorative part touching nothing at all |
| mirror symmetry | a solid with no twin across the middle (maps that set `MIRROR_AXIS`) |
| spawns and markers | spawns inside walls, without clearance, or over holes |
| playfield | holes in the ground |
| routes | every objective reachable *and* leavable (skipped with `--fast`) |

Ironvale is held to all of them; the older maps are reported, not fixed.

## Data

Everything lives in `data/blockhaven.sqlite3` (WAL mode). Delete it, or run
with `--reset`, to start over. Bots add `data/bots/` (one folder of logs per
bot and the director's snapshot), `data/navcache/` (nav grids, rebuilt
whenever a map changes) and `data/mapcache/` (each world's built map, so that a
restart reads it back instead of building it: `app/game/maps/cache.py`; rebuilt
whenever the game's code changes, and safe to delete). `data/secret.key` holds the HMAC secret used for
sessions and join tickets. `data/billing.json` holds the Stripe settings and
keys (owner-only permissions), written by the admin dashboard's Payments tab.
