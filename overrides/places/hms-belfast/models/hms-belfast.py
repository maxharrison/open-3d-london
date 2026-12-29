"""HMS Belfast, the light cruiser that lies in the Pool of London.
The ship frame is s metres forward from the stern, t metres to port and h metres above the river.
The plan comes from OSM way/5006061 and its parts. The heights of the decks, turrets and houses come from the 1 m survey.
The masts, the funnels, the crane and the paint come from four photos. Their cameras were fitted together on the survey.
"""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

ORIGIN = np.array([533257, 180371])
MATERIALS = {"light": (0x9AA4A1, .05, .65), "green": (0x748B8D, .05, .65), "mid": (0x7A7879, .05, .65), "steel": (0x686F77, .05, .65),
             "blue": (0x354D63, .05, .65), "slate": (0x434850, .05, .65), "black": (0x17191B, .1, .6), "teak": (0x74675A, 0, .85)}
AHEAD = np.array([-.96662686, .25618845])
PORT = np.array([-AHEAD[1], AHEAD[0]])
STERN = np.array([533345.23, 180347.607])
# The edge of the deck on each side, from the outline: s and the distance from the centre line.
EDGE = {1: [(0, .8), (.3, 2), (1.6, 2.9), (3.8, 3.7), (5.9, 4.2), (13.3, 5.7), (19.8, 6.7), (54.2, 10.2), (60.3, 10.4), (76, 10.7), (98.8, 10.4),
            (132.4, 9), (147, 8.5), (159.2, 7.7), (168.5, 6), (178, 2.9), (185.55, 0)],
        -1: [(0, -.4), (.5, .4), (2.4, 1.2), (5.5, 2.5), (9.3, 3.5), (17.2, 5.6), (25.6, 7.2), (39.2, 8.9), (57.4, 10.3), (79, 10.7), (100.7, 10.3),
             (118.5, 10.2), (132.8, 9.4), (148.4, 8.5), (159.4, 7.4), (169.2, 5.1), (178.3, 2.6), (185.55, 0)]}
BREAK = 60.4  # Forward of this the hull is one deck higher.
HIGH, QUARTER = [(60, 7.1), (120, 7.15), (140, 7.35), (150, 7.55), (160, 7.85), (170, 8.25), (180, 8.65), (185.6, 8.9)], 4.6
# How much of the width of the deck the hull has at the river.
WATER = [(0, 0), (4, .15), (8, .5), (15, .72), (25, .87), (40, .96), (60, 1), (125, 1), (140, .97), (150, .93), (160, .8), (170, .66), (180, .5), (185.55, 0)]


def at(table, v):
    x, y = np.array(table, float).T
    return np.interp(v, x, y)


def edge(way, v):
    """The edge of the deck, with the corners of the outline rounded off."""
    wide = np.clip(np.minimum(np.asarray(v, float), 185.55 - np.asarray(v, float)) * .45, 0, 6)
    return np.mean([at(EDGE[way], v + wide * q) for q in (-1, -.5, 0, .5, 1)], axis=0)


def place(p):
    """Ship frame to model frame."""
    p = np.asarray(p, float)
    plan = STERN - ORIGIN + p[..., :1] * AHEAD + p[..., 1:2] * PORT
    return np.stack([plan[..., 0], p[..., 2], -plan[..., 1]], -1)


def flat(shape):
    """The triangles of a flat shape, anticlockwise."""
    return [np.array(s.geometry.polygon.orient(t).exterior.coords)[:3, :2]
            for p in s.get_parts(shape) if p.geom_type == "Polygon" and p.area > 1e-3 for t in s.get_parts(s.constrained_delaunay_triangles(p))]


class Ship(Model):
    def put(self, name, t):
        self.add(name, place(t))

    def quad(self, name, a, b, c, d):
        t = np.array([[a, b, c], [a, c, d]], float)
        area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
        self.put(name, t[area > 2e-3])

    def loft(self, name, rows, closed=True, ends=True, cap=None, faces={}):
        """Join rows of points. Seen from the end of the loft, each row runs anticlockwise. faces has the colour of some sides."""
        rows = [np.asarray(r, float) for r in rows]
        n = len(rows[0])
        for lo, hi in zip(rows, rows[1:]):
            for i in range(n if closed else n - 1):
                j = (i + 1) % n
                self.quad(faces.get(i, name), lo[i], lo[j], hi[j], hi[i])
        if ends:
            for r in (rows[0][::-1], rows[-1])[ends == "top":]:
                for i in range(1, n - 1):
                    if np.linalg.norm(np.cross(r[i] - r[0], r[i + 1] - r[0])) > 2e-3:
                        self.put(cap or name, [[r[0], r[i], r[i + 1]]])

    def spar(self, name, path, n=6, ends=True):
        """A round bar along (point, radius) pairs in one straight line."""
        pts = np.array([p for p, _ in path], float)
        axis = pts[-1] - pts[0]
        axis /= np.linalg.norm(axis)
        u = np.cross(axis, [0, 0, 1] if abs(axis[2]) < .8 else [0, 1, 0])
        u /= np.linalg.norm(u)
        v = np.cross(axis, u)
        a = np.arange(n) * 2 * np.pi / n
        ring = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v
        self.loft(name, [p + r * ring for p, (_, r) in zip(pts, path)], ends=ends)

    def rod(self, name, a, b, w=.12):
        """A three-sided bar, open at both ends. w is its thickness."""
        self.spar(name, [(a, w * .62), (b, w * .62)], 3, False)

    def box(self, name, s0, s1, t0, t1, h0, h1, top=None):
        self.block([(s0, t0), (s1, t0), (s1, t1), (s0, t1)], h0, h1, name, top or name)

    def drum(self, name, c, r, h0, h1, n=10, top=None, r1=None):
        """An upright cylinder or cone at c = (s, t)."""
        a = np.arange(n) * 2 * np.pi / n + np.pi / n
        rows = [np.c_[c[0] + q * np.cos(a), c[1] + q * np.sin(a), 0 * a + h] for q, h in ((r, h0), (r1 or r, h1))]
        self.loft(name, rows, ends="top", cap=top)

    def paint(self, tri, fields):
        """Colour a face by fields drawn on the side of the ship. The last field has no shape and takes the rest."""
        tri = np.asarray(tri, float)
        face, normal = s.Polygon(tri[:, [0, 2]]), np.cross(tri[1] - tri[0], tri[2] - tri[0])
        if face.area < 1e-3:
            return
        for name, shape in fields:
            part = face if shape is None else face.intersection(shape)
            for t in flat(part):
                out = -(normal[0] * (t[:, 0] - tri[0, 0]) + normal[2] * (t[:, 1] - tri[0, 2])) / normal[1] + tri[0, 1]
                q = np.c_[t[:, 0], out, t[:, 1]]
                self.put(name, [q if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), normal) > 0 else q[::-1]])
            if shape is not None:
                face = face.difference(shape)

    def block(self, ring, h0, h1, wall, top="steel", fields=None):
        """A house with upright walls. fields has the paint of the port side."""
        ring = np.array(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)[:-1]
        for a, b in zip(ring, np.roll(ring, -1, 0)):
            p = [(*a, h0), (*b, h0), (*b, h1), (*a, h1)]
            if fields and a[1] > 0 and b[1] > 0 and abs(a[0] - b[0]) > .3:
                for t in ((p[0], p[1], p[2]), (p[0], p[2], p[3])):
                    self.paint(t, [*fields, (wall, None)])
            else:
                self.quad(wall, *p)
        self.put(top, [[(*q, h1) for q in t] for t in flat(s.Polygon(ring))])

    def rail(self, points, name="light", height=1.05, gap=3.):
        """Posts with two bars between them."""
        points = [np.asarray(p, float) for p in points]
        for a, b in zip(points, points[1:]):
            n = max(1, round(np.linalg.norm(b - a) / gap))
            for i in range(n):
                p = a + (b - a) * i / n
                self.rod(name, p, p + [0, 0, height], .1)
            for q in (.5, 1):
                self.rod(name, a + [0, 0, q * height], b + [0, 0, q * height], .1)


