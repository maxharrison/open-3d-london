"""Battersea Power Station after the rebuilding of 2022.
The building frame is a metres to the east along the river front, b metres to the north and h metres above sea level.
The plan comes from OSM way/4965216 and its parts. The heights of the roofs and the glass flats come from the 1 m survey.
The steps of the towers, the windows and the grooves come from two photos of the north side, fitted on that plan.
"""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

ORIGIN = np.array([528936, 177502])
GROUND = .86  # Where the build puts y = 0 of the power station: the middle level of the ground round it, above sea level.
SQUARE = 8  # The level in the entry of the square.
NORTH = np.array([.1927, .98126]) / np.hypot(.1927, .98126)
EAST = np.array([NORTH[1], -NORTH[0]])
MATERIALS = {"brick": (0x745A4A, 0, .9), "dark": (0x2A211C, 0, .95), "cream": (0xC4B9A3, 0, .75), "glass": (0x5E7680, .1, .12),
             "frame": (0x2B2E30, .2, .5), "stone": (0x8A847A, 0, .85), "green": (0x4A5636, 0, .95), "sedum": (0x625142, 0, .95)}
# From afar the grooves and the brick between them melt into one colour.
SIMPLE = MATERIALS | {"dark": (0x46362E, 0, .95)}
DEEP = -5.2  # The map has a pit round the building, down to -3 m.
box = s.box


