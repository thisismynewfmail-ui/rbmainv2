# =============================================================== the krewe den
def _den(b: Area, s: Surfaces) -> None:
    """The Krewe of Misrule's float den, where everybody deploys: the nave
    the floats are built in, the carpenters' shop and the paint kitchen
    under the mezzanine, the giant heads on their shelves along it, a stair
    down to the storm arcades."""
    x0, x1, z0, z1 = DEN
    y, top = WALK, 27.0
    wallc, trim = "#6a3aa8", GOLD
    s.reserve(DEN)
    for r in carve(DEN, [DEN_SHAFT]):
        slab(b, r, y, y, "#a294c8", studs=True)
    t = 2.0
    holed_wall(b, "z", x1 - 1.0, t, z0, z1, 0.0, top, wallc,
               [(-14.0, 14.0, -1.0, 19.0), (18.0, 26.0, GAL, 21.6), (-26.0, -18.0, GAL, 21.6),
                (31.0, 40.0, 15.0, 21.0), (-40.0, -31.0, 15.0, 21.0)], glass=True)
    holed_wall(b, "z", x0 + 1.0, t, z0, z1, 0.0, top, wallc,
               [(-9.0, 9.0, -1.0, 13.0), (18.0, 34.0, 16.0, 22.0), (-34.0, -18.0, 16.0, 22.0)], glass=True)
    for zz in (z0 + 1.0, z1 - 1.0):
        holed_wall(b, "x", zz, t, x0 + t, x1 - t, 0.0, top, wallc,
                   [(-152.0, -142.0, -1.0, 11.0), (-212.0, -200.0, 17.0, 23.0), (-186.0, -174.0, 17.0, 23.0),
                    (-134.0, -128.0, 17.0, 23.0)], glass=True)
    slab(b, DEN, top + 1.2, 1.2, "#3e3068", studs=True)
    # three monitors along the roof, lit from inside
    for k in range(3):
        cx = -208.0 + k * 32.0
        box(b, cx - 9.0, cx + 9.0, top + 1.2, top + 6.2, -30.0, 30.0, "#4a3a7a")
        box(b, cx - 10.0, cx + 10.0, top + 6.2, top + 7.0, -31.0, 31.0, "#2e2456")
        for side, at in (("x+", cx + 9.0), ("x-", cx - 9.0)):
            for j in range(5):
                on_wall(b, side, at, -24.0 + j * 12.0, top + 3.8, 9.0, 3.4, "#ffd890", d=0.2, material="neon")
    # the front: pilasters, the parapet stepping up to the krewe's mask
    for zz in (-43.0, -29.0, -15.6, 15.6, 29.0, 43.0):
        on_wall(b, "x+", x1, zz, (top + 1.2) / 2.0, 2.0, top + 1.2, trim if abs(zz) < 20 else CREAM, d=0.5, collide=True)
    for (w, y0, y1) in ((88.0, top + 1.2, top + 3.4), (62.0, top + 3.4, top + 6.0), (40.0, top + 6.0, top + 9.0)):
        box(b, x1 - 3.0, x1 + 0.8, y0, y1, -w / 2.0, w / 2.0, "#7a44c0")
        box(b, x1 - 3.2, x1 + 1.1, y1, y1 + 0.5, -w / 2.0 - 0.3, w / 2.0 + 0.3, trim)
        bulbs(b, [[x1 + 1.3, y1 + 0.2, -w / 2.0], [x1 + 1.3, y1 + 0.2, w / 2.0]], "gold", 2.6)
    board_letters(b, x1 + 0.52, 22.4, 0.0, "KREWE OF MISRULE", 3.6, "#2a1658", GOLD, facing="x+", depth=0.4)
    sign(b, "x+", x1 + 0.0, 0.0, 19.9, 30.0, 1.2, "FLOAT DEN  RIDERS ONLY  NO GLASS NO GLITTER NO GATORS", "#2a1658", CREAM, base=0.0, d=0.4)
    # the mask over the door: purple, gold-rimmed, a fan of feathers behind it
    my = top + 14.5
    for k in range(11):
        a = (k - 5) / 5.0 * 1.15
        c = (GREEN, PINK, CYAN, GOLD, PURPLE)[k % 5]
        b.add("feather", [x1 - 1.0 - (k % 2) * 0.3, my + math.cos(a) * 9.5, -math.sin(a) * 13.0], [5.4, 15.0, 0.8], c,
              r=[0.0, math.pi / 2.0, a], collide=False)
    b.add("mask", [x1 + 0.1, my, 0.0], [27.0, 15.0, 2.2], GOLD, r=[0.0, math.pi / 2.0, 0.0], collide=False)
    b.add("mask", [x1 + 0.8, my, 0.0], [24.6, 13.2, 2.2], "#8a3aff", r=[0.0, math.pi / 2.0, 0.0], collide=False)
    b.box([x1 - 1.6, my - 4.0, 0.0], [1.2, 14.0, 1.2], IRON)
    # the great doors, swung back into the den
    for sg in (-1.0, 1.0):
        zz = sg * 15.0
        box(b, x1 - 17.0, x1 - 2.0, y, y + 18.0, zz - 0.4, zz + 0.4, "#8a3ad0")
        for side in ("z-", "z+"):
            on_wall(b, side, zz + (0.4 if side == "z+" else -0.4), x1 - 9.5, y + 9.0, 13.0, 16.0, "#8a3ad0", "parade_sun", d=0.1)
    # -------------------------------------------------- the mezzanine
    deck = "#b8885a"
    slab(b, rect(-224.0, -124.0, 28.0, 42.0), GAL, 0.8, deck, studs=True)
    slab(b, rect(-224.0, -124.0, -42.0, -28.0), GAL, 0.8, deck, studs=True)
    slab(b, rect(-224.0, -208.0, -28.0, 28.0), GAL, 0.8, deck, studs=True)
    for sg in (-1.0, 1.0):
        rail(b, "x", sg * 28.3, -208.0, -124.0, GAL, "gold", h=3.0, pitch=8.0)
        stairs(b, "x", -184.0, -208.0, min(sg * 20.0, sg * 28.0), max(sg * 20.0, sg * 28.0), y, GAL, PLANK_DARK, fill=y)
        for xx in (-176.0, -160.0, -140.0):
            b.box([xx, (y + GAL - 0.8) / 2.0, sg * 28.6], [1.2, GAL - 0.8 - y, 1.2], trim)
        for xx in (-198.0, -158.0, -134.0):
            strip_light(b, xx, sg * 36.0 if xx > -170 or sg < 0 else 39.0, GAL - 0.8, 16.0, "x", "#ffe6b0")
    rail(b, "z", -208.3, -20.0, 20.0, GAL, "gold", h=3.0, pitch=8.0)
    for zz in (-14.0, 14.0):
        b.box([-208.6, (y + GAL - 0.8) / 2.0, zz], [1.2, GAL - 0.8 - y, 1.2], trim)
    strip_light(b, -217.0, 0.0, GAL - 0.8, 36.0, "z", "#ffe6b0")
    for zz in (-18.0, 0.0, 18.0):
        strip_light(b, -166.0, zz, top, 76.0, "x", "#ffeccc", width=2.0)
    # the roof's trusses, and what hangs from them out of other years' parades
    for xx in (-196.0, -168.0, -140.0):
        box(b, xx - 0.6, xx + 0.6, top - 2.2, top - 1.4, -42.0, 42.0, "#3a2a68", collide=False)
        for k in range(12):
            b.box([xx, top - 0.75, -38.5 + k * 7.0], [0.7, 1.5, 0.7], "#3a2a68", collide=False)

    def hang(x, yy, z, size):
        b.box([x, (yy + size + top - 1.4) / 2.0, z], [0.15, top - 1.4 - yy - size, 0.15], IRON, collide=False)
    hang(-196.0, 18.5, 0.0, 4.4)
    b.add("star", [-196.0, 18.5, 0.0], [9.5, 9.0, 1.6], GOLD, r=[0.0, math.pi / 2.0, 0.1], collide=False, material="metal")
    hang(-168.0, 18.2, -12.0, 4.6)
    b.add("crescent", [-168.0, 18.2, -12.0], [5.6, 9.6, 1.6], "#fff0a8", r=[0.0, math.pi / 2.0, -0.2], collide=False)
    hang(-168.0, 18.6, 13.0, 3.9)
    b.add("heart", [-168.0, 18.6, 13.0], [8.0, 8.0, 1.8], HOT, r=[0.0, math.pi / 2.0, 0.12], collide=False)
    hang(-140.0, 19.0, 0.0, 3.4)
    b.add("flower", [-140.0, 19.0, 0.0], [8.0, 8.0, 1.2], CYAN, r=[0.0, math.pi / 2.0, 0.0], collide=False)
    b.sphere([-140.0, 19.0, 0.0], [2.4, 2.4, 2.4], GOLD, collide=False)
    # ------------------------------------------------------ the floor
    for z in (-6.0, 6.0):
        for k in range(8):
            x = -199.0 + k * 6.6
            deploy_pad(b, x, z, y, GOLD if z > 0 else GREEN, 5.0)
            b.safe_spawn(x, y + 0.6, z, math.pi / 2.0)
    for zz in (-11.5, 11.5):
        b.box([-172.0, y + 0.03, zz], [92.0, 0.06, 0.6], "#ffd23a", collide=False)
    for (x, z, sz, k) in ((-150.0, 4.0, 9.0, 1), (-180.0, -16.0, 11.0, 2), (-138.0, -8.0, 8.0, 2), (-140.0, -34.0, 12.0, 1),
                          (-160.0, 24.0, 9.0, 1), (-130.0, 24.0, 8.0, 2)):
        flat(b, x, y, z, sz, sz, "parade_splat%d" % k)
    supply_ammo(b, -214.0, y, 20.0, "z-")
    supply_med(b, -214.0, y, -20.0, "z+")
    supply_ammo(b, -180.0, GAL, 39.0, "z-")
    sign(b, "x+", x0 + 2.0, 0.0, 17.6, 26.0, 3.0, "MAKE NOISE  MAKE FRIENDS  MAKE IT TO MIDNIGHT", "#2a1658", GOLD, d=0.4)
    _den_shops(b, y)