# ---- Hull.
def side(v, h, way):
    """A point on the side of the hull. v is where the point above it lies on the edge of the deck."""
    port, star = edge(1, v), edge(-1, v)
    middle, half = (port - star) / 2, (port + star) / 2
    low = half * at(WATER, v)
    # The hull is upright above the knuckle and leans in below it.
    knuckle = np.interp(v, (60, 100, 140, 185), (4.3, 4.3, 5, 5.7))
    t = np.where(h >= knuckle, half, np.where(h > 0, low + (half - low) * np.clip(h, 0, None) / knuckle, low * (1 + h / 30)))
    # The ends lean: the bow forward and the stern aft.
    return v - np.clip((v - 165) / 20, 0, 1) * np.interp(h, (-10, 0, 9), (4.5, 1.3, 0)) + np.clip((14 - v) / 14, 0, 1) * np.interp(h, (-10, 0, 4.6), (9, 3.4, 0)), middle + way * t


def shape(*points):
    return s.Polygon(points).buffer(0)


FAR_DOWN = -9.4  # 6 m below sea level.
BOOT = s.box(-5, -20, 200, .95)
BELT = shape((47, -1), (47, 4.4), (117.7, 4.4), (112, 3.6), (105, 2.2), (100, 1.3), (94.5, .9), (90, -1))
PAINT = {1: [("black", BOOT),
             ("green", shape((181.3, 5), (180, 6), (178.3, 6.6), (163, 5.95), (164.8, 4.7), (161, 2.3), (158.4, .9), (173.6, .9), (180, 3.9), (181.1, 4.4))),
             ("slate", shape((152.7, 9), (152.8, 7.3), (153.8, 6), (154.6, 5), (155.6, 3.8), (155.6, 3.1), (154.5, 2.85), (153, 3.1), (149.5, 4.2), (146.5, 5), (145, 6), (143.7, 7.2), (143.6, 9))),
             ("green", shape((151.2, .9), (147.5, 2.2), (145, 3.2), (142.5, 4.1), (140, 4.7), (137, 4.95), (127.5, 4.9), (120.5, 3), (113.5, .9))),
             ("slate", shape((124.4, 9), (124.2, 7), (122, 6.2), (120, 5.3), (117.7, 4.4), (117.7, 9))),
             ("slate", BELT), ("green", s.box(98.4, 4.4, 107.7, 9)),
             ("blue", shape((160.2, 9.5), (160.3, 7.8), (163, 5.95), (164.8, 4.7), (161, 2.3), (158.4, .9), (190, .9), (190, 9.5))), ("mid", None)],
         -1: [("black", BOOT),
              ("light", shape((140.3, 9), (140.5, 7), (143, 6), (146, 5.4), (149.3, 4.7), (150, 4.1), (149, 3.5), (145, 2.9), (137, 2.3), (126, 2),
                              (125.8, .9), (123.6, .9), (123.3, 2.1), (120, 2.9), (107, 4.2), (92, 4.4), (92, 9))),
              ("slate", shape((163, 9), (166, 7), (170, 5), (163, 2.5), (158, .9), (47, .9), (43, 2.6), (44, 4.4), (92, 4.4), (92, 9))),
              ("mid", s.box(47, 4.4, 92, 9)),
              ("mid", shape((47.5, .9), (43, 2.6), (44, 4.4), (44, 9), (24, 9), (25, 3.4), (31, 1.8), (32, .9))),
              ("green", shape((32, .9), (31, 1.8), (25, 3.4), (24, 9), (10, 9), (11.5, 4.6), (15, 2.6), (16, .9))),
              ("slate", s.box(-5, 0, 24, 9)), ("blue", None)]}


def hull(m, far):
    aft = [0, .15, .4, .9, 1.6, 2.6, 3.8, 5.8, 8, 11, 14, 17, 20, 25, 30, 35, 40, 45, 50, BREAK] if not far else [0, .6, 3.8, 14, 30, BREAK]
    fore = [BREAK, 70, 80, 90, 101.9, 102, 110, 118, 126, 132, 137, 142, 146, 150, 153, 156, 159, 162, 164.5, 167, 169.5, 172, 174, 176, 178, 180, 182.5, 184.4, 185.55] if not far else [BREAK, 80, 101, 126, 142, 156, 167, 177, 183, 185.55]
    # Two ledges run along the side below the knuckle, and the armour belt stands out further aft.
    ledge = lambda v: np.interp(v, (101.9, 102, 160, 168), (0, 1, 1, 0)) * (not far)
    belt = lambda v: np.interp(v, (56, 60, 101.9, 102), (0, 1, 1, 0)) * (not far)
    rows = [(FAR_DOWN, 0, 0), (-1, 0, .45), (.95, 0, .45), (1.35, .3, .45), (1.65, .08, .45), (2.3, .26, .45), (2.7, 0, .45), (4.25, 0, .45), (4.4, 0, 0), (5, 0, 0)]
    rows = [(FAR_DOWN, 0, 0), (.95, 0, 0), (4.4, 0, 0)] if far else rows
    for stations, top in ((aft, lambda v: 0 * v + QUARTER), (fore, lambda v: at(HIGH, v))):
        v = np.array(stations, float)
        for way in (1, -1):
            grid = []
            for h, a, b in rows:
                if stations is aft and h > QUARTER:
                    continue
                x, t = side(v, h, way)
                grid.append(np.c_[x, t + way * (a * ledge(v) + b * belt(v)), 0 * v + h])
            grid.append(np.c_[v, side(v, 9, way)[1], top(v)])
            for lo, hi in zip(grid, grid[1:]):
                for i in range(len(v) - 1):
                    p = (lo[i], lo[i + 1], hi[i + 1], hi[i])
                    for t in ((p[0], p[1], p[2]), (p[0], p[2], p[3])):
                        m.paint(t[::-1] if way > 0 else t, PAINT[way])
            # The low end of the hull is a wedge, so the side view misses nothing but the flat of the stern.
            if way > 0:
                port = grid
        for i in range(len(v) - 1):
            a, b, c, d = grid[-1][i], grid[-1][i + 1], port[-1][i + 1], port[-1][i]
            m.quad("teak" if stations is aft else "steel", a, b, c, d)
            a, b, c, d = port[0][i], port[0][i + 1], grid[0][i + 1], grid[0][i]
            m.quad("black", a, b, c, d)
        if stations is aft:
            for lo, hi, lo2, hi2 in zip(grid, grid[1:], port, port[1:]):
                m.quad("slate", lo[0], hi[0], hi2[0], lo2[0])
    # The step up to the higher deck.
    p, q = side(BREAK, 9, 1)[1], side(BREAK, 9, -1)[1]
    m.quad("mid", (BREAK, p, QUARTER), (BREAK, q, QUARTER), (BREAK, q, 7.1), (BREAK, p, 7.1))


