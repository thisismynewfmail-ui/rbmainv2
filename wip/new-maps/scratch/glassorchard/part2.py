

# ==================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the Great Furnace", 68.0)
    b.intro = ["The Glass Orchard -- the trees are blown, the fruit is ripe, and the furnace has "
               "never gone out.",
               "Muster in the casting halls of the Great Furnace; each flag stands in a glasshouse "
               "at the island's end, under the roots of its Mother Tree.",
               "The Sand Cellars run under everything and come up behind the tree -- and every tree "
               "a stolen flag goes past will blush."]
    b.extra.update({"accent": "#ff7a5c", "weather": "bubbles"})
    b.margin = 16.0
    holes = [rect(-CANYON[0], CANYON[0], CANYON[1], CANYON[2]),
             rect(-HALF[0] - b.margin, HALF[0] + b.margin, CANAL[0], CANAL[1])]
    for h in halves(b):
        holes += [h.r(*r) for r in (POND, VAULT_N, VAULT_S, YARD_STAIR, GH_STAIR)]
    kit.ground(b, GROUND, soil="#4e4064", holes=holes, material="")
    s = Surfaces(b)
    pv = Paving(b)
    _terrain(b, s)
    _furnace(b, pv)
    _aqueduct(b)
    _lehr(b, pv)
    _canyon(b)
    _canal(b, pv)
    _light(b, pv)
    for h in halves(b):
        _hall(b, h, pv)
        _yard(b, h, pv)
        _cellars(b, h, pv)
        _pond(b, h, pv)
        _alley(b, h, pv)
        _podium(b, h, pv)
        _glasshouse(b, h, pv)
        _mother_tree(b, h, pv)
        _gantry(b, h)
        _village(b, h, pv)
        _bottle_kiln(b, h)
        _geode(b, h)
        _winter(b, h, pv)
        _heaps(b, h)
        _quay(b, h, pv)
        _dune(b, h)
        _nursery(b, h, pv)
        _groves(b, h)
    _cliff(b)
    _edge(b)
    _backdrop(b)
    _rigs(b)
    _landmarks(b)


# ================================================================== terrain
def lip(h: Half, axis, at, lo, hi, top, facing, colour, gaps=()) -> None:
    """The lit glass edge along the top of a terrace's riser: it draws every
    step in the ground in the dusk.  ``axis`` is the way the edge runs."""
    spans = [(lo, hi)]
    for a, c in gaps:
        spans = [p for s0, s1 in spans for p in ((s0, min(s1, a)), (max(s0, c), s1)) if p[1] - p[0] > 0.4]
    for a, c in spans:
        m = (a + c) / 2.0
        if axis == "x":
            hpanel(h, m, top - 0.28, at, c - a, 0.4, facing, colour, material="neon", d=0.14)
        else:
            hpanel(h, at, top - 0.28, m, c - a, 0.4, facing, colour, material="neon", d=0.14)


