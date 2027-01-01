"""The bookshop on the corner of Gower Street and Torrington Place, built as a row of shops and flats by Charles Fitzroy Doll in 1907: red
brick and terracotta with bay windows, gables, pinnacles and a turret with a copper roof at each corner.

u goes along Torrington Place from Malet Street to Gower Street, v goes into the building and z is above sea level, all in metres. OSM gives
the plan, the survey the roofs and the distance between the chimneys, which is two bays. One photo of the right half of the front, measured
with the plan, gives the bays and all heights. The short sides on Malet Street and Gower Street repeat that front, and the back is guessed."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 26.48, 22.4
BRICK, STONE, GLASS, SASH, TIMBER, SLATE, COPPER, DARK = "brick", "stone", "glass", "sash", "timber", "slate", "copper", "dark"
LOOKS = {BRICK: (0x965F4D, 0, .9), STONE: (0xB5AA99, 0, .85), GLASS: (0x3B464C, .1, .2), SASH: (0xD9D7D0, 0, .7), TIMBER: (0x6B5440, 0, .7),
         SLATE: (0x5B504A, 0, .8), COPPER: (0x5F8F80, 0, .7), DARK: (0x2A2A2B, 0, .6)}
LONG, SMALL = 49.34, 4.54                    # the front between the turrets, and the bay with two windows at each end
WIDE = (LONG - 2 * SMALL) / 6                # the six bays with a bay window
SHOP, LEDGE, CORNICE, APEX = 30.7, 32.5, 39.7, 44.6
FLOORS = ((32.65, 34.6), (36.1, 38.0))
RIDGE, HIGH, LOW = 42.8, 44.0, 35.2
PLAN = [(-1.9, 0), (51.3, 0), (51.2, 15.0), (50.8, 18.3), (45.4, 18.3), (45.6, 14.1), (42.6, 14.1), (42.5, 18.4), (39.3, 18.3), (39.4, 10.8), (36.1, 10.8),
        (36.0, 18.0), (26.4, 18.0), (26.5, 10.4), (23.0, 10.4), (22.9, 17.8), (12.9, 17.8), (13.2, 15.3), (9.5, 15.3), (9.35, 17.5), (-2.1, 17.4), (-1.9, 15.0)]


class Shop(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (529706.04, 182071.01), (529665.21, 182043.31), LEVEL)
        self.near = near

    def sash(self, w, c, half, z0, z1, d=0):
        """A window with a stone transom and small panes above it, in a stone frame."""
        if not self.near:
            w.relief(GLASS, s.box(c - half, z0, c + half, z1), d + .04, d + .04, "none")
            return
        t = z0 + .64 * (z1 - z0)
        w.box(STONE, c - half - .13, c + half + .13, z0 - .1, z1 + .14, d, d + .1, (0,))
        w.relief(SASH, s.box(c - half, z0, c + half, z1), d + .11, d + .11, "none")
        w.relief(GLASS, s.box(c - half + .07, z0 + .07, c + half - .07, t - .06), d + .125, d + .125, "none")
        w.relief(GLASS, w.opening(c, half - .07, t + .08, z1 - .05, True, 5), d + .125, d + .125, "none")
        w.box(STONE, c - half - .05, c + half + .05, t - .05, t + .06, d + .1, d + .19, (0, 4))

    def arch(self, w, c, half, z0, z1, d=0):
        """A window with a round head."""
        if not self.near:
            w.relief(GLASS, s.box(c - half, z0, c + half, z1 - .1), d + .04, d + .04, "none")
            return
        w.relief(STONE, w.opening(c, half + .13, z0, z1 + .13, True, 6).difference(w.opening(c, half, z0 - 1, z1, True, 6)), d, d + .12)
        w.relief(SASH, w.opening(c, half, z0, z1, True, 6), d + .02, d + .02, "none")
        w.relief(GLASS, w.opening(c, half - .06, z0 + .06, z1 - .06, True, 6), d + .035, d + .035, "none")


def walls(m):
    plan = s.geometry.polygon.orient(s.Polygon(PLAN))
    upper = plan.intersection(s.box(-9, -1, 99, 15.2))
    ring = np.asarray(plan.exterior.coords)[:-1]
    # The street sides are drawn by facade(). Here come the back walls.
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        if a[1] < .1 and b[1] < .1 or min(a[1], b[1]) < .1:
            continue
        m.sweep(BRICK, [a, b], [(0, FOOT), (0, LOW)])
    m.flat(SLATE, plan.difference(upper), LOW)
    back = s.geometry.polygon.orient(upper)
    ring = np.asarray(back.exterior.coords)[:-1]
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        if min(a[1], b[1]) < .1:
            continue
        w = m.front(a, b, (a + b) / 2 + np.array([-(b - a)[1], (b - a)[0]]))
        w.relief(BRICK, s.box(0, LOW, w.length, 41.0), 0, 0, "none")
        if w.length > 2.9 and (m.near or w.length > 6):
            n = max(1, round(w.length / 2.6))
            if m.near:
                for k in range(n):
                    for z0, z1 in ((36.2, 38.0), (39.0, 40.5)):
                        c = (k + .5) * w.length / n
                        w.relief(SASH, s.box(c - .5, z0, c + .5, z1), .02, .02, "none")
                        for x in (-.24, .24):
                            w.relief(GLASS, s.box(c + x - .19, z0 + .06, c + x + .19, z1 - .06), .035, .035, "none")
            else:
                w.relief(GLASS, s.box(.9, 36.6, w.length - .9, 37.7), .04, .04, "none")
    m.flat(SLATE, back, 41.0)
    # The steep roof along the three streets, and the flat one behind its ridge.
    street = [(-1.9, 13.0), (-1.9, 0), (51.3, 0), (51.2, 14.2)]
    m.sweep(SLATE, street, [(-.25, CORNICE), (-4.6, RIDGE), (-6.6, 41.0)])
    for u, q in ((-1.9, 1), (51.2, -1)):
        v = 13.0 if q > 0 else 14.2
        m.face(BRICK, [(u + q * .25, v, CORNICE), (u + q * 4.6, v, CORNICE), (u + q * 4.6, v, RIDGE)], (0, 1, 0))
        m.face(BRICK, [(u + q * 4.6, v, CORNICE), (u + q * 6.6, v, CORNICE), (u + q * 6.6, v, 41.0), (u + q * 4.6, v, RIDGE)], (0, 1, 0))
    m.block(BRICK, s.box(4.9, 6.4, 23.7, 12.6), 40.9, HIGH, SLATE)
    for u in (4.55, 17.1, 31.0, 43.6):       # the chimneys, one for every second bay
        m.box(BRICK, u - .55, 3.4, u + .55, 5.4, 41, 44.6)
        if m.near:
            m.box(STONE, u - .7, 3.25, u + .7, 5.55, 44.3, 44.8, ())
            for v in (3.9, 4.9):
                m.lathe(BRICK, u, v, [(.17, 44.8), (.14, 45.4), (0, 45.42)], 6)


def facade(m, w, bays):
    """One street side. bays lists (start, end, kind), where kind is "wide", "small" or "plain"."""
    long = w.length
    w.relief(BRICK, s.box(0, LEDGE - .1, long, CORNICE), 0, 0, "none")
    w.relief(STONE, s.box(0, FOOT, long, LEDGE), 0, 0, "none")
    if m.near:
        w.sweep(STONE, [(0, 31.35), (.1, 31.4), (.14, 31.55), (.42, 31.65), (.48, 31.9), (.12, 31.98), (.12, 32.4), (.2, 32.45), (0, 32.55)], 0, long)
        w.row(STONE, 0, long, .24, .12, 31.12, 31.32, 0, .1)
        for z0, z1, d in ((34.82, 35.0, .14), (35.78, 35.98, .14), (38.1, 38.22, .1)):
            w.box(STONE, 0, long, z0, z1, 0, d)
        for z in (33.75, 37.2):              # bands across the brick
            w.relief(STONE, s.box(0, z, long, z + .13), .012, .012, "none")
        w.sweep(STONE, [(0, 39.25), (.16, 39.32), (.2, 39.42), (.42, 39.55), (.46, CORNICE), (0, CORNICE + .04)], 0, long)
        w.box(STONE, 0, long, 38.62, 38.72, 0, .12)
        w.box(STONE, 0, long, 39.12, 39.26, 0, .16)
        w.row(STONE, 0, long, .28, .09, 38.72, 39.12, 0, .13)      # the row of small arches below the cornice
    else:
        w.sweep(STONE, [(0, 31.35), (.42, 31.65), (.42, 31.9), (0, 32.55)], 0, long)
        w.sweep(STONE, [(0, 38.65), (.16, 39.3), (.42, CORNICE), (0, CORNICE + .04)], 0, long)
        w.relief(STONE, s.box(0, 34.8, long, 35.05), .03, .03, "none")
    for a, b, kind in bays:
        c = (a + b) / 2
        glazing(m, w, a, b)
        if kind == "wide":
            oriel(m, w, c)
            for q in (-1, 1):
                for z0, z1 in FLOORS:
                    m.sash(w, c + q * 2.05, .3, z0, z1)
                shafts(m, w, [c + q * 1.62, c + q * 2.5])
            gable(m, w, a, b, c, (-.85, 0, .85))
        elif kind == "small":
            at = c + .55 * (1 if a < 1 else -1) * -1
            for q in (-.44, .44):
                for z0, z1 in FLOORS:
                    m.sash(w, at + q, .3, z0, z1)
            shafts(m, w, [at - .92, at, at + .92, *([at - 1.75, at - 2.45] if at > c else [at + 1.75, at + 2.45])])
            gable(m, w, a, b, at, (-.45, .45))
        else:
            for z0, z1 in FLOORS:
                m.sash(w, c, .42, z0, z1)
            shafts(m, w, [c - .75, c + .75])


def glazing(m, w, a, b):
    """A shop window in a frame of wood, between two piers of stone."""
    p, q = a + .42, b - .42
    if q - p < 1.2:
        return
    w.relief(GLASS, s.box(p, 24.0, q, SHOP), .03, .03, "none")
    if not m.near:
        return
    w.box(TIMBER, p, q, FOOT, 27.55, .03, .14, (0,))
    w.box(TIMBER, p, q, 29.85, 30.02, .03, .14)
    w.box(TIMBER, p, q, SHOP - .1, SHOP, .03, .12)
    side = min(1.15, (q - p) / 3)
    for x in (p + .06, p + side, q - side, q - .06):
        w.box(TIMBER, x - .06, x + .06, 27.55, SHOP, .03, .14, (0, 1, 4))
    for x in (a, b):                         # the panels of the piers
        lo, hi = max(x - .26, 0), min(x + .26, w.length)
        w.relief(STONE, s.box(lo, 27.4, hi, 30.4), 0, .06)


def shafts(m, w, xs):
    """Thin columns of terracotta that climb over both storeys, with blocks that bite into the brick."""
    for x in xs:
        if m.near:
            w.box(STONE, x - .08, x + .08, LEDGE, 38.65, 0, .14, (0, 1, 4))
            for z in np.arange(32.9, 38.4, .72):
                w.relief(STONE, s.box(x - .2, z, x + .2, z + .3), .014, .014, "none")
        else:
            w.relief(STONE, s.box(x - .11, LEDGE, x + .11, 38.65), .03, .03, "none")


def oriel(m, w, c):
    """A bay window with three sides over both storeys, with carved panels between them."""
    out, half, flat = .75, 1.38, .68
    path = [(c - half, 0), (c - flat, out), (c + flat, out), (c + half, 0)]
    at = lambda p: w.a + w.along * p[0] + w.out * p[1]
    mid = at((c, -1))
    # A foot on the ledge, and a flat top below the cornice.
    for (p, q) in zip(path, path[1:]):
        f = m.front(at(p), at(q), mid)
        long = f.length
        f.relief(STONE, s.box(0, 31.95, long, 39.1), 0, 0, "none")
        if not m.near:
            for z0, z1 in FLOORS:
                f.relief(GLASS, s.box(.16, z0, long - .16, z1), .03, .03, "none")
            continue
        for z0, z1 in FLOORS:
            t = z0 + .64 * (z1 - z0)
            f.relief(SASH, s.box(.17, z0, long - .17, z1), .02, .02, "none")
            f.relief(GLASS, s.box(.24, z0 + .07, long - .24, t - .06), .035, .035, "none")
            f.relief(GLASS, s.box(.24, t + .07, long - .24, z1 - .07), .035, .035, "none")
            f.box(STONE, .12, long - .12, t - .05, t + .06, 0, .09, (4,))
        for z0, z1, d in ((31.95, 32.5, .1), (34.78, 35.0, .16), (35.78, 35.98, .16), (38.12, 38.3, .12), (38.9, 39.12, .2)):
            f.box(STONE, -.02, long + .02, z0, z1, 0, d)
        for x in (.08, long - .08):          # carved strips at the corners
            for z in np.arange(32.7, 38.0, .36):
                if not 34.6 < z < 35.9:
                    f.box(STONE, x - .07, x + .07, z, z + .2, 0, .07, (0, 4))
        x = long / 2                         # the arms with their scrolls, and a beast on each side, only as simple shapes
        if long > 1.2:
            f.relief(STONE, s.Polygon([(x - .24, 35.7), (x - .24, 35.35), (x, 35.08), (x + .24, 35.35), (x + .24, 35.7)]), 0, .16)
            for q in (-1, 1):
                f.relief(STONE, s.Point(x + q * .4, 35.55).buffer(.13, 2), 0, .12)
                f.relief(STONE, s.Point(x + q * .42, 35.25).buffer(.1, 2), 0, .1)
        else:
            f.relief(STONE, s.LineString([(x - .3, 35.15), (x - .05, 35.4), (x + .1, 35.35), (x + .25, 35.62)]).buffer(.11, 2), 0, .14)
            f.relief(STONE, s.LineString([(x - .1, 35.35), (x - .18, 35.65)]).buffer(.07, 2), 0, .1)
    top = s.Polygon([tuple(at(p)) for p in path])
    m.flat(STONE, s.geometry.polygon.orient(top), 39.11)
    m.flat(STONE, s.geometry.polygon.orient(top), 31.95, False)


def gable(m, w, a, b, c, lights):
    """A steep gable with curved feet, windows, a carved panel and a pinnacle. c is the place of its top."""
    base = CORNICE
    left, right = c - a, b - c
    foot = lambda x, q: [(c + q * x, base), (c + q * x, 40.35), (c + q * (x - .35), 40.25), (c + q * (x - .85), 40.35), (c + q * (x - 1.35), 40.75)] if m.near else [(c + q * x, base), (c + q * (x - .5), 40.2)]
    wide = lambda x: min(x, 3.32)
    up = lambda x, q: (c + q * (max(1.95, wide(x) - 1.6) if x > 2.6 else x), 41.25 if x > 2.6 else 41.6)
    tip = [(c + .16, APEX), (c - .16, APEX)]
    def half(x, q):
        return [*foot(wide(x), q), up(x, q)] if x > 2.6 else [(c + q * x, base), up(x, q)]
    shape = s.Polygon([*half(right, 1), *tip, *half(left, -1)[::-1]]).buffer(0)
    w.relief(BRICK if m.near else STONE, shape, -.4, .02)
    long = w.length
    back = m.front(w.b, w.a, w.a + w.out * 9)
    back.relief(BRICK, s.transform(shape, lambda p: np.stack([long - p[:, 0], p[:, 1]], -1)), .4, .4, "none")
    span = max(abs(x) for x in lights) + .5
    for x in lights:
        m.arch(w, c + x, .32, 39.95, 41.25, .02)
    if m.near:
        w.relief(STONE, shape.difference(shape.buffer(-.24, join_style="mitre")).difference(s.box(-9, 0, 99, base + .05)), .02, .2)
        w.relief(STONE, shape.intersection(s.box(c - 9, 42.0, c + 9, 50)), .03, .03, "none")
        w.box(STONE, c - span - .12, c + span + .12, 41.42, 41.62, 0, .16)
        w.box(STONE, c - span - .2, c + span + .2, 41.85, 42.02, 0, .3)
        w.relief(STONE, s.box(c - span, 41.6, c + span, 41.86), .04, .04, "none")
        for x in (*[(p + q) / 2 for p, q in zip(lights, lights[1:])], -span, span):
            w.box(STONE, c + x - .07, c + x + .07, base, 41.45, 0, .16, (0, 1))
        w.box(STONE, c - .08, c + .08, 42.0, 44.4, .03, .24, (0,))
        for x, r in ((-.75, .24), (-.42, .3), (.42, .3), (.75, .24)) if len(lights) == 3 else ():
            w.lathe(STONE, c + x, .1, [(r * .8, 42.02), (r, 42.25), (r * .6, 42.5), (r * .5, 42.75), (0, 42.9)], 6)
        # The pinnacle.
        w.box(STONE, c - .22, c + .22, APEX - .7, 45.55, -.3, .16, (0,))
        w.box(STONE, c - .34, c + .34, 45.55, 45.7, -.42, .28)
        w.gable(STONE, c - .3, c + .3, 45.7, .5, -.38, .24)
        w.lathe(STONE, c, -.07, [(.2, 45.7), (.17, 46.25), (.27, 46.32), (.27, 46.5), (.08, 46.62), (0, 47.0)], 6)
    else:
        w.box(STONE, c - .2, c + .2, APEX - .3, 46.5, -.3, .1, (0,))
    # The roof behind it runs into the main one.
    p = lambda x, d, z: (*(w.a + w.along * x + w.out * d), z)
    r = min(2.9, wide(left)), min(2.9, wide(right))
    for x, q in ((r[0], -1), (r[1], 1)):
        look = (*(w.along * q), 1)
        m.face(SLATE, [p(c + q * x, -.35, base), p(c, -.35, RIDGE), p(c, -4.6, RIDGE), p(c + q * x, -4.6, base)], look)
    if m.near:                               # pinnacles and rain pipes on the piers between the bays
        for x in (a, b):
            if .6 < x < long - .6:
                w.box(STONE, x - .2, x + .2, 38.6, 40.5, 0, .5, (0,))
                w.lathe(STONE, x, .22, [(.2, 40.4), (.2, 40.95), (.34, 41.02), (.3, 41.15), (.1, 41.35), (.06, 41.6), (0, 41.75)], 8)
                w.box(DARK, x - .09, x + .09, LEDGE, 38.6, .02, .2, (0, 1))


def turret(m, u, v, r, start):
    """A corner turret with eight sides, windows on the outer ones and a pointed roof of copper."""
    n, t = 8, np.pi / 8 + start
    m.lathe(STONE, u, v, [(r, FOOT), (r, 41.75)], n, t)
    if m.near:
        for rows in ([(r, 31.35), (r + .4, 31.65), (r + .42, 31.9), (r + .08, 31.98), (r + .08, 32.45), (r, 32.55)], [(r, 34.75), (r + .15, 34.82), (r + .15, 35.0), (r, 35.05)], [(r, 35.75), (r + .15, 35.8), (r + .15, 35.98), (r, 36.0)],
                     [(r, 38.2), (r + .15, 38.28), (r + .15, 38.45), (r, 38.5)], [(r, 39.2), (r + .4, 39.5), (r + .42, CORNICE), (r, CORNICE + .1)], [(r, 41.55), (r + .3, 41.68), (r + .3, 41.85), (r - .3, 41.9)]):
            m.lathe(STONE, u, v, rows, n, t)
    else:
        for rows in ([(r, 31.35), (r + .4, 31.65), (r + .4, 31.9), (r, 32.5)], [(r, 39.2), (r + .4, 39.5), (r, CORNICE + .1)], [(r, 41.5), (r + .25, 41.75)]):
            m.lathe(STONE, u, v, rows, n, t)
    solid = s.Polygon(PLAN).buffer(-.1)
    for k in range(n):
        a, b = t + k * np.pi / 4, t + (k + 1) * np.pi / 4
        p, q = (np.array([u, v]) + r * np.array([np.cos(e), np.sin(e)]) for e in (a, b))
        if solid.contains(s.Point((p + q) / 2)):
            continue
        w = m.front(p, q, (u, v))
        c = w.length / 2
        for z0, z1 in FLOORS:
            if not m.near:
                w.relief(GLASS, s.box(c - .38, z0, c + .38, z1), .03, .03, "none")
                continue
            e = z0 + .64 * (z1 - z0)
            w.relief(SASH, s.box(c - .4, z0, c + .4, z1), .02, .02, "none")
            w.relief(GLASS, s.box(c - .33, z0 + .07, c + .33, e - .06), .035, .035, "none")
            w.relief(GLASS, s.box(c - .33, e + .07, c + .33, z1 - .07), .035, .035, "none")
            w.box(STONE, c - .45, c + .45, e - .05, e + .06, 0, .09, (4,))
        m.arch(w, c, .32, 40.0, 41.25)
        w.relief(GLASS, s.box(c - .42, 24, c + .42, SHOP), .03, .03, "none")
        if m.near:
            w.lathe(STONE, c, .03, [(.08, 38.52), (.28, 38.65), (.2, 38.85), (.26, 39.0), (.1, 39.18)], 6)
            w.box(TIMBER, c - .42, c + .42, FOOT, 27.55, .02, .1, (0,))
            w.box(TIMBER, c - .42, c + .42, 29.85, 30.0, .02, .1)
            for z in np.arange(32.7, 38, .36):
                if not 34.6 < z < 35.9:
                    for x in (c - .5, c + .5):
                        w.box(STONE, x - .05, x + .05, z, z + .2, 0, .07, (0, 4))
    cone = [(r + .3, 41.85), (r + .22, 42.2), (r - .1, 42.75), (r - .5, 43.3), (r - .66, 43.8), (.38, 45.4), (.09, 46.7)] if m.near else [(r + .25, 41.75), (r - .5, 43.3), (.1, 46.7)]
    m.lathe(COPPER, u, v, cone, n, t)
    if m.near:
        for z, d in ((43.4, .1), (44.4, .1), (45.4, .1)):
            w = np.interp(z, [q for _, q in cone], [d_ for d_, _ in cone])
            m.lathe(COPPER, u, v, [(w, z - .05), (w + d, z), (w - .03, z + .1)], n, t)
        m.lathe(COPPER, u, v, [(.09, 46.6), (.18, 46.75), (.05, 46.9), (.05, 47.2), (0, 47.4)], 6)
    else:
        m.lathe(COPPER, u, v, [(.1, 46.7), (0, 47.3)], 4)


HERE, POINT = Path(__file__).parent, (529690, 182056)
for near, end in ((True, ""), (False, "-far")):
    m = Shop(near)
    walls(m)
    edges = [0, *[SMALL + k * WIDE for k in range(7)], LONG]
    facade(m, m.front((0, 0), (LONG, 0), (20, 9)), [(a, b, "small" if k in (0, 7) else "wide") for k, (a, b) in enumerate(zip(edges, edges[1:]))])
    for a, b in (((-1.9, 15.0), (-1.9, 0)), ((51.3, 0), (51.2, 15.0))):
        w = m.front(a, b, (20, 7))
        side = (w.length - WIDE) / 2
        facade(m, w, [(1.3, side, "plain"), (side, side + WIDE, "wide"), (side + WIDE, w.length - 1.3, "plain")])
    turret(m, 50.8, .45, 1.5, 0)
    turret(m, -1.7, -.15, 1.65, 0)
    turret(m, 50.25, 15.35, 1.5, 0)
    turret(m, -1.6, 14.45, 1.6, 0)
    # The glass roof over the shop door on Torrington Place.
    m.box(DARK, 23.6, -1.7, 33.3, 0, 30.0, 30.12, (3,))
    if m.near:
        for u in (24.6, 27.9, 30.6, 32.6):
            m.beam(DARK, (u, 30.1, 1.5), (u, 31.05, .05), .1, .1, (1, 0, 0))
        for u in (25.4, 26.6, 28.6, 29.8):   # the doors
            m.box(TIMBER, u - .06, -.16, u + .06, 0, FOOT, 29.9, (0, 1))
    m.finish(HERE / f"waterstones-gower-street{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
