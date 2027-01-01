"""The Cruciform Building on Gower Street, built as University College Hospital by Alfred Waterhouse and his son from 1897 to 1906. Its four
wings form a cross that stands diagonally on a square terrace, with a tower at each corner of the block and a spire in the middle.

u goes along Gower Street from north to south, seen from the back of the building, v points at the street and z is above sea level. OSM gives
the plan, the survey the roofs. A photo of the eastern tower, measured with the plan, gives the heights of the storeys."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 27.3, 22.4
BRICK, TERRA, BUFF, SLATE, DARK, GLASS, SASH = "brick", "terracotta", "buff", "slate", "dark", "glass", "sash"
LOOKS = {BRICK: (0x905A50, 0, .9), TERRA: (0xA46A58, 0, .8), BUFF: (0xC4AF96, 0, .85), SLATE: (0x5A6361, 0, .7), DARK: (0x2C3636, 0, .7),
         GLASS: (0x3B464C, .1, .2), SASH: (0xDBDAD3, 0, .7)}
TERRACE, CORNICE, EAVE, RIDGE = 29.2, 46.3, 48.6, 51.1
FLOORS = ((29.9, 32.1), (33.8, 36.4), (38.1, 40.7), (42.4, 44.8))
BANDS = (37.6, 41.9)
TILT = np.radians(-2.1)                      # the block stands a little askew in the frame
MIDDLE = np.array([.5, 0])
ALONG, TO_STREET = np.array([np.cos(TILT), np.sin(TILT)]), np.array([-np.sin(TILT), np.cos(TILT)])
# The four wings: the way each one points, how far its middle line passes beside the middle of the cross, and its corner of the block.
WINGS = {"east": (45, -.45, (37.3, 33.5)), "north": (135, 1.45, (-34.8, 36.2)), "west": (225, -1.45, (-37.4, -33.1)), "south": (315, .85, (34.6, -35.8))}
CROSS, HALF, WIDE = (19.5, 29.7), 5.0, 11.1  # where the cross arm of a wing lies, and half the width of a wing and of its cross arm


class Hospital(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (529471, 182221), (529491, 182193.9), LEVEL)
        self.near = near

    def window(self, w, c, half, z0, z1, arch=False, hood=False, d=0):
        if not self.near:
            w.relief(GLASS, s.box(c - half, z0, c + half, z1), d + .05, d + .05, "none")
            return
        if arch:
            out, hole = (w.opening(c, half + e, z0, z1 + e, True, 5) for e in (.2, 0))
            w.relief(TERRA, out, d, d + .1)
            w.relief(SASH, hole, d + .11, d + .11, "none")
            w.relief(GLASS, w.opening(c, half - .08, z0 + .08, z1 - .08, True, 5), d + .13, d + .13, "none")
            return
        w.box(TERRA, c - half - .2, c + half + .2, z0 - .14, z1 + .22, d, d + .1, (4,))
        w.relief(SASH, s.box(c - half, z0, c + half, z1), d + .11, d + .11, "none")
        m = z0 + (z1 - z0) * .52
        for a, b in ((z0 + .08, m - .04), (m + .04, z1 - .07)):
            w.relief(GLASS, s.box(c - half + .08, a, c + half - .08, b), d + .13, d + .13, "none")
        if hood:
            w.gable(TERRA, c - half - .35, c + half + .35, z1 + .3, .75, d, d + .2)

    def wall(self, a, b, inside, top=EAVE, foot=TERRACE - .3):
        """A brick wall with its bands and its cornice."""
        w = self.front(a, b, inside)
        long = w.length
        w.relief(BRICK, s.box(0, foot, long, top), 0, 0, "none")
        for z in BANDS if self.near else ():
            w.relief(BUFF, s.box(0, z - .55, long, z - .25), .015, .015, "none")
            w.box(TERRA, 0, long, z - .14, z, 0, .1, (3, 4, 5))
        if self.near:
            for z in (43.4, 44.2, 44.9):
                w.relief(BUFF, s.box(0, z, long, z + .16), .015, .015, "none")
            w.sweep(TERRA, [(0, CORNICE - .75), (.12, CORNICE - .65), (.12, CORNICE - .4), (.42, CORNICE - .3), (.46, CORNICE), (0, CORNICE + .05)], 0, long)
            w.row(TERRA, 0, long, 1.1, .32, CORNICE - .55, CORNICE - .28, .12, .34)
            w.box(TERRA, 0, long, top - .3, top, 0, .22, (4,))
        else:
            w.box(TERRA, 0, long, CORNICE - .5, CORNICE, 0, .42, (3, 4, 5))
        return w

    def storeys(self, w, cs, half=.66, attic=True, floors=FLOORS):
        if not self.near:                    # from afar, a row of windows is one low band
            for z0, z1 in floors:
                w.relief(GLASS, s.box(cs[0] - half, z0 + .5, cs[-1] + half, z1 - .4), .05, .05, "none")
            return
        for c in cs:
            for k, (z0, z1) in enumerate(floors):
                self.window(w, c, half, z0, z1)
                if self.near and half > .6:
                    w.relief(TERRA, s.box(c - half, z0 - .95, c + half, z0 - .2), .05, .05, "none")
            if attic:
                self.window(w, c, half * .75, CORNICE + .45, CORNICE + 1.75, True)

    def slope(self, points, look, name=SLATE):
        self.face(name, points, (*look, 1.2))


class Wing:
    """One wing, with its own way out from the middle and across."""
    def __init__(self, m, name):
        way, self.shift, self.corner = WINGS[name]
        a = np.radians(way) + TILT
        self.m, self.name = m, name
        self.out, self.across = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])

    def at(self, a, t):
        return MIDDLE + a * self.out + (t + self.shift) * self.across

    def p(self, a, t, z):
        return (*self.at(a, t), z)

    def build(self):
        m, end = self.m, 43.6
        a0, a1 = CROSS
        for q in (-1, 1):
            inside = self.at(25, 0)
            sides = [((8.6, HALF), (a0, HALF), [2.4, 5.4, 8.4]), ((a0, HALF), (a0, WIDE), [2.6]), ((a0, WIDE), (a1, WIDE), [3.4, 6.8]),
                     ((a1, WIDE), (a1, HALF), [3.5]), ((a1, HALF), (end, HALF), [2.4, 5.4, 8.4, 11.4])]
            for k, ((s0, t0), (s1, t1), cs) in enumerate(sides):
                w = m.wall(self.at(s0, q * t0), self.at(s1, q * t1), inside)
                if m.near or k != 1:
                    m.storeys(w, cs, attic=k != 2)
                if k == 2:
                    self.gable(w)
                    if m.near:
                        for c in (.95, w.length - .95):
                            m.storeys(w, [c], .3, False)
            # Roofs: the wing itself, and its cross arm.
            for s0, s1 in ((6, a0), (a1, end + 2)):
                m.slope([self.p(s0, q * (HALF + .2), EAVE), self.p(s1, q * (HALF + .2), EAVE), self.p(s1, 0, RIDGE), self.p(s0, 0, RIDGE)], q * self.across)
            mid = (a0 + a1) / 2
            for s0, look in ((a0 - .2, -1), (a1 + .2, 1)):
                m.slope([self.p(s0, 0, EAVE), self.p(s0, q * WIDE, EAVE), self.p(mid, q * WIDE, RIDGE), self.p(mid, 0, RIDGE)], look * self.out)
                m.slope([self.p(s0, 0, RIDGE), self.p(s0, q * (HALF + .2), EAVE), self.p(mid, 0, RIDGE)], q * self.across + look * self.out)
            if m.near:
                for c in (13, 16.4, 34, 37.4, 40.8):          # small dormers over the eaves
                    self.dormer(c, q)
            if m.near or q > 0:
                self.stack(12.0 if q > 0 else 32.0, q * 2.6)
        self.tower()

    def gable(self, w):
        """The end of a cross arm: a gable with a wide round window."""
        m, long = self.m, w.length
        c = long / 2
        shape = s.Polygon([(0, EAVE - .1), (long, EAVE - .1), (long, 49.3), (long - 1.5, 49.5), (c + 2.1, 51.3), (c + 2.1, 51.6), (c, 52.9), (c - 2.1, 51.6), (c - 2.1, 51.3), (1.5, 49.5), (0, 49.3)])
        if not m.near:
            shape = s.Polygon([(0, EAVE - .1), (long, EAVE - .1), (long, 49.3), (c, 52.7), (0, 49.3)])
        w.relief(BRICK, shape, -.45, .05)
        back = m.front(w.b, w.a, w.a + w.out * 9)
        turned = s.transform(shape, lambda p: np.stack([long - p[:, 0], p[:, 1]], -1))
        back.relief(BRICK, turned, .44, .44, "none")
        hole = w.opening(c, 1.75, CORNICE + .55, 49.1, True, 10 if m.near else 3)
        if m.near:
            w.relief(TERRA, w.opening(c, 2.1, CORNICE + .4, 49.5, True, 10).difference(hole), .05, .2)
            w.relief(SASH, hole, .08, .08, "none")
            w.relief(GLASS, w.opening(c, 1.62, CORNICE + .68, 48.97, True, 10), .1, .1, "none")
            for x in (-.6, .6):
                w.box(SASH, c + x - .05, c + x + .05, CORNICE + .6, 48.7, .1, .13, (4,))
            for z in (50.0, 50.5, 51.0):
                w.relief(BUFF, s.box(c - 2.0, z, c + 2.0, z + .16), .07, .07, "none")
            edge = shape.difference(shape.buffer(-.22, join_style="mitre")).difference(s.box(-1, 0, 99, EAVE + .1))
            w.relief(TERRA, edge, .05, .2)
            w.lathe(TERRA, c, -.2, [(.22, 52.7), (.12, 53.1), (.2, 53.3), (0, 53.7)], 6)
            for x in (.5, long - .5):
                w.box(TERRA, x - .5, x + .5, EAVE - .1, 49.8, -.4, .22)
        else:
            w.relief(GLASS, hole, .1, .1, "none")

    def dormer(self, c, q):
        m = self.m
        w = m.front(self.at(c - .7, q * (HALF - .1)), self.at(c + .7, q * (HALF - .1)), self.at(c, 0))
        w.box(BRICK, 0, 1.4, EAVE - .2, EAVE + 1.0, -1.8, .12, (0,))
        w.box(TERRA, -.12, 1.52, EAVE + 1.0, EAVE + 1.15, -1.9, .28)
        for x in (.4, 1.0):
            w.relief(SASH, s.box(x - .22, EAVE, x + .22, EAVE + .85), .14, .14, "none")
            w.relief(GLASS, s.box(x - .15, EAVE + .07, x + .15, EAVE + .78), .16, .16, "none")

    def stack(self, a, t, top=53.6):
        """A tall chimney of brick."""
        m = self.m
        ring = [self.at(a + x, t + y) for x, y in ((-.9, -.6), (.9, -.6), (.9, .6), (-.9, .6))]
        shape = s.geometry.polygon.orient(s.Polygon(ring))
        m.block(BRICK, shape, 48.9, top)
        if m.near:
            path = np.asarray(shape.exterior.coords)[:-1]
            m.sweep(TERRA, path, [(0, top - .8), (.16, top - .6), (.16, top - .4), (0, top - .35)], True)
            m.sweep(BUFF, path, [(.02, top - 1.6), (.02, top - 1.35)], True)

    def tower(self):
        """The corner tower. It stands square to the streets, with four small turrets on corbels and a pointed roof over a band of louvres."""
        m, size = self.m, 7.6
        p0 = np.array(self.corner)
        ways = {"east": (-1, -1), "north": (1, -1), "west": (1, 1), "south": (-1, 1)}[self.name]
        x, y = ALONG * ways[0], TO_STREET * ways[1]
        place = lambda a, b: p0 + a * x + b * y
        square = lambda d: s.geometry.polygon.orient(s.Polygon([place(d, d), place(size - d, d), place(size - d, size - d), place(d, size - d)]))
        mid = place(size / 2, size / 2)
        top, slant, crown, tip = 48.4, 51.6, 53.2, 58.2
        ring = np.asarray(square(0).exterior.coords)
        for a, b in zip(ring, ring[1:]):
            outer = min(np.hypot(*(a - p0)), np.hypot(*(b - p0))) < .1
            w = m.wall(a, b, mid, top)
            if not outer and not m.near:
                continue
            cs = (1.35, size / 2, size - 1.35)
            if not m.near:
                for c in cs:
                    for z0, z1 in ((29.5, 35.0), (38.0, 43.5)):
                        m.window(w, c, .2, z0, z1)
                continue
            for k, c in enumerate(cs):
                for n, (z0, z1) in enumerate(((29.3, 30.7), (33.6, 35.1), (37.9, 39.3), (42.2, 43.5))):
                    m.window(w, c, .3, z0, z1, hood=n > 1 and k != 1 and outer)
                if k == 1 and outer:
                    for z in (31.5, 35.8, 40.0, 44.1):
                        m.window(w, c, .28, z, z + .75)
                    for q in (-.75, .75):
                        w.box(BRICK, c + q - .12, c + q + .12, TERRACE, CORNICE - .7, 0, .1, (0, 1, 4))
            for c in (size / 2 - 1.4, size / 2, size / 2 + 1.4):
                m.window(w, c, .48, CORNICE + .25, CORNICE + 1.55, True)
        shapes = [np.asarray(square(d).exterior.coords) for d in (-.3, 1.05, 1.05, .7)]
        def skirt(a, b, z0, z1, name):
            for k in range(4):
                way = (a[k] + a[k + 1]) / 2 - mid
                m.face(name, [(*a[k], z0), (*a[k + 1], z0), (*b[k + 1], z1), (*b[k], z1)], (*way, 2))
        skirt(shapes[0], shapes[1], top, slant, SLATE)
        m.flat(TERRA, square(-.3), top - .02, False)
        m.sides(DARK, square(1.05), slant, crown)
        for a, b in zip(shapes[1], shapes[1][1:]) if m.near else ():
            w = m.front(a, b, mid)
            for k in range(9):
                c = (k + .5) * w.length / 9
                w.relief(SLATE, w.opening(c, .2, slant + .25, crown - .2, True, 5), .03, .03, "none")
            w.box(DARK, 0, w.length, slant, slant + .14, 0, .12)
        cone = [(0, crown), (1.2, crown + .9), (2.3, crown + 2.7), (2.95, tip)] if m.near else [(0, crown), (1.6, crown + 1.5), (2.95, tip)]
        rows = [(np.asarray(square(.7 + d).exterior.coords), z) for d, z in cone]
        for (a, z0), (b, z1) in zip(rows, rows[1:]):
            skirt(a, b, z0, z1, SLATE)
        m.lathe(SASH, *mid, [(.16, tip - .6), (.11, tip + 1.0), (.24, tip + 1.2), (.09, tip + 1.5), (0, tip + 2.8)] if m.near else [(.2, tip - .4), (0, tip + 2.4)], 6)
        for a, b in ((0, 0), (size, 0), (0, size), (size, size)):
            if (a, b) == (size, size):
                continue
            c = place(a, b)
            box = lambda r: s.geometry.polygon.orient(s.Polygon([c + r * (i * ALONG + k * TO_STREET) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
            rows = [(.1, 43.8), (.25, 44.4), (.45, 45.0), (.65, 45.6), (.85, 46.1)] if m.near else [(.1, 43.8), (.85, 46.1)]
            for (r0, z0), (r1, z1) in zip(rows, rows[1:]):
                e, f = (np.asarray(box(r).exterior.coords) for r in (r0, r1))
                for k in range(4):
                    way = (e[k] + e[k + 1]) / 2 - c
                    m.face(TERRA, [(*e[k], z0), (*e[k + 1], z0), (*f[k + 1], z1), (*f[k], z1)], (*way, -.5))
            m.sides(BRICK, box(.76), 46.1, 48.3)
            if m.near:
                m.flat(TERRA, box(.85), 46.1)
                e = np.asarray(box(.76).exterior.coords)
                for g, h in zip(e, e[1:]):
                    w = m.front(g, h, c)
                    w.box(TERRA, 0, w.length, 48.0, 48.35, 0, .1, (4,))
                    for k in (.42, 1.1):
                        w.relief(DARK, w.opening(k, .18, 46.6, 47.7, True, 5), .02, .02, "none")
                        w.box(TERRA, k + .26, k + .42, 46.2, 48.0, 0, .08, (0, 1, 4))
            if not m.near:
                e = np.asarray(box(.96).exterior.coords)
                for k in range(4):
                    m.face(SLATE, [(*e[k], 48.3), (*e[k + 1], 48.3), (*c, 50.6)], (*((e[k] + e[k + 1]) / 2 - c), 1))
                continue
            e, g = np.asarray(box(.96).exterior.coords), np.asarray(box(.35).exterior.coords)
            for k in range(4):
                way = (e[k] + e[k + 1]) / 2 - c
                m.face(SLATE, [(*e[k], 48.35), (*e[k + 1], 48.35), (*g[k + 1], 49.9), (*g[k], 49.9)], (*way, 1))
                m.face(SLATE, [(*g[k], 49.9), (*g[k + 1], 49.9), (*c, 50.6)], (*way, 1))
            m.flat(TERRA, box(.96), 48.34, False)
            if m.near:
                m.lathe(SASH, *c, [(.1, 50.3), (.07, 50.9), (.13, 51.0), (.05, 51.2), (0, 51.7)], 5)


def middle(m):
    """The eight-sided middle, where the wings meet, with its slate roof and the spire."""
    u, v, n = .7, .9, 8
    start = np.pi / 8 + TILT
    r = 9.6
    m.lathe(BRICK, u, v, [(r, FOOT), (r, 49.2)], n, start)
    for k in range(n):
        a = start + k * np.pi / 4
        p, q = (np.array([u, v]) + r * np.array([np.cos(b), np.sin(b)]) for b in (a, a + np.pi / 4))
        if k % 2:                            # the others open into the wings
            w = m.wall(p, q, (u, v), 49.2)
            c = w.length / 2
            for x in (c - 1.7, c, c + 1.7) if m.near else (c,):
                for z0, z1 in ((29.8, 31.8), (33.8, 36.0), (38.0, 40.2), (42.4, 44.6)):
                    m.window(w, x, .42, z0, z1, True)
    if m.near:
        m.lathe(TERRA, u, v, [(r, 48.7), (r + .35, 48.95), (r + .35, 49.25), (r, 49.27)], n, start)
    m.lathe(SLATE, u, v, [(r + .3, 49.25), (6.6, 52.0), (4.2, 54.2), (2.7, 56.4)] if m.near else [(r + .3, 49.25), (4.8, 53.4), (2.7, 56.4)], n, start)
    m.lathe(DARK, u, v, [(2.45, 56.2), (2.45, 59.6)], n, start)
    if m.near:
        for k in range(n):
            a = start + k * np.pi / 4
            p, q = (np.array([u, v]) + 2.45 * np.array([np.cos(b), np.sin(b)]) for b in (a, a + np.pi / 4))
            w = m.front(p, q, (u, v))
            for z in np.arange(56.9, 59.0, .42):
                w.box(SLATE, .4, w.length - .4, z, z + .14, 0, .08, (4,))
            w.box(TERRA, -.1, .14, 56.2, 59.6, -.1, .1, (0, 1))
    m.lathe(SLATE, u, v, [(2.85, 59.55), (2.8, 59.75), (2.0, 61.6), (1.7, 62.6), (1.95, 62.7), (1.3, 64.2), (.5, 66.2)] if m.near else [(2.8, 59.6), (.4, 66.2)], n, start)
    m.lathe(DARK, u, v, [(2.45, 59.5), (2.85, 59.55)], n, start)
    m.lathe(SASH, u, v, [(.5, 66.2), (.2, 67.0), (.32, 67.3), (.1, 67.6), (0, 69.2)] if m.near else [(.4, 66.2), (0, 68.6)], 6)
    for a, b, top, r in ((-11.4, 5.0, 57.6, .75), (-4.7, 9.8, 54.0, .65), (8.4, 9.0, 54.0, .65)):   # chimneys
        m.box(BRICK, a - r, b - r, a + r, b + r, 46, top, (0,))
        if m.near:
            m.box(TERRA, a - r - .15, b - r - .15, a + r + .15, b + r + .15, top - .9, top - .6)
            m.box(TERRA, a - r - .15, b - r - .15, a + r + .15, b + r + .15, top - .15, top + .1)
    # The block with the lifts, between the eastern and the southern wing.
    m.box(BRICK, 8, -4.6, 24.4, 2.4, FOOT, 51.5, (0,))
    m.box(BRICK, 17.2, -4.4, 23.4, 1.6, 51.5, 53.9, (0,))
    m.box(TERRA, 8, -4.75, 24.55, 2.55, 51.2, 51.55)
    w = m.front((24.4, -4.6), (24.4, 2.4), (10, 0))
    for c in (2.0, 5.0):
        for z0, z1 in FLOORS:
            m.window(w, c, .9, z0, z1)


def terrace(m):
    """The terrace that fills the block, with its parapet, and the low buildings on it."""
    ring = np.array([(37.2, 33.4), (-34.7, 36.0), (-37.3, -33.0), (34.5, -35.7)])
    shape = s.geometry.polygon.orient(s.Polygon(ring))
    m.block(TERRA, shape, FOOT, TERRACE, SLATE)
    path = np.asarray(shape.exterior.coords)
    door = (-1.6, 7.0)                       # the pavilion on Gower Street stands here
    for a, b in zip(path, path[1:]):
        w = m.front(a, b, (0, 0))
        parts = [(0, w.length)]
        if a[1] > 30 and b[1] > 30:
            parts = [(0, a[0] - door[1] - .3), (a[0] - door[0] + .3, w.length)]
        for s0, s1 in parts:
            w.box(TERRA, s0, s1, TERRACE - .1, 30.35, -.4, .05, (0,))
            if not m.near:
                continue
            w.box(TERRA, s0, s1, 30.2, 30.42, -.5, .16)
            w.box(TERRA, s0, s1, 28.9, 29.15, 0, .16, (4,))
            w.box(BUFF, s0, s1, FOOT, 27.75, 0, .1, (0, 4))
            n = max(1, round((s1 - s0) / 3.1))
            for k in range(n):
                c = s0 + (k + .5) * (s1 - s0) / n
                w.relief(DARK, s.box(c - .85, 29.45, c + .85, 30.05), .06, .06, "none")
                for q in (-1, 1):            # a lattice of terracotta
                    for i in range(3):
                        x = c - .57 + i * .57
                        w.relief(TERRA, s.LineString([(x - .28, 29.75 - q * .3), (x + .28, 29.75 + q * .3)]).buffer(.05, cap_style="flat"), .08, .08, "none")
                w.box(SASH, c - .55, c + .55, 27.9, 28.75, 0, .04, (4,))
                w.relief(GLASS, s.box(c - .47, 27.96, c + .47, 28.68), .06, .06, "none")
    m.block(BRICK, s.box(-34.5, -7, -10, 7.5), 28, 30.6, SLATE)
    m.block(BRICK, s.Polygon([(-24.8, -33.0), (-4, -33.8), (24, -34.8), (12, -22), (-14, -21)]), 28, 31.6, SLATE)
    for v in (-24.8, -30):
        m.block(SASH, s.box(-3.5, v, 5, v + 2.2), 31.5, 34.0, SLATE)


def pavilion(m):
    """The entrance on Gower Street: a low building with round corners, a porch with an arch and a mansard roof."""
    c, back, front, half = 2.55, 26, 34.9, 4.75
    t = np.linspace(0, np.pi / 2, 6 if m.near else 2)
    r = 1.7
    right = [(c + half - r + r * np.cos(a), front - r + r * np.sin(a)) for a in t]
    left = [(2 * c - u, v) for u, v in right[::-1]]
    path = [(c + half, back), *right, *left, (c - half, back)]
    shape = s.geometry.polygon.orient(s.Polygon(path))
    eave = 35.0
    rows = [(FOOT, 28.3, TERRA)]
    n = 14 if m.near else 1
    z = np.linspace(28.3, eave, n + 1)
    rows += [(z[k], z[k + 1], TERRA if k % 2 == 0 else BUFF) for k in range(n)]
    for z0, z1, name in rows:
        m.sweep(name, path, [(0, z0), (0, z1)])
    if m.near:
        m.sweep(TERRA, path, [(0, 31.6), (.2, 31.75), (.2, 31.95), (0, 32)])
        m.sweep(TERRA, path, [(0, eave - .7), (.12, eave - .6), (.12, eave - .35), (.45, eave - .25), (.5, eave), (0, eave + .03)])
    else:
        m.sweep(TERRA, path, [(0, eave - .4), (.45, eave - .2), (.45, eave), (0, eave + .03)])
    m.sweep(SLATE, path, [(.1, eave), (-1.0, 37.2)])
    m.flat(SLATE, shape.buffer(-1.0, join_style="mitre"), 37.2)
    m.sides(BRICK, s.box(c - half, back - .1, c + half, back + .1), FOOT, 37.0)
    f = m.front((c + half, front), (c - half, front), (c, 30))
    mid = half
    side = [m.front((c - half, back), (c - half, front - r), (c, 30)), m.front((c + half, front - r), (c + half, back), (c, 30))]
    if m.near:
        for x in (mid - 2.9, mid + 2.9):
            m.window(f, x, .62, 28.7, 31.1, True)
            m.window(f, x, .62, 32.3, 34.0)
            f.box(SASH, x - .75, x + .75, eave + .1, 36.9, -1.3, .02)
            for q in (-.36, .36):
                for z in (eave + .3, eave + 1.05):
                    f.relief(GLASS, s.box(x + q - .29, z, x + q + .29, z + .66), .04, .04, "none")
        for x in (mid - .85, mid + .85):
            m.window(f, x, .5, 32.5, 34.0)
        for w in side:
            for x in np.arange(1.3, w.length - .5, 1.65):
                m.window(w, x, .45, 32.3, 34.0)
                m.window(w, x, .45, 28.7, 30.9, True)
                w.box(SASH, x - .55, x + .55, eave + .1, 36.9, -1.3, .02)
                w.relief(GLASS, s.box(x - .43, eave + .25, x + .43, 36.7), .04, .04, "none")
        f.gable(TERRA, mid - 2.35, mid + 2.35, eave, 1.65, -1.6, .3)
        f.relief(BRICK, s.Polygon([(mid - 1.75, eave + .15), (mid + 1.75, eave + .15), (mid, eave + 1.35)]), .32, .32, "none")
    else:
        for w, xs in ((f, (mid - 2.9, mid, mid + 2.9)), (side[0], (3.5,)), (side[1], (3.5,))):
            for x in xs:
                m.window(w, x, .7, 32.4, 34)
    # The porch: a round arch between two columns, with two steps in front of the door.
    out, floor = 1.7, 27.95
    w = m.front((c + half, front + out), (c - half, front + out), (c, 30))
    arch = w.opening(mid, 1.4, floor - .7, 31.35, True, 12 if m.near else 4)
    w.relief(TERRA, s.box(mid - 2.35, FOOT, mid + 2.35, 32.3).difference(arch), -out, 0)
    m.box(TERRA, c - 2.35, front, c + 2.35, front + out, 32.2, 32.35)
    d = m.front((c + half, front + .1), (c - half, front + .1), (c, 30))
    d.relief(DARK, arch, 0, 0, "none")
    if m.near:
        w.relief(BUFF, w.opening(mid, 1.75, 29.95, 31.7, True, 12).difference(w.opening(mid, 1.4, 29.5, 31.35, True, 12)), 0, .08)
        for q in (-1, 1):
            w.box(TERRA, mid + q * 2.05 - .4, mid + q * 2.05 + .4, FOOT, 28.8, 0, .55, (0,))
            w.lathe(BUFF, mid + q * 2.05, .28, [(.27, 28.8), (.2, 28.95), (.18, 31.3), (.3, 31.6), (.3, 31.7)], 8)
            w.lathe(TERRA, mid + q * 1.95, -.2, [(.14, 33.1), (.1, 33.3), (.22, 33.5), (.22, 33.7), (0, 33.9)], 8)
            w.box(TERRA, mid + q * 1.95 - .4, mid + q * 1.95 + .4, 32.3, 33.1, -.7, .3, (0,))
        w.box(TERRA, mid - 2.5, mid + 2.5, 31.75, 32.35, 0, .4, (4,))
        w.box(TERRA, mid - 1.6, mid + 1.6, 32.3, 32.75, -.4, .1, (0,))
        for k in range(5):
            d.relief(GLASS, s.box(mid - 1.18 + k * .52, 29.2, mid - .86 + k * .52, 29.9), .03, .03, "none")
        for k, z in enumerate((27.5, 27.73, floor)):
            m.box(BUFF, c - 1.4, front + .1, c + 1.4, front + out + .75 - k * .35, FOOT, z, (0,))
        for q in (-1, 1):
            m.box(TERRA, c + q * 1.55 - .2, front + out, c + q * 1.55 + .2, front + out + .8, FOOT, 28.3, (0,))
    else:
        m.flat(BUFF, s.box(c - 1.4, front, c + 1.4, front + out), floor)
        m.face(BUFF, [(c - 1.75, front + out + 1.1, 27.3), (c + 1.75, front + out + 1.1, 27.3), (c + 1.75, front + out, floor), (c - 1.75, front + out, floor)], (0, .1, 1))
    # The passage from the pavilion to the middle of the cross.
    a, b = c - 3.3, c + 3.2
    m.sides(BRICK, s.box(a, 8, b, back), FOOT, 34.0)
    for q, u in ((-1, a), (1, b)):
        m.face(SLATE, [(u + q * .2, 8, 33.95), (u + q * .2, back, 33.95), (c, back, 36.3), (c, 8, 36.3)], (q, 0, 1))
        w = m.front((u, 8), (u, back), (c, 20))
        for x in np.arange(3.5, 17, 2.4) if m.near else ():
            m.window(w, x, .42, 30.4, 33.2, True)


HERE, POINT = Path(__file__).parent, (529471, 182221)
for near, end in ((True, ""), (False, "-far")):
    m = Hospital(near)
    for name in WINGS:
        Wing(m, name).build()
    middle(m)
    terrace(m)
    pavilion(m)
    m.finish(HERE / f"cruciform-building{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