def _terrain(b, s: Surfaces) -> None:
    """The island in terraces: the alley and its banks, the three streets of
    the village climbing to the ridge, the winter grove's snowy steps."""
    for h in halves(b):
        c = SIDE[h.team]
        for r in (POND, VAULT_N, VAULT_S, YARD_STAIR, GH_STAIR):
            s.reserve(h.r(*r))
        s.reserve(h.r(PODIUM[0], PODIUM[1], -PODIUM[2], PODIUM[2]))
        s.reserve(h.r(0.0, 70.0, CANYON[2], 53.0))
        s.reserve(h.r(70.0, 134.0, -12.0, 12.0))
        s.reserve(h.r(134.0, 192.0, -34.0, 34.0))
        # north: the banks, then the streets
        s.lay(h.r(70.0, 134.0, 12.0, 34.0), 2.0, c["bank"][0], studs=True)
        s.lay(h.r(70.0, 134.0, 34.0, 56.5), 4.0, c["bank"][1], studs=True)
        s.lay(h.r(134.0, 192.0, 34.0, 46.0), 2.0, c["bank"][0], studs=True)
        s.lay(h.r(134.0, 192.0, 46.0, 56.5), 4.0, c["bank"][1], studs=True)
        s.lay(h.r(0.0, 70.0, 53.0, 56.5), 2.0, c["street2"], studs=True)
        s.lay(h.r(0.0, 192.0, 56.5, STREETS[1]), L1, c["street"], studs=True)
        s.lay(h.r(0.0, 192.0, STREETS[1], STREETS[2]), L2, c["street2"], studs=True)
        s.lay(h.r(0.0, 192.0, STREETS[2], STREETS[3]), L3, c["street"], studs=True)
        s.lay(h.r(0.0, 300.0, STREETS[3], STREETS[4]), RIDGE, BASALT, studs=True)
        # the winter grove
        snow = c["snow"]
        s.lay(h.r(192.0, 300.0, 46.0, 78.0), 4.0, snow[0], studs=True)
        s.lay(h.r(192.0, 300.0, 78.0, 94.0), 6.0, snow[1], studs=True)
        s.lay(h.r(192.0, 300.0, 94.0, 110.0), 8.0, snow[0], studs=True)
        s.lay(h.r(192.0, 300.0, 110.0, 122.0), 10.0, snow[1], studs=True)
        s.lay(h.r(192.0, 300.0, 122.0, 154.0), 12.0, snow[0], studs=True)
        # south: the banks, the crest over the canyon
        s.lay(h.r(70.0, 134.0, -34.0, -12.0), 2.0, c["south"][0], studs=True)
        s.lay(h.r(70.0, 134.0, -49.0, -34.0), 4.0, c["south"][1], studs=True)
        s.lay(h.r(70.0, 134.0, -52.5, -49.0), 2.0, c["south"][0], studs=True)
        s.lay(h.r(134.0, 192.0, -46.0, -34.0), 2.0, c["south"][0], studs=True)
        s.lay(h.r(292.0, 300.0, -152.0, -60.0), 4.0, c["south"][1], studs=True)
        s.lay(h.r(284.0, 300.0, -162.0, -50.0), 2.0, c["south"][0], studs=True)
        s.lay(h.r(288.0, 300.0, -46.0, 46.0), 2.0, BLACK_SAND, studs=True)
        s.lay(h.r(0.0, 316.0, -230.0, CANAL[0]), MOLE_Y, "#9a8aa8", studs=True)
        # the lit edges
        m, n = FAM[c["main"]]["neon"], FAM[c["second"]]["neon"]
        lip(h, "x", 12.0, 70.0, 134.0, 2.0, "z-", m)
        lip(h, "x", 34.0, 70.0, 134.0, 4.0, "z-", m)
        lip(h, "x", 34.0, 134.0, 192.0, 2.0, "z-", m)
        lip(h, "x", 46.0, 134.0, 192.0, 4.0, "z-", m, gaps=((149.0, 161.0),))
        lip(h, "x", 53.0, 0.0, 70.0, 2.0, "z-", LAMP)
        lip(h, "x", 56.5, 0.0, 70.0, 4.0, "z-", LAMP)
        lip(h, "z", 70.0, 12.0, 34.0, 2.0, "x-", m, gaps=((23.5, 31.5),))
        lip(h, "z", 70.0, 34.0, 53.0, 4.0, "x-", m)
        stairs = ((10.0, 22.0), (98.0, 110.0), (164.0, 176.0))
        lip(h, "x", STREETS[1], 0.0, 192.0, L2, "z-", LAMP, gaps=stairs)
        lip(h, "x", STREETS[2], 0.0, 192.0, L3, "z-", LAMP, gaps=stairs[:2] + ((135.0, 145.0),))
        lip(h, "x", STREETS[3], 0.0, 172.0, RIDGE, "z-", EMBER, gaps=stairs[:2])
        lip(h, "x", STREETS[3], 218.0, 300.0, RIDGE, "z-", FAM["ice"]["neon"])
        for z, y in ((78.0, 6.0), (94.0, 8.0), (110.0, 10.0), (122.0, 12.0)):
            lip(h, "x", z, 192.0, 300.0, y, "z-", FAM["ice"]["neon"])
        lip(h, "x", -12.0, 70.0, 134.0, 2.0, "z+", n)
        lip(h, "x", -34.0, 70.0, 134.0, 4.0, "z+", n)
        lip(h, "x", -34.0, 134.0, 192.0, 2.0, "z+", n)
        lip(h, "x", -46.0, 134.0, 192.0, 2.0, "z-", n)
        lip(h, "x", -49.0, 70.0, 134.0, 4.0, "z-", n)
        lip(h, "x", -52.5, 70.0, 134.0, 2.0, "z-", n)
        lip(h, "z", 70.0, -34.0, -12.0, 2.0, "x-", n, gaps=((-31.5, -23.5),))
        lip(h, "z", 70.0, -49.0, -34.0, 4.0, "x-", n)
        lip(h, "z", 134.0, -49.0, -46.0, 4.0, "x+", n)
        # the stairs between the streets
        for x0, x1 in stairs:
            h.flight_z(78.0, STREETS[1], x0, x1, L1, L2, PALE_DARK, fill=L1, rise=1.4)
        for x0, x1 in stairs[:2]:
            h.flight_z(110.0, STREETS[2], x0, x1, L2, L3, PALE_DARK, fill=L2, rise=1.4)
            h.flight_z(146.0, STREETS[3], x0, x1, L3, RIDGE, BASALT_LIGHT, fill=L3, rise=1.4)


