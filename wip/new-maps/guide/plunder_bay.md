# Plunder Bay (pirate treasure haul) -- how its islands work

Files: data `app/models/areas/plunder_bay/<id>.py` (AREA, TWIST, BADGES, SPEECH...); place
`app/game/maps/events/plunder_bay/<id>.py` (HALF ~ (170, 120), up to (200, 150) if you fill it; SKY, AMBIENT, GROUND, FOG, build(b)); rules
`app/game/worlds/area_rules/plunder_bay/<id>.py`:

    from ...plunder_twists import Twist, ballistic, creature, flat, register
    creature("golem_x", 20, half=..., height=..., head=..., name="...", aim=(..., ...))   # only if it brings creatures
    @register
    class Bubbles(Twist):
        kind = "bubbles"; title = "the bubbles"      # kind = extra["twist"] of the map

Creature codes are for good and unique: bathtub 20-23, inkwell 24-27, toadstool 28-31, hulltown 32-35, powderkeg 36-39, serpent 40-43,
xochi 44-47, lamps 48-51. Script `static/js/worlds/plunder_bay/<id>.js` (rigs `<prefix>_*`, sounds `pb_<id>_*`, `PBTwists.register(kind, {...})`,
`AreaIntro.register('pb_<id>', ...)`, `Thumbs.registerWorld('pb_<id>', ...)`).

Read first: app/game/worlds/plunder_bay.py's docstring and every place `self.tw` is used; app/game/worlds/plunder_twists.py (base class; then
Typhoon, Waterspouts and Launch whole: models of a twist with bots, creatures, tests); maps shoals.py, slip.py, sirenreef.py, typhoon.py with their
.js files and static/js/worlds/plunder_bay_twists.js (the client half's interface); kits common.py (Isle, galleon) and wilds.py; README "Plunder Bay".

## The game on every island
- Two crews (Scarlet red, Azure blue); their galleons (`galleon(isle, "red"/"blue", z)`) are moored off either end (x = -/+): spawns, holds and deck
  cannons come with them. Haul treasure into your own ship's hold: pouches 2, bars 4, jewels 6, chests 12 (dig at an X, hold E; two-handed, slow), the cursed
  idol 25 (rises on its altar two minutes from the end). First to 300 or the richest after 5 minutes. 16 players. Everybody fights with their own weapons.
- An island needs: >= 10 dig spots (`isle.dig`) in places with character (fair: mirrored or balanced distances to both ships), lots of loot spots
  (`isle.loot`), one idol altar (`isle.idol`) in the most dramatic place, mark points your twist needs (`b.mark`).
- Routes: at least three ways across that feel different (beach/shallows, interior, high), plus a cave/tunnel system (10+ headroom, lit, 2+ mouths) with
  treasure worth the detour; high ground with two ways up; a chest carrier (slow, no weapon) needs a sensible covered way home from every dig.
- Mirror-fair layout (`wilds.mirror`), decoration may differ.
- The sea: wading slows, deep water more; swimming lanes are fine but never a trap: ways out everywhere. Land is terraced (6+ heights, up to 30+).
- Your TWIST: every ~45-60 s, announced ~6 s ahead, lasts 20-35 s, makes everybody change plans, creates treasure or chances (feats count for the Old Salt
  badge: `throw(..., feat=True)`), has a counterplay, is drawn clearly (rings/shadows where danger comes), never kills without warning. Bots react (bot_tick,
  bot_job, bot_urgent, haul_weight, move_scale). `hud()`/`snapshot()` feed the client. Give `tests` rows.
- `b.extra.update({"twist": kind, "<kind>_every": [a, b], "<kind>_for": s, "warn": 6.0, "accent": "#..", "twist_line": "..."})` as shoals.py does.
- BADGES: one ladder `("pb_<x>", "Name", "pb_<stat>", [1, 5, 15, 40, 100], [5 ranks], "description", "em_pb_<x>", "unit")`, counted with `self.w.badge(player, stat)`.
  Paint its emblem in static/js/engine/world_emblems.js between the marker lines of your map id.
- TWIST in the data module: kind, line, mind, says (a short clause that reads on in "..., the new hull thunders down Shipwright's Slip, <says> -- thirty islands"), place.

## Checks

    $SLOT python3 tools/mapcheck.py plunder_bay --area <id>
    $SLOT python3 tools/eventtests.py plunder_bay --solo <id>                        # client,map,play
    $SLOT python3 tools/eventtests.py plunder_bay --solo <id> --only play --seconds 420
    $SLOT python3 tools/shots.py plunder_bay <id> ...

The play run must show both crews banking treasure, digging, raiding, the idol moving and your twist happening with the
bots reacting, nobody stuck, selftest rows green.

## Shared hooks added while building (rebase to have them)
- HOLD E in a twist: `Twist.use(player, moment) -> bool` and `Twist.unuse(player)` on the server, `use(api)` in the `PBTwists.register` definition on the
  client (return true to send E to the server); `player.extra["using"]` stays set while E is held. Use these (powderkeg, lamps, xochi...) instead of your own.
- DRY ROOMS under the waterline: `b.extra["dry"] = [[x0, x1, z0, z1, top], ...]` (the island's own coordinates): below `top` inside such a rectangle nobody
  wades, slows down or splashes. Give one for every tunnel, cellar or cave whose floor is lower than the sea (otherwise everybody down there moves at 0.6).
- LIGHT GRAVITY: `Twist.gravity(player)` (bots) with `gravityScale(api)` in `PBTwists.register` (people), `jumpScale(api)`, and `Twist.loot_gravity()` for
  treasure thrown by hand or let go of in the air; `self.w._launch(item, origin, v, moment, pull)` flies one piece under a gravity of its own.
