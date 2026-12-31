# Rail Rivals (payload race) -- how its railroads work

Files: data `app/models/areas/rail_rivals/<id>.py` (AREA, TWIST, BADGES, SPEECH, describe, CANNED); place
`app/game/maps/events/rail_rivals/<id>.py` (HALF ~ (400, 250), SKY, AMBIENT, GROUND, FOG, build(b)); rules
`app/game/worlds/area_rules/rail_rivals/<id>.py`:

    from ...rail_twists import Act, Stop, Twist, flat, register
    @register
    class Elephant(Twist):
        kind = "elephant"            # = extra["twist"] of the map

script `static/js/worlds/rail_rivals/<id>.js` (rigs `<prefix>_*`, sounds `rr_<id>_*`, `global.RailTwists[kind] = function (ctx) {...}`,
`AreaIntro.register('rr_<id>', ...)`, `Thumbs.registerWorld('rr_<id>', ...)`).

Read first: app/game/worlds/rail_rivals.py docstring and the places where `self.tw` is used (every hook), app/game/worlds/
rail_twists.py (Twist base class, then Ferry, Lava and Sweep whole: they are the best models of a twist with bots, HUD,
state, selftest), maps bayou.py, firemountain.py, nightmarket.py, highland.py with their .js files (each has its RailTwists half),
kits rails.py, land.py (Land heightfield: terrain here is graded, the track climbs), newlines.py (start_yard, terminus, rim,
levers_at), common.py, scenery.py; app/models/event_worlds/rail_rivals.py for how BADGES / SPEECH / describe / CANNED look (yours have
the same shapes but live in your data module: `describe(kind, event, name, team)`); README "Rail Rivals".

## The game on every line
- Two companies (Crimson red, Bluebird blue) each push an ore cart along their own track (lanes `a` and `b`), start yards at one
  end, termini at the other, mirror-fair; the tracks CROSS once in the middle (the diamond/junction): the brawl. First cart to its
  terminus wins; teams swap tracks for race 2. 16 players.
- On each lane: 3 depots (respawns move up), brake levers beside the track, coal heaps to stoke; the cart needs a clear loading gauge
  (nothing within ~6 of the track centre, 14+ headroom in tunnels), walkable ground both sides, and flanking routes above and below
  the line; perches for snipers with two ways up; buildings to fight through.
- `b.extra.update({...})` holds accent, twist, lanes (world coordinates via land.world_lane) and the twist's own data: copy a new
  map's block (bayou / firemountain / nightmarket).
- The track should be a journey: grades, curves, tunnel, bridge, streets, 5+ named districts, each half unlike the other.
- Your TWIST changes how carts are pushed or stopped, gives both teams something to DO (hold E jobs, risks, timing) and a
  way to answer it. Announce it, show it on the HUD, let bots use it (bot_job/urgent/flee), give a job score/badge stat, write
  `selftest` rows, make `observe()` useful. Balance: a twist hinders a cart ~10-25 s at a time, never decides alone.
- BADGES: one or two ladders `("rr_<x>", "Name", "rr_<stat>", [1, 5, 15, 40, 100], [5 ranks], "description", "em_rr_<x>", "unit")`, stats
  counted by the twist (`self.score(player, points, stat, badge)` / `self.w.badge`). Paint each emblem in static/js/engine/world_emblems.js
  between the two marker lines of your map id. SPEECH ids start `rr_`.
- TWIST in the data module: kind, line, mind, says (a short clause that reads on after "On the newest lines, ..."), place.

## Checks

    $SLOT python3 tools/mapcheck.py rail_rivals --area <id>
    $SLOT python3 tools/eventtests.py rail_rivals --solo <id>                       # client,map,play
    $SLOT python3 tools/eventtests.py rail_rivals --solo <id> --only play --seconds 700
    $SLOT python3 tools/shots.py rail_rivals <id> ...

The play run must show carts reaching depots and a terminus, levers, coal and YOUR twist happening with bots
playing it, in both directions, and the selftest rows green.