# ================================================================== furnace
def _furnace(b, pv: Paving) -> None:
    """The Great Furnace: a brick glass cone, the crucible hall inside it,
    its great pot and the iron the furnace blows its bubbles through; the
    annealing gallery round the wall sixteen up."""
    rng = random.Random(0xF0)
    holes = [(-8.0, 8.0, 27.0, 37.0, 0.0, 13.0), (-8.0, 8.0, -37.0, -27.0, 0.0, 13.0),
             (-4.0, 4.0, 27.0, 37.0, GALLERY_Y, DRUM_H), (-4.0, 4.0, -37.0, -27.0, GALLERY_Y, DRUM_H)]
    for sx in (-1, 1):
        lo, hi = sorted((sx * 26.0, sx * 37.0))
        holes += [(lo, hi, 6.0, 14.0, 0.0, 10.0), (lo, hi, -14.0, -6.0, 0.0, 10.0),
                  (lo, hi, -4.0, 4.0, GALLERY_Y, DRUM_H)]
    for k in range(4):
        ring_wall(b, 0.0, 0.0, R_OUT, R_IN, 6.0 * k, 6.0 * (k + 1), BRICKS, holes, rng=rng)
    # the cone, course on course, up to the chimney's mouth
    n = 16
    course = (CONE_TOP - DRUM_H) / n
    lava = [(-4.0, 4.0, 20.0, 37.0, 27.0, 34.0)]
    for k in range(n):
        ro = 35.0 - 25.0 * (k / (n - 1.0)) ** 0.92
        y = DRUM_H + course * k
        ring_wall(b, 0.0, 0.0, ro, ro - 4.5, y, y + course, BRICKS, lava if k < 3 else (),
                  band=4.0 if ro > 20.0 else 3.0, rng=rng)
        if k in (4, 8, 12):
            rim(b, 0.0, 0.0, ro, 0.5, y + 1.0, y + 2.4, IRON, band=4.0 if ro > 20.0 else 3.0,
                collide=False, material="metal")
    rim(b, 0.0, 0.0, R_OUT, 0.5, DRUM_H - 1.6, DRUM_H, IRON, collide=False, material="metal",
        gaps=[(-6.0, 6.0, 30.0, 40.0), (-6.0, 6.0, -40.0, -30.0), (30.0, 40.0, -5.0, 5.0),
              (-40.0, -30.0, -5.0, 5.0)])
    ring_wall(b, 0.0, 0.0, 11.5, 6.0, CONE_TOP, CONE_TOP + 3.0, (BRICKS[3],), band=3.0)
    b.cyl([0.0, CONE_TOP - 0.6, 0.0], [11.6, 0.4, 11.6], MOLTEN, collide=False, material="neon")
    b.sphere([0.0, CONE_TOP + 1.0, 0.0], [22.0, 14.0, 22.0], EMBER, collide=False, material="neon", alpha=0.16)
    # the crucible hall's floor: brick, iron plates round the pot, the
    # runnels that carry the melt into both casting halls
    for sx in (-1, 1):
        pv.lay(rect(sx * 10.5, sx * R_IN, -0.8, 0.8), 0.0, MOLTEN, material="neon")
        for sz in (-1, 1):
            pv.lay(rect(sx * 10.5, sx * R_IN, sz * 0.8, sz * 1.6), 0.0, BASALT_DARK)
    for r in disc_rects(0.0, 0.0, 14.0):
        pv.lay(r, 0.0, IRON)
    for r in disc_rects(0.0, 0.0, R_IN):
        pv.lay(r, 0.0, BRICK_FLOOR, studs=True)
    # the great pot
    for r in disc_rects(0.0, 0.0, 10.5, band=3.0):
        slab(b, r, 1.4, 1.4, BASALT_LIGHT, studs=True)
    for r in disc_rects(0.0, 0.0, HEARTH_R, band=3.0):
        slab(b, r, 9.4, 8.0, BRICKS[3])
    rim(b, 0.0, 0.0, HEARTH_R, 0.5, 8.0, 10.2, IRON, band=3.0, material="metal")
    rim(b, 0.0, 0.0, HEARTH_R, 0.4, 3.6, 4.6, IRON, band=3.0, material="metal")
    b.cyl([0.0, 9.55, 0.0], [16.4, 0.3, 16.4], MOLTEN, collide=False, material="neon")
    b.cyl([0.0, 9.75, 0.0], [10.0, 0.14, 10.0], WHITE_HOT, collide=False, material="neon")
    w = chord(HEARTH_R, 1.5)
    for facing, x, z in (("x+", w, 0.0), ("x-", -w, 0.0), ("z+", 0.0, 9.0), ("z-", 0.0, -9.0)):
        panel(b, x, 6.2, z, 3.6, 2.6, facing, MOLTEN, P + "fire", material="neon", d=0.16)
    # the giant's blowing iron, up through the chimney
    b.cyl([0.0, 53.0, 0.0], [1.9, 86.0, 1.9], IRON_LIGHT, material="metal")
    # four pot arches carry the gallery at the corners, columns between them
    for sx in (-1, 1):
        for sz in (-1, 1):
            x0, x1 = sorted((sx * 16.6, sx * 22.4))
            z0, z1 = sorted((sz * 16.6, sz * 22.4))
            box(b, x0, x1, 0.0, GALLERY_Y - 1.2, z0, z1, BRICKS[1])
            for y in (1.2, 8.6):
                box(b, x0 - 0.3, x1 + 0.3, y, y + 0.7, z0 - 0.3, z1 + 0.3, IRON, collide=False,
                    material="metal")
            panel(b, sx * 16.6, 4.6, sz * 19.5, 3.6, 4.2, "x-" if sx > 0 else "x+", MOLTEN, P + "fire",
                  material="neon", d=0.16)
            panel(b, sx * 19.5, 4.6, sz * 16.6, 3.6, 4.2, "z-" if sz > 0 else "z+", MOLTEN, P + "fire",
                  material="neon", d=0.16)
            box(b, *sorted((sx * 10.5, sx * 12.5)), 0.0, GALLERY_Y - 1.2, *sorted((sz * 20.4, sz * 22.4)),
                IRON, material="metal")
            # a gaffer's bench: the arms the iron is rolled along, a bucket
            bx, bz = sx * 14.5, sz * 9.5
            b.box([bx, 1.5, bz], [6.0, 0.5, 1.6], TIMBER, studs=True)
            for dx in (-2.6, 2.6):
                b.box([bx + dx, 0.62, bz], [0.5, 1.24, 1.6], TIMBER_DARK)
                b.box([bx + dx, 2.1, bz + sz * 1.4], [0.4, 0.4, 2.6], IRON_LIGHT, collide=False,
                      material="metal")
        # blowpipes in racks between the doors to the casting hall
        for k in range(9):
            z = -4.4 + k * 1.1
            x = sx * (chord(R_IN, 2.0 if abs(z) < 4.0 else 6.0) - 0.22)
            b.box([x, 5.0, z], [0.24, 7.0, 0.24], IRON_LIGHT if k % 2 else "#b0a8c4", collide=False,
                  material="metal")
            b.box([x, 8.8, z], [0.3, 0.8, 0.5], (FAM["ruby"], FAM["amber"], FAM["aqua"])[k % 3]["neon"],
                  collide=False, material="neon")
    # the gallery: iron and timber round the wall, a railing over the hall
    for i, r in enumerate(disc_rects(0.0, 0.0, R_IN, GALLERY_R)):
        slab(b, r, GALLERY_Y, 1.2, TIMBER if i % 2 else TIMBER_DARK, studs=True)
    rim(b, 0.0, 0.0, GALLERY_R, 0.5, GALLERY_Y, GALLERY_Y + 2.6, IRON, material="metal")
    # finished pieces cooling on shelves along the gallery's wall
    for sx in (-1, 1):
        for sz in (-1, 1):
            for k, (x, z) in enumerate(((27.0, 9.6), (22.0, 17.6), (11.6, 26.0))):
                fx, fz = sx * x, sz * z
                b.box([fx, GALLERY_Y + 1.1, fz], [3.0, 2.2, 3.0], IRON, material="metal")
                f = FAM[("ruby", "amber", "violet") [k] if sx < 0 else ("cobalt", "aqua", "emerald")[k]]
                b.add(("bell", "flute", "teardrop")[k], [fx, GALLERY_Y + 3.6, fz], [2.0, 2.8, 2.0],
                      f["main"], collide=False, material="neon", alpha=0.75)
    # lamps under the gallery
    for sx in (-1, 1):
        for sz in (-1, 1):
            hanging_lamp(b, sx * 25.5, GALLERY_Y - 1.2, sz * 10.0, 1.6)
    # the horseshoe stair from the gallery down to the north yard
    box(b, -6.0, 6.0, GALLERY_Y - 1.2, GALLERY_Y, R_OUT, 44.0, IRON, studs=True, material="metal")
    for sx in (-1, 1):
        kit.flight(b, "x", sx * 6.0, sx * 24.0, 37.0, 44.0, GALLERY_Y, 0.0, PALE_DARK, fill=0.0)
        box(b, *sorted((sx * 5.4, sx * 6.0)), GALLERY_Y, GALLERY_Y + 2.4, R_OUT, 37.0, IRON, material="metal")
    box(b, -6.0, 6.0, GALLERY_Y, GALLERY_Y + 2.4, 43.4, 44.0, IRON, material="metal")


