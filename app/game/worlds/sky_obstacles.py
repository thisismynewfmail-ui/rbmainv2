"""Sky Sprint's newer obstacles: how each one moves, in one place.

The rules (app/game/worlds/sky_sprint.py), the course kit
(app/game/maps/events/sky_sprint/common.py) and the route runner
(tools/mapcheck.py) all ask these; static/js/worlds/sky_sprint.js keeps the
same formulas for the browser, so a cannon fires everybody along the same
arc and a swing docks at the same moment on every screen.

  **cannons**   climb into the breech: the fuse burns and you are fired
                along an arc onto a landing.  A cannon on a swivel swings its
                aim on the hammer clock, so you pick your moment to get in.
  **ziplines**  grab the trolley at the top and ride the cable down -- or,
                with no cable (``hang`` 0), sit and ride a slide's chute.
  **carriers**  a swing (a trapeze, a vine, a chandelier, a metronome's
                weight) or a shuttle (a lift, a cloud, a bee) that docks at
                one side on the hammer clock: stand at the edge and it picks
                you up, carries you over and sets you down on the far side.
  **portals**   step in, step out somewhere else -- and some of them lie
                part of the time (their light says which way they go now).
  **colour floors**  a lamp calls a colour on the beat; every tile of
                another colour drops away for a moment, then comes back.
  **punchers**  pistons in the walls that punch out across the way.
  **ice**       you slide: you speed up slowly, turn slowly, stop slowly.
  **tides**     water, honey or ectoplasm that rises and falls on the beat;
                caught under it, you are washed back to your checkpoint.

A ride (a cannon, a zipline, a carrier) carries its rider along a path they
cannot steer: the route marks name it (``zip``, ``cannon``, ``carry``: the
ride's id) and :func:`prove_leg` checks the path is clear and the landing
is solid, as the route runner does for every other leg.
"""
from __future__ import annotations

import math
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

HANG = 6.6              # how far a rider's feet hang under a cable or a bar
RIDE_GRACE = 1.5        # movement allowance after a ride, for a person
CANNON_FUSE = 0.8       # seconds in the barrel before it fires
CANNON_G = 62.0         # the arc's gravity (the game's own)
LAND_CLEAR = 0.4        # a flight ends this far over its landing
SWING_DOCK = 0.985      # sin of the swing's phase at which it counts as docked
ICE_GRIP = 30.0         # how hard you can push on ice, units/s/s (dry ground: ~90)
ICE_DRAG = 7.0          # how fast a slide dies away with nobody pushing
FREEZE_GRIP = 40.0      # the deep freeze: everything is ice, a little less so
PUNCH_KNOCK = 44.0
PUNCH_UP = 14.0
PORTAL_COOL = 0.9       # a body just through a portal is not taken again yet

Vec = List[float]


def clamp01(f: float) -> float:
    return 0.0 if f < 0.0 else (1.0 if f > 1.0 else f)


def smooth(f: float) -> float:
    f = clamp01(f)
    return f * f * (3.0 - 2.0 * f)


def in_rect(rect: Sequence[float], pos: Sequence[float], pad: float = 0.0) -> bool:
    return rect[0] - pad <= pos[0] <= rect[1] + pad and rect[2] - pad <= pos[2] <= rect[3] + pad


def in_zone(zone: Sequence[float], zy: float, pos: Sequence[float]) -> bool:
    """Is a body standing in a ride's boarding zone (a rect at height zy)?"""
    return in_rect(zone, pos) and -1.2 < pos[1] - zy < 1.6


def _lerp(a: Sequence[float], b: Sequence[float], f: float) -> Vec:
    return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]


def _phase(t: float, period: float, ph: float) -> float:
    """Where in its cycle something on a clock is, 0 to 1."""
    x = ((t + ph) % period) / period
    return x + 1.0 if x < 0.0 else x