def openings(m):
    """Dark openings and windows in the side of the hull, port holes, hawse pipes and the anchor on the starboard bow."""
    def patch(name, s0, s1, h0, h1, way, out=.05):
        t = [side(v, 6, way)[1] + way * out for v in (s0, s1)]
        p = (s0, t[0], h0), (s1, t[1], h0), (s1, t[1], h1), (s0, t[0], h1)
        m.quad(name, *(p if way < 0 else p[::-1]))
    hexagon = np.arange(6) * np.pi / 3

    def hole(v, h, way, r=.21, name="black"):
        _, t = side(v, h, way)
        p = [(v + r * np.cos(a), t + way * .06, h + r * np.sin(a)) for a in hexagon]
        p = p if way < 0 else p[::-1]
        for i in range(1, 5):
            m.put(name, [[p[0], p[i], p[i + 1]]])
    for way in (1, -1):
        patch("black", 78, 86.4, 4.95, 6.5, way)
        for v in (62.6, 65.4, 68.4, 72):
            patch("black", v, v + 2, 5.5, 6.5, way)
        for v in (177.2, 172.5, 164.3, 162.5, 160.7, 158.8, 156.5, 154, 151.6, 150.3, 147.8, 145.2, 143.3, 124.5, 122.8, 121.5, 120.3, 115.9, 113.4, 112.1, 103.2, 99.7, 95.9, 91.6):
            hole(v, 6. + max(0, v - 160) * .055, way)
        for v in (168.9, 160.9, 156.8, 144.5, 142.5, 138.5, 126.5, 125.3):
            hole(v, 3.25, way)
        # The hawse pipe with its rim.
        v, h = 181.4, 7.5
        t = side(v, h, way)[1]
        m.spar("steel", [((v + .3, t - way * .5, h), .75), ((v + .1, t + way * .35, h), .62)], 8)
        m.spar("black", [((v + .1, t + way * .3, h), .4), ((v + .1, t + way * .37, h), .4)], 8)
    m.spar("black", [((181.6, -2.8, 7.4), .16), ((181.2, -3.1, 5.6), .16)], 5)
    m.spar("black", [((180.4, -3.4, 6.2), .1), ((181.2, -3.1, 5.6), .2), ((182, -2.7, 6.2), .1)], 5)
    # Mooring chains.
    for a, b in (((183.6, 1.4, 8.9), (180, 3.6, -1)), ((181.5, 2.8, 7.5), (189.5, 6.5, -1)), ((184.6, .8, 9), (195, 3.4, -1)),
                 ((183.4, -1.4, 8.9), (187.5, -4.2, -1)), ((184.6, -.8, 9), (194, -4.5, -1))):
        m.rod("light", a, b, .2)
    # The white pipe along the edge of the deck and down to the ledge.
    for way in (1, -1):
        edge = lambda v, h, out: np.array([v, side(v, 9, way)[1] + way * out, h])
        for a, b in zip((92.8, 104, 118), (104, 118, 133)):
            m.rod("light", edge(a, 7.25, .15), edge(b, 7.3, .15), .22)
        m.rod("light", edge(92.8, 7.3, .15), edge(92.8, 4.65, .15), .22)
        for a, b in ((92.8, 80), (80, 64)):
            m.rod("light", edge(a, 4.65, .3), edge(b, 4.65, .3), .2)


# ---- Guns.
def turret(m, c, turn, h0, h1, rise, far, name="mid", side_=None, rear=None):
    """A 6-inch turret with three guns. turn is in degrees from the bow to port and rise is that of the guns."""
    a = np.radians(turn)
    d, e = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
    ring = lambda q, h: [(*(np.array(c) + x * d + y * e), h) for x, y in q]
    low = [(-4.3, -2.7), (-3, -3.25), (1.6, -3.25), (3.7, -2.2), (4.3, -.9), (4.3, .9), (3.7, 2.2), (1.6, 3.25), (-3, 3.25), (-4.3, 2.7)]
    high = [(-4.3, -2.6), (-3, -3.05), (.6, -3.05), (2.2, -2.1), (2.6, -.9), (2.6, .9), (2.2, 2.1), (.6, 3.05), (-3, 3.05), (-4.3, 2.6)]
    if far:
        low, high = ([q[i] for i in (0, 2, 4, 5, 7, 9)] for q in (low, high))
    if not far:
        low, high = ([*q[:2], (x, -y), *q[2:8], (x, y), *q[8:]] for q, x, y in ((low, .9, 3.25), (high, -.1, 3.05)))
    n = len(low)
    paint = {1: side_, n - 3: side_, 0: rear, n - 2: rear, n - 1: rear} if rear and not far else {}
    m.loft(name, [ring(low, h0), ring(high, h1)], ends="top", cap="steel", faces=paint)
    if not far:
        # A ladder at the rear corner, a hood on the roof and a door in the rear.
        foot = lambda x, y, h: np.array([*(np.array(c) + x * d + y * e), h])
        for y in (3.42, -3.42):
            for x in (-2.7, -2.2):
                m.rod("light", foot(x, y, h0), foot(x, y * .95, h1), .1)
            for h in np.arange(h0 + .3, h1, .5):
                m.rod("light", foot(-2.7, y * .985, h), foot(-2.2, y * .985, h), .1)
        for x, y in ((-2.6, 1.6), (-2.6, -1.6), (-.6, 0)):
            m.drum("light", foot(x, y, 0)[:2], .35, h1, h1 + .3, 8)
        for y in (1.2, -1.2):
            q = [foot(-4.38, y + .4, h0 + .3), foot(-4.38, y - .4, h0 + .3), foot(-4.32, y - .4, h0 + 1.9), foot(-4.32, y + .4, h0 + 1.9)]
            m.quad("light", *q)
    up = np.radians(rise)
    for y in (-1.85, 0, 1.85):
        root, way = np.array([*(np.array(c) + 1.6 * d + y * e), h1 - 1.15]), np.array([*(d * np.cos(up)), np.sin(up)])
        if far:
            m.spar(name, [(root, .3), (root + 6 * way, .26)], 3, False)
        else:
            m.spar("light" if y < 1 else "steel", [(root, .36), (root + 3.2 * way, .31), (root + 6 * way, .2)], 8)
            m.box("black", *(sorted((root[0] - .5, root[0] + .9 * d[0]))), root[1] - .4, root[1] + .4, h1 - .9, h1 + .03)


