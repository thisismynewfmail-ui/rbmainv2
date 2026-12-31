"""Prototype: a troll's head as a voxel sculpture; how many boxes, what does it look like."""
import math, sys, time, random


def ell(p, c, r):
    x, y, z = (p[0]-c[0])/r[0], (p[1]-c[1])/r[1], (p[2]-c[2])/r[2]
    return x*x + y*y + z*z < 1.0


def bx(p, c, h):
    return abs(p[0]-c[0]) < h[0] and abs(p[1]-c[1]) < h[1] and abs(p[2]-c[2]) < h[2]


def head(p, kind):
    """p = (u toward the middle, v up, w along z), 0 at the head's centre."""
    u, v, w = p
    aw = abs(w)
    q = (u, v, aw)
    # carve first
    if ell(q, (31, 6, 16), (10, 9, 10)):
        return ''
    if bx(q, (36, -25, 0), (14, 4.2, 20)) and not ell(q, (6, -25, 0), (20, 30, 26)):
        return ''
    solid = (ell(q, (-4, 8, 0), (32, 36, 36)) or ell(q, (6, -22, 0), (30, 24, 36)) or
             ell(q, (22, -10, 20), (15, 13, 15)))
    if solid or bx(q, (10, -30, 0), (20, 12, 27)):
        return 'stone'
    # the brow: a shelf of rock over the eyes, dipping to the middle
    if bx(q, (26, 17 + aw*0.12, 0), (12, 4.5, 34)):
        return 'dark'
    # nose
    if ell(q, (34, 2, 0), (12, 12, 8)) or ell(q, (42, -8, 0), (14, 13, 11)) or ell(q, (40, -13, 9), (8, 7, 7)):
        return 'nose'
    # ears
    if ell(q, (-4, 4, 44), (7, 15, 14)) and not ell(q, (3, 4, 46), (6, 9, 9)):
        return 'ear'
    # lower lip/jaw jut
    if ell(q, (24, -35, 0), (16, 9, 24)):
        return 'stone'
    return ''


def voxels(fn, lo, n, s):
    nx, ny, nz = n
    g = {}
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                c = fn((lo[0]+(i+.5)*s[0], lo[1]+(j+.5)*s[1], lo[2]+(k+.5)*s[2]))
                if c:
                    g[(i, j, k)] = c
    return g


def partition(g):
    """Cut a set of cells into boxes: grow each along z, then x, then y."""
    out = []
    left = dict(g)
    for key in sorted(g):
        if key not in left:
            continue
        c = left[key]
        i, j, k = key
        k1 = k
        while left.get((i, j, k1+1)) == c:
            k1 += 1
        i1 = i
        while all(left.get((i1+1, j, m)) == c for m in range(k, k1+1)):
            i1 += 1
        j1 = j
        while all(left.get((a, j1+1, m)) == c for a in range(i, i1+1) for m in range(k, k1+1)):
            j1 += 1
        for a in range(i, i1+1):
            for b in range(j, j1+1):
                for m in range(k, k1+1):
                    del left[(a, b, m)]
        out.append((i, i1+1, j, j1+1, k, k1+1, c))
    return out


if __name__ == '__main__':
    for s in (4.0, 5.0, 6.0):
        t = time.time()
        lo = (-44.0, -48.0, -60.0)
        n = (int(104/s), int(96/s), int(120/s))
        g = voxels(lambda p: head(p, 'red'), lo, n, (s, s, s))
        b = partition(g)
        # drop boxes with no visible face
        def vis(bb):
            i0, i1, j0, j1, k0, k1, c = bb
            for a in range(i0, i1):
                for b_ in range(j0, j1):
                    if (a, b_, k0-1) not in g or (a, b_, k1) not in g: return True
            for a in range(i0, i1):
                for m in range(k0, k1):
                    if (a, j0-1, m) not in g or (a, j1, m) not in g: return True
            for b_ in range(j0, j1):
                for m in range(k0, k1):
                    if (i0-1, b_, m) not in g or (i1, b_, m) not in g: return True
            return False
        v = [x for x in b if vis(x)]
        print(s, 'voxels', len(g), 'boxes', len(b), 'visible', len(v), 'time', round(time.time()-t, 2))
