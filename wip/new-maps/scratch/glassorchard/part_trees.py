def twisted(h: Half, x, y, z, height, w0, w1, colours, turn=0.34, alpha=0.5, step=1.3, core="",
            core_w=0.0, solid=True, material="neon") -> None:
    """A twisted cane of glass: square slabs, each turned a little on the
    one below, round a lit core -- which is what a body bumps into."""
    n = max(2, int(round(height / step)))
    dy = height / n
    for i in range(n):
        u = (i + 0.5) / n
        w = w0 + (w1 - w0) * u
        c = colours[min(len(colours) - 1, int(u * len(colours)))]
        h.box(x, y + dy * (i + 0.5), z, w, dy * 0.94, w, c, r=[0.0, turn * i + 0.2, 0.0],
              collide=False, material=material if i % 2 else "glass", alpha=alpha if i % 2 else alpha + 0.2)
    if core:
        cw = core_w or (w1 * 0.55)
        h.cyl(x, y + height / 2.0, z, cw, height, cw, core, material="neon", collide=solid)


def bubble(h: Half, x, y, z, r, c, rim="#ffffff", core="", a=0.42, k=0.34) -> None:
    """One blown bubble: the coloured light in it, the clear skin that
    catches the sky at its rim, and the seed it was blown round."""
    h.sphere(x, y, z, 1.9 * r, 1.9 * r, 1.9 * r, c, collide=False, material="neon", alpha=a)
    h.sphere(x, y, z, 2 * r, 2 * r, 2 * r, rim, collide=False, material="glass", alpha=0.10)
    if core:
        h.sphere(x, y, z, 2 * k * r, 2 * k * r, 2 * k * r, core, collide=False, material="neon")


# ==================================================================== trees
def bubble_tree(h: Half, x, z, y, s, fam, seed=0, pool=True) -> None:
    """A tree blown rather than grown: a twisted cane for a trunk, arms of
    drawn glass and a crown of bubbles, each lit by a seed of light, with
    square leaves of the same glass breaking out all over it."""
    f = FAM[fam]
    b = h.b
    rng = random.Random(seed * 7919 + 13)
    twisted(h, x, y, z, 11.0 * s, 2.8 * s, 1.8 * s, (f["deep"], f["deep"], f["main"]), core=f["core"],
            core_w=1.1 * s)
    for k in range(5):
        a = k * math.tau / 5.0 + seed
        hrod(h, (x + math.cos(a) * 1.0 * s, y + 1.8 * s, z + math.sin(a) * 1.0 * s),
             (x + math.cos(a) * 3.2 * s, y + 0.15, z + math.sin(a) * 3.2 * s), 0.8 * s, f["deep"],
             material="neon", alpha=0.7)
    top = y + 11.0 * s
    crown = [(0.0, 4.4, 0.0, 4.5)]
    for k in range(5):
        a = k * math.tau / 5.0 + seed * 1.7 + rng.uniform(-0.2, 0.2)
        d = rng.uniform(3.8, 4.6)
        crown.append((math.cos(a) * d, rng.uniform(1.8, 3.2), math.sin(a) * d, rng.uniform(2.6, 3.3)))
    for k in range(2):
        a = k * math.pi + seed * 0.9
        crown.append((math.cos(a) * 2.4, rng.uniform(6.8, 7.8), math.sin(a) * 2.4, rng.uniform(2.2, 2.8)))
    for k, (dx, dy, dz, r) in enumerate(crown):
        cx, cy, cz = x + dx * s, top + dy * s, z + dz * s
        if k:
            hrod(h, (x, top - 0.6 * s, z), (cx, cy, cz), 0.5 * s, f["light"], material="neon", alpha=0.75)
        c = (f["main"], f["main"], f["neon"], f["deep"])[k % 4]
        bubble(h, cx, cy, cz, r * s, c, f["light"], f["core"] if k % 2 == 0 else f["light"],
               a=0.40 if k else 0.3)
    for k in range(20):
        a = k * 2.399 + seed
        v = 1.0 - 2.0 * (k + 0.5) / 20.0
        rr = math.sqrt(max(0.0, 1.0 - v * v)) * 6.6
        px, py, pz = x + math.cos(a) * rr * s, top + (4.0 + v * 4.6) * s, z + math.sin(a) * rr * s
        w = rng.uniform(1.3, 2.1) * s
        h.box(px, py, pz, w, 0.22 * s, w, (f["light"], f["neon"], f["main"])[k % 3], collide=False,
              material="neon", alpha=0.8, r=[rng.uniform(-0.7, 0.7), a, rng.uniform(-0.7, 0.7)])
    if pool:
        light_pool(b, h.x(x), y, z, 8.5 * s, f["pool"])