def bofors(m, c, h, way):
    """A twin 40 mm gun behind a shield, seen as a box with a leaning front."""
    x, t = c
    out = lambda q: t + way * q
    row = lambda v: [(v, out(-1.1), h), (v, out(1.1), h), (v, out(.7), h + 1.75), (v, out(-1.1), h + 1.75)]
    a, b = row(x - 1.1), row(x + 1.1)
    m.loft("light", [a, b] if way < 0 else [b, a])
    for q in (-.35, .35):
        m.spar("black", [((x + q, out(.2), h + 1.3), .09), ((x + q + .9, out(1.2), h + 3.1), .07)], 4)


def high_angle(m, c, h0, h1, cover, far, r=1.65):
    """A director for the high-angle guns: a drum on a column, some below a canvas cover."""
    if far:
        m.drum("light", c, .95, h0, h1 - 2.3, 4)
        m.drum("light", c, r * .95, h1 - 2.3, h1 - .3, 6)
        return
    m.drum("light", c, .95, h0, h1 - 2.3, 8)
    m.drum("light", c, r, h1 - 2.3, h1 - .8, 10, None, r * .98)
    m.drum(cover, c, r * 1.04, h1 - .8, h1, 10, None, r * .6)


def dome(m, c, h0, h1, r, far):
    if far:
        m.drum("black", c, r * .95, h0, h1, 6, None, r * .5)
        return
    m.drum("steel", c, r * .85, h0, h1 - 1.5, 10)
    n, rows = 10, ((r, h1 - 1.6), (r * .97, h1 - .9), (r * .62, h1 - .2), (r * .1, h1))
    for (a, x), (b, y) in zip(rows, rows[1:]):
        m.drum("black", c, a, x, y, n, None, b)


def armament(m, far):
    turret(m, (156.5, .5), -19, 7.95, 10.35, 40, far)
    turret(m, (146.7, .1), -19, 9.95, 12.75, 40, far, "mid", "slate", "green")
    turret(m, (32.1, .5), 180, 7.25, 9.85, 5, far, "light")
    turret(m, (41.9, .5), 180, 9.65, 12.35, 5, far, "light")
    n = 7 if far else 16
    if not far:
        m.drum("mid", (156.5, .5), 2.9, 7.4, 8.2, n)
    m.drum("steel", (32.1, .5), 3.1, 4.5, 7.4, n)
    for way in (1, -1):
        high_angle(m, (124.9, way * 7.5), 12, 16.5, "mid", far)
        high_angle(m, (62, way * 4), 9.4, 17, "mid", far)
        # The 4-inch guns look out of round shields on the edge of the hull.
        for v in (89.7, 75.6):
            m.drum("slate", (v, way * 9.7), 1.75, 6.5, 8.75, 5 if far else 12)
            if not far:
                m.block([(v - 1.5, way * 7), (v + 1.5, way * 7), (v + 1.2, way * 9.6), (v - 1.2, way * 9.6)], 7.1, 10, "slate")
                for q in (-.45, .45):
                    m.spar("light", [((v + q, way * 9.2, 9.2), .17), ((v + q, way * 12.3, 10), .11)], 6)
        for v in (120.9, 130.6):
            if far:
                m.drum("light", (v, way * 7.5), 1.45, 12, 13.8, 4)
            else:
                bofors(m, (v, way * 7.6), 12.25, way)
    dome(m, (88.3, 3.5), 10, 13.2, 1.75, far)
    dome(m, (90.5, -4), 10, 13.2, 1.75, far)
    dome(m, (78, -4), 10, 13.2, 1.75, far)


# ---- Houses, from the bow to the stern.
def mirror(points):
    """A ring from its port half, given from the bow aft."""
    return [*points, *((x, -y) for x, y in points[::-1])]


DECKHOUSE = [("light", shape((143.5, 7), (139.2, 9.4), (137.6, 9.4), (130.8, 7))), ("light", s.box(110, 7, 128.4, 13)), ("steel", s.box(128.4, 7, 160, 9.7))]
LOWER = [("slate", shape((132.8, 12.3), (132.8, 9.6), (130.5, 9), (127.6, 12.3))), ("slate", shape((124, 12.3), (123.5, 10), (122.2, 9.2), (120.6, 9.6), (119, 12.3))),
         ("steel", shape((132.8, 9.6), (127.6, 12.3), (124, 11.2), (118, 9.7)))]
BRIDGE = [("slate", shape((139, 9.6), (138.4, 11), (136.4, 12.6), (133.5, 13.8), (129, 14.2), (129, 9.6)))]