# ================================================================ ziplines
def zip_points(z: Dict[str, Any]) -> List[Vec]:
    """The line a zipline's rider follows (the cable, or a slide's chute)."""
    if z.get("path"):
        return [list(p) for p in z["path"]]
    a, b, sag = z["a"], z["b"], float(z.get("sag", 0.0))
    n = 12
    return [[a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n - 4.0 * sag * (k / n) * (1.0 - k / n),
             a[2] + (b[2] - a[2]) * k / n] for k in range(n + 1)]


def _lengths(pts: Sequence[Sequence[float]]) -> List[float]:
    out = [0.0]
    for p, q in zip(pts, pts[1:]):
        out.append(out[-1] + math.dist(p, q))
    return out


def zip_length(z: Dict[str, Any]) -> float:
    return _lengths(zip_points(z))[-1]


def zip_time(z: Dict[str, Any]) -> float:
    """How long the ride takes: an ease-in over ``ease`` then the speed."""
    ease = float(z.get("ease", 0.5))
    return zip_length(z) / float(z["speed"]) + ease / 2.0


def zip_at(z: Dict[str, Any], s: float) -> Tuple[Vec, Vec]:
    """The point ``s`` along the line, and the way it runs there."""
    pts = zip_points(z)
    lens = _lengths(pts)
    s = max(0.0, min(lens[-1], s))
    for k in range(1, len(pts)):
        if s <= lens[k] or k == len(pts) - 1:
            seg = max(1e-6, lens[k] - lens[k - 1])
            f = (s - lens[k - 1]) / seg
            p, q = pts[k - 1], pts[k]
            d = [(q[0] - p[0]) / seg, (q[1] - p[1]) / seg, (q[2] - p[2]) / seg]
            return _lerp(p, q, f), d
    return list(pts[-1]), [0.0, 0.0, 1.0]


def zip_rider(z: Dict[str, Any], tau: float) -> Tuple[Vec, Vec, bool]:
    """Where a rider's feet are ``tau`` seconds after grabbing on, how fast
    they are going, and whether the ride is over (they let go at the end)."""
    v = float(z["speed"])
    ease = float(z.get("ease", 0.5))
    if tau < ease:
        s, speed = v * tau * tau / (2.0 * ease), v * tau / ease
    else:
        s, speed = v * (tau - ease / 2.0), v
    length = zip_length(z)
    done = s >= length
    p, d = zip_at(z, s)
    hang = float(z.get("hang", HANG))
    return [p[0], p[1] - hang, p[2]], [d[0] * speed, d[1] * speed, d[2] * speed], done


def zip_release(z: Dict[str, Any]) -> Tuple[Vec, Vec]:
    """Where a zipline lets its rider go, and the hop they are let go with."""
    land = list(z["land"])
    _, d = zip_at(z, zip_length(z))
    flat = math.hypot(d[0], d[2]) or 1.0
    hop = float(z.get("hop", 6.0))
    return land, [d[0] / flat * hop, 4.0, d[2] / flat * hop]


# ================================================================= cannons
def cannon_yaw(c: Dict[str, Any], hc: float) -> float:
    """Where a cannon is aimed at hammer time ``hc`` (a swivel swings it)."""
    amp = float(c.get("amp", 0.0))
    if not amp:
        return float(c["yaw"])
    return float(c["yaw"]) + amp * math.sin(2.0 * math.pi * hc / float(c["period"]) + float(c.get("ph", 0.0)))


def cannon_muzzle(c: Dict[str, Any], yaw: float) -> Vec:
    """A rider's feet in the cannon's mouth, the barrel turned to ``yaw``."""
    p, length, pitch = c["p"], float(c.get("barrel", 4.0)), float(c["pitch"])
    return [p[0] + math.sin(yaw) * math.cos(pitch) * length, p[1] + math.sin(pitch) * length - 2.7,
            p[2] + math.cos(yaw) * math.cos(pitch) * length]


