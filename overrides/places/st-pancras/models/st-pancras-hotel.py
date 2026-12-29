"""St Pancras hotel, the former Midland Grand: the long red front with its ramp, the clock tower in the east, the great
tower over the entrance, the wing that curves down to Euston Road, and the low blocks behind it.

The main part is drawn in the frame of the station: u runs to the east along the front and v to the north, in metres from
the inner corner of the hotel in OSM. The wing uses metres east and north of the entry. Heights are above the entry's ground.
The survey gives all eaves, ridges, chimneys and towers. The spires, which it misses, come from photos 05, 17 and 21, and
the storeys from photos 16, 19 and 20."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

BRICK, STONE, GLASS, SLATE, LEAD, DARK, FACE = "brick", "stone", "glass", "slate", "lead", "iron", "face"
MATERIALS = {BRICK: (0x7F4A3D, 0, .85), STONE: (0xCDBE9E, 0, .85), GLASS: (0x59696F, .1, .15), SLATE: (0x5F666B, .1, .7),
             LEAD: (0x8D979E, .2, .5), "brick:far": (0x7B4B40, 0, .85), DARK: (0x3A2A2B, .2, .7), FACE: (0xF0EEE4, 0, .5)}
CORNER = np.array([10.89, 1.36])
V = np.array([-.45716537, .88938171])
U = np.array([V[1], -V[0]])
TERRACE, EAVES, RIDGE = 4.3, 29.4, 36.6
FRONT, BACK = -18.3, -3.2                   # the two faces of the main part
WEST, EAST = -17, 76.9                      # it runs from the great tower to the clock tower


def en(u, v):
    return CORNER + u * U + v * V


def P(p, h):
    return np.array([p[0], h, -p[1]])


def facing(m, name, tris, out):
    """Flat faces that look the given way, as east, north and up."""
    want = np.array([out[0], out[2], -out[1]])
    m.add(name, [f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), want) > 0 else f[::-1] for f in np.asarray(tris, float)])


def quad(m, name, a, b, c, d, out):
    facing(m, name, [[a, b, c], [a, c, d]], out)


def triangles(shape):
    for part in s.get_parts(shape):
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            yield np.asarray(t.exterior.coords)[:3]


def flat(m, name, shape, h):
    facing(m, name, [[P(q, h) for q in t] for t in triangles(shape)], (0, 0, 1))


def ring(shape):
    return np.asarray(s.geometry.polygon.orient(shape).exterior.coords)


def walls(m, name, shape, h0, h1):
    c = ring(shape)
    for a, b in zip(c, c[1:]):
        quad(m, name, P(a, h0), P(b, h0), P(b, h1), P(a, h1), (b[1] - a[1], a[0] - b[0], 0))


def prism(m, name, shape, h0, h1, top=None):
    walls(m, name, shape, h0, h1)
    flat(m, top or name, shape, h1)


def box(m, name, c, wide, deep, h0, h1, along=U, taper=1, bottom=False):
    """A block with its middle at c. taper is the size of its top as a share of its foot."""
    side = np.array([-along[1], along[0]])
    p = [P(c + (along * x * wide + side * y * deep) / 2 * k, h) for h, k in ((h0, 1), (h1, taper)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.hexa(name, p, () if bottom else (0,))


def turned(m, name, c, rings, sides=8):
    """Bands round an upright axis, from rings of (radius, height). A radius of 0 is a point."""
    t = (np.arange(sides + 1) + .5) * 2 * np.pi / sides + np.arctan2(U[1], U[0])
    at = lambda r, h, a: P(c + r * np.array([np.cos(a), np.sin(a)]), h)
    for low, high in zip(rings, rings[1:]):
        for a, b in zip(t, t[1:]):
            f = [[at(*low, a), at(*low, b), at(*high, b)], [at(*low, a), at(*high, b), at(*high, a)]]
            m.add(name, [x for x, r in zip(f, (low[0], high[0])) if r > 0])


def hip(m, shape, h0, h1, run, edge=.7, name=SLATE):
    """A steep roof with a flat top: its slopes rise from h0 to h1 over a distance of run from the edge."""
    low, high = shape.buffer(-edge, join_style="mitre"), shape.buffer(-edge - run, join_style="mitre")
    top = [np.array(q) for part in s.get_parts(high) for q in part.exterior.coords]
    level = lambda q: h1 if min(np.hypot(*(q - t)) for t in top) < 1e-3 else h0
    facing(m, name, [[P(q, level(q)) for q in t] for t in triangles(low.difference(high))], (0, 0, 1))
    flat(m, name, high, h1)
    flat(m, name, shape.difference(low), h0)


def pointed(c, half, h0, h1, steps=3, sharp=1.6):
    """The outline of an opening with a pointed head. sharp is the radius of its two arcs as a share of half its width."""
    r = sharp * half
    rise = np.sqrt(r * r - (r - half) ** 2)
    t = np.linspace(0, np.arccos((r - half) / r), steps + 1)
    right = [(c + half - r + r * np.cos(a), h1 - rise + r * np.sin(a)) for a in t]
    return s.Polygon([(c - half, h0), (c + half, h0), *right, *[(2 * c - x, y) for x, y in right[-2::-1]]])


def window(f, o, deep=.4, trim=.34, bars=1, eye=False, banded=False):
    """Glass, the sides of the opening, a pale band round its head and stone bars. The wall leaves the hole."""
    x0, y0, x1, y1 = o.bounds
    c, w = (x0 + x1) / 2, x1 - x0
    if w < 1:                               # narrow windows are not deep enough to show their sides
        deep = .1
    else:
        f.reveal(BRICK, o, -deep)
    f.relief(GLASS, o, -deep, -deep, "none")
    head = o.buffer(trim, join_style="mitre").difference(o).intersection(s.box(x0 - 9, y1 - w * .72, x1 + 9, y1 + 9))
    f.relief(STONE, head, .06, .06, "none")
    if banded:                              # red bricks between the pale stones of the arch
        middle = np.array([c, y1 - w * .72])
        for a in np.radians((38, 66, 114, 142)):
            way = np.array([np.cos(a), np.sin(a)])
            f.relief(BRICK, s.LineString([middle, middle + way * 3 * w]).buffer(.13, cap_style="flat").intersection(head), .08, .08, "none")
    for k in range(1, bars + 1):
        x = x0 + w * k / (bars + 1)
        f.relief(STONE, s.box(x - .08, y0, x + .08, y1 - w * (.45 if eye else .25)), -deep + .1, -deep + .1, "none")
    if eye:
        f.relief(STONE, s.Point(c, y1 - w * .52).buffer(w * .26, quad_segs=2).union(s.box(x0, y1 - w * .86, x1, y1 - w * .74)), -deep + .1, -deep + .1, "none")
    if banded:
        f.relief(STONE, s.box(x0 - .15, y0 - .2, x1 + .15, y0), .08, .08, "none")


# The storeys of the great front: half the width, sill, top of the arch, bars and whether an eye sits in the head.
STOREYS = [(1.15, 5.2, 9.3, 1, False), (1.05, 10.9, 16.2, 1, True), (.95, 17.5, 21.9, 1, False), (.42, 23.2, 25.9, 0, False)]
BACKS = [(1.1, 8.2, 12, 1, False), (.9, 13.3, 16.8, 1, False), (.8, 20.3, 23.4, 1, False), (.7, 25, 27.8, 1, False)]
SIDES = [(.9, 1.2, 4.4, 1, False), (.95, 6, 10, 1, False), (.95, 11.4, 15.6, 1, False), (.85, 17, 20.9, 1, False), (.75, 22.9, 26, 1, False)]


def spots(length, pitch, gaps=()):
    """The middles of the bays between the gaps, which are given as (from, to)."""
    edges = [0, *[x for g in sorted(gaps) for x in g], length]
    found = []
    for a, b in zip(edges[::2], edges[1::2]):
        n = round((b - a) / pitch)
        found += [a + (k + .5) * (b - a) / n for k in range(n)] if n > 0 else []
    return found


def facade(m, a, b, inside, storeys, bays, base=-3.2, top=EAVES, banded=False, extra=(), rails=False, plain=False):
    """One brick wall with rows of windows. A row with very narrow windows gets three of them in each bay."""
    f = Front(m, a, b, inside)
    holes = list(extra)
    for half, h0, h1, bars, eye in storeys:
        for c in bays:
            for x in (c - 1.05, c, c + 1.05) if half < .5 else (c,):
                if x - half > .15 and x + half < f.length - .15:
                    o = pointed(x, half, h0, h1, 3 if half > .5 and banded else 2)
                    holes.append(o)
                    window(f, o, bars=bars, eye=eye, banded=banded and half > .5, trim=.34 if half > .5 else .22)
    f.relief(BRICK, s.box(0, base, f.length, top - 1).difference(s.union_all(holes)), 0, 0, "none")
    if plain:
        return f
    eaves(f, 0, f.length, top)
    for h in (10, 16.9) if rails else (5, 10.7, 16.3):
        f.box(STONE, 0, f.length, h, h + (.3 if rails else .22), 0, .75 if rails else .12, (4,))
        if rails:
            for y in (.6, 1.1):
                f.box(DARK, 0, f.length, h + y, h + y + .1, .6, .7, (4,))
    f.box(STONE, 0, f.length, 22.3, 22.5, 0, .12, (4,))
    return f


def eaves(f, x0, x1, top, brackets=True):
    """Small brackets under a pale cornice, with an open parapet on it."""
    f.box(STONE, x0, x1, top - 1.35, top - .9, -.2, .55, (4,))
    f.box(BRICK, x0, x1, top - .9, top - .2, -.2, .35, (0, 4))
    f.box(STONE, x0, x1, top - .2, top + .05, -.25, .5, (4,))
    f.box(BRICK, x0, x1, top - 2.15, top - 1.35, 0, .16, (1, 4))
    n = max(1, round((x1 - x0) / 1.9))
    for k in range(n if brackets else 0):
        c = x0 + (k + .5) * (x1 - x0) / n
        f.box(STONE, c - .16, c + .16, top - 1.95, top - 1.35, .16, .5, (1, 4))
        f.relief(DARK, s.box(c - .5, top - .8, c + .5, top - .3), .37, .37, "none")


def dormer(m, p, out, h, wide=1.7, tall=2.3, deep=3.4):
    """A small gabled window on a slope. p is the middle of its front, out the way it looks."""
    out = np.asarray(out, float) / np.hypot(*out)
    side = np.array([-out[1], out[0]])
    at = lambda x, d, y: P(p + side * x - out * d, h + y)
    w = wide / 2
    o = (*out, 0)
    wall = tall * .42
    quad(m, LEAD, at(-w, 0, 0), at(w, 0, 0), at(w, 0, wall), at(-w, 0, wall), o)
    facing(m, LEAD, [[at(-w - .2, 0, wall), at(w + .2, 0, wall), at(0, 0, tall)]], o)
    quad(m, GLASS, at(-w * .6, -.05, .1), at(w * .6, -.05, .1), at(w * .6, -.05, wall + .1), at(-w * .6, -.05, wall + .1), o)
    facing(m, GLASS, [[at(-w * .6, -.05, wall + .1), at(w * .6, -.05, wall + .1), at(0, -.05, tall * .82)]], o)
    for q in (-1, 1):
        quad(m, LEAD, at(q * w, 0, 0), at(q * w, deep, 0), at(q * w, deep, wall), at(q * w, 0, wall), (*(side * q), 0))
        quad(m, SLATE, at(q * (w + .25), -.12, wall - .1), at(q * (w + .25), deep, wall - .1), at(0, deep, tall + .05), at(0, -.12, tall + .05), (*(side * q), 1))
    if tall > 2:
        box(m, FACE, p, .1, .1, h + tall, h + tall + .55, side)


def chimney(m, p, wide, deep, h0, h1, along=U):
    """A stack of brick flues with a heavy head."""
    box(m, BRICK, p, wide, deep, h0, h1 - 1, along)
    box(m, BRICK, p, wide + .2, deep + .2, h1 - 1, h1 - .3, along, bottom=True)
    box(m, DARK, p, wide + .35, deep + .35, h1 - .3, h1, along, bottom=True)


def gable(m, a, b, inside, h0, h1, deep, eye=True, steps=4):
    """A stepped gable over the eaves, with a small roof behind it."""
    f = Front(m, a, b, inside)
    L, c = f.length, f.length / 2
    left = []
    for k in range(steps):
        x, y0, y1 = c * k / steps * .86, h0 + (h1 - h0) * (.28 + .72 * k / steps), h0 + (h1 - h0) * (.28 + .72 * (k + 1) / steps)
        left += [(x, y0), (x, y1)]
    left[0] = (0, h0)
    shape = s.Polygon([*left, *[(L - x, y) for x, y in left[::-1]]])
    o = pointed(c, L * .2, h0 + .9, h0 + (h1 - h0) * .62)
    f.relief(BRICK, shape.difference(o), 0, .3)
    window(f, o, deep=.1, trim=.3, eye=eye)
    for k in range(steps):                  # pale stones on the steps
        x, y = left[2 * k + 1]
        nx = left[2 * k + 2][0] if k + 1 < steps else c
        for x0, x1 in ((x, nx), (L - nx, L - x)):
            f.box(STONE, x0 - .08, x1 + .08, y, y + .22, -.1, .42)
    box(m, DARK, (np.asarray(a) + b) / 2, .12, .12, h1, h1 + 2.4)
    top = h0 + (h1 - h0) * .8
    at = lambda x, d, y: f.at(x, y, -d)
    for x, q in ((.1, -1), (L - .1, 1)):
        way = f.along * q
        quad(m, SLATE, at(x, 0, h0), at(x, deep, h0), at(c, deep, top), at(c, 0, top), (*way, .6))


def spire(m, p, r, h0, h1, h2, name=LEAD):
    """An eight-sided turret from h0 to h1 with a spire up to h2."""
    turned(m, BRICK, p, [(r, h0), (r, h1 - 3)])
    turned(m, STONE, p, [(r, h1 - 3), (r * 1.18, h1 - 2.8), (r * 1.18, h1 - 2.5), (r * .95, h1 - 2.5)])
    turned(m, STONE, p, [(r * .95, h1 - 2.5), (r * .95, h1 - .5), (r * 1.22, h1 - .2), (r * 1.22, h1), (r, h1)])
    for k in range(8):                      # slits between its small columns
        a = np.arctan2(U[1], U[0]) + (k + 1) * np.pi / 4
        way = np.array([np.cos(a), np.sin(a)])
        side = np.array([-way[1], way[0]]) * r * .2
        c = p + way * (r * .95 * np.cos(np.pi / 8) + .03)
        quad(m, DARK, P(c - side, h1 - 2.3), P(c + side, h1 - 2.3), P(c + side, h1 - .7), P(c - side, h1 - .7), (*way, 0))
    turned(m, name, p, [(r * 1.05, h1), (0, h2)])
    box(m, DARK, p, .12, .12, h2 - .4, h2 + 1.6)


# The plan of the main parts, as east and north.
MAIN = s.Polygon([en(WEST, FRONT), en(EAST, FRONT), en(EAST, BACK), en(WEST, BACK)])
TOWER = s.Polygon([en(-34.5, FRONT), en(-17, FRONT), en(-17, -1), en(-34.5, -1)])
WING = s.Polygon([(-38.9, -13), (-35.63, -36.79), (-30.45, -63.78), (-23.96, -74.07), (-20.91, -72.29), (-9.95, -64.95), (-7.33, -63.35),
                  (-11.87, -55.56), (-14.02, -51.91), (-13.95, -46.13), (-13.52, -39.37), (-11.5, -31.2), (-19.3, -15.3), (-20.2, -13)])
PORCH = s.Polygon([(-20.91, -72.29), (-18.07, -76.85), (-6.95, -69.68), (-9.95, -64.95)])
OFFICE = s.Polygon([(-38.9, -13), (-43.05, 3.32), (-34.6, 4.29), (-36.96, 8.56), (-28.6, 11.2), (-20.2, -4), (-20.2, -13)])
CLOCK, HALF = en(81.6, -13.6), 4.75
ORIELS = [1.3, 31.5]                        # the two bays that run up the front below a gable
CAB = 56.2                                  # the second entrance, for cabs, below the third gable: people walk through it to the trains


def front(m):
    """The main part, from the great tower to the clock tower."""
    a, b, inside = en(WEST, FRONT), en(EAST, FRONT), en(30, -10)
    gaps = [(u - WEST - 2.9, u - WEST + 2.9) for u in ORIELS]
    bays = spots(EAST - WEST, 3.5, gaps)
    cab = CAB - WEST
    low = [c for c in bays if abs(c - cab) > 3]
    arch = pointed(cab, 2.7, TERRACE - .3, 15.2, 5)
    f = facade(m, a, b, inside, STOREYS[2:], bays, base=16.9, banded=True, rails=False, plain=True)
    f = facade(m, a, b, inside, STOREYS[:2], low, top=17.9, banded=True, extra=[arch], plain=True)
    eaves(f, 0, f.length, EAVES)
    f.box(STONE, 0, f.length, 22.3, 22.5, 0, .12, (4,))
    for h, parts in ((10, ((0, cab - 3.2), (cab + 3.2, f.length))), (16.9, ((0, f.length),))):
        for x0, x1 in parts:
            f.box(STONE, x0, x1, h, h + .3, 0, .8, (4,))
            for y in (.55, 1.1):
                f.box(DARK, x0, x1, h + y, h + y + .1, .65, .75, (4,))
    portal(m, f, arch)
    f.reveal(STONE, arch, FRONT - BACK)     # the way through the hotel to the trains. Its steps are in st-pancras-inside.py.
    # The oriels: three sides of brick with stone round the windows, on a stone foot.
    for u in ORIELS:
        plan = [en(u - 2.9, FRONT), en(u - 1.6, FRONT - 1.7), en(u + 1.6, FRONT - 1.7), en(u + 2.9, FRONT)]
        for p, q in zip(plan, plan[1:]):
            wide = np.hypot(*(q - p))
            half = .95 if wide > 3 else .62
            facade(m, p, q, inside, [(half, y0, y1, 1, e) for _, y0, y1, _, e in STOREYS[1:3]] + [(half * .9, 23.2, 25.9, 1, False)], [wide / 2], base=10, banded=wide > 3, rails=True)
        shape = s.Polygon(plan)
        flat(m, STONE, shape, EAVES)
        foot = [en(u - .5, FRONT), en(u + .5, FRONT)]
        for p, q, x, y in ((plan[0], plan[1], foot[0], foot[0]), (plan[1], plan[2], foot[0], foot[1]), (plan[2], plan[3], foot[1], foot[1])):
            quad(m, STONE, P(x, 7.2), P(y, 7.2), P(q, 10), P(p, 10), (*-V, -.6))
    # The back, which looks into the shed.
    cab = EAST - 3 - CAB
    arch = pointed(cab, 2.7, TERRACE - .3, 15.2, 5)
    bays = spots(EAST - 3 - WEST, 4.8)
    facade(m, en(EAST - 3, BACK), en(WEST, BACK), inside, BACKS[2:], bays, base=18.5, plain=True)
    f = facade(m, en(EAST - 3, BACK), en(WEST, BACK), inside, BACKS[:2], [c for c in bays if abs(c - cab) > 4.6], base=-3.2, top=19.5, extra=[arch], plain=True)
    eaves(f, 0, f.length, EAVES, False)     # nobody sees brackets here, behind the roof of the shed
    portal(m, f, arch)
    for h in (16.3, 22.3):
        f.box(STONE, 0, f.length, h, h + .22, 0, .12, (4,))
    hip(m, MAIN.buffer(.01), EAVES, RIDGE, 5)
    for u in (*ORIELS, CAB):
        gable(m, en(u - 2.9, FRONT + .3), en(u + 2.9, FRONT + .3), inside, EAVES - .2, 38.6, 6)
    free = lambda u: all(abs(u - x) > 3.8 for x in (*ORIELS, CAB))
    for k in range(25):                     # two rows of dormers, the upper one between the lower ones
        u = WEST + 2.4 + k * 3.65
        if free(u) and u < EAST - 1:
            dormer(m, en(u, FRONT + 1.5), -V, EAVES + .55)
        if free(u + 1.8) and u + 1.8 < EAST - 1:
            dormer(m, en(u + 1.8, FRONT + 3.7), -V, EAVES + 3.6, 1.4, 2, 2.6)
        if k % 2 and u < EAST - 5:
            dormer(m, en(u, BACK - 1.5), V, EAVES + .55)
    for u in (-9.8, -2.6, 5.4, 12.6, 20, 27, 35.9, 43, 50.5, 60.9, 65.5, 72.6):
        chimney(m, en(u, -11.6), 1.5, 3, 34, 40.3)
        chimney(m, en(u + .6, -4.9), 2.6, 1.3, 32, 40)


def deep_arch(m, f, arch, deep):
    """A wide open entrance: its pale arch, its sides, and doors at the back."""
    f.reveal(STONE, arch, -deep)
    x0, y0, x1, y1 = arch.bounds
    f.relief(DARK, arch, -deep, -deep, "none")
    f.relief(GLASS, s.box(x0 + .6, y0, x1 - .6, y0 + 4.2), -deep + .1, -deep + .1, "none")
    portal(m, f, arch)


def portal(m, f, arch):
    """The pale bands round a wide arch."""
    y0 = arch.bounds[1]
    f.relief(STONE, arch.buffer(1.1, join_style="mitre").difference(arch).intersection(s.box(0, y0 + 2, 999, 99)), 0, .3)
    f.relief(BRICK, arch.buffer(.65, join_style="mitre").difference(arch.buffer(.4, join_style="mitre")).intersection(s.box(0, y0 + 3, 999, 99)), .32, .32, "none")


def great_tower(m):
    """The tower over the main entrance, with a turret at each corner and a steep roof between them."""
    inside = en(-25.7, -10)
    top = 47.5
    rows = [(.95, 18.6, 23, 1, True), (.85, 24.4, 28.6, 1, False), (.95, 31, 35.6, 1, True), (.7, 38.2, 42.6, 1, False)]
    arch = pointed(8.75, 3.9, TERRACE - .3, 16.2, 6, 1.35)
    f = facade(m, en(-34.5, FRONT), en(-17, FRONT), inside, rows, [4.6, 7.4, 10.1, 12.9], top=top, banded=True, extra=[arch], plain=True)
    deep_arch(m, f, arch, 6)
    for x in (2.6, 14.9):                   # the small doors beside the great arch
        f.relief(DARK, pointed(x, .9, TERRACE, 8.6), .03, .03, "none")
        f.relief(STONE, pointed(x, 1.3, TERRACE, 9.1).difference(pointed(x, .9, TERRACE - 1, 8.6)), .04, .04, "none")
    sides = [f, facade(m, en(-17, FRONT), en(-17, -1), inside, rows[2:], spots(17.3, 3.6), top=top, plain=True),
             facade(m, en(-17, -1), en(-34.5, -1), inside, BACKS[2:] + rows[2:], spots(17.5, 3.6), top=top, plain=True),
             facade(m, en(-34.5, -1), en(-34.5, FRONT), inside, rows[2:], spots(17.3, 3.6), top=top, plain=True)]
    for g in sides:
        eaves(g, 0, g.length, top)
        for h in (17.3, 23.6, 30, 36.8):
            g.box(STONE, 0, g.length, h, h + .3, 0, .7 if h in (17.3, 30) and g is f else .15, (4,))
    for y in (.6, 1.1):
        f.box(DARK, 1.5, 16, 17.3 + y, 17.4 + y, .55, .65, (4,))
    hip(m, TOWER, top, 60, 5.6, .9)
    for u, v in ((-34.2, FRONT + .3), (-17.3, FRONT + .3), (-17.3, -1.3), (-34.2, -1.3)):
        spire(m, en(u, v), 1.55, -3.2 if v < -10 else 20, 53, 64.5)
    for a, b in (((-29.5, FRONT + .3), (-22, FRONT + .3)), ((-22, -1.3), (-29.5, -1.3))):
        gable(m, en(*a), en(*b), inside, top - .2, 57.5, 5, steps=5)
    for u in (-33.4, -18.1):                # the broad stacks on both flanks
        box(m, BRICK, en(u, -9.3), 1.9, 6.5, 40, 53)
        for v in (-11.6, -7.2):
            chimney(m, en(u, v), 1.7, 2, 52, 60.6)
    for u in (-28.2, -23.4):
        box(m, DARK, en(u, -9.7), .14, .14, 60, 63)
    for v in (-12, -7.4):                   # the iron crest of the ridge
        for y in (60.3, 60.8):
            box(m, DARK, en(-25.7, v), 5.2, .1, y, y + .1)


def clock_tower(m):
    c, half = CLOCK, HALF
    at = lambda x, y: c + x * U + y * V
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    faces = [(corners[k], corners[(k + 1) % 4]) for k in range(4)]
    low = [(.8, 6, 10, 1, False), (.8, 13, 17.2, 1, True), (.8, 19, 23, 1, False)]
    for k, (p, q) in enumerate(faces):
        a, b = at(p[0] * half, p[1] * half), at(q[0] * half, q[1] * half)
        out = [-V, U, V, -U][k]
        # The two tall pairs of windows above the roofs, on every side.
        rows = [(1.05, 30.8, 40.3, 1, True)] + (low if k == 1 else [])
        f = facade(m, a, b, c, rows, [3.35, 6.15], top=43.3, banded=True, plain=True)
        f.box(STONE, 1.6, 7.9, 29.6, 30.3, 0, .8, (4,))
        for h in (12, 18, 24.5, 36.2, 41.2):
            f.box(STONE, 0, f.length, h, h + .22, 0, .1, (4,))
        n = 9
        for j in range(n):                  # brackets below the clock storey
            x = (j + .5) * f.length / n
            f.box(STONE, x - .2, x + .2, 42.3, 43.6, 0, .55, (4,))
        f.box(STONE, -.5, f.length + .5, 43.6, 44.1, -.2, .7, ())
        f.box(BRICK, -.35, f.length + .35, 44.1, 45.1, -.2, .5, (0,))
        for j in range(n):
            x = (j + .5) * f.length / n
            f.relief(DARK, s.box(x - .3, 44.3, x + .3, 44.9), .52, .52, "none")
        f.box(STONE, -.35, f.length + .35, 45.1, 45.3, -.2, .55, ())
        # The clock storey with its gable.
        big = half + .3
        a, b = at(p[0] * big, p[1] * big), at(q[0] * big, q[1] * big)
        g = Front(m, a, b, c)
        mid = g.length / 2
        g.relief(BRICK, s.Polygon([(0, 45), (g.length, 45), (g.length, 51.6), (mid + 3.7, 51.6), (mid, 58), (mid - 3.7, 51.6), (0, 51.6)]), -.2, 0)
        g.relief(STONE, s.Polygon([(mid - 4, 51.3), (mid, 58.6), (mid + 4, 51.3), (mid + 3.4, 51.3), (mid, 57.4), (mid - 3.4, 51.3)]), 0, .3)
        g.relief(STONE, s.box(mid - 3.9, 51.1, mid + 3.9, 51.5), 0, .15)
        g.relief(DARK, s.Point(mid, 53.9).buffer(.55, quad_segs=2), .05, .05, "none")
        dial = s.Point(mid, 48.4)
        g.relief(STONE, dial.buffer(2.65, quad_segs=5).difference(dial.buffer(2.2, quad_segs=5)), 0, .3)
        g.relief(FACE, dial.buffer(2.22, quad_segs=5), .1, .1, "none")
        for j in range(12):
            t = j * np.pi / 6
            mark = s.LineString([(mid + r * np.cos(t), 48.4 + r * np.sin(t)) for r in (1.6, 2.05)]).buffer(.1, cap_style="flat")
            g.relief(DARK, mark, .13, .13, "none")
        g.relief(DARK, dial.buffer(1.4, quad_segs=3).difference(dial.buffer(1.28, quad_segs=3)), .13, .13, "none")
        for t, r in ((2.2, 1.25), (.6, 1.95)):
            g.relief(DARK, s.LineString([(mid, 48.4), (mid + r * np.cos(t), 48.4 + r * np.sin(t))]).buffer(.09, cap_style="flat"), .16, .16, "none")
        for x in (-1, 1):                   # the two slopes behind each gable
            top_, foot, back = g.at(mid, 58.2, 0), g.at(mid + x * 3.8, 51.4, 0), g.at(mid, 58.2, -4)
            facing(m, SLATE, [[top_, foot, back]], (*(g.along * x), .6))
    for x, y in corners:
        p = at(x * (half - .1), y * (half - .1))
        turned(m, BRICK, p, [(1.35, 45), (1.35, 51.4)])
        turned(m, STONE, p, [(1.35, 51.4), (1.6, 51.6), (1.6, 51.9), (1.1, 51.9), (1.1, 54.6), (1.55, 55), (1.55, 55.4), (1.15, 55.4)])
        for k in range(5):                  # striped stone caps
            r0, r1 = 1.15 * (1 - k / 5), 1.15 * (1 - (k + 1) / 5)
            turned(m, STONE if k % 2 else BRICK, p, [(r0, 55.4 + k * 1.1), (r1, 56.5 + k * 1.1)])
        box(m, STONE, p, .22, .22, 60.7, 61.8)
    # The slate spire: a steep lower part, an open lantern and a sharp point.
    box(m, SLATE, c, 8.4, 8.4, 51.3, 64, taper=3.3 / 8.4)
    box(m, LEAD, c, 3.7, 3.7, 63.9, 64.4, bottom=True)
    box(m, DARK, c, 2.5, 2.5, 64.4, 67)
    for x in (-1, -.33, .33, 1):
        for y in (-1, -.33, .33, 1):
            if max(abs(x), abs(y)) == 1:
                box(m, LEAD, at(x * 1.4, y * 1.4), .34, .34, 64.4, 67)
    box(m, LEAD, c, 3.5, 3.5, 67, 67.7, bottom=True)
    for x, y in corners:
        box(m, LEAD, at(x * 1.5, y * 1.5), .4, .4, 67.7, 69.2, taper=.3)
    box(m, SLATE, c, 3, 3, 67.7, 77.4, taper=.12)
    box(m, DARK, c, .16, .16, 77.4, 82)
    for y, r in ((79.6, 1.5), (80.6, 1)):
        box(m, DARK, c, r, .1, y, y + .12, bottom=True)
        box(m, DARK, c, .1, r, y, y + .12, bottom=True)
    # The stone bay on the south face.
    plan = [at(-2.3, -half), at(-1.3, -half - 1.4), at(1.3, -half - 1.4), at(2.3, -half)]
    for p, q in zip(plan, plan[1:]):
        f = Front(m, p, q, c)
        x = f.length / 2
        half_ = .8 if f.length > 2 else .5
        o = [pointed(x, half_, 13.6, 18, 3), pointed(x, half_, 20, 24, 3)]
        f.relief(STONE, s.box(0, 12.2, f.length, 25.6).difference(s.union_all(o)), 0, 0, "none")
        for w in o:
            window(f, w, deep=.25, trim=.15)
        for h in (12, 18.8, 25.4):
            f.box(STONE, 0, f.length, h, h + .4, 0, .2, (4,))
        quad(m, STONE, P(at(0, -half), 9), P(at(0, -half), 9), P(q, 12.2), P(p, 12.2), (*-V, -.6))
        quad(m, LEAD, P(p, 25.8), P(q, 25.8), P(at(.5, -half), 28.6), P(at(-.5, -half), 28.6), (*-V, .8))


def east_end(m):
    """The narrow block between the clock tower and the shed, with a stepped gable and a turret to Pancras Road."""
    shape = s.Polygon([en(73.7, -9), en(82.4, -9), en(82.3, -2.5), en(73.7, -2.6)])
    inside = en(78, -6)
    rows = [(.75, 5.8, 9.8, 1, False), (.75, 13, 17.2, 1, True), (.75, 19, 23, 1, False), (.7, 25, 28.6, 1, False)]
    facade(m, en(82.4, -9), en(82.3, -2.5), inside, rows, [1.7, 4.3], top=33, banded=True)
    facade(m, en(82.3, -2.5), en(73.7, -2.6), inside, rows[2:], spots(8.6, 3), top=33)
    walls(m, BRICK, shape, 29, 33)
    hip(m, shape, 32.9, 36.5, 2.2, .4)
    gable(m, en(82.1, -8.6), en(82.1, -3.6), inside, 32.8, 40, 4)
    spire(m, en(81.7, -3), 1.1, -3.2, 38.5, 47)
    chimney(m, en(76.6, -3.6), 1.6, 1.3, 33, 40)


def wing(m):
    """The wing along Midland Road. Its front curves from the great tower to a corner turret on Euston Road."""
    c = ring(WING)
    inside = np.array([-24, -45])
    for a, b in zip(c, c[1:]):
        L = np.hypot(*(b - a))
        key = (round(float(b[0]), 2), round(float(b[1]), 2))
        out = np.array([b[1] - a[1], a[0] - b[0]]) / L
        if out[1] > .8 or key == (-19.3, -15.3) or (round(float(a[0]), 2), round(float(a[1]), 2)) == (-11.5, -31.2):
            quad(m, BRICK, P(a, 10), P(b, 10), P(b, EAVES), P(a, EAVES), (*out, 0))
            continue
        west = out[0] < -.8                 # the plain side to Midland Road
        bays = spots(L, (4.3 if west else 3.6) if L > 5 else L)
        rows = SIDES if west or out[1] < -.8 else STOREYS
        if L < 4:
            rows = [(min(h, L / 2 - .5), *r) for h, *r in rows if h > .5]
        facade(m, a, b, inside, rows, bays, banded=not west, rails=not west and L > 5)
        if L > 6:
            for k in range(round(L / 3.9)):
                q = a + (b - a) * (k + .5) / round(L / 3.9)
                dormer(m, q - out * 1.5, out, EAVES + .55)
                if k % 2:
                    dormer(m, q - out * 3.7 + (b - a) / L * 1.8, out, EAVES + 3.6, 1.4, 2, 2.6)
    hip(m, WING, EAVES, RIDGE, 5)
    along = np.array([.17, -.985])
    for p in ((-27.5, -17.5), (-19.5, -21.5), (-32, -26.5), (-19.5, -31.5), (-31.5, -38.8), (-20.5, -43.7), (-28.3, -48.4), (-19.5, -47.6),
              (-26, -54.3), (-19.2, -56.6), (-25.3, -61), (-17.6, -63.5)):
        chimney(m, np.array(p, float), 3, 1.5, 34, 40.2, along)
    # The stepped gable to Midland Road.
    a, b = np.array([-38.35, -17]), np.array([-37.35, -24.3])
    gable(m, a + (.35, 0), b + (.35, 0), inside, EAVES - .2, 40, 7, steps=5)
    # The corner turret with its tall spire, and a small one on the other corner.
    way = np.array([3.05, 1.78]) / np.hypot(3.05, 1.78)
    p, half = np.array([-23.5, -70.2]), 2.7
    side = np.array([-way[1], way[0]])
    sq = [p + way * x * half + side * y * half for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for a, b in zip(sq, sq[1:] + sq[:1]):
        f = facade(m, a, b, p, [(.85, 31.2, 36.6, 1, True)], [half], base=EAVES - .5, top=38.6, plain=True)
        f.box(STONE, -.15, f.length + .15, 29.6, 30.2, -.1, .35, ())
        f.relief(BRICK, s.Polygon([(.3, 37.5), (2 * half - .3, 37.5), (half, 42.6)]), -.3, .12)
        f.relief(STONE, s.Polygon([(.1, 37.4), (half, 43), (2 * half - .1, 37.4), (2 * half - .5, 37.4), (half, 42.1), (.5, 37.4)]), .12, .25)
    box(m, LEAD, p, 5.5, 5.5, 38.5, 54.5, way, taper=.02)
    box(m, STONE, p, .4, .4, 54.2, 55.6, way)
    spire(m, np.array([-11.6, -63.4]), 1, 20, 38, 46.5)
    # The arcade in front of the end wall, with a balcony on it.
    c = ring(PORCH)
    middle = np.array(PORCH.centroid.coords[0])
    for a, b in zip(c, c[1:]):
        L = np.hypot(*(b - a))
        if np.dot(np.array([b[1] - a[1], a[0] - b[0]]), (.54, -.84)) < -.1 * L and L > 8:
            continue
        f = Front(m, a, b, middle)
        n = max(1, round(L / 4.4))
        o = [pointed((k + .5) * L / n, 1.55, .6, 6.8, 4, 1.3) for k in range(n)]
        f.relief(BRICK, s.box(0, -3.2, L, 9.4).difference(s.union_all(o)), 0, 0, "none")
        for q in o:
            f.reveal(STONE, q, -.8)
            f.relief(DARK, q, -.8, -.8, "none")
            f.relief(STONE, q.buffer(.5, join_style="mitre").difference(q).intersection(s.box(-9, 4, 99, 99)), .08, .08, "none")
        f.box(STONE, -.2, L + .2, 8.6, 9.6, 0, .4, ())
        for y in (10, 10.5):
            f.box(DARK, 0, L, y, y + .12, .1, .22, ())
    flat(m, STONE, PORCH, 9.6)


def yards(m):
    """The low blocks behind the great tower."""
    c = ring(OFFICE)
    inside = np.array(OFFICE.centroid.coords[0])
    for a, b in zip(c, c[1:]):
        L = np.hypot(*(b - a))
        if (b[1] - a[1]) / L < -.5:         # this side looks to Midland Road
            facade(m, a, b, inside, SIDES[:4], spots(L, 4.3), top=23.4)
        else:
            quad(m, BRICK, P(a, -3.2), P(b, -3.2), P(b, 23.4), P(a, 23.4), (b[1] - a[1], a[0] - b[0], 0))
    flat(m, SLATE, OFFICE, 23.2)
    low = s.Polygon([(-52.1, 42.57), (-45.54, 10.11), (-42.52, 7.64), (-40.11, 6.64), (-36.96, 8.56), (-28.6, 11.2), en(-19, 2), en(-19, 62.3), (-36.45, 47.11)])
    a, b = np.array([-52.1, 42.57]), np.array([-45.54, 10.11])
    walls(m, BRICK, low, 10, 13.6)
    c = ring(low)
    for p, q in zip(c, c[1:]):
        if np.allclose(p, a) and np.allclose(q, b):
            facade(m, p, q, np.array([-40, 30]), SIDES[:2], spots(33, 3.9), top=11, plain=True)
        else:
            quad(m, BRICK, P(p, -3.2), P(q, -3.2), P(q, 10), P(p, 10), (q[1] - p[1], p[0] - q[0], 0))
    flat(m, SLATE, low, 13.6)
    high = s.Polygon([en(-19, 1), en(-2, 1), en(-2.4, 62.3), en(-19, 62.3)])
    prism(m, BRICK, high, -3.2, 17.6, SLATE)
    for k in range(9):                      # glass ridges over the old yard
        v = 5 + k * 4.3
        u0, u1 = -31.5 if v > 8 else -28, -20
        for q in (-1, 1):
            quad(m, GLASS, P(en(u0, v + q * 1.8), 13.6), P(en(u1, v + q * 1.8), 13.6), P(en(u1, v), 15.6), P(en(u0, v), 15.6), (*(V * q), .8))
        for u, q in ((u0, -1), (u1, 1)):
            facing(m, LEAD, [[P(en(u, v - 1.8), 13.6), P(en(u, v + 1.8), 13.6), P(en(u, v), 15.6)]], (*(U * q), 0))
    p = np.array([-41, 21])                 # a round stair with a stack beside it
    turned(m, BRICK, p, [(4, 10), (4, 20)])
    turned(m, SLATE, p, [(4.2, 20), (0, 25.5)])
    chimney(m, p + (3, 1), 1.4, 1.4, 14, 34)


def terrace(m, detail=True):
    """The top of the ramp in front of the doors, and its steps."""
    a, b, c = en(-18.6, FRONT), en(20.3, FRONT), en(86.7, FRONT)
    edge = [en(-18.6, FRONT - .1), en(20.3, -23.9), en(48.4, -23.5), en(86.7, -23.7)]
    n = 4 if detail else 1
    for k in range(n):
        inner = s.Polygon([a, b, c, *(q + V * .5 * (n - 1 - k) * min(1, i) for i, q in reversed(list(enumerate(edge))))])
        h = TERRACE - .17 * (n - 1 - k)
        walls(m, STONE, inner, h - .5 if k == 0 else h - .2, h)
        if k == 0:
            walls(m, BRICK, inner, -3.2, h - .5)
        flat(m, STONE, inner, h)
    if detail:                              # the arches of the shops below, at the corner of Pancras Road
        for p, q, n in ((en(60, -23.42), en(86.7, -23.7), 5), (en(86.7, -23.7), en(86.7, FRONT), 1)):
            f = Front(m, p, q, en(70, -20))
            for x in spots(f.length, f.length / n):
                o = pointed(x, 1.5, .1, 3.1, 3, 1.15)
                f.relief(DARK, o, .04, .04, "none")
                f.relief(STONE, o.buffer(.35, join_style="mitre").difference(o).intersection(s.box(-9, 1.3, 99, 9)), .06, .06, "none")


# The brick arch of the Underground at the corner of Pancras Road, OSM node/4281073750. The notes of the Tube model give the middle of
# the opening, its width and the ellipse of its head. It looks to the east. Its floor lies at 17 m above the sea, .97 m below this model.
TUBE, TUBE_HALF, TUBE_FLOOR = (88.5, -26.9), 2.6, -.97
TUBE_SPRING, TUBE_TOP = TUBE_FLOOR + 2.82, TUBE_FLOOR + 3.938


def tube_arch(m, detail=True):
    """The end of the forecourt with this arch and a plain closed gate. The survey has the top of the block at 22 m above the sea."""
    u, v = TUBE
    block = s.Polygon([en(74, -30.3), en(u, -30.3), en(u, -23.65), en(74, -23.65)])
    c = ring(block)
    for a, b in zip(c, c[1:]):
        if np.dot((b[1] - a[1], a[0] - b[0]), U) < .9 * np.hypot(*(b - a)):
            quad(m, BRICK if detail else "brick:far", P(a, -3.2), P(b, -3.2), P(b, 4.9), P(a, 4.9), (b[1] - a[1], a[0] - b[0], 0))
    flat(m, STONE, block, 4.9)
    f = Front(m, en(u, -30.3), en(u, -23.65), en(80, -27))
    x = v + 30.3
    turn = np.linspace(0, np.pi, 9)
    arch = s.Polygon([(x + TUBE_HALF, -1.8), *[(x + TUBE_HALF * np.cos(q), TUBE_SPRING + (TUBE_TOP - TUBE_SPRING) * np.sin(q)) for q in turn], (x - TUBE_HALF, -1.8)])
    if not detail:
        f.relief("brick:far", s.box(0, -3.2, f.length, 4.9), 0, 0, "none")
        f.relief(DARK, arch.simplify(.2), .05, .05, "none")
        return
    f.relief(BRICK, s.box(0, -3.2, f.length, 4.9).difference(arch), 0, 0, "none")
    f.reveal(BRICK, arch, -.7)
    f.relief(DARK, arch, -.7, -.7, "none")
    for k in range(-3, 4):                  # the bars of the gate
        f.box(LEAD, x + .72 * k - .05, x + .72 * k + .05, TUBE_FLOOR, 2.5 if abs(k) < 3 else 2, -.7, -.6, (0, 1))
    f.relief(STONE, arch.buffer(.4, join_style="mitre").difference(arch).intersection(s.box(-9, 1.2, 99, 99)), 0, .15)
    f.box(STONE, 0, f.length, 3.9, 4.2, 0, .15, (4,))


def full():
    m = Model(MATERIALS)
    front(m)
    great_tower(m)
    clock_tower(m)
    east_end(m)
    wing(m)
    yards(m)
    terrace(m)
    tube_arch(m)
    return m


def far_wall(m, a, b, rows, pitch, top=EAVES, base=-3.2, gaps=(), hole=None):
    """A plain wall with a pale cornice and flat windows. The hole goes from the sill of the arch to 13 m, from one x to another."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.hypot(*(b - a))
    way = (b - a) / L
    out = np.array([way[1], -way[0]])
    at = lambda x, h, d=0: P(a + way * x + out * d, h)
    o = (*out, 0)
    for x0, x1, h in ((0, hole[0], base), (hole[1], L, base), (*hole, 13)) if hole else ((0, L, base),):
        quad(m, "brick:far", at(x0, h), at(x1, h), at(x1, top), at(x0, top), o)
    if hole:
        quad(m, "brick:far", at(hole[0], base), at(hole[1], base), at(hole[1], TERRACE - .3), at(hole[0], TERRACE - .3), o)
    quad(m, STONE, at(0, top - 1.3, .2), at(L, top - 1.3, .2), at(L, top - .7, .2), at(0, top - .7, .2), o)
    for h in (10, 16.4) if len(rows) > 2 else ():
        for x0, x1 in ((0, hole[0]), (hole[1], L)) if hole and h < 13 else ((0, L),):
            quad(m, STONE, at(x0, h, .2), at(x1, h, .2), at(x1, h + .5, .2), at(x0, h + .5, .2), o)
    for h0, h1 in rows:
        for x in spots(L, pitch, gaps):
            if hole and h0 < 13 and hole[0] - .8 < x < hole[1] + .8:
                continue
            quad(m, GLASS, at(x - .8, h0, .15), at(x + .8, h0, .15), at(x + .8, h1, .15), at(x - .8, h1, .15), o)