def forward(m, far):
    """The deckhouse, the platforms of the light guns, the bridge and the block behind it."""
    house = [(149, 2.6), (147.4, 5), (144.5, 7), (136, 7.6), (132, 7.9), (118.7, 7.9)]
    m.block(mirror(house), 7, 9.65, "steel", "steel", DECKHOUSE)
    m.block(mirror([(135, 5), (132.8, 7.9), (118.7, 7.9)]), 9.65, 12.1, "light", "steel", LOWER)
    front = [(141, 1.4), (139.6, 3.4), (136.9, 4.7), (129.6, 4.9)]
    m.block(mirror(front), 9.65, 16.85 if not far else 17.5, "light", "steel", BRIDGE)
    m.block([(118.8, -4.4), (129.8, -4.4), (129.8, 4.4), (118.8, 4.4)], 9.65, 16.9, "light")
    m.box("light", 113.6, 118.7, -3, .2, 7, 10.6, "steel")
    # The director on the bridge, with the wide aerial of its radar.
    m.drum("light", (130, 0), 1.5, 16.8, 18.4, 6 if far else 10)
    m.block([(127.9, -1.7), (130.6, -1.9), (132.6, -1), (132.6, 1), (130.6, 1.9), (127.9, 1.7)], 18.4, 20.7, "light", "light")
    m.box("light", 128.6, 130.6, -1.2, 1.2, 20.7, 21.6)
    if far:
        m.box("light", 129.4, 131, -2.4, 2.4, 21.7, 23.3)
    else:
        # The aerial has two long half-round reflectors, one above the other, in a frame on two arms.
        for h in (22.1, 22.95):
            a = np.linspace(-np.pi / 2, np.pi / 2, 6)
            rows = [[(130.1 + .75 * np.cos(q), y, h + .36 * np.sin(q)) for q in a] for y in (-2.4, 2.4)]
            m.loft("light", rows[::-1])
        for y in (-2.45, -.8, .8, 2.45):
            m.box("light", 129.7, 130.2, y - .07, y + .07, 21.6, 23.4)
        for y in (-1.3, 1.3):
            m.box("light", 128.9, 130, y - .15, y + .15, 20.6, 22.9)
        m.box("light", 128.2, 129, -.7, .7, 21.6, 22.3)
        for y in (-1.95, 1.95):
            m.spar("light", [((130.6, y * .9, 19.8), .22), ((130.6, y * 1.25, 19.8), .22)], 6)
    for way in (1, -1):
        for v in (120.9, 130.6):
            m.box("steel", v - 2.6, v + 2.6, *sorted((way * 7.8, way * 9.3)), 11.95, 12.2)
        if far:
            continue
        for v in (120.9, 130.6):
            for q in (-2.2, -.7, .7, 2.2):
                p = [(v + q, way * 7.9, 10.2), (v + q, way * 9.2, 11.95), (v + q, way * 7.9, 11.95)]
                m.put("steel", [p, p[::-1]])
            m.rail([(v - 2.5, way * 7.9, 12.2), (v - 2.5, way * 9.2, 12.2), (v + 2.5, way * 9.2, 12.2), (v + 2.5, way * 7.9, 12.2)], gap=2)
        m.rail([(118.9, way * 4.3, 16.9), (129.5, way * 4.3, 16.9)])
        m.rail([(147, way * 5, 9.65), (144.4, way * 6.9, 9.65), (135.2, way * 7.5, 9.65)])
        for v in (149.2, 126, 121.5, 143):
            m.box("black", v - .4, v + .4, *sorted((way * (at([(140, 7.4), (144.5, 7), (149, 2.4)], v) if v > 132 else 7.9), way * (at([(140, 7.4), (144.5, 7), (149, 2.4)], v) if v > 132 else 7.9) + way * .06)), 7.4, 9.2)
        for v in np.arange(133, 143, 1.6):
            wall = way * (float(at([(132, 7.9), (136, 7.6), (144.5, 7)], v)) + .02)
            m.spar("black", [((v, wall - way * .1, 8.9), .17), ((v, wall + way * .05, 8.9), .17)], 6)
        # Ladders, pipes and lockers on the side of the deckhouse.
        for v in (127.2, 135.4):
            t = way * (8.05 if v < 132 else 7.8)
            top = 12 if v < 132 else 9.65
            for q in (0, .45):
                m.rod("light", (v + q, t, 7.2), (v + q, t, top), .1)
            for h in np.arange(7.5, top, .55):
                m.rod("light", (v, t, h), (v + .45, t, h), .1)
        for v in (125, 124.4, 123.8, 119.4):
            m.rod("light", (v, way * 8, 7.2), (v, way * 8, 11.8), .13)
        for a, b, w in ((132.8, 130.9, .7), (124.2, 122.6, .8), (140.8, 138.6, .7)):
            m.box("light", b, a, *sorted((way * 8.05, way * (8.05 + w))), 7.1, 7.9)
        m.rod("light", (144, way * 7.1, 8.2), (132, way * 8, 8.2), .1)
        for v in (123, 121.4, 120):
            m.quad("black", *[(v + q, way * 4.46, h) for q, h in (((0, 15.2), (.8, 15.2), (.8, 15.9), (0, 15.9)) if way < 0 else ((.8, 15.2), (0, 15.2), (0, 15.9), (.8, 15.9)))])
        for v in (127.6, 128.8):
            m.spar("black", [((v, way * 4.3, 15.4), .2), ((v, way * 4.45, 15.4), .2)], 6)
        # Signal lamps and lookout sights round the open bridge, and lockers for flags behind it.
        for v, t in ((138.6, 3.2), (136.6, 4), (133.8, 4.1), (131.4, 4.1)):
            m.drum("steel", (v, way * t), .16, 16.85, 18, 6)
            m.spar("light", [((v - .15, way * t, 18.1), .28), ((v + .3, way * (t + .15), 18.1), .3)], 7)
        m.box("light", 126.5, 128.7, *sorted((way * 2.6, way * 3.9)), 16.9, 17.8)
        m.box("light", 119.4, 121.6, *sorted((way * 2.4, way * 3.9)), 16.9, 18)
        m.drum("light", (123.4, way * 3.5), .5, 16.9, 18.4, 8)
        for v in (119.7, 122.6, 125.6, 128.4, 131.3):
            m.spar("black", [((v, way * 7.8, 10.9), .19), ((v, way * 7.95, 10.9), .19)], 6)
    if far:
        # One dark band for each row of windows.
        for h in (13.2, 15.6):
            q = [(141.03, 1.41), (139.63, 3.43), (136.92, 4.76), (133.5, 4.86)]
            q = [*((x, -y) for x, y in q[::-1]), *q]
            for a, b in zip(q, q[1:]):
                m.quad("black", (*a, h), (*b, h), (*b, h + .75), (*a, h + .75))
        return
    # The parapet round the open bridge.
    ring = s.Polygon(mirror(front))
    wall = ring.buffer(.12, join_style="mitre").difference(ring.buffer(-.12, join_style="mitre"))
    edge = np.array(s.geometry.polygon.orient(ring.buffer(.12, join_style="mitre")).exterior.coords)
    inner = np.array(s.geometry.polygon.orient(ring.buffer(-.12, join_style="mitre")).exterior.coords)
    for a, b in zip(edge, edge[1:]):
        m.quad("light", (*a, 16.6), (*b, 16.6), (*b, 17.6), (*a, 17.6))
    for a, b in zip(inner, inner[1:]):
        m.quad("light", (*b, 16.8), (*a, 16.8), (*a, 17.6), (*b, 17.6))
    m.put("light", [[(*q, 17.6) for q in t] for t in flat(wall)])
    for h in (12.55, 14.95):
        m.loft("light", [[(*q, h + d) for q in np.array(s.geometry.polygon.orient(ring.buffer(o, join_style="mitre")).exterior.coords)[:-1]] for d, o in ((0, .02), (.06, .2), (.16, .2), (.2, .02))], ends=False)
    # Two rows of square windows round the front.
    for h in (13.2, 15.6):
        q = [(131.6, 4.85), (136.9, 4.7), (139.6, 3.4), (141, 1.4), (141, -1.4), (139.6, -3.4), (136.9, -4.7), (131.6, -4.85)][::-1]
        for a, b in zip(q, q[1:]):
            a, b = np.array(a), np.array(b)
            length = np.linalg.norm(b - a)
            n, along = max(2, round(length / 1.05)), (b - a) / length
            out = np.array([along[1], -along[0]]) * .05
            for i in range(n):
                p, r = a + along * (i * length / n + .14) + out, a + along * ((i + 1) * length / n - .14) + out
                m.quad("black", (*p, h), (*r, h), (*r, h + .75), (*p, h + .75))


