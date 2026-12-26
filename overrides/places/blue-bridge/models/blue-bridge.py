"""Blue Bridge, Preston's Road, with the leaf down. u runs north along the road, v east across it.
The sizes come from five photographs, with their cameras solved against the length and width of the mapped deck.
Heights are above the road at the ends of the deck, so a new survey needs only a new DECK table."""

import sys
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tower-bridge/models"))
from bridge import SIDES, flat, solid

ORIGIN = 538306, 179914
# The south and north ends of the road on way/27277986. They give the direction of the bridge.
SOUTH, NORTH = (538305.29, 179898.94), (538307.39, 179929.4)
# From data/build/decks.json for way/1378617284: the middle of each section, then the west and the east edge.
# Copy the table again when the build gives other heights.
DECK = {
    "middle": [(538302.312, 179899.144, 6.891), (538305.62, 179903.928, 7.015), (538305.974, 179908.915, 7.068),
              (538306.329, 179913.902, 7.031), (538306.683, 179918.89, 6.929), (538307.038, 179923.877, 6.791),
              (538307.014, 179928.891, 6.626)],
    -1: [(538299.246, 179900.361), (538299.21, 179901.15), (538299.513, 179905.55), (538299.817, 179909.95),
         (538300.12, 179914.35), (538300.423, 179918.75), (538300.727, 179923.15), (538301.03, 179927.55),
         (538300.96, 179928.34), (538300.63, 179929.11), (538299.817, 179929.923), (538299.893, 179929.917)],
    1: [(538311.516, 179899.514), (538311.875, 179904.413), (538312.234, 179909.313), (538312.593, 179914.212),
        (538312.952, 179919.111), (538313.311, 179924.011), (538313.67, 179928.91), (538313.67, 179928.967),
        (538313.62, 179928.97)],
}
MATERIALS = {
    "navy": (0x38465B, .1, .45), "dark": (0x141821, .1, .6), "white": (0xE4E5E1, .05, .6),
    "red": (0xBF2A2B, .05, .5), "glass": (0x6C7D80, .15, .3), "stone": (0x9C978A, 0, .88),
    "wall": (0x6B6152, 0, .9), "tidal": (0x3C4231, 0, .9),
}
# From far away the white railing mixes with what is behind it.
FAR = {**MATERIALS, "white": (0xB4B9C0, .05, .6)}

along = np.subtract(NORTH, SOUTH) / np.hypot(*np.subtract(NORTH, SOUTH))
across = np.array([along[1], -along[0]])


def local(points):
    p = np.array(points)[:, :2] - SOUTH
    return np.column_stack((p @ along, p @ across))


ROAD = np.column_stack((local(DECK["middle"])[:, 0], np.array(DECK["middle"])[:, 2]))
BASE = (ROAD[0, 1] + ROAD[-1, 1]) / 2
EDGE = {q: local(DECK[q]) for q in SIDES}
QUAY = -2.45
END = ROAD[-1, 0] + .6
GUARD = 2.6, 27.4                                      # the low rail beside the road

# Towers: inner and outer face, south and north face, eaves and top. The cap leans in on three sides.
VI, VO, US, UN, EAVES, TOP = 4.6, 8.4, -9, -5.18, 13.95, 16.8
# The passage for the pavement through each tower.
ARCH = [(4.93, -.75), (6.27, -.75), (6.27, 1.8), (5.95, 2.12), (5.25, 2.12), (4.93, 1.8)]
# The mapped road runs up to the inner face of the east tower, so that tower stands a little further out.
SHIFT = {-1: 0, 1: .12}
# The frame: distance along, underside, top.
FRAME = [(-18.2, 14.05, 16.33), (-13.5, 13.93, 16.55), (-6.1, 13.45, 16.8), (-4.7, 13.5, 16.8),
         (3, 14.42, 16.6), (9.7, 14.68, 16.27), (14.6, 14.88, 15.91)]
TAIL, ROUND = (-21.34, 15.2), 1.07


# Where the racks end, across the road. The west one is pushed out, because the mapped pavement widens there.
PIN = {-1: -7.18, 1: 6.78}


def level(u):
    """The road above BASE."""
    return np.interp(u, *ROAD.T) - BASE


def edge(u, side):
    e = EDGE[side]
    return np.interp(u, e[2:-1, 0], abs(e[2:-1, 1]))