def outside_drum(r: Rect) -> List[Rect]:
    """The part of ``r`` that is not inside the furnace's drum."""
    return carve(r, [(-chord(R_OUT, mid), chord(R_OUT, mid), z0, z1) for z0, z1, mid in bands(R_OUT)
                     if chord(R_OUT, mid) > 0])


def _hall(b, h: Half, pv: Paving) -> None:
    """A casting hall: the team musters between the moulds.  The melt comes
    in from the crucible hall along a trough to the casting table; the roof
    is stepped glass, lit from below by the fires, with an iron walk along
    its ridge."""
    c = SIDE[h.team]
    wx = HALL_X - 2.0
    for sz in (-1, 1):
        za, zb = sorted((sz * (HALL_Z - 2.0), sz * HALL_Z))
        for r in outside_drum(h.r(20.0, wx, za, zb)):
            pierced(b, r, 0.0, HALL_TIERS[0][2] - 1.2, BRICKS[1],
                    [(*h.xs(46.0, 56.0), za, zb, 0.0, 9.0)])
        # tall lit windows either side of the side door, inside and out
        for x in (37.0, 41.4, 60.0):
            hpanel(h, x, 6.4, sz * HALL_Z, 2.8, 6.6, "z+" if sz > 0 else "z-", MOLTEN, P + "lancet",
                   material="neon", d=0.16)
            hpanel(h, x, 6.4, sz * (HALL_Z - 2.0), 2.8, 6.6, "z-" if sz > 0 else "z+", MOLTEN,
                   P + "lancet", material="neon", d=0.16)
        # the roof's tiers: glass over iron
        for i, (z0, z1, top) in enumerate(HALL_TIERS[:3]):
            for r in outside_drum(h.r(20.0, wx, sz * z0, sz * z1)):
                slab(b, r, top, 1.2, ("#ff9a50", "#ffb060", "#ffc878")[i], material="glass", alpha=0.72)
            for x in (38.0, 46.0, 54.0, 62.0):
                hbox(h, x - 0.4, x + 0.4, top - 1.7, top - 1.2, sz * z0, sz * z1, IRON, collide=False,
                     material="metal")
        # the stack at each corner of the roof
        for x, topy, w in ((40.0, 38.0, 1.9), (47.5, 31.0, 1.6)):
            hbox(h, x - w, x + w, HALL_TIERS[0][2], topy, sz * 20.6 - w, sz * 20.6 + w, BRICKS[3])
            hbox(h, x - w - 0.5, x + w + 0.5, topy, topy + 1.4, sz * 20.6 - w - 0.5, sz * 20.6 + w + 0.5,
                 BRICKS[1])
            hbox(h, x - w + 0.5, x + w - 0.5, topy + 1.4, topy + 1.5, sz * 20.6 - w + 0.5,
                 sz * 20.6 + w - 0.5, MOLTEN, collide=False, material="neon")
            for y in (18.0, 25.0):
                hbox(h, x - w - 0.2, x + w + 0.2, y, y + 0.7, sz * 20.6 - w - 0.2, sz * 20.6 + w + 0.2,
                     IRON, collide=False, material="metal")
        # the outside stair up to the roof, and its landing
        h.flight_x(74.0, 60.0, sz * HALL_Z, sz * 31.0, 2.0, HALL_TIERS[0][2], IRON_LIGHT, fill=0.0,
                   lights=LAMP)
        hbox(h, 54.0, 60.0, HALL_TIERS[0][2] - 1.0, HALL_TIERS[0][2], sz * HALL_Z, sz * 31.0, IRON,
             studs=True, material="metal")
        for x in (54.6, 59.4):
            hbox(h, x - 0.5, x + 0.5, 0.0, HALL_TIERS[0][2] - 1.0, sz * 30.4 - 0.5, sz * 30.4 + 0.5, IRON,
                 material="metal")
    # the ridge walk
    for r in outside_drum(h.r(20.0, wx, -5.0, 5.0)):
        slab(b, r, RIDGE, 1.2, IRON, studs=True, material="metal")
    # the face onto the alley: a stepped gable, the great door in it
    for (z0, z1, top), col in zip(HALL_TIERS, (BRICKS[1], BRICKS[0], BRICKS[2], BRICKS[1])):
        for sz in (-1, 1):
            za, zb = sorted((sz * z0, sz * z1))
            head = top + 1.6 if z0 > 0 else RIDGE - 1.2
            pierced(b, h.r(wx, HALL_X, za, zb), 0.0, head, col, [(*h.xs(wx, HALL_X), -8.0, 8.0, 0.0, 11.0)])
            if z0 > 0:
                hbox(h, wx - 0.3, HALL_X + 0.3, head, head + 0.5, za, zb, c["trim"], collide=False)
    for sz in (-1, 1):
        for z, y, w, hgt in ((11.4, 5.4, 3.0, 8.0), (16.0, 5.0, 3.0, 7.4), (20.6, 4.6, 3.0, 6.6)):
            hpanel(h, HALL_X, y, sz * z, w, hgt, "x+", MOLTEN, P + "lancet", material="neon", d=0.16)
            hpanel(h, wx, y, sz * z, w, hgt, "x-", MOLTEN, P + "lancet", material="neon", d=0.16)
        hbox(h, HALL_X, HALL_X + 0.7, 0.0, 11.0, sz * 8.0, sz * 9.0, c["trim"])
    hbox(h, HALL_X, HALL_X + 0.7, 11.0, 12.0, -9.0, 9.0, c["trim"])
    kit.board_letters(b, h.x(HALL_X), 13.5, 0.0, "FORNACE", 2.0, BRICKS[1], "#fff0d0",
                      facing=h.outward, solid=False, depth=0.16)
    # inside: the trough, the casting table, moulds, sand
    for r in outside_drum(h.r(20.0, 46.0, -1.5, 1.5)):
        slab(b, r, 2.2, 2.2, BASALT_LIGHT)
    for r in outside_drum(h.r(20.0, 46.0, -0.8, 0.8)):
        pv.lay(r, 2.2, MOLTEN, material="neon")
    hbox(h, 46.0, 53.0, 0.0, 2.6, -2.8, 2.8, IRON, material="metal", studs=True)
    hbox(h, 46.4, 52.6, 2.6, 2.7, -2.4, 2.4, EMBER, collide=False, material="neon")
    for r in outside_drum(h.r(20.0, HALL_X, -HALL_Z, HALL_Z)):
        pv.lay(r, 0.0, BRICK_FLOOR if h.sx < 0 else "#6a6890", studs=True)
    for x in (41.5, 50.5, 59.5):
        for sz in (-1, 1):
            b.muster(h.team, h.x(x), 0.0, sz * 14.6, h.yaw_out, size=6.0)
    strip_light(b, h.x(50.0), 0.0, RIDGE - 1.2, 22.0, "x", LAMP)
    h.sign(wx - 0.36, 12.6, 0.0, 11.0, 2.6, "sign_%s" % h.team, "x-")
    light_pool(b, h.x(40.0), 0.0, 0.0, 9.0, "ember", rz=6.0)