def midships(m, far):
    """The funnels, the boat deck with its crane, and the deck of the 4-inch guns."""
    for base, top, h0, wide in (((97.4, 91.5), (95.9, 90), 9.1, 1.9), ((71, 65.2), (69.8, 64), 10, 1.95)):
        n = 8 if far else 20
        a = np.arange(n) * 2 * np.pi / n
        def ring(q, h, grow=0., tilt=0.):
            mid, half = (q[0] + q[1]) / 2, (q[0] - q[1]) / 2 + grow
            return np.c_[mid + half * np.cos(a), .2 + (wide + grow) * np.sin(a), h + tilt * np.cos(a)]
        shift = lambda f: tuple(np.array(base) + (np.array(top) - base) * f)
        m.loft("light", [ring(base, h0), ring(shift(.96), 19.1, 0, .45)], ends=False)
        m.loft("black", [ring(shift(.96), 18.95, .1, .45), ring(shift(.98), 19.25, .35, .45), ring(top, 19.6, .1, .45)], ends="top")
        if not far:
            m.loft("light", [ring(base, h0 - .1, .35), ring(base, h0 + .45, .35)], ends="top")
            for i in range(0, n, 2):
                p, q = ring(top, 20.05, 0, .45)[i], ring(top, 20.05, 0, .45)[(i + 2) % n]
                m.rod("black", p, q, .1)
                m.rod("black", p - [0, 0, .5], p, .1)
    m.box("light", 92.8, 100.2, -2.2, 2.4, 7, 9.1, "steel")
    m.box("green", 98, 101, 2.6, 5, 7.1, 9, "green")
    # The deck of the 4-inch guns, with the open bay for the boats' crews below it.
    for s0, s1 in ((76.4, 92.4), (61, 71.2)):
        for way in (1, -1):
            m.block([(s0, way * 6.8), (s1, way * 6.8), (s1, way * 9.6), (s0, way * 9.7)], 7, 9.45, "slate" if s0 > 70 else "mid", "steel")
    m.box("steel", 64, 92.4, -6.8, 6.8, 7, 10.05)
    m.box("light", 81.2, 86, -1.7, 1.7, 10, 12.3, "steel")
    m.box("light", 72.6, 74.8, -2, 2, 10, 11.8, "steel")
    m.box("steel", 88.6, 92, -1.6, 1.2, 10, 11.8)
    m.drum("light", (76, 6.1), 1.1, 9.5, 13, 6 if far else 10)
    # The crane lies along the ship with a bent jib.
    path = [np.array(p, float) for p in ((113.2, -.2, 8.7), (107.2, -.2, 12), (98.3, -.2, 11.2))]
    if far:
        for a, b in zip(path, path[1:]):
            m.spar("light", [(a, .5), (b, .4)], 4)
    else:
        for a, b, n in ((path[0], path[1], 6), (path[1], path[2], 8)):
            up = np.array([0, 0, .75])
            wide = np.array([0, .55, 0])
            for q in (-wide - up * .6, wide - up * .6, up):
                m.rod("light", a + q * .6, b + q * (1 if n == 6 else .5), .16)
            for i in range(n):
                f, g = i / n, (i + 1) / n
                p, r = a + (b - a) * f, a + (b - a) * g
                for q in (-wide - up * .6, wide - up * .6):
                    m.rod("light", p + (q if i % 2 else up) * .8, r + (up if i % 2 else q) * .8, .1)
        m.rod("light", path[2], path[2] - [0, 0, 2.6], .14)
        m.spar("black", [(path[2] - [0, 0, 2.6], .25), (path[2] - [0, 0, 3.2], .18)], 6)
    m.spar("light", [((102.6, -.2, 7), .3), ((102.6, -.2, 11.4), .22)], 6)
    m.drum("steel", (112.6, -.2), 1.2, 7, 8.6, 8)
    for x, t in ((105.5, 4), (105, -4), (110.5, 4.6)):
        rows = []
        for q in ((0, .1), (.15, .75), (.5, 1), (.85, .75), (1, .1)) if not far else ((0, .4), (.5, 1), (1, .4)):
            v, w = x - 3.3 + 6.6 * q[0], q[1]
            rows.append([(v, t, 7.5), (v, t + w, 8.1), (v, t + .9 * w, 8.5), (v, t - .9 * w, 8.5), (v, t - w, 8.1)])
        m.loft("light" if t > 0 else "steel", rows)
        if not far:
            for q in (-2, 2):
                m.box("steel", x + q - .15, x + q + .15, t - .9, t + .9, 7, 7.7)
    if far:
        return
    # A pipe, a platform and a ladder on the after funnel, and a pipe on the front of the other.
    m.rod("light", (97.7, .2, 9.5), (96.2, .2, 19.6), .22)
    m.rod("light", (71.3, .2, 10.3), (70.1, .2, 19.4), .22)
    m.block([(63.3, -.8), (64.6, -1.2), (64.6, 1.6), (63.3, 1.2)], 16.6, 16.72, "light", "light")
    m.rail([(64.5, -1.2, 16.7), (63.3, -.8, 16.7), (63.3, 1.2, 16.7), (64.5, 1.6, 16.7)], gap=1.5)
    for t in (0, .4):
        m.rod("light", (65.2, t, 10), (64, t, 19), .1)
    for h in np.arange(10.4, 19, .6):
        v = 65.2 - (h - 10) * .133
        m.rod("light", (v, 0, h), (v, .4, h), .1)
    # Ventilators with a bent head, and mushroom vents.
    for v, t in ((101.6, 5.8), (101.6, -5.8), (109.5, 7.4), (109.5, -7.4), (87.2, 6.2), (87.2, -6.4), (74, 5.6), (74, -5.8)):
        h = 7.1 if v > 92 else 10
        m.drum("light", (v, t), .24, h, h + 1.3, 6)
        m.spar("light", [((v - .1, t, h + 1.4), .28), ((v + .55, t, h + 1.55), .4)], 7)
        m.spar("black", [((v + .52, t, h + 1.54), .3), ((v + .57, t, h + 1.55), .3)], 7)
    for v, t in ((106.6, 1.8), (110.5, 2.2), (111.4, -2.6), (80, 5), (83.6, 4.4), (79, -6), (84.2, -5.2), (67.5, 5.4), (67.5, -4.8), (63.2, 6.1)):
        h = 7.1 if v > 92 else 9.95 if abs(t) < 6.8 else 9.4
        m.drum("light", (v, t), .2, h, h + .5, 6)
        m.drum("light", (v, t), .45, h + .5, h + .75, 8, None, .25)
    # Life rafts in white drums on the edge of the gun deck.
    for v in (79, 81, 83, 85, 63.4, 65.4, 67.4):
        for way in (1, -1):
            if way > 0 or v > 72:
                m.spar("light", [((v - .65, way * 8.6, 9.85), .34), ((v + .65, way * 8.6, 9.85), .34)], 8)
    for x, t, l, w, h in ((103, 6.8, 1.4, .8, 1), (108, 7, 1.2, 1, .8), (115, 5.6, 1, .8, 1.3), (107.5, -7, 1.4, .8, 1), (112, -6, 1.1, 1, 1.2), (115.4, -5.6, 1, .8, 1.3), (98, -5, 1.6, 1.1, 1.2)):
        m.box("steel" if l > 1.1 else "light", x - l, x + l, t - w, t + w, 7, 7.1 + h)
    for way in (1, -1):
        # Lockers stand in the recesses of the dark side.
        for v in (78.6, 80.4, 82.2, 84):
            m.box("steel", v, v + 1.3, *sorted((way * 9.62, way * 9.75)), 7.4, 8.5)
        m.rail([(76.6, way * 9.5, 9.45), (92.2, way * 9.4, 9.45)])
        m.rail([(61.2, way * 9.5, 9.45), (71, way * 9.5, 9.45)])
        for v in (94.5, 96.5):
            m.drum("light", (v, way * 5.2), .3, 7, 8.6, 6)
            m.spar("light", [((v, way * 5, 8.7), .42), ((v + .5, way * 5, 8.7), .5)], 8)