def outer(u):
    return 4.46 + max(0, u - UN) / (14.6 - UN) * 1.79


def inner(u):
    return 2.92 + max(0, u + 6.1) / 20.7 * 2.43


def p(u, v, z):
    return v, z, -u


def box(m, name, u, v, z, skip=()):
    m.hexa(name, [p(a, b, h) for h in z for a, b in ((u[0], v[0]), (u[0], v[1]), (u[1], v[1]), (u[1], v[0]))], skip)


def rings(m, name, a, b, skip=()):
    """A solid between two quads of (u, v, z)."""
    m.hexa(name, [p(*q) for q in (*a, *b)], skip)


def north(m):
    """Draw in (v, z) and push out along the road."""
    return Front(m, (0, 0), (1, 0), (0, -1))


def east(m):
    """Draw in (u, z) and push out across the road."""
    return Front(m, (0, 0), (0, 1), (-1, 0))


def disc(m, name, u, v, z, r, sides=12):
    solid(east(m), name, s.Point(u, z).buffer(r, quad_segs=sides // 4), *sorted(v))


def bar(m, name, a, b, wide, deep):
    """A bar in a plane along the road: wide across it, deep in the plane."""
    a, b = np.array(p(*a)), np.array(p(*b))
    m.beam(name, a, b, deep, wide, (1, 0, 0))


def tower(m, q, far):
    f = north(m)
    arch = s.Polygon([(q * v, z) for v, z in ARCH])
    body = s.box(min(q * VI, q * VO), -6.2 - BASE, max(q * VI, q * VO), EAVES)
    solid(f, "navy", body.difference(arch), US, UN)
    top = [(US + .75, VI), (US + .75, VO - 1.38), (UN - .87, VO - 1.38), (UN - .87, VI)]
    eaves = [(US, VI), (US, VO), (UN, VO), (UN, VI)]
    rings(m, "navy", [(u, q * v, EAVES) for u, v in eaves], [(u, q * v, TOP) for u, v in top], () if far else (0,))
    # The bearing of the frame.
    box(m, "dark", (-7.4, -5.9), (q * 4.33, q * 4.7), (14.2, 15.8))
    if far:
        return
    # The passage is dark inside.
    liner = arch.buffer(-.015, join_style="mitre")
    f.relief("dark", liner.buffer(.5).difference(liner), US + .05, UN - .05, "holes", False)
    # A thin lip under the cap, and the seams of the plates.
    for u in (US, UN):
        d = -1 if u == US else 1
        w = tuple(sorted((u - .02 * d, u + .035 * d)))
        box(m, "navy", w, (q * (VI + .02), q * (VO + .035)), (EAVES - .07, EAVES + .05))
        box(m, "navy", w, (q * 6.62, q * 6.7), (2.2 if u == US else 9.6, EAVES - .07))
    box(m, "navy", (US, UN), (q * (VO - .02), q * (VO + .035)), (EAVES - .07, EAVES + .05))
    for u in (-7.13, -7.05):
        box(m, "navy", (u, u + .05), (q * (VO - .02), q * (VO + .03)), (-2, EAVES - .07))
    # South face: a hatch below the cap.
    box(m, "navy", (US - .16, US + .02), (q * 6.33, q * 6.87), (13.28, 13.5))
    for a, b, c, d in ((6.24, 6.31, 11.3, 13.3), (6.89, 6.96, 11.3, 13.3), (6.24, 6.96, 11.24, 11.32)):
        box(m, "dark", (US - .03, US + .02), (q * a, q * b), (c, d))
    # Inner face: a slot at the top beside the frame, and two seams.
    v = q * VI
    box(m, "dark", (-7.5, -6), (v + q * .02, v - q * .02), (11.75, 13.3))
    for a, b, c, d in ((-7.6, -7.48, 11.65, 13.4), (-6.02, -5.9, 11.65, 13.4), (-7.6, -5.9, 11.62, 11.75)):
        box(m, "navy", (a, b), (v + q * .02, v - q * .06), (c, d))
    for u in (-7.8, -5.6):
        box(m, "navy", (u, u + .06), (v + q * .02, v - q * .03), (-.4, 13.4))
    # North face: a floodlight, and the opening that the rack runs into.
    rings(m, "dark", [(UN - .02, q * 5.15, 12.55), (UN - .02, q * 5.92, 12.55), (UN + .3, q * 5.92, 12.35), (UN + .3, q * 5.15, 12.35)],
          [(UN - .02, q * 5.15, 13.12), (UN - .02, q * 5.92, 13.12), (UN + .42, q * 5.92, 13.0), (UN + .42, q * 5.15, 13.0)])
    box(m, "dark", (UN - .02, UN + .03), (q * 6.12, q * 6.9), (8.15, 9.6))
    for a, b, c, d in ((6.04, 6.13, 8.1, 9.68), (6.89, 6.98, 8.1, 9.68), (6.04, 6.98, 9.59, 9.69)):
        box(m, "navy", (UN - .02, UN + .07), (q * a, q * b), (c, d))


def rack(m, q, far):
    """The toothed rack that pulls the leaf up. It runs from the tower to a pin beside the girder."""
    a, b = np.array([UN - .3, q * 6.55, 9.16]), np.array([4.5, PIN[q], -1.2])
    if far:
        bar(m, "navy", a, b, .55, .72)
        box(m, "navy", (4, 5), (q * 4, b[1] + q * .1), (-1.75, -.85))
        return
    way = (b - a) / np.linalg.norm(b - a)
    up = np.array([-way[2], 0, way[0]]) / np.hypot(way[0], way[2])
    side = np.array([0, 1, 0])
    bar(m, "navy", a - up * .12, b - up * .12, .34, .4)
    for k in SIDES:
        bar(m, "navy", a + k * side * .21, b + k * side * .21, .1, .74)
    n = 44
    for t in np.linspace(.02, .93, n):
        c = a + (b - a) * t + up * .2
        bar(m, "dark", c - way * .055, c + way * .055, .33, .22)
    disc(m, "navy", b[0], (b[1] - .28, b[1] + .28), b[2], .52)
    disc(m, "dark", b[0], (b[1] - .34, b[1] + .34), b[2], .2)
    # The bracket on the girder.
    box(m, "navy", (4.15, 4.85), (q * 4, b[1] - q * .27), (-1.56, -.82))


def frame(m, far):
    for q in SIDES:
        rows = [[(u, q * inner(u), lo), (u, q * outer(u), lo), (u, q * outer(u), hi), (u, q * inner(u), hi)]
                for u, lo, hi in FRAME]
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            rings(m, "navy", a, b, ([] if i == 0 else [0]) + ([1] if i < len(rows) - 2 else []))
    # The counterweight: a box with a round back.
    n = 5 if far else 12
    turn = np.linspace(np.pi / 2, 3 * np.pi / 2, n + 1)
    u, z = TAIL
    back = [(u + ROUND * np.cos(a), z + ROUND * np.sin(a)) for a in turn]
    solid(east(m), "navy", s.Polygon([(-18.2, FRAME[0][2]), *back, (-18.2, FRAME[0][1])]), -4.46, 4.46)
    f = north(m)
    for (a, b), v, lo, end, z in (((13.98, 14.6), 5.0, 15.1, 5.4, 15.91), ((2.4, 3), 3.15, 15.39, 4.08, 16.58),
                                  ((-8.1, -6.1), 1.35, 14.45, 3.0, 16.77)):
        # Each cross beam gets deeper where it meets the arms.
        low = {5.4: 14.84, 4.08: 14.72, 3.0: 13.5}[end]
        wide = 6.25 if end == 5.4 else end
        shape = s.Polygon([(-wide, z), (-wide, low), (-end, low), (-v, lo), (v, lo), (end, low), (wide, low), (wide, z)])
        solid(f, "navy", s.remove_repeated_points(shape), a, b)
    if far:
        return
    # Seams of the plates on the arms and the round back.
    for q in SIDES:
        for u in (-13.5, 9.7):
            lo, hi = (np.interp(u, [r[0] for r in FRAME], [r[k] for r in FRAME]) for k in (1, 2))
            box(m, "dark", (u, u + .05), (q * (outer(u) - .02), q * (outer(u) + .02)), (lo + .02, hi - .03))


def hanger(m, q, far):
    a, b = np.array([14.35, q * 6.68, 15.45]), np.array([17.75, q * 6.74, -1.06])
    if far:
        bar(m, "navy", a, b, .5, .5)
        box(m, "navy", (17.1, 18.4), (q * 4, q * 6.95), (-1.6, -.5))
        return
    middle = a + (b - a) * .5
    way = (b - a) / np.linalg.norm(b - a)
    # A box section with a fork and a pin at both ends.
    bar(m, "navy", a + way * 1.3, b - way * .9, .26, .34)
    bar(m, "navy", middle - way * 4, middle + way * 4, .29, .38)
    for end, d, r in ((a, way, .36), (b, -way, .42)):
        disc(m, "navy", end[0], (end[1] - .17, end[1] + .17), end[2], r)
        bar(m, "navy", end, end + d * 1.5, .32, .5)
        disc(m, "dark", end[0], (end[1] - .23, end[1] + .23), end[2], .17)
    disc(m, "navy", a[0], (q * 6.2, a[1]), a[2], .24)
    # The bracket that carries the pin outside the pavement.
    lo = [(17.0, q * 4, -1.75), (18.5, q * 4, -1.75), (18.2, q * 6.56, -1.5), (17.3, q * 6.56, -1.5)]
    rings(m, "navy", lo, [(u, v, level(u) - .42) for u, v, _ in lo])
    for k in (6.5, 6.92):
        solid(east(m), "navy", s.Polygon([(17.15, -.42), (18.35, -.42), (18.15, -1.35), (17.75, -1.6), (17.35, -1.35)]),
              *sorted((q * k, q * (k + .08))))


def rail(m, line, q, far, foot=None):
    """A railing on a line of (u, v, road height), with its inner face on the line."""
    line = [np.array(c, float) for c in line]
    for i, (a, b) in enumerate(zip(line, line[1:])):
        way = (b - a)[:2] / np.linalg.norm((b - a)[:2])
        out = np.array([way[1], -way[0]])
        out = out if out[1] * q > 0 or (out[1] == 0 and q > 0) else -out

        def strip(name, t0, t1, lo, hi, d0, d1, skip=()):
            ends = [a + (b - a) * t for t in (t0, t1)]
            m.hexa(name, [p(*(c[:2] + out * d), c[2] + z) for z in (lo, hi)
                          for c, d in ((ends[0], d0), (ends[1], d0), (ends[1], d1), (ends[0], d1))], skip)

        length = np.linalg.norm((b - a)[:2])
        if far:
            strip("navy" if foot is None else "stone", 0, 1, -.5 if foot is None else foot, .12, 0, .52)
            strip("white", 0, 1, 0, 1.18, 0, .5, (0,))
            continue
        # A steel fascia on the leaf, and a stone kerb on the ground.
        if foot is None:
            strip("navy", 0, 1, -.42, .13, 0, .16)
            strip("navy", 0, 1, -.42, -.34, .14, .24)
        else:
            strip("stone", 0, 1, foot, .24, 0, .36)
        strip("white", 0, 1, 1.07, 1.18, 0, .13)
        strip("white", 0, 1, .29, .39, .02, .12)
        if length < .4:
            continue
        posts = max(1, round(length / 2.1))
        w = .06 / length
        for k in range(posts + 1):
            if k == 0 and i:
                continue
            t = np.clip(k / posts, w, 1 - w)
            strip("white", t - w, t + w, .1, 1.08, -.005, .135, (0, 1))
        for k in range(posts):
            n = max(1, round(length / posts / .3))
            for j in range(1, n):
                t = (k + j / n) / posts
                strip("white", t - .05 / length, t + .05 / length, .38, 1.08, .02, .12, (0, 1))


def leaf(m, far):
    """The steel deck: slab, two plate girders, cross beams and the brackets under the pavements."""
    cut = [0, *ROAD[1:-1, 0], END]
    for i, (a, b) in enumerate(zip(cut, cut[1:])):
        r = [[(u, -edge(u, -1), level(u) + z) for z in (-.36, -.13)] + [(u, edge(u, 1), level(u) + z) for z in (-.13, -.36)]
             for u in (a, b)]
        rings(m, "navy", *r, [k for k, yes in ((0, i > 0), (1, i < len(cut) - 2)) if yes])

    def low(u):
        return np.interp(u, [2.4, 27.9], [-2.32, -1.76])

    for q in SIDES:
        for a, b in ((2.4, 15), (15, 27.9)):
            rings(m, "navy", [(a, q * v, z) for v, z in ((3.75, low(a)), (4.05, low(a)), (4.05, level(a) - .3), (3.75, level(a) - .3))],
                  [(b, q * v, z) for v, z in ((3.75, low(b)), (4.05, low(b)), (4.05, level(b) - .3), (3.75, level(b) - .3))])
            if not far:
                rings(m, "navy", [(a, q * v, low(a) + z) for v, z in ((3.62, -.08), (4.18, -.08), (4.18, .03), (3.62, .03))],
                      [(b, q * v, low(b) + z) for v, z in ((3.62, -.08), (4.18, -.08), (4.18, .03), (3.62, .03))])
    for u in (2.4, 27.6):
        box(m, "navy", (u, u + .3), (-3.8, 3.8), (low(u) + .05, level(u) - .3))
    if far:
        return
    for u in np.linspace(3.6, 27, 10):
        z = level(u)
        box(m, "navy", (u - .1, u + .1), (-3.78, 3.78), (z - 1.15, z - .33))
        for q in SIDES:
            e = edge(u, q) - .02
            rings(m, "navy", [(u - .09, q * 4.02, z - 1.25), (u + .09, q * 4.02, z - 1.25), (u + .09, q * e, z - .52), (u - .09, q * e, z - .52)],
                  [(u - .09, q * 4.02, z - .33), (u + .09, q * 4.02, z - .33), (u + .09, q * e, z - .33), (u - .09, q * e, z - .33)])


def abutment(m, far):
    wet = 2.6 - BASE
    for a, b, top in ((UN - .02, 3.02, QUAY), (27.55, 31.2, QUAY)):
        box(m, "tidal", (a, b), (-6.9, 6.9), (-6.2 - BASE, wet), (1,))
        box(m, "wall", (a, b), (-6.9, 6.9), (wet, top), (0,))
        if not far:
            box(m, "stone", (a - .02, b + .08), (-6.96, 6.96), (top - .35, top + .02))
    # South: a white frame with blue doors below the fixed deck. North: a plain retaining wall.
    box(m, "navy", (UN - .02, 1.9), (-6.05, 6.05), (QUAY, -.4))
    box(m, "stone", (28.3, 31.2), (-6.05, 6.05), (QUAY, -.4))
    if not far:
        for q in SIDES:
            for u in (-5.1, -3.45, -1.8, -.15, 1.5):
                box(m, "white", (u, u + .35), (q * 6, q * 6.2), (QUAY, -.75))
            box(m, "white", (UN, 1.9), (q * 6, q * 6.24), (-.78, -.42))


def cabin(m, far):
    """The control cabin wraps round the outer side of the west tower."""
    u0, u1, v0, v1 = -10.66, -4.1, -10.35, -7.05
    sill, head, lean = 9.38, 10.86, .43

    def ring(z, g):
        return [(u0 - g, v0 - g, z), (u1 + g, v0 - g, z), (u1 + g, v1 + g, z), (u0 - g, v1 + g, z)]

    box(m, "navy", (u0, u1), (v0, v1), (8.06, sill))
    rings(m, "glass", ring(sill, -.05), ring(head, lean - .05), (0, 1))
    rings(m, "navy", ring(head, lean + .1), ring(head + .24, lean + .14))
    if far:
        return
    rings(m, "white", ring(head + .15, lean + .17), ring(head + .22, lean + .17))
    rings(m, "white", ring(sill - .02, .05), ring(sill + .1, .05))
    lo, hi = np.array(ring(sill + .05, 0)), np.array(ring(head + .02, lean))
    for i, n in enumerate((7, 3, 3, 3)):
        j = (i + 1) % 4
        out = np.array([(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)][i])
        for t in np.linspace(0, 1, n + 1)[:-1 if i < 3 else None]:
            if i == 2 and t > .2 and t < .8:
                continue
            a, b = lo[i] + (lo[j] - lo[i]) * t, hi[i] + (hi[j] - hi[i]) * t
            m.beam("white", p(*a), p(*b), .1, .1, p(*out))
        m.beam("white", p(*hi[i]), p(*hi[j]), .1, .1, (0, 1, 0))
    # A hatch in the floor, a lamp on an arm and the aerial on the cap.
    box(m, "dark", (-9.6, -6.4), (-9.95, -8.75), (8.03, 8.1))
    m.beam("dark", p(-7, -8.3, 6.45), p(-7, -9.25, 6.6), .1, .1, (0, 1, 0))
    box(m, "dark", (-7.2, -6.8), (-9.4, -9.1), (6.48, 6.78))
    box(m, "white", (-7.3, -6.9), (-6.6, -6.2), (TOP - .02, TOP + .22))
    box(m, "white", (-7.15, -7.05), (-6.45, -6.35), (TOP + .2, TOP + 1.75))


def barrier(m, u, q, face, far):
    """A raised boom and a signal beside the pavement. face is the side of the bridge that it looks to."""
    v = q * 7.1
    box(m, "navy", (u - .3, u + .3), (v - .3, v + .3), (-1.6, 1.15))
    if far:
        return
    foot, tip = np.array([u, v - q * .1, .85]), np.array([u, v - q * 1.1, 7.75])
    n = 10
    for k in range(n):
        a, b = (foot + (tip - foot) * t / n for t in (k, k + 1))
        m.beam("red" if k % 2 == 0 else "white", p(*a), p(*b), .2, .14, (0, 0, 1))
    # The counterweight of the boom.
    box(m, "dark", (u - .2, u + .2), (v - q * .05, v + q * .5), (.35, .95))
    # Signal: a black board with a white edge, with three unlit lamps.
    u += face * 1.6
    box(m, "dark", (u - .07, u + .07), (v - .07, v + .07), (-1.6, 2.4))
    f = Front(m, (v, u), (v + 1, u), (v, u - face))
    f.box("white", -.62, .62, 2.3, 3.24, .05, .13)
    f.box("dark", -.55, .55, 2.37, 3.17, .1, .16)
    for x, z in ((-.3, 2.93), (.3, 2.93), (0, 2.58)):
        f.relief("dark", s.Point(x, z).buffer(.17, quad_segs=3).difference(s.Point(x, z).buffer(.12, quad_segs=3)), .15, .3)
        flat(f, "wall", s.Point(x, z).buffer(.125, quad_segs=3), .19)


def guard(m, q):
    """The low white rail on the leaf, between the road and the pavement. It stands in the on_deck strip of the entry."""
    cut = np.linspace(*GUARD, 14)
    for a, b in zip(cut, cut[1:]):
        rings(m, "white", *([(u, q * v, level(u) + z) for v, z in ((4.38, .55), (4.58, .55), (4.58, .69), (4.38, .69))] for u in (a, b)),
              [k for k, yes in ((0, a > cut[0]), (1, b < cut[-1])) if yes])
    for u in cut:
        box(m, "white", (u - .06, u + .06), (q * 4.43, q * 4.53), (level(u) + .1, level(u) + .56), (0, 1))


def build(far):
    m = Model(FAR if far else MATERIALS)
    if far:
        # The solid shape keeps every face, so that each part is closed.
        whole = m.hexa
        m.hexa = lambda name, corners, skip=(): whole(name, corners)
    leaf(m, far)
    abutment(m, far)
    frame(m, far)
    cabin(m, far)
    for q in SIDES:
        part = Model(m.materials)
        tower(part, q, far)
        for name, tris in part.tris.items():
            for t in tris:
                m.add(name, t + [SHIFT[q], 0, 0])
        rack(m, q, far)
        hanger(m, q, far)
        if not far:
            guard(m, q)
        line = [(u, v, level(u)) for u, v in EDGE[q]]
        rail(m, line, q, far)
        # The fixed railings: from the towers to the leaf, and on the ground beyond both ends.
        u, v, z = line[0]
        rail(m, [(UN, q * 6.42, z), (u, v, z)], q, far, QUAY)
        rail(m, [(-17, q * 6.6, z), (US, q * 6.45, z)], q, far, QUAY)
        u, v, z = line[-1]
        rail(m, [(u, v, z), (END, q * 6.3, z), (36, q * 6.5, z)], q, far, QUAY)
        for u, face in ((-18.5, -1), (38, 1)):
            barrier(m, u, q, face, far)
    # Turn onto the National Grid, and lift to the height of the road.
    shift = np.subtract(SOUTH, ORIGIN)
    turn = np.array([[across[0], 0, -across[1]], [0, 1, 0], [-along[0], 0, along[1]]])
    for name, parts in m.tris.items():
        if parts:
            m.tris[name] = [np.concatenate(parts) @ turn + [shift[0], BASE, -shift[1]]]
    m.save(Path(__file__).with_name("blue-bridge-far.glb" if far else "blue-bridge.glb"))


for far in (False, True):
    build(far)
