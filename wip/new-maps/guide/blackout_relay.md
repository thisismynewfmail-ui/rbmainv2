# Blackout Relay (capture the flag) -- how its maps work

Place module: `app/game/maps/relay/<id>.py` (HALF, SKY, AMBIENT, GROUND, FOG, build(b)).
Data module: `app/models/areas/blackout_relay/<id>.py`: only `AREA = {"name", "blurb"}` (blurb 200-330
characters in the voice of RELAY_AREAS in app/models/worlds.py; captures 3 / minutes 15 are filled in).
Script: `static/js/worlds/blackout_relay/<id>.js` (rigs `<id>_*`, `AreaIntro.register('br_<id>', ...)`,
`Thumbs.registerWorld('br_<id>', ...)`). No rules module: relay maps have no twist of their own; their
life is in layout, rigs and mood (rigs hear the game: flag taken, captured, returned, shots -- use it:
one great thing in every map WATCHES or REACTS to the flag carriers).

Exemplars, newest and best: relay/stepwells.py + stepwells.js, tomorrow.py + .js, corniche.py + .js,
kapok canopy.py + .js, breakers.py + .js, shellback.py + .js. Kit: relay/kit.py (read its docstring and
Half), plus app/game/maps/events/kit.py. README "Blackout Relay / The rotation / Living props".

## The game on every map
- Red's flag at the west end (-x), blue's at the east. Both teams deploy from the RELAY, the one
  building in the middle that the map turns on, each through doors on its own side: muster pads (6+ per
  team, `b.muster`). First to 3 captures or 15 minutes. 24 players.
- When a team's flag is away it respawns at its OUTPOSTS (2 per half, 3+ pads each, `b.outpost`) which
  sit across the carrier's road home (Outpost lockdown).
- Flags: `b.flag(team, x, y_top_of_pedestal, z)` on `kit.pedestal`; in a room or place of real character
  with at least three ways in/out, one of them low or hidden.
- `HALF` about (300, 215); flags at |x| ~ 230-260. Keep all scenery within ~790 of the centre along z
  (neighbouring maps are 1600 apart) and don't rely on seeing further than FOG.
- **Mirrored**: every SOLID on red's half has its exact twin on blue's (x -> -x). Build with `Half`
  (magnitudes along x) so both halves come from the same code. Decoration (collide=False, rigs) may differ:
  use it to give each side its own colour and jokes.
- At least THREE lanes that feel different end to end (e.g. a fast exposed one, a covered/indoor one, a
  high one with sniping, a low/underground one), linked across every ~60-90 units; a tunnel or
  underneath route on each half that comes up near (not on) the flag; sightlines broken so nobody snipes
  flag to flag; cover every 15-25 units on open ground. Carriers should have to choose.
- `b.relay("Name", radius)`, `b.captures_to_win`/`round_seconds` stay default, `b.intro = [3 lines]` (what
  to know about THIS place, shown as you arrive), `b.extra["accent"] = "#..."` (HUD colour),
  `b.landmark(x, z, "name")` for 10+ places (both halves), `b.camera(...)` x3-5 (spectators see these;
  make them postcards).
- Water you can stand in: shallow only (feet under, no swimming); deep water is a no-go you cannot reach, or
  a channel <= 2 deep with ways out every ~30 units.

## Checks (all must be clean)

    $SLOT python3 tools/mapcheck.py relay --area <id>
    $SLOT python3 tools/relaytests.py --solo <id>          # catalogue, map, walk, play with bots
    $SLOT python3 tools/shots.py blackout_relay <id> ...

`--only catalogue,map,walk,play` runs parts. Read the play report: bots of both teams must take and
capture flags and use the outposts; if nobody ever reaches the flag, the routes are too narrow, too long or
blocked -- look at where they get stuck.