def pane_tree(h: Half, x, z, y, s, fam, fam2="", seed=0, pool=True) -> None:
    """A tree of fused panes: square leaves of coloured glass threaded on an
    iron stem like a kebab, each turned on the one below, narrowing to a tip."""
    f = FAM[fam]
    g = FAM[fam2 or fam]
    n = 9
    h.cyl(x, y + 9.4 * s, z, 0.9 * s, 18.8 * s, 0.9 * s, f["core"], material="neon")
    twisted(h, x, y, z, 7.2 * s, 2.4 * s, 1.5 * s, (f["deep"], f["main"]))
    for k in range(n):
        u = k / (n - 1.0)
        w = (9.6 * (1.0 - u) ** 0.8 + 1.6) * s
        if k == 0:
            w = 7.4 * s
        cy = y + (9.0 + 1.25 * k) * s
        c = (f["main"], g["main"], f["light"], g["neon"], f["neon"])[(k + seed) % 5]
        h.box(x, cy, z, w, 0.62 * s, w, c, r=[0.0, 0.42 * k + seed, 0.0], collide=False,
              material="neon" if k % 2 else "glass", alpha=0.6 if k % 2 else 0.8, studs=True)
    h.b.add("gem", [h.x(x), y + 20.6 * s, z], [1.8 * s, 2.8 * s, 1.8 * s], f["neon"], collide=False,
            material="neon")
    if pool:
        light_pool(h.b, h.x(x), y, z, 7.6 * s, f["pool"])


def icicle_tree(h: Half, x, z, y, s, fam="ice", seed=0, pool=True) -> None:
    """A winter tree: frosted boughs in tiers, a fringe of icicles hanging
    from every one, a star of frost on top."""
    f = FAM[fam]
    rng = random.Random(seed * 131 + 7)
    twisted(h, x, y, z, 17.0 * s, 2.4 * s, 0.9 * s, ("#b4c4f0", "#dce6ff", "#ffffff"), core=f["core"],
            core_w=0.8 * s, alpha=0.55)
    for t, (ty, r, n) in enumerate(((9.6, 5.6, 9), (13.0, 4.2, 7), (16.0, 2.8, 5))):
        h.cone(x, y + (ty + 1.6) * s, z, 2 * r * s, 3.6 * s, 2 * r * s, ("#c8dcff", "#dce8ff", "#f4f8ff")[t],
               collide=False, material="neon", alpha=0.62)
        for k in range(n):
            a = k * math.tau / n + seed + t * 0.4
            ln = rng.uniform(1.6, 3.0) * s
            h.b.add("icicle", [h.x(x + math.cos(a) * (r - 0.5) * s), y + (ty - 0.1) * s - ln / 2.0,
                               z + math.sin(a) * (r - 0.5) * s], [0.8 * s, ln, 0.8 * s],
                    "#f4faff", collide=False, material="neon", alpha=0.85, r=[math.pi, 0.0, 0.0])
    h.b.add("star", [h.x(x), y + 19.6 * s, z], [2.6 * s, 2.6 * s, 0.7 * s], "#ffffff", collide=False,
            material="neon")
    if pool:
        light_pool(h.b, h.x(x), y, z, 7.6 * s, f["pool"])