def _yard(b, h: Half, pv: Paving) -> None:
    """The yards round the furnace: brick setts, carts of cullet, and the
    way down to the Sand Cellars under its glass petals."""
    c = SIDE[h.team]
    x0, x1, z0, z1 = YARD_STAIR
    h.flight_x(x0, x1, z0, z1, 0.0, CELLAR_Y, PALE_DARK, fill=CELLAR_Y - 1.0, lights="#9fe8ff")
    for za, zb in ((z0 - 1.0, z0), (z1, z1 + 1.0)):
        hbox(h, x0, x1, 0.0, 2.6, za, zb, BASALT_LIGHT)
    hbox(h, x1, x1 + 1.0, 0.0, 2.6, z0 - 1.0, z1 + 1.0, BASALT_LIGHT)
    fams = (c["main"], c["second"], c["third"], c["main"])
    for k, x in enumerate((41.0, 48.0, 55.0, 62.0)):
        f = FAM[fams[k]]
        for z in (z0 - 0.5, z1 + 0.5):
            hbox(h, x - 0.3, x + 0.3, 2.6, 9.0, z - 0.3, z + 0.3, VERDIGRIS, material="metal")
        hrod(h, (x, 9.0, z0 - 0.5), (x, 11.6, (z0 + z1) / 2.0), 0.4, VERDIGRIS, material="metal")
        hrod(h, (x, 9.0, z1 + 0.5), (x, 11.6, (z0 + z1) / 2.0), 0.4, VERDIGRIS, material="metal")
        if k < 3:
            for z in (z0 - 0.5, z1 + 0.5):
                mid = (z0 + z1) / 2.0
                hrod(h, (x + 3.5, 9.1, z), (x + 3.5, 11.7, mid), 6.4, f["main"], d=0.16, material="neon",
                     alpha=0.5)
    hbox(h, x0 + 0.9, x0 + 1.1, 8.4, 9.0, z0 - 0.2, z1 + 0.2, VERDIGRIS, collide=False)
    hpanel(h, x0 + 0.9, 7.6, (z0 + z1) / 2.0, 8.0, 1.6, "x-", "#2a2440",
           kit.sign_decal("SAND CELLARS", "#2a2440", "#ffe0a0", 5.0))
    # setts in the yards
    for za, zb in ((HALL_Z, 53.0), (CANYON[2], -HALL_Z)):
        for r in outside_drum(h.r(0.0, 70.0, za, zb)):
            for p in carve(r, [h.r(*YARD_STAIR)]):
                pv.lay(p, 0.0, mix(c["street2"], BRICK_FLOOR, 0.35), studs=True)
    # carts of cullet and crates: cover
    for x, z, fam in ((30.0, -48.0, c["main"]), (62.0, -44.0, c["second"]), (24.0, 50.0, c["third"]),
                      (54.0, 47.5, c["main"])):
        _cart(h, x, z, 0.0, fam)
    for x, z in ((40.0, -36.0), (18.0, -52.0), (66.0, 47.0)):
        _crate(h, x, z, 0.0)
    lamp(b, h.x(28.0), 0.0, 40.0 if False else 29.5, 9.0)
    lamp(b, h.x(28.0), 0.0, -38.0, 9.0)
    lamp(b, h.x(56.0), 0.0, -52.0, 9.0)