def after(m, far):
    """The deckhouse, the after control position and its directors."""
    m.block([(31, -3), (33.5, -5.2), (38, -6.5), (BREAK, -7.6), (BREAK, 8), (38, 7.4), (33.5, 6.4), (31, 4)], QUARTER, 7, "mid")
    m.block([(40.3, -2.4), (41.6, -4.4), (44, -5.4), (61, -6.2), (61, 6.4), (44, 6), (41.6, 5), (40.3, 3.2)], 7, 9.5, "light")
    m.block([(46.9, -1.4), (50.4, -3.5), (64, -3.6), (64, 4.2), (50.4, 4.3), (46.9, 2.2)], 9.5, 11.9, "light")
    m.drum("light", (50.3, -.1), 1.2, 11.9, 14.4, 6 if far else 10)
    m.block([(48.8, -1.7), (51.3, -1.8), (52.2, 0), (51.3, 1.6), (48.8, 1.5)], 14.4, 16.4, "light")
    m.box("light", 49.6, 51, -2.3, 2.1, 16.4, 17.4)
    m.drum("light", (55.8, 0), 1.5, 11.9, 15.2, 6 if far else 10)
    for way in (1, -1):
        m.box("steel", 56, 61, *sorted((way * 4, way * 7.4)), 11.75, 11.95)
        if not far:
            for v, t in ((56.3, 7.2), (60.7, 7.2)):
                m.rod("light", (v, way * t, 9.4), (v, way * t, 11.8), .16)
            m.rail([(56, way * 4.4, 11.95), (56.1, way * 7.3, 11.95), (60.9, way * 7.3, 11.95), (61, way * 5, 11.95)], gap=2)
            for v in np.arange(43, 60, 2.6):
                m.box("black", v, v + .7, *sorted((way * 6.12, way * 6.5)) if v > 47 else sorted((way * 5.9, way * 6.3)), 8.2, 8.8)
            for v in np.arange(39, 60, 3.4):
                t = float(np.interp(v, (38, BREAK), (6.5, 7.6) if way < 0 else (7.4, 8)))
                m.box("black", v, v + 1.4, *sorted((way * t, way * (t + .12))), 5.5, 6.4)
            m.rail([(44, way * 5.9, 9.5), (55.5, way * 6.2, 9.5)])
            m.rail([(33.5, way * (5.1 if way < 0 else 6.3), 7), (38, way * (6.4 if way < 0 else 7.3), 7), (BREAK, way * 7.5, 7)])
    # The awning over the starboard side.
    m.box("light", 61, 70.4, -9.2, -3, 11.95, 12.15)
    if not far:
        for v in (61.3, 65.7, 70.1):
            m.rod("light", (v, -9, 9.4), (v, -9, 12), .14)


# ---- Masts. Four legs lean together, with the higher part white and the middle black.
def lattice(m, feet, heads, h0, h1, step, far, black):
    """feet and heads are (s, half the width) of the after and the forward pair of legs."""
    def leg(k, way, h):
        f = (h - h0) / (h1 - h0)
        return np.array([feet[k][0] + (heads[k][0] - feet[k][0]) * f, way * (feet[k][1] + (heads[k][1] - feet[k][1]) * f), h])
    corners = [(0, -1), (1, -1), (1, 1), (0, 1)]
    levels = [h0, black[0], black[1], h1]
    for a, b, name in zip(levels, levels[1:], ("light", "black", "light")):
        if far:
            for c in corners:
                m.spar(name, [(leg(*c, a), .24), (leg(*c, b), .22)], 3, False)
            m.quad(name, leg(0, 1, a), leg(1, -1, a), leg(1, -1, b), leg(0, 1, b))
            m.quad(name, leg(1, -1, a), leg(0, 1, a), leg(0, 1, b), leg(1, -1, b))
            continue
        for c in corners:
            m.spar(name, [(leg(*c, a), .15), (leg(*c, b), .14)], 5, False)
        n = max(1, round((b - a) / step))
        for i in range(n):
            lo, hi = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            for c, d in zip(corners, corners[1:] + corners[:1]):
                m.rod(name, leg(*c, lo), leg(*d, hi) if i % 2 else (leg(*c, hi) + leg(*d, hi)) / 2, .11)
                m.rod(name, leg(*d, lo), leg(*c, hi) if i % 2 else (leg(*c, hi) + leg(*d, hi)) / 2, .11)
                m.rod(name, leg(*c, hi), leg(*d, hi), .11)
    return leg


def yard(m, x, half, h, name, up, far, foot):
    """A yard with struts and a lamp at each end."""
    if far:
        m.spar(name, [((x, -half, h + up), .27), ((x, half, h + up), .27)], 3, False)
        return
    for way in (1, -1):
        m.rod(name, (x, way * .7, h), (x, way * half, h + up), .15)
        m.rod(name, (x, way * .8, h - foot), (x, way * half * .72, h + up * .7), .12)
        m.rod(name, (x, way * half, h + up - .5), (x, way * half, h + up + 1), .1)
        m.spar("light", [((x, way * half, h + up + .3), .16), ((x, way * half, h + up + .8), .16)], 5)
        for q in (.6, .85):
            m.rod("light", (x, way * half * q, h + up * q), (x - .6, way * (half * q * .7 + 2), 17), .1)