class Station(Model):
    def __init__(self, materials, level):
        super().__init__(materials)
        self.level = level

    def lay(self, name, t):
        """Triangles in the building frame, given as (a, b, h)."""
        t = np.asarray(t, float).reshape(-1, 3, 3)
        plan = t[..., :1] * EAST + t[..., 1:2] * NORTH
        self.add(name, np.stack([plan[..., 0], t[..., 2] - self.level, -plan[..., 1]], -1))

    def quad(self, name, a, b, c, d):
        self.lay(name, [[a, b, c], [a, c, d]])

    def flat(self, name, shape, h):
        for p in s.get_parts(shape):
            if p.geom_type == "Polygon" and p.area > .01:
                self.lay(name, [[(*q, h) for q in list(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                                for t in s.get_parts(s.constrained_delaunay_triangles(p))])

    def block(self, shape, h0, h1, name, top=None):
        """A house on a flat shape, with a roof and without a floor. The shape can have holes."""
        for p in s.get_parts(shape):
            p = s.geometry.polygon.orient(p)
            for ring in (p.exterior, *p.interiors):
                c = list(ring.coords)
                for a, b in zip(c, c[1:]):
                    self.quad(name, (*a, h0), (*b, h0), (*b, h1), (*a, h1))
        self.flat(top or name, shape, h1)

    def drum(self, name, c, rows, n=24, flute=0., cap=None):
        """A round shape through (radius, height) rows. flute is the depth of grooves between the corners."""
        a = np.arange(n) * 2 * np.pi / n
        rings = [[(c[0] + (r - flute * (i % 2)) * np.cos(q), c[1] + (r - flute * (i % 2)) * np.sin(q), h) for i, q in enumerate(a)] for r, h in rows]
        for lo, hi in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                self.quad(name, lo[i], lo[j], hi[j], hi[i])
        if cap:
            self.lay(cap, [[rings[-1][0], rings[-1][i], rings[-1][i + 1]] for i in range(1, n - 1)])


class Face:
    """A wall from p to q, seen from outside with p on the left. u runs along it, h up and d out."""
    def __init__(self, m, p, q):
        self.m, self.p = m, np.array(p, float)
        self.length = np.hypot(*(np.array(q, float) - p))
        self.along = (np.array(q, float) - p) / self.length
        self.out = np.array([self.along[1], -self.along[0]])

    def at(self, u, h, d):
        return (*(self.p + self.along * u + self.out * d), h)

    def front(self, name, shape, d):
        for p in s.get_parts(shape):
            if p.geom_type == "Polygon" and p.area > .005:
                self.m.lay(name, [[self.at(*q, d) for q in list(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                                  for t in s.get_parts(s.constrained_delaunay_triangles(p))])

    def sides(self, name, shape, d0, d1):
        """The faces between two depths round the edges and the holes of a shape."""
        for p in s.get_parts(shape):
            p = s.geometry.polygon.orient(p)
            for ring in (p.exterior, *p.interiors):
                c = list(ring.coords)
                for a, b in zip(c, c[1:]):
                    self.m.quad(name, self.at(*a, d0), self.at(*b, d0), self.at(*b, d1), self.at(*a, d1))

    def wall(self, shape, holes, d=0., name="brick"):
        """A wall with recesses. holes lists (shape, depth, what lies at the back)."""
        self.front(name, shape.difference(s.union_all([q for q, *_ in holes])) if holes else shape, d)
        for q, deep, back in holes:
            for part in s.get_parts(q):
                self.reveal("dark" if back == "dark" else name, part, d - deep, d)
                self.front(back, part, d - deep)

    def reveal(self, name, shape, d0, d1):
        """The sides of a recess, which face into it."""
        c = list(s.geometry.polygon.orient(shape).exterior.coords)
        for a, b in zip(c, c[1:]):
            self.m.quad(name, self.at(*b, d0), self.at(*a, d0), self.at(*a, d1), self.at(*b, d1))

    def bar(self, name, u0, u1, h0, h1, d0, d1):
        """A raised strip with a front, two sides and a top."""
        self.front(name, box(u0, h0, u1, h1), d1)
        for a, b, c, e in (((u0, h0), (u0, h1), d1, d0), ((u1, h1), (u1, h0), d1, d0), ((u0, h1), (u1, h1), d1, d0), ((u1, h0), (u0, h0), d1, d0)):
            self.m.quad(name, self.at(*a, c), self.at(*b, c), self.at(*b, e), self.at(*a, e))

    def panes(self, shape, d, cols, rise):
        """Bars in front of the glass of a window."""
        u0, h0, u1, h1 = shape.bounds
        for i in range(1, cols):
            u = u0 + (u1 - u0) * i / cols
            self.front("frame", box(u - .05, h0, u + .05, h1), d + .06)
        n = max(1, round((h1 - h0) / rise))
        for i in range(1, n):
            h = h0 + (h1 - h0) * i / n
            self.front("frame", box(u0, h - .05, u1, h + .05), d + .06)


def rail(face, h, tall):
    """A thin rail with posts. Its glass is clear, so it is left out."""
    for h0, h1 in ((h + tall - .12, h + tall), (h + tall * .45, h + tall * .45 + .1)):
        face.bar("frame", 0, face.length, h0, h1, -.12, 0)
    n = max(1, round(face.length / 3))
    for i in range(n + 1):
        u = min(max(i * face.length / n, .06), face.length - .06)
        face.bar("frame", u - .06, u + .06, h, h + tall, -.12, 0)


def slots(first, last, n, wide, h0, h1):
    """Upright grooves at even distances."""
    return [box(u - wide / 2, h0, u + wide / 2, h1) for u in np.linspace(first, last, n)]


# ---- The four towers and their chimneys.
HALF, FRONT, BACK = 12.65, 84.2, 72.6
CHIMNEYS = {"north-west": (-25.2, 77.7), "north-east": (24.4, 78.3), "south-west": (-25.1, -78.2), "south-east": (23.6, -78.6)}


def tower(m, middle, way, far, chimney, lift):
    """way is 1 in the north and -1 in the south. The front looks to the river or to the street."""
    f = FRONT if way > 0 else 84.6
    ring = lambda half, front, back: box(middle - half, min(way * front, way * back), middle + half, max(way * front, way * back))
    outer = 1 if middle > 0 else -1
    # Three steps at the shoulders and the stepped block in the middle that carries the chimney.
    block = [(7.4, 57.3, 59.4), (5.9, 59.4, 60.5), (5.3, 60.5, 61.3), (4.7, 61.3, 62), (4.1, 62, 62.7)]
    if far:
        m.block(ring(HALF, f, BACK - 2), DEEP, 52.8, "brick", "stone")
        m.block(ring(HALF - .9, f - .7, BACK), 52.8, 57.3, "brick", "stone")
        m.block(ring(5.9, f + .6, BACK - 1.5), 52.8, 60.8, "brick", "stone")
        m.block(ring(4.6, f - .8, BACK), 60.8, 62.7, "brick", "stone")
        # The grooves at the head read as dark bands from afar.
        for half, centre in ((3.4, 0), (1.5, 10.6), (1.5, -10.6)):
            u = middle + centre
            p = [(u + half, way * (f + (.65 if not centre else .05))), (u - half, way * (f + (.65 if not centre else .05)))]
            p = p if way > 0 else p[::-1]
            m.quad("dark", (*p[0], 46.3), (*p[1], 46.3), (*p[1], 52), (*p[0], 52))
        m.drum("frame", chimney, [(5.3, 62.6), (5, 65.8)], 10, cap="frame")
        m.drum("cream", chimney, [(4.5, 65.8), (4, 70), (3.55, 107.4)], 12, cap="stone")
        return
    m.block(ring(HALF - .45, f - .4, BACK), 52.8, 55.4, "brick", "stone")
    m.block(ring(HALF - 1, f - 1, BACK), 55.4, 57.3, "brick", "stone")
    m.flat("stone", ring(HALF, f, BACK - 2), 52.8)
    for half, h0, h1 in block:
        m.block(ring(half, f - .2 - (h0 - 57.3) * .25, BACK - 1.5 + (h0 - 57.3) * .25), h0, h1, "brick", "stone")
    # The front: three planes, one before the other, with long flutes and dark slots at the head.
    p, q = ((middle + HALF, f), (middle - HALF, f)) if way > 0 else ((middle - HALF, -f), (middle + HALF, -f))
    face = Face(m, p, q)
    c = HALF
    base = box(0, DEEP, 2 * HALF, 52.8)
    doors = [box(c - 3, 8, c + 3, 11), box(c + 7, 8, c + 9, 11)] if way > 0 else [box(c - 8.6, 8, c - 6.2, 11), box(c + 6, 8, c + 8.4, 11)]
    wing = [g for side in (-1, 1) for g in slots(c + side * 9.2, c + side * 12.0, 4, .5, 46.3, 52)]
    face.wall(base.difference(box(c - 8.4, 12.4, c + 8.4, 53)), [(g, .5, "dark") for g in wing] + [(g, .6, "frame") for g in doors])
    second = box(c - 8.4, 12.4, c + 8.4, 52.8).difference(box(c - 5.7, 12.4, c + 5.7, 53))
    face.front("brick", second, .35)
    face.sides("brick", box(c - 8.4, 12.4, c + 8.4, 52.8), 0, .35)
    stairs = s.Polygon([(c - 5.7, 12.4), (c + 5.7, 12.4), (c + 5.7, 60.5), (c + 5.1, 60.5), (c + 5.1, 61.3), (c + 4.5, 61.3), (c + 4.5, 62), (c + 3.9, 62), (c + 3.9, 62.7),
                        (c - 3.9, 62.7), (c - 3.9, 62), (c - 4.5, 62), (c - 4.5, 61.3), (c - 5.1, 61.3), (c - 5.1, 60.5), (c - 5.7, 60.5)])
    flutes = slots(c - 3.2, c + 3.2, 5, .5, 15.2, 45.9)
    heads = slots(c - 3.2, c + 3.2, 5, .74, 46.3, 53.4) + slots(c - 3.2, c + 3.2, 5, .8, 57, 60.9)
    face.wall(stairs, [(g, .35, "brick") for g in flutes] + [(g, .9, "dark") for g in heads], .8)
    face.sides("brick", box(c - 5.7, 12.4, c + 5.7, 60.5), .35, .8)
    face.sides("brick", stairs.intersection(box(0, 52.8, 99, 63)), -1.4, .8)
    # A band of pale ribbed stone above the doors.
    face.bar("stone", -.06, 2 * HALF + .06, 10.95, 12.3, 0, .1)
    # The sides, with a row of slots. The inner one is short, because the wall between the towers stands further back.
    for side, back in ((outer, BACK), (-outer, 78.9 if way > 0 else 73.8)):
        a = middle + side * HALF
        p, q = (a, way * f), (a, way * back)
        if side * way > 0:
            p, q = q, p
        wall = Face(m, p, q)
        n = 11 if side == outer else 5 if way > 0 else 9
        wall.wall(box(0, DEEP, wall.length, 52.8), [(g, .5, "dark") for g in slots(.9, wall.length - .9, n, .5, 46.3, 52)])
        wall.bar("stone", 0, wall.length, 10.95, 12.3, 0, .1)
        # Above the roofs beside it the tower goes on.
        p, q = (a, way * back), (a, way * (BACK - 2))
        if side * way > 0:
            p, q = q, p
        m.quad("brick", (*p, 30), (*q, 30), (*q, 52.8), (*p, 52.8))
    # The collar with its brackets, and the fluted chimney with two rings.
    m.drum("dark", chimney, [(5.5, 62.6), (5.5, 63.3), (5.05, 63.6), (5.05, 64.6), (5.45, 64.9), (5.3, 65.6), (4.6, 66)], 28)
    for i in range(28):
        q = 2 * np.pi * (i + .5) / 28
        x = np.array([np.cos(q), np.sin(q)])
        y = np.array([-x[1], x[0]])
        o = np.array(chimney)
        k = [o + x * r + y * w for r, w in ((5.42, -.22), (5.42, .22), (5, .22), (5, -.22))]
        for u, v in ((0, 1), (1, 2), (3, 0)):
            m.quad("frame", (*k[u], 63.6), (*k[v], 63.6), (*k[v], 64.75), (*k[u], 64.75))
    m.drum("cream", chimney, [(4.6, 66), (4.35, 67.2), (4.12, 69.2)], 32)
    m.drum("cream", chimney, [(4.18, 69.2), (3.68, 100.8)], 64, .16)
    m.drum("cream", chimney, [(4.18, 69.2), (3.95, 69.2)], 32)
    m.drum("cream", chimney, [(3.5, 100.8), (3.72, 100.8), (3.72, 102), (3.86, 102), (3.86, 102.4), (3.66, 102.4), (3.64, 104.7), (3.8, 104.7), (3.8, 105.1), (3.58, 105.1), (3.54, 107.5), (2.9, 107.5), (2.9, 105.5)], 32, cap="dark")
    if lift:
        # The glass lift stands out of the top.
        m.drum("glass", chimney, [(2.2, 105.5), (2.2, 109.2)], 16)
        m.drum("frame", chimney, [(2.35, 109.2), (2.35, 109.5), (.3, 109.8)], 16, cap="frame")
        for h in (107.5, 108.4):
            m.drum("frame", chimney, [(2.2, h), (2.28, h), (2.28, h + .12), (2.2, h + .12)], 16)


# ---- The boiler house between the towers.
WEST, EASTERN = -35.3, 34.1


def river_front(m, far):
    """The north wall, between the towers."""
    face = Face(m, (12.1, 78.9), (-13.2, 78.9))
    c = face.length / 2
    if far:
        face.front("brick", box(0, DEEP, 2 * c, 52.3), 0)
        face.front("dark", box(.6, 46.2, 2 * c - .6, 51.5), .06)
        for u in (-8.5, 8.5):
            face.front("glass", box(c + u - .8, 20.8, c + u + .8, 43), .06)
        face.front("glass", box(c - 2, 20.8, c + 2, 43), .06)
        m.block(box(-13.15, 78.9, 12.05, 86.6), 16.9, 17.6, "frame", "stone")
        return
    rows = [(40.8, 43.1, 40.8), (36, 39.9, 36), (31.3, 34.2, 31.3), (25.4, 29.2, 24.7), (20.8, 23.2, 20.8), (19.1, 20, 19.1), (12.7, 14.5, 12.7)]
    holes = []
    for k, (low, top, middle) in enumerate(rows):
        holes += [box(c + u - .82, low, c + u + .82, top) for u in (-8.5, 8.5)]
        holes += [box(c - 3.25, middle, c + 3.25, top)] if k == 2 else [box(c + u - .82, middle, c + u + .82, top) for u in (-2.4, 0, 2.4)]
    arch = lambda u: s.Polygon([(c + u - 1.2, 20.6), (c + u + 1.2, 20.6), (c + u + 1.2, 37.2), *((c + u + 1.2 * np.cos(q), 37.2 + 1.2 * np.sin(q)) for q in np.linspace(0, np.pi, 7)[1:-1]), (c + u - 1.2, 37.2)])
    doors = [box(c - 4.4, 8, c + 4.4, 10.7), box(c - 9.6, 8, c - 7.4, 10.7), box(c + 7.4, 8, c + 9.6, 10.7)]
    face.wall(box(0, DEEP, 2 * c, 52.3), [(q, .45, "glass") for q in holes] + [(arch(u), .22, "brick") for u in (-5.5, 5.5)]
              + [(q, .5, "glass") for q in doors] + [(q, .55, "dark") for q in slots(.9, 2 * c - .9, 24, .56, 46.2, 51.4)])
    for q in holes:
        u0, h0, u1, h1 = q.bounds
        face.panes(q, -.45, 3 if u1 - u0 < 3 else 9, .75)
    for q in doors:
        face.panes(q, -.5, round((q.bounds[2] - q.bounds[0]) / 1.1), 9)
    face.bar("stone", 0, 2 * c, 10.95, 12.3, 0, .1)
    # The balcony over the doors reaches from tower to tower.
    slab = box(-13.15, 78.9, 12.05, 86.6)
    m.block(slab, 16.9, 17.6, "frame", "stone")
    m.lay("frame", [[(-13.15, 78.9, 16.9), (-13.15, 86.6, 16.9), (12.05, 86.6, 16.9)], [(-13.15, 78.9, 16.9), (12.05, 86.6, 16.9), (12.05, 78.9, 16.9)]])
    edge = Face(m, (12.05, 86.6), (-13.15, 86.6))
    edge.bar("stone", 0, edge.length, 17.25, 17.62, 0, .08)
    rail(edge, 17.6, 1.2)


def street_front(m, far):
    """The south wall, with tall windows down to the doors and a lower hall below the street."""
    face = Face(m, (-13.1, -73.7), (12.1, -73.7))
    c = face.length / 2
    if far:
        face.front("brick", box(0, DEEP, 2 * c, 52.3), 0)
        face.front("dark", box(.6, 46.2, 2 * c - .6, 51.5), .06)
        for u, w in ((-8.5, .8), (8.5, .8), (0, 2.6)):
            face.front("glass", box(c + u - w, 12.8, c + u + w, 35.2), .06)
            face.front("glass", box(c + u - w, 37.8, c + u + w, 43), .06)
        return
    high = [box(c + u - .82, 37.8, c + u + .82, 43.1) for u in (-8.5, -2.4, 0, 2.4, 8.5)]
    tall = [box(c + u - .85, 12.8, c + u + .85, 35.3) for u in (-8.5, -2.4, 0, 2.4, 8.5)]
    arch = lambda u: s.Polygon([(c + u - 1.25, 12.8), (c + u + 1.25, 12.8), (c + u + 1.25, 37.6), *((c + u + 1.25 * np.cos(q), 37.6 + 1.25 * np.sin(q)) for q in np.linspace(0, np.pi, 7)[1:-1]), (c + u - 1.25, 37.6)])
    doors = [box(c - 10, 8, c - 7.6, 10.7), box(c + 7.6, 8, c + 10, 10.7), box(c - 9.5, -3, c + 9.5, 6.9)]
    face.wall(box(0, DEEP, 2 * c, 52.3), [(q, .45, "glass") for q in high + tall + doors] + [(arch(u), .22, "brick") for u in (-5.5, 5.5)]
              + [(q, .55, "dark") for q in slots(.9, 2 * c - .9, 24, .56, 46.2, 51.4)])
    for q in high + tall:
        face.panes(q, -.45, 3, .95)
        for h in (31, 24.2, 17.6):
            u0, h0, u1, h1 = q.bounds
            if h0 < h < h1:
                face.front("frame", box(u0, h - .45, u1, h + .45), -.3)
    face.panes(doors[2], -.45, 9, 2.4)
    face.bar("stone", 0, 2 * c, 10.95, 12.3, 0, .1)


def long_walls(m, far):
    """The two long sides stand above the halls. Their tall windows stand in pairs."""
    for a, way, roof in ((EASTERN, 1, 33), (WEST, -1, 30.4)):
        face = Face(m, (a, -72 * way), (a, 72 * way))
        wall = box(0, 20, 144, 52.4)
        pairs = [72 + way * (63.75 - 7.95 * i) for i in range(17)]
        if far:
            face.front("brick", wall, 0)
            for u in pairs:
                face.front("glass", box(u - 1.4, roof + 1.6, u + 1.4, 50.7), .08)
            continue
        glass = [box(u + d - .75, roof + 1.6, u + d + .75, 50.6) for u in pairs for d in (-1.25, 1.25)]
        # Each pair lies in a shallow bay with a small notch above it.
        notch = [box(u + d - .3, 51, u + d + .3, 51.9) for u in pairs for d in (-3.1, -1.9, -.65, .65, 1.9, 3.1)]
        face.wall(wall, [(q, .7, "glass") for q in glass] + [(q, .25, "dark") for q in notch])
        for q in glass:
            face.panes(q, -.7, 2, 2.2)
        for u in pairs:
            face.bar("brick", u - 3.35, u - 2.5, roof, 50.9, 0, .4)
            face.bar("brick", u + 2.5, u + 3.35, roof, 50.9, 0, .4)


def edges(shape):
    """The outer edges of a shape, anticlockwise from above."""
    return [e for p in s.get_parts(shape) for c in [list(s.geometry.polygon.orient(p).exterior.coords)] for e in zip(c, c[1:])]


def flats(m, shape, h0, h1, floors, far, roof="sedum", every=2.6):
    """Glass flats with dark lines at the floors, thin posts and a pale edge of the roof."""
    m.block(shape, h0, h1, "glass", "stone")
    if roof:
        m.flat(roof, shape.buffer(-1.6, join_style="mitre"), h1 + .02)
    if far:
        return
    for p, q in edges(shape):
        face = Face(m, p, q)
        for h in floors:
            face.bar("frame", 0, face.length, h - .16, h + .16, 0, .1)
        face.bar("stone", 0, face.length, h1 - .3, h1 + .05, 0, .16)
        n = max(1, round(face.length / every))
        for i in range(n):
            u = (i + .5) * face.length / n
            wide = (.3, .06, .16, .06, .5, .06)[i % 6]
            face.front("stone" if wide > .2 else "frame", box(u - wide, h0, u + wide, h1 - .3), .07)


def decks(m, area, h, step, seed, across=3.2):
    """Pale wooden terraces with a glass box for the stairs, one for each flat, on a planted roof."""
    x0, y0, x1, y1 = area
    n = int((y1 - y0) // step)
    for i in range(n):
        y = y0 + (i + .5) * (y1 - y0) / n
        shift = ((i * 7 + seed) % 3 - 1) * .8
        c = (x0 + x1) / 2 + shift
        m.flat("stone", box(c - across, y - step * .3, c + across, y + step * .22), h + .06)
        m.block(box(c - across, y + step * .26, c + across * .5, y + step * .26 + .9), h, h + .8, "glass")


def bushes(m, spots, h, seed):
    """Low round shrubs, each a small cone with six sides."""
    for i, (a, b) in enumerate(spots):
        k = (i * 37 + seed * 11) % 17 / 17
        r, tall = .8 + .8 * k, 1.1 + 1.5 * ((i * 53 + seed) % 13 / 13)
        m.drum("green", (a, b), [(r * .8, h), (r, h + tall * .45), (r * .45, h + tall)], 6, cap="green")


def boiler_roof(m, far):
    """The flats and the garden on the roof of the boiler house."""
    whole = box(WEST, -73.7, EASTERN, 78.9).difference(box(-99, 72.6, -13.2, 99)).difference(box(12.1, 72.6, 99, 99))
    m.flat("stone", whole, 52.2)
    lower = box(WEST + 2, -70.5, EASTERN - 2, 75.7).difference(box(-99, 71.5, -13.2, 99)).difference(box(12.1, 71.5, 99, 99))
    long_west, long_east = box(-30.2, -70.4, -14.7, 71.4), box(14.6, -70.4, 29.3, 71.4)
    north, south = box(-10.6, 57.4, 10.2, 73), box(-14.7, -66, 14.6, -54.4)
    wings = box(-14.7, 57.4, 14.6, 71.4)
    m.block(lower, 52.2, 56.3, "glass", "stone")
    flats(m, long_west, 56.3, 64.2, (60.2,), far)
    flats(m, long_east, 56.3, 64.2, (60.2,), far)
    flats(m, wings.difference(north), 56.3, 58.6, (), far)
    flats(m, north, 56.3, 61.3, (), far)
    flats(m, south, 56.3, 61.4, (), far)
    # Two glass roofs over the halls below.
    for b0, b1 in ((-38.5, 4.5), (15.5, 43)):
        m.block(box(-9, b0, 8.4, b1), 56.3, 57.9, "stone", "glass")
    if far:
        for a in (-12, 11.6):
            m.flat("green", box(a - 2, -52, a + 2, 55), 56.34)
        return
    c = list(s.geometry.polygon.orient(lower).exterior.coords)
    for p, q in zip(c, c[1:]):
        face = Face(m, p, q)
        n = max(1, round(face.length / 2.6))
        for i in range(n):
            u = (i + .5) * face.length / n
            face.front("frame", box(u - .06, 52.2, u + .06, 56.2), .05)
        face.bar("frame", 0, face.length, 56.1, 56.4, 0, .1)
        # The rail of the terrace above.
        if face.length > 4:
            rail(face, 56.4, 1.05)
    for b0, b1 in ((-38.5, 4.5), (15.5, 43)):
        for i in range(1, 6):
            a = -9 + 17.4 * i / 6
            m.flat("frame", box(a - .07, b0, a + .07, b1), 57.94)
        n = round((b1 - b0) / 3.3)
        for i in range(1, n):
            b = b0 + (b1 - b0) * i / n
            m.flat("frame", box(-9, b - .07, 8.4, b + .07), 57.95)
    decks(m, (-28.4, -66, -16.4, 68), 64.22, 9.6, 1)
    decks(m, (16.4, -66, 27.6, 68), 64.22, 9.6, 2)
    m.flat("stone", box(-6, 60, 5, 70), 61.4)
    m.flat("stone", box(-7, -63.5, 6, -57), 61.5)
    for a in (-12, 11.6):
        m.flat("green", box(a - 1.7, -52, a + 1.7, 55), 56.34)
        bushes(m, [(a + (.9 if i % 2 else -.8), -50.5 + 3.4 * i) for i in range(31)], 56.34, 3 if a < 0 else 5)
    bushes(m, [(-7 + 2.8 * i, 10 + (i % 2) * 1.6) for i in range(6)], 56.34, 7)
    # The ledge outside the flats has a gutter with small roof lights.
    for a in (WEST + 1.05, EASTERN - 1.05):
        for i in range(8):
            m.block(box(a - .4, -60 + 16 * i, a + .4, -57 + 16 * i), 52.2, 52.6, "stone", "glass")


# ---- The two turbine halls with the flats on their outer sides.
EAST_HALL = s.Polygon([(EASTERN, -72.6), (37.4, -72.6), (37.4, -80.1), (66.1, -80.1), (66.1, -61.8), (78.5, -61.7), (78.5, -58.9), (79.5, -58.9), (79.4, -20), (78.6, 10), (77.9, 26), (77.7, 72.5), (EASTERN, 72.6)])
WEST_HALL = s.Polygon([(WEST, 72.6), (-55, 72.6), (-55.1, 61.3), (-80.7, 61.2), (-80.5, 0), (-80.8, -52), (-66.4, -52), (-66.3, -56.8), (-54.8, -57), (-54.8, -73.1), (WEST, -73.1)])
EAST_WELLS = [box(59, -48, 65.8, -31), box(59, -7, 66, 13), box(59, 34, 65.8, 51)]
WEST_WELLS = [box(-60.6, -44, -55.6, -29), box(-60.6, 31, -55.6, 44.5)]


def hall_wall(m, p, q, top, holes, far):
    face = Face(m, p, q)
    wall = box(0, DEEP, face.length, top)
    if far:
        face.front("brick", wall, 0)
        for h in holes:
            face.front("glass", h, .08)
        return face
    face.wall(wall, [(h, .5, "glass") for h in holes])
    for h in holes:
        u0, h0, u1, h1 = h.bounds
        face.panes(h, -.5, 2 if u1 - u0 < 2.3 else 3, 1.6 if h1 - h0 > 3 else 1)
    # A row of upright bricks under the edge of the roof, and the top of the wall.
    face.bar("brick", 0, face.length, top - .9, top - .45, 0, .12)
    a, b = face.at(0, top, 0), face.at(face.length, top, 0)
    c, e = face.at(face.length, top, -.6), face.at(0, top, -.6)
    m.quad("stone", a, b, c, e)
    m.quad("brick", (*e[:2], top - 1.1), e, c, (*c[:2], top - 1.1))
    return face


def windows(length, first, pitch, n, wide, h0, h1):
    return [box(first + pitch * i - wide / 2, h0, first + pitch * i + wide / 2, h1) for i in range(n) if first + pitch * i < length - 1]


def halls(m, far):
    for hall, top, wells, way in ((EAST_HALL, 33.6, EAST_WELLS, 1), (WEST_HALL, 32.2, WEST_WELLS, -1)):
        ring = list(s.geometry.polygon.orient(hall).exterior.coords)
        inner = EASTERN if way > 0 else WEST
        for p, q in zip(ring, ring[1:]):
            length = np.hypot(q[0] - p[0], q[1] - p[1])
            if max(abs(p[0] - inner), abs(q[0] - inner)) < .1 or length < .3:
                continue
            north, south = q[0] < p[0] - 3, q[0] > p[0] + 3
            holes = []
            if abs(p[0]) > 77 and abs(q[0]) > 77 and length > 20:
                # The long outer walls have one narrow window after the other.
                n = round(length / 5.2)
                holes = windows(length, length / n / 2, length / n, n, 1.45, 17, 31 if way > 0 else 29.8)
            elif north and way > 0:
                # From the east: two tall windows, the tower of the stairs and three rows of small windows.
                x = lambda a: p[0] - a
                holes = [box(x(a) - .8, h0, x(a) + .8, h1) for a in (75, 68.6) for h0, h1 in ((13, 15), (15.6, 31.2))]
                holes += [box(x(a) - .7, h - 1.45, x(a) + .7, h) for a in (50.3, 47.7, 45.1, 42.5, 39.9) for h in (31, 26.7, 21.1)]
            elif north and p[1] > 70:
                x = lambda a: p[0] - a
                holes = [box(x(a) - .85, h0, x(a) + .85, h1) for a in (-41.3, -43.8, -46.3) for h0, h1 in ((14.4, 20.4), (21.3, 24.2))]
            elif north:
                x = lambda a: p[0] - a
                holes = [box(x(a) - .85, h0, x(a) + .85, h1) for a in (-57.6, -60.2, -62.8, -70.4, -75.6) for h0, h1 in ((13, 14.8), (15.6, 30))]
            elif south and length > 10:
                n = round(length / 5)
                holes = windows(length, length / n / 2, length / n, n, 1.6, 15.6, top - 2.4)
            hall_wall(m, p, q, top, holes, far)
        floor = top - .8
        m.flat("stone", hall.buffer(-.55, join_style="mitre").difference(s.union_all(wells)) if not far else hall, floor if not far else top)
        if far:
            m.flat("green", box(37.5, -76, 56.5, 70) if way > 0 else box(-54, -70, -38, 70), top + .03)
        else:
            for w in wells:
                c = list(s.geometry.polygon.orient(w).exterior.coords)
                for p, q in zip(c, c[1:]):
                    face = Face(m, q, p)
                    face.front("glass", box(0, 20, face.length, floor), 0)
                    for h in (24.2, 28.4, floor - .1):
                        face.front("frame", box(0, h - .2, face.length, h + .2), .05)
                m.flat("stone", w, 20)
    roof_flats(m, far)
    stair_tower(m, far)


def roof_flats(m, far):
    """Two storeys of flats stand on each hall. Their inner side has bays over the light wells."""
    east = box(57, -56.3, 77.4, 63.4)
    west = box(-79.6, -51, -59.4, 58.2)
    if not far:
        east = east.difference(s.union_all([w.buffer(.3, join_style="mitre") for w in EAST_WELLS]).union(s.union_all([box(56, w.bounds[1] - .3, 60, w.bounds[3] + .3) for w in EAST_WELLS])))
        west = west.difference(s.union_all([w.buffer(.3, join_style="mitre") for w in WEST_WELLS]))
    flats(m, east, 33.6 if not far else 33.6, 42.8, (35, 38.9), far, "sedum" if far else None)
    flats(m, west, 32.2, 40.9, (33.5, 37.2), far, "sedum" if far else None)
    if far:
        return
    m.flat("sedum", east.buffer(-1.4, join_style="mitre"), 42.83)
    m.flat("sedum", west.buffer(-1.4, join_style="mitre"), 40.93)
    # The foot of the flats is set back and dark, between the edge of the wall and the glass.
    decks(m, (68.4, -53, 75.6, 61), 42.85, 9.5, 1, 2.6)
    decks(m, (-77.6, -48, -69, 56), 40.95, 9.5, 2, 2.6)
    decks(m, (-68, -28, -61, 30), 40.95, 9.5, 4, 2.2)
    m.block(box(57, -56.3, 77.4, 63.4).difference(s.union_all(EAST_WELLS)).buffer(-.02), 32.8, 33.6, "frame", "stone")
    m.block(box(-79.6, -51, -59.4, 58.2).difference(s.union_all(WEST_WELLS)).buffer(-.02), 31.4, 32.2, "frame", "stone")
    # The gardens: lawns, a winding path and shrubs.
    for a0, a1, b0, b1, h, seed in ((36.8, 55.8, -78, 71, 32.8, 1), (-53.6, -36.8, -71, 71, 31.4, 2)):
        m.flat("green", box(a0, b0, a1, b1), h + .05)
        middle = (a0 + a1) / 2
        y = np.linspace(b0, b1, 26)
        for shift, turn in ((-3.4, 0), (4.2, 2)):
            x = middle + shift + 1.7 * np.sin(y / 7 + turn)
            m.flat("stone", s.LineString(np.c_[x, y]).buffer(.75, cap_style="flat", join_style="mitre"), h + .1)
        spots = []
        for i in range(46):
            a, b = a0 + 1.2 + (a1 - a0 - 2.4) * ((i * 61) % 101) / 101, b0 + 2 + (b1 - b0 - 4) * (i + .5) / 46
            clear = min(abs(a - np.interp(b, y, middle + k + 1.7 * np.sin(y / 7 + turn))) for k, turn in ((-3.4, 0), (4.2, 2)))
            if clear > 1.7:
                spots.append((a, b))
        bushes(m, spots, h + .05, seed)


def stair_tower(m, far):
    """The small tower on the north side of the east hall, with a square window and five slits."""
    if far:
        m.block(box(54.6, 66.5, 64.6, 73.5), DEEP, 37.8, "brick", "stone")
        face = Face(m, (64.6, 73.5), (54.6, 73.5))
        face.front("frame", box(2.2, 28.7, 7, 32.6), .06)
        face.front("dark", box(1.6, 13, 7.6, 27.2), .06)
        return
    m.flat("stone", box(54.6, 66.5, 64.6, 73.5), 37.8)
    face = Face(m, (64.6, 73.5), (54.6, 73.5))
    square, slits = box(2.8, 29.2, 6.6, 32.2), slots(2.1, 7.2, 5, .55, 13, 27.2)
    face.wall(box(0, DEEP, 10, 37.8), [(square, .4, "glass")] + [(q, .6, "dark") for q in slits])
    frame = square.buffer(.8, join_style="mitre").difference(square)
    face.front("frame", frame, .12)
    face.sides("frame", frame, 0, .12)
    face.bar("brick", 0, 10, 36.6, 37.1, 0, .15)
    for p, q, low in (((54.6, 73.5), (54.6, 66.5), DEEP), ((54.6, 66.5), (64.6, 66.5), 30), ((64.6, 66.5), (64.6, 73.5), DEEP)):
        m.quad("brick", (*p, low), (*q, low), (*q, 37.8), (*p, 37.8))


# ---- The square in the north. The survey of the ground was flown during the works, so the map has a pit along this wall.
# The edge follows the ground of the map. Each point has its height.
EDGE_NORTH = [(-84, 59.5, 7.65), (-84, 66, 7.75), (-84, 71, 7.65), (-84, 76, 6.95), (-84, 79, 7), (-83, 82, 7.55), (-79, 85.5, 7.75), (-75, 88.5, 7.72), (-71, 91, 7.68), (-66, 94, 7.9),
              (-60, 95, 8.02), (-54, 95, 8.1), (-49, 93, 8.05), (-44, 90, 8.12), (-41, 92, 7.6), (-38, 95, 7.18), (-30, 96, 7.17), (-22, 95, 7.13), (-14, 93, 7.47), (-6, 92, 7.63), (2, 92, 7.56),
              (8, 92.5, 7.57), (12, 94, 7.44), (18, 96, 7.27), (26, 95.5, 7.27), (34, 97, 7.28), (39, 96, 7.42), (43, 94, 7.7), (47, 91.5, 7.92), (52, 89, 8), (60, 88.5, 8.1), (67, 87, 8.15), (72, 85.5, 8.18), (74.6, 83.5, 8.13)]


def square(m):
    """The ground between the street and the north wall. It is a model of its own, because the build checks the outline of the other."""
    plan = np.array(EDGE_NORTH)
    inner = [(77.7, 72.5, 7.95), (54.5, 72.6, 7.9), (42, 72.6, 7.85), (37.4, 72.6, 7.8), (37.4, 84.2, 7.7), (12.1, 84.2, 7.65), (12.1, 78.9, 7.68), (-13.2, 78.9, 7.68), (-13.2, 84.2, 7.65), (-38, 84.2, 7.65),
             (-38, 72.6, 7.75), (-55, 72.6, 7.85), (-55.1, 61.3, 7.8), (-80.7, 61.2, 7.75), (-80.7, 59.5, 7.7)]
    points = np.array([*map(tuple, plan), *inner])
    height = {(round(a, 3), round(b, 3)): h for a, b, h in points}
    whole = s.Polygon(points[:, :2])
    for t in s.get_parts(s.constrained_delaunay_triangles(whole)):
        c = np.array(s.geometry.polygon.orient(t).exterior.coords)[:3]
        m.lay("stone" if -40 < c[:, 0].mean() < 42 else "green", [[(*q, height[tuple(np.round(q, 3))]) for q in c]])
    # A wall closes the east end, where the map drops to the lower road.
    p, q = np.array([77.7, 72.5]), np.array([74.6, 83.5])
    d = np.array([q[1] - p[1], p[0] - q[0]]) / np.hypot(*(q - p)) * .15
    m.block(s.Polygon([p + d, q + d, q - d, p - d]), DEEP, 9.2, "brick", "stone")


for far in (False, True):
    m = Station(SIMPLE if far else MATERIALS, GROUND)
    for name, chimney in CHIMNEYS.items():
        west, north = "west" in name, "north" in name
        tower(m, (-25.65 if west else 24.75) if north else (-25.6 if west else 24.75), 1 if north else -1, far, chimney, name == "north-west")
    river_front(m, far)
    street_front(m, far)
    long_walls(m, far)
    boiler_roof(m, far)
    halls(m, far)
    m.save(Path(__file__).with_name("battersea-power-station-far.glb" if far else "battersea-power-station.glb"))
    m = Station(MATERIALS, SQUARE)
    square(m)
    m.save(Path(__file__).with_name("battersea-square-far.glb" if far else "battersea-square.glb"))