def _cart(h: Half, x, z, y, fam) -> None:
    """A two-wheeled barrow heaped with broken glass."""
    f = FAM[fam]
    h.box(x, y + 1.9, z, 6.0, 2.0, 4.0, TIMBER, studs=True)
    for dz in (-2.25, 2.25):
        h.cyl(x, y + 1.2, z + dz, 2.4, 0.4, 2.4, TIMBER_DARK, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    h.box(x, y + 0.45, z, 0.6, 0.9, 3.6, TIMBER_DARK)
    for dx in (-1.6, 0.4, 1.8):
        h.box(x + dx, y + 3.3, z + dx * 0.3, 1.6, 1.3, 2.2, (f["main"], f["light"], f["neon"])[int(dx) % 3],
              collide=False, material="neon", alpha=0.85, r=[0.3, dx * 2.0, 0.4])


def _crate(h: Half, x, z, y, s=4.0) -> None:
    """A straw-packed crate of finished glass."""
    h.box(x, y + s / 2.0, z, s, s, s, TIMBER, studs=True)
    for facing, dx, dz in (("z+", 0.0, 1.0), ("z-", 0.0, -1.0), ("x+", 1.0, 0.0), ("x-", -1.0, 0.0)):
        hpanel(h, x + dx * s / 2.0, y + s / 2.0, z + dz * s / 2.0, s * 0.9, s * 0.9, facing, TIMBER,
               P + "fragile", d=0.1)


# ================================================================== cellars
RAMP = {"red": ("#9a5aff", "#d84ae8", "#ff4696", "#ff3c48", "#ff6e2c", "#ffa228", "#ffd83c"),
        "blue": ("#9a5aff", "#6a5cff", "#3e78ff", "#2ab0ff", "#24dce4", "#24e0a4", "#8cec52")}


def hue(team: str, x: float) -> str:
    """The spectrum along the cellars: violet under the furnace, out to
    amber at red's end and green at blue's."""
    ramp = RAMP[team]
    u = max(0.0, min(0.9999, x / 262.0)) * (len(ramp) - 1)
    i = int(u)
    return mix(ramp[i], ramp[i + 1], u - i)


def bottles(h: Half, x, z, w, facing, y0=CELLAR_Y + 1.2, y1=CEIL_Y - 1.6, col="") -> None:
    """A wall of bottles with the light behind it."""
    hpanel(h, x, (y0 + y1) / 2.0, z, w, y1 - y0, facing, col or hue(h.team, x), P + "bottles",
           material="neon", d=0.14)


def _cellars(b, h: Half, pv: Paving) -> None:
    """The Sand Cellars, twenty under the ground and well lit: the old
    casting pit under the furnace, the colour library, the fish vault
    under the pond, the root cellar under the Mother Tree."""
    wall, floor = CELLAR, CELLAR_FLOOR
    y0, y1 = CELLAR_Y, CEIL_Y

    def floor_at(x0, x1, z0, z1, col=floor):
        slab(b, h.r(x0, x1, z0, z1), y0, 1.0, col, studs=True)

    def w_x(z0, x0, x1, holes=()):          # a wall along x, one thick, from z0 up
        lo, hi = h.xs(x0, x1)
        holed_wall(b, "x", z0 + 0.5, 1.0, lo, hi, y0, y1, wall,
                   holes=[(*h.xs(a, c), y0 - 1.0, y1) for a, c in holes])

    def w_z(x0, z0, z1, holes=()):
        lo, hi = h.xs(x0, x0 + 1.0)
        holed_wall(b, "z", (lo + hi) / 2.0, 1.0, z0, z1, y0, y1, wall,
                   holes=[(a, c, y0 - 1.0, y1) for a, c in holes])
    # floors
    for r in ((0.0, 31.0, -24.0, 24.0), (31.0, 128.0, -12.0, 12.0), (64.0, 74.0, 12.0, 40.0),
              (TUNNEL[0], TUNNEL[1], CANYON[2], -12.0), (128.0, VAULT[1], -VAULT[2], VAULT[2]),
              (196.0, 212.0, -8.0, 8.0), (212.0, 246.0, -16.0, 16.0)):
        floor_at(*r)
    # walls
    w_x(24.0, 0.0, 31.0)
    w_x(-25.0, 0.0, 31.0)
    w_z(30.0, 12.0, 24.0)
    w_z(30.0, -24.0, -12.0)
    w_x(12.0, 31.0, 127.0, holes=((64.0, 74.0),))
    w_x(-13.0, 31.0, 127.0, holes=(TUNNEL,))
    w_z(63.0, 13.0, YARD_STAIR[2] - 1.0)
    w_x(YARD_STAIR[2] - 1.0, YARD_STAIR[0], 64.0)
    w_x(40.0, YARD_STAIR[0], 75.0)
    w_z(74.0, 13.0, 40.0)
    w_z(TUNNEL[0] - 1.0, CANYON[2], -13.0)
    w_z(TUNNEL[1], CANYON[2], -13.0)
    w_z(127.0, 12.0, 41.0)
    w_z(127.0, -41.0, -12.0)
    w_x(40.0, 128.0, 197.0, holes=(VAULT_N[:2],))
    w_x(-41.0, 128.0, 197.0, holes=(VAULT_S[:2],))
    w_z(196.0, 8.0, 40.0)
    w_z(196.0, -40.0, -8.0)
    for x in (VAULT_N[0] - 1.0, VAULT_N[1]):
        w_z(x, 41.0, VAULT_N[3])
    for x in (VAULT_S[0] - 1.0, VAULT_S[1]):
        w_z(x, VAULT_S[2], -41.0)
    w_x(8.0, 197.0, 211.0)
    w_x(-9.0, 197.0, 211.0)
    w_z(211.0, 8.0, 17.0)
    w_z(211.0, -17.0, -8.0)
    w_x(16.0, 212.0, 247.0)
    w_x(-17.0, 212.0, 247.0)
    w_z(246.0, 5.0, 16.0)
    w_z(246.0, -16.0, -5.0)
    w_x(5.0, 247.0, GH_STAIR[1])
    w_x(-6.0, 247.0, GH_STAIR[1])
    # stairs
    h.flight_z(40.0, VAULT_N[3], VAULT_N[0], VAULT_N[1], y0, L1, PALE_DARK, fill=y0 - 1.0, lights="#9fe8ff")
    h.flight_z(-40.0, VAULT_S[2], VAULT_S[0], VAULT_S[1], y0, 0.0, PALE_DARK, fill=y0 - 1.0, lights="#9fe8ff")
    h.flight_x(GH_STAIR[0], GH_STAIR[1], GH_STAIR[2], GH_STAIR[3], y0, PODIUM_Y, PALE_DARK, fill=y0 - 1.0,
               lights=FAM[SIDE[h.team]["main"]]["neon"])
    h.flight_z(-56.0, CANYON[2], TUNNEL[0], TUNNEL[1], y0, PIT_Y, PALE_DARK, fill=y0)
    # --- the colour library: bays of backlit bottles through the spectrum
    piers = (40.0, 57.0, 80.0, 100.0, 117.0)
    for x in piers:
        for sz in (-1, 1):
            hbox(h, x - 1.2, x + 1.2, y0, y1 - 1.6, sz * 7.0, sz * 9.4, BASALT_LIGHT)
            hbox(h, x - 1.5, x + 1.5, y0, y0 + 1.0, sz * 6.7, sz * 9.7, BASALT, collide=False)
        hbox(h, x - 1.2, x + 1.2, y1 - 1.6, y1, -12.0, 12.0, BASALT_LIGHT)
        hanging_lamp(b, h.x(x), y1 - 1.6, 0.0, 0.8, hue(h.team, x), 1.4)
    bays = ((32.6, 38.4), (41.8, 55.2), (58.8, 63.4), (74.6, 82.4), (82.0, 98.0), (102.0, 115.0),
            (119.0, 126.4))
    for x0, x1 in bays:
        for sz in (-1, 1):
            a, c = x0, x1
            if sz < 0 and x0 in (74.6, 82.0):
                a, c = ((58.8, 82.8) if x0 == 74.6 else (95.2, 98.4))
            if sz < 0 and x0 == 58.8:
                continue
            bottles(h, (a + c) / 2.0, sz * 12.0, c - a, "z-" if sz > 0 else "z+")
    for x in (48.0, 90.0, 108.0):
        light_pool(b, h.x(x), y0, 0.0, 7.0, SIDE[h.team]["main"] if x > 60 else "violet")
    # the sand cart's rails along the north aisle, sleepers and all
    for z in (9.9, 11.3):
        hbox(h, 33.0, 63.0, y0 + 0.12, y0 + 0.36, z - 0.12, z + 0.12, IRON_LIGHT, collide=False,
             material="metal")
        hbox(h, 75.0, 126.0, y0 + 0.12, y0 + 0.36, z - 0.12, z + 0.12, IRON_LIGHT, collide=False,
             material="metal")
    for k in range(24):
        x = 34.0 + k * 4.0
        if 62.0 < x < 76.0:
            continue
        hbox(h, x - 0.4, x + 0.4, y0, y0 + 0.12, 9.6, 11.6, TIMBER_DARK, collide=False)
    # barrels of sand and pigment between the piers: cover
    for x, z, k in ((48.0, -9.4, 0), (51.4, -9.8, 1), (107.0, -9.6, 2), (111.0, -9.4, 0), (90.0, 5.6, 1)):
        h.cyl(x, y0 + 1.9, z, 3.4, 3.8, 3.4, TIMBER)
        h.cyl(x, y0 + 3.86, z, 2.8, 0.14, 2.8, (SILICA, hue(h.team, x), hue(h.team, x + 60.0))[k],
              collide=False)
        for y in (0.8, 3.0):
            h.cyl(x, y0 + y, z, 3.55, 0.3, 3.55, IRON, collide=False)
    # --- the old casting pit under the furnace
    for x in (15.0,):
        for sz in (-1, 1):
            hbox(h, x - 1.6, x + 1.6, y0, y1, sz * 14.0 - 1.6, sz * 14.0 + 1.6, BASALT_LIGHT)
            hanging_lamp(b, h.x(22.0), y1, sz * 17.0, 1.6, "#d8a8ff", 1.8)
    for sz in (-1, 1):
        bottles(h, 15.4, sz * 24.0, 28.8, "z-" if sz > 0 else "z+", col=RAMP["red"][0])
        bottles(h, 30.0, sz * 18.0, 11.4, "x-", col=mix(RAMP["red"][0], hue(h.team, 40.0), 0.6))
    # --- the fish vault: columns under the pond's frame, bubbling flasks
    for x in (139.0, 161.0, 183.0):
        for sz in (-1, 1):
            hbox(h, x - 1.2, x + 1.2, y0, y1, sz * 28.4 - 1.2, sz * 28.4 + 1.2, BASALT_LIGHT)
    for sz in (-1, 1):
        for x0, x1 in ((129.0, 149.0 if sz > 0 else 151.0), (161.0 if sz > 0 else 163.0, 195.4)):
            bottles(h, (x0 + x1) / 2.0, sz * 40.0, x1 - x0, "z-" if sz > 0 else "z+")
        bottles(h, 128.0, sz * 26.4, 26.6, "x+")
        bottles(h, 196.0, sz * 24.4, 30.4, "x-")
        for x in (134.0, 172.0, 190.0):
            hanging_lamp(b, h.x(x), y1, sz * 34.0, 1.4, hue(h.team, x), 1.6)
    for x, z in ((146.0, -14.0), (176.0, 13.0), (164.0, -33.0), (138.0, 20.0)):
        # demijohns as tall as a man in their baskets
        h.cyl(x, y0 + 1.5, z, 5.0, 3.0, 5.0, TIMBER, studs=True)
        h.sphere(x, y0 + 4.4, z, 5.2, 5.2, 5.2, FAM[SIDE[h.team]["second"]]["main"], material="neon", alpha=0.5)
        h.cyl(x, y0 + 7.4, z, 1.3, 1.8, 1.3, FAM[SIDE[h.team]["second"]]["light"], collide=False,
              material="neon", alpha=0.6)
    for z in (-7.0, 7.0):
        hbox(h, 129.0, 195.0, y0, y0 + 0.08, z - 0.4, z + 0.4, FAM["ice"]["neon"], collide=False,
             material="neon")
    # --- the root cellar: the Mother Tree's roots come through its ceiling
    f = FAM[SIDE[h.team]["main"]]
    rng = random.Random(77)
    for k in range(14):
        a = k * math.tau / 14.0 + 0.2
        r1, r2 = rng.uniform(5.0, 8.0), rng.uniform(9.0, 15.0)
        px, pz = 229.0 + math.cos(a) * r1, math.sin(a) * r1
        qx = max(213.0, min(245.0, 229.0 + math.cos(a) * r2))
        qz = max(-15.2, min(15.2, math.sin(a) * r2))
        hrod(h, (229.0, y1 - 0.3, 0.0), (px, y1 - 1.6, pz), 1.5, f["neon"], material="neon", alpha=0.8)
        hrod(h, (px, y1 - 1.6, pz), (qx, y1 - rng.uniform(3.4, 5.4), qz), 0.9, f["main"], material="neon",
             alpha=0.8)
    h.sphere(229.0, y1 - 0.6, 0.0, 9.0, 5.0, 9.0, f["neon"], collide=False, material="neon", alpha=0.85)
    light_pool(b, h.x(229.0), y0, 0.0, 14.0, f["pool"])
    for sz in (-1, 1):
        bottles(h, 229.0, sz * 16.0, 33.0, "z-" if sz > 0 else "z+")
        bottles(h, 204.0, sz * 8.0, 13.4, "z-" if sz > 0 else "z+")
        hbox(h, 219.0, 225.0, y0, y0 + 2.6, sz * 10.0 - 1.4, sz * 10.0 + 1.4, TIMBER, studs=True)
        h.cyl(238.0, y0 + 1.9, sz * 11.0, 3.4, 3.8, 3.4, TIMBER)
    # --- the lights along the runs that have no bottles
    for x, z, ax in ((69.0, 26.0, "x"), (89.0, -28.0, "x"), (89.0, -44.0, "x"), (155.0, 41.5, "x"),
                     (157.0, -41.5, "x")):
        strip_light(b, h.x(x), z, y1, 6.0, ax, "#bfe8ff")
    for z in (20.0, 34.0):
        bottles(h, 74.0, z, 9.0, "x-", col=hue(h.team, 74.0))
    for z in (-24.0, -40.0):
        for x, facing in ((TUNNEL[0], "x+"), (TUNNEL[1], "x-")):
            bottles(h, x, z, 10.0, facing, col=hue(h.team, 90.0))