def masts(m, far):
    lattice(m, [(117.4, 1.7), (122.7, 1.7)], [(118.7, .8), (121, .9)], 16.8, 32.2, 1.9, far, (23.9, 28.7))
    lattice(m, [(77, 1.35), (80.4, 1.35)], [(77.7, .75), (79.4, .75)], 10, 27.4, 1.9, far, (18.8, 26.1))
    plate = lambda s0, s1, w, h, name="black": m.box(name, s0, s1, -w, w, h, h + .16)
    plate(118.3, 124.4, 1.6, 23.8)
    if not far:
        plate(119.6, 123.6, 1.3, 28.6)
        plate(118.2, 121.6, 1.3, 32.2, "light")
        plate(77.2, 80, 1.3, 27.3, "light")
    r = .22 if far else .11
    for x, h0, h1 in ((118.4, 32, 38), (79, 27.3, 34.5)):
        m.spar("light", [((x, 0, h0), r * 1.3), ((x, 0, h1), r)], 3 if far else 6, not far)
    yard(m, 120, 5.4, 31.4, "light", .5, far, 1.6)
    yard(m, 119.6, 6.2, 25.4, "black", .2, far, -1.7)
    yard(m, 78.6, 4.7, 27.3, "light", .4, far, 1.4)
    # The radar aerials of the foremast: a bar on top, a small one on the upper platform and an oval grid below it.
    if far:
        m.box("light", 120.8, 121.8, -1.7, 1.7, 33.6, 34.4)
    else:
        a = np.linspace(-np.pi / 2, np.pi / 2, 6)
        m.loft("light", [[(120.9 + .8 * np.cos(q), y, 34 + .42 * np.sin(q)) for q in a] for y in (1.7, -1.7)])
    m.spar("light", [((121.1, 0, 32.2), .3), ((121.1, 0, 33.7), .3)], 3 if far else 6, not far)
    a = np.arange(6 if far else 12) * np.pi / (3 if far else 6)
    m.loft("light", [[(x, .95 * np.cos(b), 26 + 1.45 * np.sin(b)) for b in a] for x in (123.4, 123.7)])
    if far:
        return
    m.spar("light", [((123.2, 0, 24), .45), ((123.2, 0, 25), .4)], 6)
    m.spar("light", [((122.7, 0, 28.7), .3), ((122.7, 0, 29.8), .22)], 6)
    m.box("light", 122.3, 123.1, -.9, .9, 29.8, 30.1)
    m.rail([(118.4, -1.5, 23.96), (124.3, -1.5, 23.96), (124.3, 1.5, 23.96), (118.4, 1.5, 23.96)], "black", gap=2)
    m.rail([(118.3, -1.2, 32.36), (121.5, -1.2, 32.36), (121.5, 1.2, 32.36), (118.3, 1.2, 32.36), (118.3, -1.2, 32.36)], gap=2)
    m.rod("light", (118.4, -1.2, 35), (118.4, 1.2, 35), .1)
    m.rod("light", (117.2, 0, 34.8), (119.6, 0, 35.2), .1)
    m.spar("light", [((118.4, 0, 37.7), .2), ((118.4, 0, 38.1), .2)], 6)
    for h in (30.8, 32.4):
        m.rod("light", (79, -1.15, h), (79, 1.15, h), .1)
    m.rod("light", (79, -1.15, 30.8), (79, -1.15, 32.4), .1)
    m.rod("light", (79, 1.15, 30.8), (79, 1.15, 32.4), .1)
    # The round dish and the lockers beside the foot of the foremast.
    m.spar("light", [((125.8, 1.8, 18), 1.1), ((126.2, 1.8, 18), .95)], 10)
    m.box("light", 124, 126, -2, .6, 16.9, 18.6)
    # Wire aerials.
    m.rod("steel", (121, 0, 28), (184.2, 0, 13), .1)
    m.rod("steel", (118.6, 0, 27), (80, 0, 25.5), .1)


def deck_works(m):
    """What stands on the open deck, and the rails round it."""
    line = lambda v, way, h, inn=.15: (v, side(v, 9, way)[1] - way * inn, h)
    for way in (1, -1):
        m.rail([line(v, way, float(at(HIGH, v))) for v in (184.5, 181, 176, 169, 160, 150, 140, 126, 112, 101, 93)])
        gate = [(.8, 2, 4, 8, 13.3), (16.7, 24, 34, 44, 54, BREAK)] if way > 0 else [(.8, 2, 4, 8, 14, 24, 34, 44, 54, BREAK)]
        for part in gate:
            m.rail([line(v, way, QUARTER) for v in part])
        for v in (178.5, 167, 137, 106):
            h = float(at(HIGH, v))
            for q in (-.45, .45):
                m.drum("steel", (v + q, line(v, way, 0)[1] - way * .5), .2, h, h + .55, 6)
        for v in (9, 24.5):
            for q in (-.45, .45):
                m.drum("steel", (v + q, line(v, way, 0)[1] - way * .5), .2, QUARTER, QUARTER + .5, 6)
        # The breakwater in front of the first turret.
        m.quad("steel", (165.5, 0, 8), (163.2, way * 5.4, 8), (163.2, way * 5.4, 8.8), (165.5, 0, 8.9))
        m.quad("steel", (165.5, 0, 8.9), (163.2, way * 5.4, 8.8), (163.2, way * 5.4, 8), (165.5, 0, 8))
        # Cable from the capstans to the hawse pipes.
        m.rod("black", (173.8, way * 1.2, 8.55), (181, way * 1.9, 8.8), .2)
        m.drum("light", (173.4, way * 1.2), .55, 8.35, 9.2, 10)
    m.drum("light", (170.8, 0), .5, 8.25, 9.1, 10)
    # Hatches, lockers and reels on the open decks.
    for x, t, l, w, h in ((176, 0, .8, .7, .5), (167.8, 0, .9, .8, .45), (163.8, -3.6, .7, .7, .5), (163.8, 3.8, .7, .7, .5), (151.6, 5.4, .8, .7, .9), (151.6, -5.4, .8, .7, .9)):
        z = float(at(HIGH, x))
        m.box("steel", x - l, x + l, t - w, t + w, z - .1, z + h)
        m.box("light", x - l * .8, x + l * .8, t - w * .8, t + w * .8, z + h, z + h + .06)
    for x, way in ((174.6, 1), (174.6, -1), (153.5, 1), (153.5, -1), (22, 1), (22, -1)):
        z, t = float(at(HIGH, x)) if x > 60 else QUARTER, way * (side(x, 9, 1)[1] - 1.3)
        m.spar("light", [((x, t - .55, z + .55), .42), ((x, t + .55, z + .55), .42)], 8)
        for q in (-.6, .6):
            m.box("steel", x - .35, x + .35, t + q - .06, t + q + .06, z, z + 1.05)
    m.rail([line(.8, 1, QUARTER), line(.8, -1, QUARTER)])
    m.spar("light", [((184.6, 0, 8.8), .09), ((184.6, 0, 14.4), .06)], 5)
    m.spar("light", [((1.2, .8, QUARTER), .09), ((.2, .8, 10.4), .06)], 5)
    m.drum("light", (20, -.4), .5, QUARTER, QUARTER + .8, 10)
    for x, t in ((8.5, .8), (15, -1.5), (24, 2.8)):
        m.box("steel", x - .7, x + .7, t - .6, t + .6, QUARTER, QUARTER + .55)


def guard(m):
    """In the simple file the rails are walls, so that nobody falls off the deck. The brow lands in the gap."""
    line = lambda v, way, inn: (v, side(v, 9, way)[1] - way * inn)
    for way, parts in ((1, [(.6, 4, 13.3), (16.7, 34, BREAK)]), (-1, [(.6, 4, 14, 34, BREAK)])):
        for part in parts:
            for a, b in zip(part, part[1:]):
                o, i = [line(v, way, .02) for v in (a, b)], [line(v, way, .2) for v in (a, b)]
                for (p, q), turn in ((o, way > 0), (i, way < 0)):
                    f = [(*p, QUARTER), (*q, QUARTER), (*q, QUARTER + 1.05), (*p, QUARTER + 1.05)]
                    m.quad("mid", *(f[::-1] if turn else f))
                f = [(*o[0], QUARTER + 1.05), (*o[1], QUARTER + 1.05), (*i[1], QUARTER + 1.05), (*i[0], QUARTER + 1.05)]
                m.quad("mid", *(f[::-1] if way > 0 else f))


for far in (False, True):
    m = Ship(MATERIALS)
    hull(m, far)
    armament(m, far)
    forward(m, far)
    midships(m, far)
    after(m, far)
    masts(m, far)
    if far:
        guard(m)
    else:
        openings(m)
        deck_works(m)
    m.save(Path(__file__).with_name("hms-belfast-far.glb" if far else "hms-belfast.glb"))