def cannon_velocity(c: Dict[str, Any], yaw: float) -> Vec:
    speed, pitch = float(c["speed"]), float(c["pitch"])
    return [math.sin(yaw) * math.cos(pitch) * speed, math.sin(pitch) * speed,
            math.cos(yaw) * math.cos(pitch) * speed]


def cannon_flight(c: Dict[str, Any], yaw: float) -> float:
    """How long the flight lasts: until the feet come down to ``land_y``."""
    m = cannon_muzzle(c, yaw)
    vy = cannon_velocity(c, yaw)[1]
    g = float(c.get("g", CANNON_G))
    drop = m[1] - (float(c["land_y"]) + LAND_CLEAR)
    return (vy + math.sqrt(max(0.0, vy * vy + 2.0 * g * drop))) / g


def cannon_rider(c: Dict[str, Any], yaw: float, tau: float) -> Tuple[Vec, Vec, bool]:
    """A cannonball's feet ``tau`` seconds after the bang (``yaw`` is the aim
    it fired at), its velocity, and whether it has come down."""
    m = cannon_muzzle(c, yaw)
    v = cannon_velocity(c, yaw)
    g = float(c.get("g", CANNON_G))
    end = cannon_flight(c, yaw)
    done = tau >= end
    tau = min(tau, end)
    return ([m[0] + v[0] * tau, m[1] + v[1] * tau - 0.5 * g * tau * tau, m[2] + v[2] * tau],
            [v[0], v[1] - g * tau, v[2]], done)


def cannon_release(c: Dict[str, Any], yaw: float) -> Tuple[Vec, Vec]:
    p, v, _ = cannon_rider(c, yaw, cannon_flight(c, yaw))
    return p, [v[0] * 0.12, -6.0, v[2] * 0.12]


def cannon_aim_for(c: Dict[str, Any], target: Sequence[float]) -> float:
    """The yaw a cannon has to be at to land a rider on ``target``."""
    return math.atan2(target[0] - c["p"][0], target[2] - c["p"][2])


def angle_gap(a: float, b: float) -> float:
    d = (a - b) % (2.0 * math.pi)
    return min(d, 2.0 * math.pi - d)


# ================================================================ carriers
def carrier_phase(cr: Dict[str, Any], hc: float) -> float:
    return _phase(hc, float(cr["period"]), float(cr.get("ph", 0.0)))


def carrier_deck(cr: Dict[str, Any], hc: float) -> Vec:
    """Where a carrier's deck (the top of its seat, or its bar) is."""
    x = carrier_phase(cr, hc)
    if cr["kind"] == "swing":
        c, u = cr["c"], cr["u"]
        theta = float(cr["amp"]) * math.sin(2.0 * math.pi * x)
        length = float(cr["len"])
        up = 1.0 if cr.get("inverted") else -1.0
        return [c[0] + u[0] * length * math.sin(theta), c[1] + up * length * math.cos(theta),
                c[2] + u[1] * length * math.sin(theta)]
    return _shuttle_point(cr, _shuttle_u(cr, x))


def _shuttle_u(cr: Dict[str, Any], x: float) -> float:
    d = float(cr.get("dwell", 0.2))
    if x < d:
        return 0.0
    if x < 0.5:
        return smooth((x - d) / (0.5 - d))
    if x < 0.5 + d:
        return 1.0
    return 1.0 - smooth((x - 0.5 - d) / (0.5 - d))


def _shuttle_point(cr: Dict[str, Any], u: float) -> Vec:
    a, b = cr["a"], cr["b"]
    via = cr.get("via")
    if not via:
        return _lerp(a, b, u)
    w = 1.0 - u
    return [w * w * a[i] + 2.0 * w * u * via[i] + u * u * b[i] for i in range(3)]