def _den_shops(b: Area, y: float) -> None:
    # ---- the carpenters, under the north side: bench, tools, saw, timber
    box(b, -167.0, -155.0, y, y + 3.4, 38.6, 42.0, WOOD)
    box(b, -167.4, -154.6, y + 3.4, y + 3.9, 38.2, 42.0, WOOD_LIGHT)
    on_wall(b, "z-", 42.0, -161.0, y + 7.6, 11.0, 5.2, "#c89a62", "parade_tools", d=0.14)
    box(b, -165.0, -162.6, y + 3.9, y + 5.1, 39.4, 40.8, RED)
    box(b, -160.0, -156.0, y + 3.9, y + 4.4, 39.0, 41.0, "#e0c08a")
    box(b, -139.0, -132.0, y, y + 3.0, 33.0, 38.0, "#3a6a9a", material="metal")
    box(b, -139.4, -131.6, y + 3.0, y + 3.4, 32.6, 38.4, "#c8d0dc", material="metal")
    for k in range(4):
        box(b, -131.0, -124.0, y + 0.4 + k * 2.2, y + 1.3 + k * 2.2, 39.0, 42.0, ("#e0c08a", "#c89a62", "#b07a4a", "#d8b078")[k])
    for xx in (-130.6, -124.4):
        box(b, xx - 0.3, xx + 0.3, y, y + 9.4, 38.6, 39.0, STEEL_DARK)
    # ---- the paint kitchen, under the south side: vats, drums, cans
    for k, c in enumerate((PURPLE, GREEN, GOLD, PINK, CYAN, RED, ORANGE)):
        cx, cz = -138.0 + (k % 4) * 3.7, -39.6 + (k // 4) * 3.6
        b.cyl([cx, y + 1.9, cz], [3.4, 3.8, 3.4], "#d8d4e4", material="metal")
        b.cyl([cx, y + 3.9, cz], [2.8, 0.3, 2.8], c, collide=False)
        b.box([cx, y + 2.0, cz + 1.44], [1.6, 1.4, 0.1], c, collide=False)
    b.cyl([-159.0, y + 2.2, -36.0], [7.0, 4.4, 7.0], "#8a93a8", material="metal")
    b.cyl([-159.0, y + 4.45, -36.0], [6.2, 0.2, 6.2], "#f0e8d8", collide=False)
    for k in range(3):
        box(b, -168.0, -164.8, y + 0.2 + k * 2.6, y + 0.6 + k * 2.6, -42.0, -34.0, WOOD)
        for j in range(4):
            c = (PINK, GREEN, GOLD, CYAN, PURPLE, RED)[(k * 2 + j) % 6]
            b.cyl([-166.4, y + 1.3 + k * 2.6, -41.0 + j * 2.0], [1.4, 1.4, 1.4], c)
    for zz in (-41.8, -34.2):
        box(b, -168.0, -164.8, y, y + 6.6, zz - 0.2, zz + 0.2, WOOD_DARK)
    # ---- the wardrobe: racks of last year's finery, a cutting table
    for zz in (-39.8, -34.4):
        box(b, -192.0, -174.0, y + 5.2, y + 5.5, zz - 0.15, zz + 0.15, "#c8d0dc", material="metal")
        for xx in (-191.6, -183.0, -174.4):
            box(b, xx - 0.2, xx + 0.2, y, y + 5.2, zz - 0.2, zz + 0.2, "#8a93a8", material="metal")
        for k in range(8):
            u = -190.6 + k * 2.15
            c = (PURPLE, GOLD, GREEN, PINK, CYAN, RED, WHITE, ORANGE)[(k + (3 if zz < -36 else 0)) % 8]
            box(b, u - 0.85, u + 0.85, y + 0.9, y + 5.0, zz - 0.75, zz + 0.75, c)
    # ---- the riders' corner: a sofa, the urn, the noticeboard
    box(b, -222.0, -212.0, y, y + 1.8, -41.6, -38.0, HOT, studs=True)
    box(b, -222.0, -212.0, y + 1.8, y + 4.0, -41.6, -40.4, HOT)
    box(b, -208.0, -201.0, y, y + 3.2, -41.6, -38.6, WHITE)
    b.cyl([-206.0, y + 4.2, -40.2], [1.8, 2.0, 1.8], "#c8d0dc", material="metal")
    box(b, -204.4, -202.0, y + 3.2, y + 3.9, -41.0, -39.4, "#f0b0d0")
    on_wall(b, "z+", -42.0, -205.0, y + 7.6, 9.0, 5.0, "#c89a62", "parade_notices", d=0.14)
    box(b, -218.0, -214.0, y, y + 1.2, -35.4, -32.4, PLANK_DARK)
    # ---- barrels of beads under the west end, sorted by colour, more or less
    for k, c in enumerate((PURPLE, GREEN, GOLD, PINK)):
        cz = 26.0 + (k % 2) * 4.0
        cx = -221.8 + (k // 2) * 4.0
        b.cyl([cx, y + 1.7, cz], [3.6, 3.4, 3.6], WOOD)
        b.sphere([cx, y + 3.4, cz], [3.0, 1.8, 3.0], c, collide=False)
    # ---- the float they never finished: chassis, ribs of lath, steps up to it
    x0, x1, z0, z1 = -182.0, -156.0, -26.0, -14.0
    box(b, x0, x1, y + 2.0, y + 3.2, z0, z1, PLANK, studs=True)
    for xx in (x0 + 3.0, x1 - 3.0):
        for zz in (z0 + 1.0, z1 - 1.0):
            b.cyl([xx, y + 1.0, zz], [2.0, 1.0, 2.0], BLACK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    box(b, x0 + 1.0, x1 - 1.0, y + 0.9, y + 2.0, z0 + 2.0, z1 - 2.0, STEEL_DARK)
    stairs(b, "x", x1 + 5.0, x1, z0 + 2.0, z1 - 2.0, y, y + 3.2, WOOD_LIGHT, fill=y)
    for k in range(5):
        xx = x0 + 3.0 + k * 3.6
        hh = 8.0 + 3.0 * math.sin(k / 4.0 * math.pi)
        for zz in (z0 + 1.2, z1 - 1.2):
            box(b, xx - 0.25, xx + 0.25, y + 3.2, y + 3.2 + hh, zz - 0.25, zz + 0.25, WOOD_LIGHT)
        box(b, xx - 0.25, xx + 0.25, y + 3.2 + hh, y + 3.7 + hh, z0 + 0.95, z1 - 0.95, WOOD_LIGHT)
    sign(b, "z+", z1, -169.0, y + 1.6, 16.0, 1.6, "THE KING'S CHARIOT  WET PAINT", CREAM, "#7a1c4a", d=0.2)