def far_gable(m, a, b, h0, h1, deep):
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = (b - a) / np.hypot(*(b - a))
    back = np.array([-way[1], way[0]]) * deep
    c = (a + b) / 2
    facing(m, "brick:far", [[P(a, h0), P(b, h0), P(c, h1)]], (*-back, 0))
    for p, q in ((a, -way), (b, way)):
        quad(m, "brick:far", P(p, h0), P(p + back, h0), P(c + back, h1), P(c, h1), (*q, .6))


def simple():
    """The same outline from afar, with flat windows."""
    m = Model(MATERIALS)
    three = [(5.4, 8.8), (11, 15.4), (17.6, 21.4)]
    far_wall(m, en(WEST, FRONT), en(EAST, FRONT), three, 3.7, hole=(CAB - 2.7 - WEST, CAB + 2.7 - WEST))
    far_wall(m, en(82.4, BACK), en(WEST, BACK), [(20.5, 23)], 6, hole=(82.4 - CAB - 2.7, 82.4 - CAB + 2.7))
    for u, q in ((CAB - 2.7, 1), (CAB + 2.7, -1)):          # the way through
        quad(m, "brick:far", P(en(u, FRONT), 4), P(en(u, BACK), 4), P(en(u, BACK), 13), P(en(u, FRONT), 13), (*(U * q), 0))
    for h, q in ((4, 1), (13, -1)):
        quad(m, STONE, P(en(CAB - 2.7, FRONT), h), P(en(CAB + 2.7, FRONT), h), P(en(CAB + 2.7, BACK), h), P(en(CAB - 2.7, BACK), h), (0, 0, q))
    hip(m, MAIN, EAVES, RIDGE, 5)
    for u in ORIELS:
        plan = [en(u - 2.9, FRONT), en(u - 1.6, FRONT - 1.7), en(u + 1.6, FRONT - 1.7), en(u + 2.9, FRONT)]
        prism(m, "brick:far", s.Polygon(plan), 9, EAVES, STONE)
    for u in (*ORIELS, CAB):
        far_gable(m, en(u - 2.9, FRONT + .3), en(u + 2.9, FRONT + .3), EAVES, 39, 6)
    for u in (-9.8, -2.6, 5.4, 12.6, 20, 27, 35.9, 43, 50.5, 60.9, 65.5, 72.6):
        box(m, "brick:far", en(u, -11.6), 1.7, 3.2, 34, 40.3)
        box(m, "brick:far", en(u + .6, -4.9), 2.8, 1.5, 32, 40)
    # The great tower.
    corners = [(-34.5, FRONT), (-17, FRONT), (-17, -1), (-34.5, -1)]
    for k, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
        far_wall(m, en(*a), en(*b), [(18.8, 28.4), (31.2, 42)] if k == 0 else [(31.2, 42)], 4, 47.5)
    hip(m, TOWER, 47.5, 60, 5.6, .9)
    for u, v in ((-34.2, FRONT + .3), (-17.3, FRONT + .3), (-17.3, -1.3), (-34.2, -1.3)):
        turned(m, "brick:far", en(u, v), [(1.75, 0), (1.75, 53)], 5)
        turned(m, LEAD, en(u, v), [(1.9, 53), (0, 65.5)], 5)
    far_gable(m, en(-29.5, FRONT + .3), en(-22, FRONT + .3), 47.5, 58, 5)
    far_gable(m, en(-22, -1.3), en(-29.5, -1.3), 47.5, 58, 5)
    for u in (-33.4, -18.1):
        box(m, "brick:far", en(u, -9.3), 1.9, 6.5, 40, 60)
    # The clock tower.
    at = lambda x, y: CLOCK + x * U + y * V
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for p, q in zip(corners, corners[1:] + corners[:1]):
        a, b = at(p[0] * HALF, p[1] * HALF), at(q[0] * HALF, q[1] * HALF)
        far_wall(m, a, b, [(31, 39)], 4.5, 43.6)
        big = 5.05
        a, b = at(p[0] * big, p[1] * big), at(q[0] * big, q[1] * big)
        far_wall(m, a, b, [], 5, 51.6, 43.6)
        far_gable(m, a + (b - a) * .14, b + (a - b) * .14, 51.4, 58.4, 4)
        way = (b - a) / np.hypot(*(b - a))
        out, c = np.array([way[1], -way[0]]), (a + b) / 2
        t = np.arange(9) * np.pi / 4
        dial = lambda x: P(c + out * .3 + way * 2.5 * np.cos(x), 48.4 + 2.5 * np.sin(x))
        facing(m, FACE, [[P(c + out * .3, 48.4), dial(x), dial(y)] for x, y in zip(t, t[1:])], (*out, 0))
        turned(m, STONE, at(p[0] * 4.7, p[1] * 4.7), [(1.4, 51.4), (1.4, 55.4), (0, 61.5)], 5)
    box(m, SLATE, CLOCK, 8.4, 8.4, 51.3, 64, taper=3.3 / 8.4)
    box(m, LEAD, CLOCK, 3.4, 3.4, 64, 67.7)
    box(m, SLATE, CLOCK, 3, 3, 67.7, 81, taper=.08)
    box(m, STONE, at(0, -5.2), 3.8, 1.6, 11, 27, taper=.9)
    shape = s.Polygon([en(73.7, -9), en(82.4, -9), en(82.3, -2.5), en(73.7, -2.6)])
    prism(m, "brick:far", shape, -3.2, 33, SLATE)
    far_gable(m, en(82.3, -8.6), en(82.3, -3.6), 33, 40.5, 4)
    turned(m, "brick:far", en(81.7, -3), [(1.2, -3.2), (1.2, 38.5)], 5)
    turned(m, LEAD, en(81.7, -3), [(1.3, 38.5), (0, 47.5)], 5)
    # The wing.
    c = ring(WING)
    for a, b in zip(c, c[1:]):
        L = np.hypot(*(b - a))
        far_wall(m, a, b, [(1.4, 4), (6.2, 9.6), (11.6, 15.2), (17.2, 20.5)] if b[1] - a[1] < -.8 * L else three, 4.4 if L > 5 else 99)
    hip(m, WING, EAVES, RIDGE, 5)
    along = np.array([.17, -.985])
    for p in ((-27.5, -17.5), (-32, -26.5), (-19.5, -31.5), (-31.5, -38.8), (-20.5, -43.7), (-28.3, -48.4), (-26, -54.3), (-19.2, -56.6), (-25.3, -61), (-17.6, -63.5)):
        box(m, "brick:far", np.array(p, float), 3.2, 1.7, 34, 40.2, along)
    far_gable(m, (-38, -17), (-37, -24.3), EAVES, 40.3, 7)
    way = np.array([3.05, 1.78]) / np.hypot(3.05, 1.78)
    box(m, "brick:far", np.array([-23.5, -70.2]), 5.4, 5.4, EAVES - .5, 38.6, way)
    box(m, LEAD, np.array([-23.5, -70.2]), 5.6, 5.6, 38.6, 55, way, taper=.02)
    turned(m, "brick:far", np.array([-11.6, -63.4]), [(1.1, 20), (1.1, 38)], 5)
    turned(m, LEAD, np.array([-11.6, -63.4]), [(1.2, 38), (0, 47)], 5)
    prism(m, STONE, PORCH, -3.2, 9.6)
    # The low blocks and the terrace.
    prism(m, "brick:far", OFFICE, -3.2, 23.3, SLATE)
    low = s.Polygon([(-52.1, 42.57), (-45.54, 10.11), (-42.52, 7.64), (-40.11, 6.64), (-36.96, 8.56), (-28.6, 11.2), en(-19, 2), en(-19, 62.3), (-36.45, 47.11)])
    prism(m, "brick:far", low, -3.2, 14, SLATE)
    prism(m, "brick:far", s.Polygon([en(-19, 1), en(-2, 1), en(-2.4, 62.3), en(-19, 62.3)]), -3.2, 17.6, SLATE)
    turned(m, "brick:far", np.array([-41, 21]), [(4, 13), (4, 20), (0, 25.5)], 6)
    terrace(m, False)
    tube_arch(m, False)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    full().save(here.with_suffix(".glb"))
    simple().save(here.with_name(here.stem + "-far.glb"))