def carrier_docked(cr: Dict[str, Any], hc: float) -> Tuple[bool, bool]:
    """(at its near dock, taking riders on; at its far dock, setting down)."""
    x = carrier_phase(cr, hc)
    if cr["kind"] == "swing":
        s = math.sin(2.0 * math.pi * x)
        return s < -SWING_DOCK, s > SWING_DOCK
    d = float(cr.get("dwell", 0.2))
    return x < d - 0.02, 0.5 <= x < 0.5 + d - 0.02


def carrier_rider(cr: Dict[str, Any], hc: float, spread: float = 0.0) -> Vec:
    """A rider's feet on (or under) a carrier: on its deck, or hanging from
    its bar ``hang`` below; ``spread`` steps riders apart across it."""
    p = carrier_deck(cr, hc)
    u = cr.get("u") or _shuttle_dir(cr)
    hang = float(cr.get("hang", 0.0))
    return [p[0] - u[1] * spread, p[1] - hang + 0.05, p[2] + u[0] * spread]


def _shuttle_dir(cr: Dict[str, Any]) -> List[float]:
    a, b = cr.get("a") or [0, 0, 0], cr.get("b") or [0, 0, 1]
    dx, dz = b[0] - a[0], b[2] - a[2]
    d = math.hypot(dx, dz) or 1.0
    return [dx / d, dz / d]


def carrier_wait(cr: Dict[str, Any], hc: float, rate: float = 1.0) -> float:
    """Seconds (real time) until the carrier next docks at its near side."""
    period = float(cr["period"])
    x = carrier_phase(cr, hc)
    if cr["kind"] == "swing":
        target = 0.75                    # sin(2 pi x) = -1
    else:
        target = 0.0
    gap = (target - x) % 1.0
    return gap * period / max(rate, 1e-6)


def carrier_trip(cr: Dict[str, Any]) -> float:
    """How long a ride lasts, dock to dock, on the hammer clock."""
    return float(cr["period"]) * 0.5


# ================================================================= portals
def portal_dest(pt: Dict[str, Any], bt: float) -> Tuple[Vec, float, bool]:
    """Where a portal sends you now (beat time ``bt``), facing which way,
    and whether that is the way on (a portal with an ``alt`` lies part of
    the time: it is true for the first ``on`` of each cycle)."""
    alt = pt.get("alt")
    if alt and _phase(bt, float(pt["period"]), float(pt.get("ph", 0.0))) >= float(pt.get("on", 0.5)):
        return list(alt), float(pt.get("alt_yaw", pt.get("yaw", 0.0))), False
    return list(pt["dest"]), float(pt.get("yaw", 0.0)), True


def in_portal(pt: Dict[str, Any], pos: Sequence[float]) -> bool:
    c = pt["c"]
    return math.hypot(pos[0] - c[0], pos[2] - c[2]) < float(pt.get("r", 2.0)) and -1.0 < pos[1] - c[1] < 2.5


def portal_true_for(pt: Dict[str, Any], bt: float, span: float) -> bool:
    """Will the portal still be telling the truth ``span`` beats from now?"""
    if not pt.get("alt"):
        return True
    period, on = float(pt["period"]), float(pt.get("on", 0.5))
    x = _phase(bt, period, float(pt.get("ph", 0.0)))
    return x + span / period < on


# =========================================================== colour floors
def colour_of(seed: int, k: int, n: int) -> int:
    """The colour a floor calls on its ``k``-th cycle (the same everywhere:
    the client keeps this exact sum)."""
    h = (k * 1103515245 + seed * 12345 + 1013904223) % 2147483648
    return (h // 256) % n


def colour_state(cf: Dict[str, Any], bt: float) -> Tuple[int, int, float]:
    """(0 calm / 1 called / 2 dropped, the colour called, seconds of the beat
    clock left in that state)."""
    period, warn, drop = float(cf["period"]), float(cf["warn"]), float(cf["drop"])
    x = (bt + float(cf.get("ph", 0.0))) % period
    k = int((bt + float(cf.get("ph", 0.0))) // period)
    colour = colour_of(int(cf.get("seed", 0)), k, int(cf["n"]))
    if x < period - warn - drop:
        return 0, colour, period - warn - drop - x
    if x < period - drop:
        return 1, colour, period - drop - x
    return 2, colour, period - x


def colour_calm_for(cf: Dict[str, Any], bt: float, span: float) -> bool:
    """Will the floor be all there for ``span`` more beats?"""
    state, _, left = colour_state(cf, bt)
    return state == 0 and left > span


# ================================================================ punchers
def puncher_ext(pu: Dict[str, Any], hc: float) -> float:
    """How far out a puncher's head is, 0 (in the wall) to 1 (all the way):
    at rest most of the cycle, a pull back (the tell), the punch, a hold,
    then hauled back in.  Below 0 is the pull back."""
    x = _phase(hc, float(pu["period"]), float(pu.get("ph", 0.0)))
    if x < 0.5:
        return 0.0
    if x < 0.62:
        return -0.12 * math.sin(math.pi * (x - 0.5) / 0.12)
    if x < 0.67:
        return (x - 0.62) / 0.05
    if x < 0.8:
        return 1.0
    return 1.0 - smooth((x - 0.8) / 0.2)


def puncher_box(pu: Dict[str, Any], e: float) -> Tuple[Vec, Vec]:
    """The head's box with the piston ``e`` of the way out."""
    o, d = pu["o"], pu["dir"]
    reach, depth = float(pu["reach"]), float(pu.get("depth", 2.0))
    w, h, lift = float(pu["w"]), float(pu["h"]), float(pu.get("lift", 0.4))
    front = max(0.0, e) * reach
    back = front - depth
    a = [o[0] + d[0] * back, o[2] + d[1] * back]
    b = [o[0] + d[0] * front, o[2] + d[1] * front]
    across = [-d[1] * w / 2.0, d[0] * w / 2.0]
    xs = [a[0] + across[0], a[0] - across[0], b[0] + across[0], b[0] - across[0]]
    zs = [a[1] + across[1], a[1] - across[1], b[1] + across[1], b[1] - across[1]]
    return [min(xs), o[1] + lift, min(zs)], [max(xs), o[1] + lift + h, max(zs)]


def puncher_hit(pu: Dict[str, Any], hc: float, pos: Sequence[float]) -> Optional[Tuple[float, float]]:
    """Is a body at ``pos`` in the way of a punch (going out, or held out)?
    The way it is knocked, or None."""
    x = _phase(hc, float(pu["period"]), float(pu.get("ph", 0.0)))
    if not (0.62 <= x < 0.8):
        return None
    e = puncher_ext(pu, hc)
    if e < 0.1:
        return None
    lo, hi = puncher_box(pu, e)
    if hi[0] < pos[0] - 1.2 or lo[0] > pos[0] + 1.2 or hi[2] < pos[2] - 0.9 or lo[2] > pos[2] + 0.9:
        return None
    if hi[1] < pos[1] or lo[1] > pos[1] + 5.4:
        return None
    return float(pu["dir"][0]), float(pu["dir"][1])


def puncher_lane(pu: Dict[str, Any], pos: Sequence[float]) -> bool:
    """Is a body standing where the punch reaches (at full stretch)?"""
    lo, hi = puncher_box(pu, 1.0)
    return lo[0] - 1.2 <= pos[0] <= hi[0] + 1.2 and lo[2] - 0.9 <= pos[2] <= hi[2] + 0.9 and \
        lo[1] - 5.4 <= pos[1] <= hi[1]


# ==================================================================== tides
def tide_level(td: Dict[str, Any], bt: float) -> float:
    """The surface of a tide at beat time ``bt``: low, rising, high a while,
    falling, low again."""
    x = _phase(bt, float(td["period"]), float(td.get("ph", 0.0)))
    lo, hi = float(td["lo"]), float(td["hi"])
    if x < 0.4:
        f = 0.0
    elif x < 0.55:
        f = smooth((x - 0.4) / 0.15)
    elif x < 0.8:
        f = 1.0
    elif x < 0.95:
        f = 1.0 - smooth((x - 0.8) / 0.15)
    else:
        f = 0.0
    return lo + (hi - lo) * f


def tide_hit(td: Dict[str, Any], bt: float, pos: Sequence[float]) -> bool:
    return in_rect(td["rect"], pos, 0.3) and pos[1] < tide_level(td, bt) - 0.4 and pos[1] > float(td["lo"]) - 8.0


# ====================================================================== ice
def ice_under(zones: Sequence[Dict[str, Any]], pos: Sequence[float]) -> Optional[Dict[str, Any]]:
    for z in zones:
        if in_rect(z["rect"], pos) and abs(pos[1] - float(z["y"])) < 0.6:
            return z
    return None


def ice_velocity(last: Sequence[float], want: Sequence[float], grip: float, dt: float) -> List[float]:
    """A step of sliding: the velocity only changes toward what the legs
    want by ``grip`` a second (dry ground does it near enough at once), and
    with nobody pushing a slide dies away slowly."""
    if abs(want[0]) < 1e-3 and abs(want[1]) < 1e-3:
        speed = math.hypot(last[0], last[1])
        if speed < 1e-3:
            return [0.0, 0.0]
        k = max(0.0, speed - ICE_DRAG * dt) / speed
        return [last[0] * k, last[1] * k]
    dx, dz = want[0] - last[0], want[1] - last[1]
    gap = math.hypot(dx, dz)
    step = grip * dt
    if gap <= step:
        return [float(want[0]), float(want[1])]
    return [last[0] + dx * step / gap, last[1] + dz * step / gap]


def ice_want(dx: float, dz: float, grip: float, speed: float = 22.0) -> List[float]:
    """What a sure-footed racer (a bot, the route runner) asks of its legs on
    ice to arrive at a mark ``(dx, dz)`` away: full pace, but braking early
    enough to stop on it."""
    dist = math.hypot(dx, dz)
    if dist < 1e-6:
        return [0.0, 0.0]
    pace = min(speed, math.sqrt(2.0 * grip * 0.75 * dist))
    return [dx / dist * pace, dz / dist * pace]


# =================================================== the route runner's part
def ride_of(mark: Dict[str, Any]) -> Optional[Tuple[str, int]]:
    """The ride a route mark boards, if any: ('zip' | 'cannon' | 'carry', id)."""
    for kind in ("zip", "cannon", "carry"):
        if mark.get(kind) is not None:
            return kind, int(mark[kind])
    return None


def _by_id(items: Sequence[Dict[str, Any]], ident: int) -> Optional[Dict[str, Any]]:
    for item in items or []:
        if int(item.get("id", -1)) == ident:
            return item
    return None


def ride_spec(extra: Dict[str, Any], kind: str, ident: int) -> Optional[Dict[str, Any]]:
    return _by_id(extra.get({"zip": "zips", "cannon": "cannons", "carry": "carriers"}[kind]) or [], ident)


def ride_path(kind: str, spec: Dict[str, Any], target: Optional[Sequence[float]] = None
              ) -> Tuple[List[Vec], Vec, Vec]:
    """The rider's feet along a ride (sampled), where it lets them go and
    the velocity it lets them go with.  A cannon is taken at the aim that
    lands on ``target``."""
    pts: List[Vec] = []
    if kind == "zip":
        total = zip_time(spec)
        n = max(8, int(total / 0.05))
        for k in range(n + 1):
            pts.append(zip_rider(spec, total * k / n)[0])
        land, vel = zip_release(spec)
        return pts, land, vel
    if kind == "cannon":
        yaw = cannon_aim_for(spec, target) if target is not None else float(spec["yaw"])
        total = cannon_flight(spec, yaw)
        n = max(8, int(total / 0.05))
        for k in range(n + 1):
            pts.append(cannon_rider(spec, yaw, total * k / n)[0])
        land, vel = cannon_release(spec, yaw)
        return pts, land, vel
    # a carrier: its deck from the near dock to the far one
    period = float(spec["period"])
    x0 = 0.75 if spec["kind"] == "swing" else 0.0
    t0 = (x0 * period - float(spec.get("ph", 0.0))) % period
    n = 40
    for k in range(n + 1):
        pts.append(carrier_rider(spec, t0 + period * 0.5 * k / n))
    return pts, list(spec["land"]), [0.0, 0.0, 0.0]


def prove_leg(solid, a: Dict[str, Any], b: Dict[str, Any], extra: Dict[str, Any], body_module,
              run: Callable[[Dict[str, Any], Dict[str, Any]], Tuple[bool, str]]) -> Tuple[bool, str]:
    """A leg that starts on a ride or at a portal, the way a bot takes it:
    into the boarding zone (or the portal), along the ride's path -- which
    must be clear of everything solid -- and set down, which must be on
    something, then on to the next mark the usual way (``run``)."""
    portals = a.get("portal")
    if portals is not None:
        ids = portals if isinstance(portals, list) else [portals]
        for ident in ids:
            pt = _by_id(extra.get("portals") or [], int(ident))
            if pt is None:
                return False, "portal %s is not on the course" % ident
            ok, why = run(a, {"p": list(pt["c"]), "how": 0, "i": a.get("i")})
            if not ok:
                return False, "into portal %s: %s" % (ident, why)
            dest = pt["dest"]
            if solid.blocked(dest[0], dest[1], dest[2]):
                return False, "portal %s sets you down inside something at %.1f,%.1f,%.1f" % (
                    (ident,) + tuple(dest))
            ok, why = run({"p": list(dest), "how": 0}, b)
            if not ok:
                return False, "out of portal %s: %s" % (ident, why)
        return True, ""
    ride = ride_of(a)
    if ride is None:
        return True, ""
    kind, ident = ride
    spec = ride_spec(extra, kind, ident)
    if spec is None:
        return False, "%s %d is not on the course" % (kind, ident)
    zone, zy = spec["zone"], float(spec["zy"])
    if kind == "cannon":
        # a bot waits short of the breech and walks in on its moment
        ok, why = run(a, {"p": [(zone[0] + zone[1]) / 2.0, zy, (zone[2] + zone[3]) / 2.0], "how": 0})
        if not ok:
            return False, "into the cannon: %s" % why
        amp = float(spec.get("amp", 0.0))
        want = cannon_aim_for(spec, b["p"])
        if angle_gap(want, float(spec["yaw"])) > amp + 0.02:
            return False, "cannon %d never aims at the landing (it wants %.2f)" % (ident, want)
    elif not in_zone(zone, zy, a["p"]):
        return False, "the mark is not in the %s's boarding zone" % kind
    pts, land, vel = ride_path(kind, spec, b["p"])
    for k, p in enumerate(pts):
        if k < 2 or k > len(pts) - 3:
            continue
        # (feet may brush the deck it leaves from or comes down on)
        if solid.blocked(p[0], p[1] + 0.5, p[2]):
            return False, "the %s carries you through something at %.1f,%.1f,%.1f" % ((kind,) + tuple(p))
    # set down: a moment's fall onto whatever is there
    pos, v = list(land), list(vel)
    landed = False
    for _ in range(60):
        v[1] -= 62.0 * 0.05
        result = body_module.move(solid.near(pos[0], pos[2]), pos, v, 0.05)
        if result.grounded and v[1] <= 0.0:
            landed = True
            break
    if not landed:
        return False, "the %s sets you down over nothing (at %.1f,%.1f,%.1f)" % ((kind,) + tuple(land))
    if abs(pos[1] - b["p"][1]) > 2.5:
        return False, "the %s sets you down at %.1f, not level with the next mark (%.1f)" % (
            kind, pos[1], b["p"][1])
    return run({"p": pos, "how": 0}, b)
