"""The Thames Barrier: nine piers, their steel hoods, machinery, raised falling gates and two access bridges.

Local axes: x runs downstream along the piers from the west nose of pier 5, y runs across the river to the
north, z is metres above Ordnance Datum. The outlines and the axis come from OSM. Every other size was measured in
the photographs, with cameras fitted to those outlines. The 1 m survey sets the access bridges and, with the aerial
photo 26, the place of the falling gates. The tide board on pier 8 sets the datum.
Its zero is taken as chart datum, 3.35 m below Ordnance Datum at North Woolwich: Port of London Authority,
Tide Tables and Port Information 2026, second edition, page 19, "Chart Datums & Standard Levels in the Port of London"."""

import json
import struct
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model
from shapely import affinity

MATERIALS = {"steel": (0xC3C8CB, .92, .27), "seam": (0x6C7274, .45, .55), "concrete": (0x5F615D, 0, .9),
             "green": (0x343C28, 0, .8), "yellow": (0xC68D1C, .1, .5), "iron": (0x33373B, .25, .6),
             "pale": (0xA7B1B7, .15, .55), "red": (0x5C332C, .1, .7)}
# West nose of pier 5 and the bearing of the piers, then the model origin.
START, TURN, ORIGIN = (541457.6145, 179595.3688), np.radians(7), (541495, 179563)
RINGS = {
    1: [(14.4, 192.7), (15.6, 193.8), (17.2, 194.5), (21.5, 195.7), (24, 193.6), (35, 193.6), (42.4, 193.7), (45.6, 193.7),
        (47.2, 193.3), (48.6, 192.5), (49.6, 191.3), (48.8, 190.1), (47.3, 189.1), (46.1, 188.9), (44.7, 188.8), (42.3, 188.8),
        (35.1, 188.9), (24, 189.1), (21.4, 186.9), (17.2, 188.2), (15.7, 188.6), (14.1, 189.5), (13.1, 191.3)],
    2: [(14, 154.1), (15.6, 155.3), (17.1, 156.1), (21.4, 157.3), (24, 155.2), (35.2, 155.2), (42.5, 155.1), (46.3, 155.1),
        (47.7, 154.6), (49, 153.6), (49.9, 152.4), (49.2, 151.5), (47.9, 150.7), (46.7, 150.4), (42.3, 150.5), (35, 150.5),
        (24, 150.6), (21.3, 148.4), (17.2, 149.7), (15.7, 150.4), (13.9, 151.6), (13, 152.9)],
    3: [(3.8, 113.8), (5.2, 115.3), (8.7, 117.2), (12.3, 118.3), (21.7, 118.3), (34.8, 118.1), (42.4, 117.9), (47, 116.9),
        (49.2, 116.2), (51.6, 114.6), (53.2, 112.7), (52.1, 111.1), (50, 109.7), (47.5, 108.7), (31.1, 108.6), (12, 108.5),
        (8.5, 108.7), (5, 110.1), (2.6, 112.5)],
    4: [(1.3, 73.4), (2.6, 74.8), (4.9, 76.8), (8.3, 77.8), (31, 77.5), (51.7, 77.4), (56.1, 77.1), (58.8, 76.3), (61.4, 74.4),
        (62.7, 73.1), (63.8, 71.4), (62.6, 69.7), (61.5, 68.4), (59.4, 67.1), (57, 66.1), (52, 66), (36.1, 66.1), (7.4, 66.3),
        (4.2, 67.3), (2, 68.9), (-.3, 71.7)],
    5: [(1.3, 1.6), (3.5, 3.6), (5.8, 5.2), (9, 5.8), (13.5, 5.9), (36.9, 5.6), (57.4, 5.4), (59, 4.9), (60.5, 4.3), (62.8, 2.3),
        (64.2, .9), (65.3, -.5), (63.9, -2.3), (62.1, -4.2), (59.6, -5.3), (57.1, -5.9), (36.9, -5.9), (8.2, -5.9), (6.4, -5.5),
        (3.5, -4.3), (1.7, -2.9), (.7, -1.6), (0, -.3)],
    6: [(1.3, -70.3), (3.3, -68.6), (6.3, -67.1), (12, -66.6), (37, -66.8), (43.8, -66.8), (56, -67), (59.8, -67.7), (62, -69),
        (63.7, -70.6), (65.1, -72.5), (64.4, -73.6), (62.7, -75.5), (61.6, -76.4), (59.1, -77.6), (57.1, -77.9), (36.8, -77.9),
        (6.5, -77.9), (4, -76.5), (1.4, -74.7), (-.4, -72.5)],
    7: [(.7, -142.9), (1.8, -141.8), (2.7, -141), (4.9, -139.6), (7.3, -139.1), (9, -138.7), (36.6, -138.8), (56, -138.9),
        (58.5, -139.3), (61.1, -140.3), (63, -141.8), (64.2, -143.2), (65.1, -144.4), (64.4, -145.5), (63.3, -146.9), (61.9, -148.3),
        (60.1, -149.1), (57.2, -150), (36.2, -149.8), (12.4, -149.9), (6.5, -149.7), (4.9, -149.2), (2.9, -147.9), (1.6, -146.7),
        (.5, -145.4), (-.1, -144.3)],
    8: [(1, -214.7), (2.4, -213.3), (5.2, -211.5), (7.9, -211), (10.5, -210.8), (36.1, -210.8), (55, -210.9), (56.4, -211.1),
        (58.8, -211.8), (61.1, -213.4), (62.8, -215.2), (63.5, -216.6), (62.3, -218.2), (61.2, -219.6), (59.2, -220.8), (55.8, -221.9),
        (50.9, -221.9), (31.1, -222), (14, -222), (6.9, -221.9), (5.6, -221.5), (4.1, -220.7), (2.5, -219.6), (1, -218.1), (-.4, -216.4)],
    9: [(3.2, -256.5), (4.1, -255.4), (5.6, -253.9), (7.3, -253.4), (9.8, -253.2), (31.2, -253.3), (47, -253.3), (48.6, -253.7),
        (50.1, -254.3), (51.7, -255.9), (52.8, -257.5), (51.3, -259.3), (49.6, -260.4), (47.8, -261.2), (46.2, -261.5), (42.3, -261.6),
        (20.7, -261.6), (12.3, -261.5), (9.4, -261.5), (8.2, -261.3), (6.8, -260.8), (4.7, -259.6), (3, -258.2), (2.6, -257.4)]}
# What fills each side of a pier: the arm of a 61 m gate, of a 31 m gate, or of a falling gate. South, then north.
SIDES = {3: ("small", "fall"), 4: ("big", "small"), 5: ("big", "big"), 6: ("big", "big"), 7: ("big", "big"),
         8: ("small", "big"), 9: ("fall", "small")}
WEST, EAST, SPINE, BED = 5.1, 8, 11.6, -6     # deck levels and the river bed
TRUSS = (7.35, 11.15)                         # bottom and top of the access bridges
FALL, CROWN = 39.3, 9.5                       # the middle of a falling gate along the pier, and its highest line
HOUSE = (24.6, 34.4)                          # the ribbed housing beside it


class Part:
    """Draws in local axes. far leaves out everything thin."""
    def __init__(self, far):
        self.m, self.far, self.normals = Model(MATERIALS), far, []

    def tris(self, name, t, out=None, smooth=None):
        t = np.asarray(t, float).reshape(-1, 3, 3)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        keep = np.linalg.norm(n, axis=1) > 2e-3
        t, n = t[keep], n[keep]
        if not len(t):
            return
        if out is not None:
            flip = np.einsum("ij,ij->i", n, np.broadcast_to(out, t.shape[:1] + (3,) if np.ndim(out) == 1 else out[keep])) < 0
            t[flip] = t[flip][:, ::-1]
        if name == "steel":   # The shells are smooth, so they carry normals.
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, None] if smooth is None else np.array([[smooth(c) for c in q] for q in t])
            n = np.broadcast_to(n / np.linalg.norm(n, axis=-1, keepdims=True), t.shape)
            self.normals.append(np.stack([n[..., 0], n[..., 2], -n[..., 1]], -1))
        self.m.add(name, np.stack([t[..., 0], t[..., 2], -t[..., 1]], -1))

    def quad(self, name, a, b, c, d, out, smooth=None):
        self.tris(name, [[a, b, c], [a, c, d]], out, smooth)

    def flat(self, name, shape, put, out):
        """A flat shape. put turns its two axes into a position."""
        t = [[put(*q) for q in x.exterior.coords[:3]] for p in s.get_parts(shape) if p.area > 1e-3
             for x in s.get_parts(s.constrained_delaunay_triangles(p))]
        if t:
            self.tris(name, t, out)

    def rim(self, name, shape, put0, put1):
        for p in s.get_parts(shape):
            p = s.geometry.polygon.orient(p)
            for ring in (p.exterior, *p.interiors):
                for a, b in zip(ring.coords, ring.coords[1:]):
                    n = np.subtract(put0(b[1] - a[1], a[0] - b[0]), put0(0, 0))
                    self.quad(name, put0(*a), put0(*b), put1(*b), put1(*a), n)

    def plan(self, name, shape, z0, z1, top=None, low=False):
        self.rim(name, shape, lambda x, y: (x, y, z0), lambda x, y: (x, y, z1))
        if top != "":
            self.flat(top or name, shape, lambda x, y: (x, y, z1), (0, 0, 1))
        if low:
            self.flat(name, shape, lambda x, y: (x, y, z0), (0, 0, -1))

    def side(self, name, shape, y0, y1, face=None, back=True):
        """A shape in (x, z), solid from y0 to y1. face is the material of the end at y1."""
        o = np.sign(y1 - y0)
        self.rim(name, shape, lambda x, z: (x, y0, z), lambda x, z: (x, y1, z))
        self.flat(face or name, shape, lambda x, z: (x, y1, z), (0, o, 0))
        if back:
            self.flat(name, shape, lambda x, z: (x, y0, z), (0, -o, 0))

    def box(self, name, x0, x1, y0, y1, z0, z1, low=True):
        self.plan(name, s.box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), z0, z1, low=low)

    def bar(self, name, a, b, w=.12, h=None):
        """A straight three-sided bar without ends."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        side = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)); side /= np.linalg.norm(side)
        up = np.cross(side, d) * (h or w) / 2; side = side * w / 2
        c = [up, -side - up, side - up]
        for p, q in zip(c, c[1:] + c[:1]):
            self.quad(name, a + p, a + q, b + q, b + p, p + q)

    def rail(self, line, z, step=3.6, rows=(.55, 1.1), name="seam"):
        if self.far:
            return
        line = s.LineString(line)
        for a, b in zip(line.coords, line.coords[1:]):
            for r in rows:
                self.bar(name, (*a, z + r), (*b, z + r))
        n = max(1, round(line.length / step))
        for k in range(n + 1):
            p = line.interpolate(k / n, normalized=True)
            self.bar(name, (p.x, p.y, z), (p.x, p.y, z + rows[-1]))


def table(points):
    a = np.array(sorted(points))
    return lambda v: np.interp(v, a[:, 0], a[:, 1])


# Half width of a hood by the depth below its ridge: a pointed arch that turns into upright walls.
BIG = table([(0, 0), (.4, .75), (.9, 1.5), (2, 2.7), (4, 3.95), (6.6, 4.8), (9, 5.2)])
SMALL_PROW = table([(0, 0), (.15, .4), (.6, 1), (1.2, 1.5), (1.8, 1.8), (2.7, 2), (4, 2.1)])
SMALL_MOUTH = table([(0, 0), (.5, .75), (1.5, 1.6), (3, 2.35), (5, 2.8), (7, 2.95)])
RIDGE = table([(3, 16.85), (5.2, 18.8), (7.15, 20.4), (9.1, 21.5), (11.1, 22.3), (13.2, 22.85), (15.2, 23.25), (17.3, 23.55), (19, 23.7)])



def big_arch(depth, u):
    return BIG(depth) * np.interp(u, [5, 13], [.96, 1.01])


def small_arch(depth, u):
    """The small hoods widen from a blunt prow to a sharper mouth."""
    t = np.clip((u - 4) / 6.5, 0, 1)
    return SMALL_PROW(depth) * (1 - t) + SMALL_MOUTH(depth) * t


RIDGE_LOW = table([(5.8, 15.2), (7.4, 16.6), (9.2, 17.8), (11.4, 19.1), (13.7, 20), (16.3, 20.6), (19, 20.9)])
RIDGE_SMALL = table([(2.4, 16.25), (3.1, 16.95), (4, 17.7), (5.4, 18.6), (6.9, 19.3), (8.3, 19.8), (9.8, 20)])
# The two ends of each hood, by the share of the height from the deck to the ridge.
PROW = table([(0, 5.85), (.25, 5.85), (.43, 5.6), (.6, 5.35), (.72, 5), (.84, 4.45), (.92, 3.9), (.97, 3.4), (1, 3)])
MOUTH = table([(0, 25.95), (.21, 25.95), (.235, 24.9), (.28, 23.7), (.34, 22.6), (.41, 21.75), (.5, 20.8), (.6, 20.05), (.7, 19.5),
               (.83, 19.1), (.91, 18.95), (1, 19)])
PROW_SMALL = table([(0, 4.55), (.41, 4.5), (.55, 4.3), (.67, 4.05), (.77, 3.7), (.87, 3.2), (.94, 2.8), (1, 2.4)])
MOUTH_SMALL = table([(0, 11.25), (.53, 11.4), (.68, 11.35), (.825, 10.9), (.92, 10.4), (1, 9.8)])
LEVELS = [0, .21, .28, .37, .48, .6, .72, .83, .92, 1]


def hood(p, ridge, half, prow, mouth, base, across, pitch, cut=(99, 99), wall=None, small=False):
    """Overlapping upright strips. Each keeps its place along the pier and leans towards the prow with the ridge.
    across is (centre, direction of x, x of the nose, scale of the width). cut stops the mouth where a bridge arrives."""
    y0, way, nose, scale = across
    far = p.far

    def at(u, f, side, off=0.):
        h = ridge(u) - base
        w = half(h * (1 - f), u) * scale + off
        return np.array([nose + way * u, y0 + side * max(w, 0), base + h * f + (off if f > .93 else 0)])

    levels = [0, .21, .45, .8, 1] if far and not small else [0, .6, .87, 1] if far else LEVELS
    if small and not far:
        levels = [0, .5, .64, .76, .87, .95, 1]
    lip = .5 if far else .35
    shelter = lambda f: prow(f) + (0 if far else .4 + (1.6 if small else .8) * f)   # the wall behind the prow
    for k, side in enumerate((-1, 1)):
        a = [prow(f) for f in levels]
        b = [min(mouth(f), cut[k]) for f in levels]
        n = (1 if small else 3) if far else 5 if small else 9
        cols = np.array([[min(a[0] + (b[0] - a[0]) * c / n + a[j] - a[0], b[j]) if c < n else b[j]
                          for j in range(len(levels))] for c in range(n + 1)])

        def simple(line, slack):
            """The levels that a strip needs to stay this close to the shape."""
            pts, keep = np.array(line), [0]
            while keep[-1] < len(levels) - 1:
                i, best = keep[-1], keep[-1] + 1
                for j in range(i + 2, len(levels)):
                    w = np.linalg.norm(pts[i + 1:j] - pts[i], axis=1)[:, None] / np.linalg.norm(pts[j] - pts[i])
                    if np.abs(pts[i] + (pts[j] - pts[i]) * w - pts[i + 1:j]).max() > slack:
                        break
                    best = j
                keep.append(best)
            return list(zip(keep, keep[1:]))

        def smooth(q):
            """The normal of the shell at a point on it."""
            u, h = (q[0] - nose) * way, ridge((q[0] - nose) * way) - base
            f = min((q[2] - base) / h, .985)
            du, df = at(u + .2, f, side) - at(u - .2, f, side), at(u, f + .015, side) - at(u, max(f - .015, 0), side)
            v = np.cross(du, df)
            return v * np.sign(v[1] * side)
        for c in range(n):
            both = [np.r_[at(cols[c][j], levels[j], side), at(cols[c + 1][j], levels[j], side)] for j in range(len(levels))]
            for i, j in zip(range(len(levels)), range(1, len(levels))) if far else simple(both, .03):
                q = [at(cols[c][i], levels[i], side), at(cols[c + 1][i], levels[i], side),
                     at(cols[c + 1][j], levels[j], side), at(cols[c][j], levels[j], side)]
                p.quad("steel", *q, (0, side, .3), None if far else smooth)
        # The laps between the strips stand proud.
        for u in [] if far else np.arange(a[0] + pitch, b[0] - .3, pitch):
            line = [min(u + a[j] - a[0], b[j]) for j in range(len(levels))]
            w = .06
            for i, j in simple([at(line[k], levels[k], side) for k in range(len(levels))], .05):
                if line[j] + w >= b[j] and line[i] + w >= b[i]:
                    break
                q = [at(line[i] - w, levels[i], side, .035), at(line[i] + w, levels[i], side, .035),
                     at(min(line[j] + w, b[j]), levels[j], side, .035), at(min(line[j], b[j]) - w, levels[j], side, .035)]
                p.quad("seam", *q, (0, side, .3))
        # The edge of the shell at both ends, and its inside back to the end wall.
        for edge, depth, o in ((a, shelter, -1), (b, wall, 1)):
            if far and (o < 0 or small):
                continue
            for i, j in zip(range(len(levels)), range(1, len(levels))):
                f, g = levels[i], levels[j]
                p.quad("steel", at(edge[i], f, side), at(edge[j], g, side), at(edge[j], g, side, -lip), at(edge[i], f, side, -lip), (o * way, 0, .1))
                p.quad("pale", at(edge[i], f, side, -lip), at(edge[j], g, side, -lip), at(depth(g), g, side, -lip), at(depth(f), f, side, -lip), (0, -side, -.3))
    for depth, o in ((shelter, -1), (wall, 1)):
        for f, g in zip(levels, levels[1:]):
            off = 0 if far and (o < 0 or small) else -lip
            p.quad("pale", at(depth(f), f, -1, off), at(depth(f), f, 1, off), at(depth(g), g, 1, off), at(depth(g), g, -1, off), (o * way, 0, 0))
    if not far:   # A capping along the ridge.
        u = cols[:, -1]
        for g, h in zip(u, u[1:]):
            for side in (-1, 1):
                p.quad("seam", at(g, 1, 0) + (0, 0, .12), at(h, 1, 0) + (0, 0, .12), at(h, 1, 0) + (0, side * .2, -.02), at(g, 1, 0) + (0, side * .2, -.02), (0, side * .3, 1))


def port(p, x, y, z, out, r=.72):
    """A round window with a raised ring. out is the axis it faces, as (x, y)."""
    if p.far:
        return
    t = np.arange(12) * np.pi / 6
    side, out = np.array([-out[1], out[0], 0]), np.array([*out, 0])
    put = lambda q, d: [np.array([x, y, z]) + out * d + side * q * r * np.cos(a) + np.array([0, 0, q * r * np.sin(a)]) for a in t]
    a, b = put(1.22, .02), put(1, .12)
    for k in range(12):
        j = (k + 1) % 12
        p.quad("seam", a[k], a[j], b[j], b[k], (a[k] + a[j]) / 2 - (x, y, z))
    p.tris("iron", [[b[0], b[k], b[k + 1]] for k in range(1, 11)], out)


def circle(x, z, r, floor, n=18):
    a0 = np.arcsin((floor - z) / r)
    a = np.linspace(a0, np.pi - a0, n + 1)
    return s.Polygon(zip(x + r * np.cos(a), z + r * np.sin(a)))


ARM = s.Polygon([(22.3, 11.3), (24.8, 11.6), (30.3, 10.35), (38.5, 9.2), (40, 8.6), (39.5, 7.9), (29.7, 5.9), (26.6, 5.9), (24.3, 7.6), (22.6, 9.6)],
                [[(26.3, 9.2), (33.8, 8.35), (32.6, 7.8), (27, 7.2)]])


def gate(p, kind, y0, o, edge):
    """The round arm of a rising gate in its open position, the rocker beside it and the plant housing. o is the side."""
    big = kind == "big"
    x, z, r, d0, d1 = (38.2, -2.7, 12.1, edge - .75, edge) if big else (31.1, -.8, 9.2, 3.7, 4.3)
    shift = 0 if big else -7.7
    disc = circle(x, z, r, BED if big else BED, 5 if p.far else 14)
    if not p.far:
        p.side("iron", disc.intersection(s.box(0, -4, 99, 99)), y0 + o * d0, y0 + o * d1, back=False)
        t = .22 if big else .5
        inner = disc.buffer(-.35)
        heights = [7.3, 5.5, 3.6, 1.7, -.2, -2] if big else [7.2, 5.6, 4, 2.4, .8, -.8, -2.2]
        for h in heights:
            x0, _, x1, _ = s.LineString([(0, h), (99, h)]).intersection(inner).bounds
            if big and h > 7:
                x0, x1 = 32, 44
            p.side("concrete" if h > 2.7 else "green", s.box(x0, h - .17, x1, h + .17), y0 + o * d1, y0 + o * (d1 + t), back=False)
        for q in ((32.1, 38.2, 44.1) if big else (27.4, 31.3, 35)):
            top = s.LineString([(q, 0), (q, 99)]).intersection(inner).bounds[3]
            p.side("concrete", s.box(q - .15, 2.7, q + .15, min(top, 9)), y0 + o * d1, y0 + o * (d1 + t * .85), back=False)
            p.side("green", s.box(q - .15, -2.5, q + .15, 2.7), y0 + o * d1, y0 + o * (d1 + t * .85), back=False)
    arm = ARM if big else affinity.scale(ARM, .72, 1, origin=(22.3, 0))
    a0, a1 = (4.1, 4.8) if big else (2.7, 3.55)
    if not p.far:
        p.side("yellow", arm, y0 + o * a0, y0 + o * a1)
        top = s.LineString([(22.6, 11.25), (24.8, 11.55), (30.3, 10.3), (38, 9.25)] if big else [(22.6, 11.25), (24.1, 11.55), (28, 10.3), (33.4, 9.3)])
        p.side("yellow", top.buffer(.13, cap_style="flat"), y0 + o * (a0 - .15), y0 + o * (a1 + .15))
        hub = s.Point(24.2, 10.5).buffer(.62, quad_segs=3)
        p.side("yellow", hub, y0 + o * a1, y0 + o * (a1 + .12), back=False)
        # Landing stage between the hood and the arm.
        p.box("seam", 26.1, 28.4, y0 + o * (edge - 1.3), y0 + o * (edge - .1), WEST + .2, WEST + .35)
        p.rail([(26.1, y0 + o * (edge - .15)), (28.3, y0 + o * (edge - .15))], WEST + .35, 1.1)
        # The latch gear above the arm, in a rounded yellow casing.
        gx = 44.8 + shift
        case = s.LineString([(gx - 1, 9.55), (gx + 1, 9.55)]).buffer(.85, quad_segs=2)
        g0 = 3.1 if big else 2.6
        p.side("yellow", case, y0 + o * g0, y0 + o * (g0 + 1.5))
        p.side("iron", s.Polygon([(gx - 2, 8.65), (gx + 2.2, 8.65), (gx + 2.2, 7)]), y0 + o * g0, y0 + o * (g0 + 1.6))
    # Corrugated housing with cut corners that hangs over the arm.
    h0, h1 = 46.3 + shift, 57.8 + shift * .95
    face = edge + .1
    if p.far:
        return
    low = s.Polygon([(h0, 7.3), (h0 + 1.2, 6.4), (52 + shift, 6.4), (52 + shift, EAST), (h1, EAST), (h1, 11.05), (h0 + .6, 11.05), (h0, 10.4)])
    p.side("seam", low, y0 + o * 2.4, y0 + o * (face - .1), back=False)
    n = 11
    q = np.linspace(h0 + .05, h1 - .05, 2 * n + 1)
    lo, hi = np.interp(q, [h0, h0 + 1.2, 52 + shift, 52.001 + shift], [7.3, 6.4, 6.4, EAST]), np.interp(q, [h0, h0 + .6], [10.4, 11.05])
    lo[q > 52 + shift] = EAST
    y = y0 + o * np.where(np.arange(2 * n + 1) % 2, face, face - .1)
    for k in range(2 * n):
        bottom = max(lo[k], lo[k + 1]) if abs(lo[k] - lo[k + 1]) > 1 else None
        p.quad("seam", (q[k], y[k], bottom or lo[k]), (q[k + 1], y[k + 1], bottom or lo[k + 1]), (q[k + 1], y[k + 1], hi[k + 1]), (q[k], y[k], hi[k]), (0, o, 0))
    p.rail([(h0 + .8, y0 + o * (face - .5)), (h1 - .2, y0 + o * (face - .5))], 11.05, 2.6)


def body(p, plan, layers, top):
    """Upright concrete with the tide mark. layers is a list of (material, z0, z1)."""
    for name, z0, z1 in layers:
        p.plan(name, plan, z0, z1, top="")
    p.flat("concrete", plan, lambda x, y: (x, y, top), (0, 0, 1))


TIDE = [("concrete", BED, .9), ("green", .9, 2.75), ("concrete", 2.75, 4)]


def pier(p, n):
    far = p.far
    ring = s.Polygon(RINGS[n])
    y0 = (ring.bounds[1] + ring.bounds[3]) / 2
    half = (ring.bounds[3] - ring.bounds[1]) / 2
    x0, _, x1, _ = ring.bounds
    ring = ring.simplify(1.4 if far else .3)
    if n < 3:
        west, rest = ring.intersection(s.box(0, -999, 24, 999)), ring.intersection(s.box(24, -999, 47.6, 999))
        east = ring.intersection(s.box(43.5, -999, 99, 999))
        if far:
            p.plan("green", ring, BED, 2.75, "", True)
            p.plan("concrete", ring, 2.75, WEST)
        else:
            body(p, ring, TIDE + [("concrete", 4, WEST)], WEST)
        if far:
            p.box("concrete", 16.5, 22.3, y0 - 3.2, y0 + 3.2, WEST, TRUSS[0], False)
        else:
            p.plan("concrete", west, WEST, TRUSS[0])
        p.plan("concrete", east, WEST, 11.2)
        p.box("concrete", 24, 43.5, y0 - 1.1, y0 + 1.1, WEST, 11.2, False)
        if not far:
            p.box("concrete", 23.2, 43.5, y0 - 1.4, y0 + 1.4, 10.75, 11.25)
            for side in (-1, 1):
                p.rail([(24, y0 + side * 1.3), (43.3, y0 + side * 1.3)], 11.25)
            p.rail(east.buffer(-.2).simplify(.4).exterior.coords, 11.2)
            for side in (-1, 1):
                for x in np.arange(26, 43, 2.6):
                    p.quad("iron", *[(q, y0 + side * 1.14, z) for q, z in ((x, 8.2), (x + 1.4, 8.2), (x + 1.4, 10.2), (x, 10.2))], (0, side, 0))
        return
    kinds = SIDES[n]
    # Where the upper block starts on each side, and how far in the recess for the gate arm goes.
    start = {"big": 52, "small": 43, "fall": 47.6}
    deep = {"big": 4, "small": 2.6, "fall": 3.05}
    if far:
        x = min(start[k] for k in kinds)
        p.plan("green", ring, BED, 2.75, "", True)
        p.plan("concrete", ring.intersection(s.box(-9, -999, x, 999)), 2.75, WEST)
        p.plan("concrete", ring.intersection(s.box(x, -999, 99, 999)), 2.75, EAST)
    else:
        cut, upper = [], []
        for side, kind in zip((-1, 1), kinds):
            y = sorted((y0 + side * deep[kind], y0 + side * 99))
            cut.append(s.box(26.05 if kind != "fall" else HOUSE[1] + .6, y[0], start[kind], y[1]))
            y = sorted((y0, y0 + side * 99))
            upper.append(ring.intersection(s.box(start[kind], y[0], 99, y[1])))
        shape, upper = ring.difference(s.union_all(cut)), s.union_all(upper).buffer(0)
        body(p, shape, TIDE, 4)
        inner = shape.buffer(-.14, join_style="mitre")
        p.plan("iron", inner, 4, 4.2, "")
        p.flat("concrete", shape, lambda x, y: (x, y, 4.2), (0, 0, -1))
        p.plan("concrete", shape, 4.2, WEST)
        p.plan("concrete", upper, WEST, EAST)
        # Deck rails, the ladder in its slot and the number plates, left blank.
        east = s.Polygon(RINGS[n]).buffer(-.25).exterior.intersection(s.box(x1 - 9.5, -999, 99, 999))
        west = s.Polygon(RINGS[n]).buffer(-.25).exterior.intersection(s.box(-9, -999, x0 + 5, 999))
        for line, z in ((s.line_merge(east).simplify(.6), EAST), (s.line_merge(west).simplify(.6), WEST)):
            p.rail(max(s.get_parts(line), key=lambda q: q.length).coords, z)
        for side in (-1, 1):
            edge = lambda x: y0 + side * abs(max((q[1] - y0) * side for q in ring.intersection(s.LineString([(x, -999), (x, 999)])).coords))
            for x, top in ((x1 - 4.9, EAST), (x0 + 4.9, WEST)):
                y = edge(x) + side * .02
                q = edge(x + .5) + side * .02
                p.quad("iron", (x, y, -3), (x + .5, q, -3), (x + .5, q, top - .1), (x, y, top - .1), (0, side, 0))
                for z in np.arange(.4, top - .3, .9):
                    p.quad("seam", (x, y + side * .05, z), (x + .5, q + side * .05, z), (x + .5, q + side * .05, z + .12), (x, y + side * .05, z + .12), (0, side, 0))
            x = x1 - 2.6
            p.quad("pale", (x - .4, edge(x - .4) + side * .06, 6.9), (x + .4, edge(x + .4) + side * .06, 6.9),
                   (x + .4, edge(x + .4) + side * .06, 7.75), (x - .4, edge(x - .4) + side * .06, 7.75), (0, side, 0))
            if n in (5, 6, 7) and side < 0:   # Rubbing strips on the south faces.
                for z in (6.9, 5.8, 4.55):
                    p.box("red", 52.6, 57, y0 - half - .12, y0 - half + .3, z, z + .28)
            if n == 8 and side < 0:           # Tide board.
                p.box("pale", x1 - 4.1, x1 - 3.6, edge(x1 - 3.6) - .12, edge(x1 - 4.1) + .2, -1, 4.8)
    # The gallery between the hoods, with its row of openings.
    end = x1 - 10.9
    if far:
        for side in (-1, 1):
            p.quad("concrete", *[(x, y0 + side * 2.6, z) for x, z in ((18.4, WEST), (end, WEST), (end, SPINE), (18.4, SPINE))], (0, side, 0))
        p.quad("concrete", (18.4, y0 - 2.6, SPINE), (end, y0 - 2.6, SPINE), (end, y0 + 2.6, SPINE), (18.4, y0 + 2.6, SPINE), (0, 0, 1))
    else:
        p.box("concrete", 18.4, end, y0 - 2.45, y0 + 2.45, 4, SPINE - .6, False)
        p.box("concrete", 18.4, end, y0 - 2.8, y0 + 2.8, SPINE - .6, SPINE)
        for side in (-1, 1):
            for x in np.arange(27.2, end - 1.5, 1.45):
                p.quad("iron", *[(q, y0 + side * 2.49, z) for q, z in ((x, 8.2), (x + .8, 8.2), (x + .8, 10.4), (x, 10.4))], (0, side, 0))
            p.rail([(20, y0 + side * 2.7), (end, y0 + side * 2.7)], SPINE, 4, (1.1,))
    low = n in (3, 9)
    width = (half - .15 if low else 5.25) / 5.2
    cuts = [22.2 if low and k == "fall" else 99 for k in kinds]
    prow = (lambda f: PROW(f) + 2.75) if low else PROW
    hood(p, RIDGE_LOW if low else RIDGE, big_arch, prow, MOUTH, WEST, (y0, 1, 0, width), .9, cuts, lambda f: 18.3)
    hood(p, RIDGE_SMALL, small_arch, PROW_SMALL, MOUTH_SMALL, EAST, (y0, -1, x1, 1), .75, wall=lambda f: 9.6 if not far else MOUTH_SMALL(f), small=True)
    if not far:
        for side, kind in zip((-1, 1), kinds):
            if kind != "fall":
                port(p, 23.4, y0 + side * 5.2 * width, 8.25, (0, side), .8)
        def panel(z):
            """Where the wall behind the prow stands."""
            f = (z - WEST) / ((15.2 if low else 16.85) - WEST)
            return prow(f) + .4 + .8 * f
        port(p, panel(13.2 if low else 14.8) - .12, y0, 13 if low else 14.6, (-1, 0), .75)
        port(p, x1 - 5.45, y0 + .55, 12.4, (1, 0), .6)
        z = 11.7 if low else 12.3
        p.box("seam", panel(z + .5) - .05, 9, y0 - 1.1, y0 + 1.1, z - .5, z + .5)
        p.box("seam", x1 - 6.5, x1 - 5.4, y0 - 1.45, y0 - .55, 12, 12.6)
        # The upper part of the mouth is a grey louvre. A blue door and dark openings are below.
        top = 18.6 if low else 21
        p.box("steel", 18, 18.4, y0 - 1.3, y0 + 1.3, top - 3, top + (.7 if low else 1.2))
        p.box("iron", 18, 18.4, y0 - 3.9 * width, y0 - 2.8 * width, SPINE, SPINE + 2.2, False)
        p.box("iron", 18, 18.4, y0 - 1.6, y0 + 1.8, SPINE, SPINE + 2.6, False)
        p.box("seam", x1 - 9.5, x1 - 9.7, y0 - 2, y0 + 2, 16, 16.15)
    # The control cabin in the mouth: rounded concrete on two posts.
    drop = -2 if low else 0
    z0, z1, w = 14.5 + drop, 18 + drop, 3 if not low else 2.6
    core = s.box(18.2, y0 - w, 23, y0 + w)
    if far:
        p.plan("concrete", core, z0, z1, low=True)
    else:
        shape = core.buffer(-1).buffer(1, quad_segs=2)
        rings = [(shape.buffer(-.9), z0), (shape.buffer(-.12), z0 + .55), (shape.buffer(-.12), z1 - .95), (shape.buffer(.1), z1 - .75), (shape.buffer(.1), z1 - .25), (shape.buffer(-.5), z1)]
        base = np.array(shape.exterior.coords)[:-1]
        c = np.array([20.6, y0])
        scale = lambda q: 1 + q / np.abs(base - c).max(0)
        loops = [np.c_[c + (base - c) * scale(q), np.full(len(base), z)] for q, z in
                 ((-.9, z0), (-.12, z0 + .55), (-.12, z1 - .95), (.12, z1 - .75), (.12, z1 - .3), (-.4, z1))]
        for a, b in zip(loops, loops[1:]):
            for i in range(len(base)):
                j = (i + 1) % len(base)
                out = np.append((a[i][:2] + a[j][:2]) / 2 - c, 0)
                p.quad("concrete", a[i], a[j], b[j], b[i], out)
        for a, o in ((loops[0], -1), (loops[-1], 1)):
            p.tris("concrete", [[a[0], a[i], a[i + 1]] for i in range(1, len(a) - 1)], (0, 0, o))
        for side in (-1, 1):
            p.box("iron", 22.4, 22.98, y0 + side * (w - 1.75), y0 + side * (w - .55), z0 + .85, z1 - 1.05, False)
            p.box("iron", 20.2, 21.8, y0 + side * (w - .4), y0 + side * (w - .02), z0 + .85, z1 - 1.05, False)
            p.box("red", 21.6, 22, y0 + side * (w - .9), y0 + side * (w - .5), SPINE - .1, z0 + .3, False)
        p.rail([(18.9, y0 - w + .3), (22.7, y0 - w + .3), (22.7, y0 + w - .3), (18.9, y0 + w - .3)], z1, 1.9)
        # Jib crane under the cabin.
        jib = -1 if not low or kinds[0] != "fall" else 1
        p.box("yellow", 22.3, 22.75, y0 + jib * 2.75, y0 + jib * 2.35, SPINE, 13.9, False)
        p.box("yellow", 22.3, 29.8 if not low else 28, y0 + jib * 2.85, y0 + jib * 2.25, 13.6, 14.3)
    # Hydraulic crane folded along the gallery.
    q = 48.6 if not low else 38
    if far:
        p.box("yellow", q - 8.5, q + 2.2, y0 - .4, y0 + .4, 13.5, 14.6, False)
    else:
        p.box("yellow", q - .6, q + .6, y0 - .6, y0 + .6, SPINE, 12.6, False)
        p.box("yellow", q - .9, q + 1, y0 - .8, y0 + .8, 12.5, 14.2)
        p.box("yellow", q + .9, q + 2.3, y0 - .95, y0 + .95, 12.5, 14.6)
        p.box("seam", q - .7, q + .5, y0 - 1.1, y0 - .75, 13, 14.3)
        boom = s.Polygon([(q + .6, 14.1), (q + .6, 14.75), (q - 8.2, 14.6), (q - 8.8, 13.2), (q - 8.2, 13), (q - 7.8, 13.9)])
        p.side("yellow", boom, y0 - .3, y0 + .3)
        p.bar("yellow", (q - 6.5, y0, 15), (q + .2, y0, 15.05), .26)
        p.bar("yellow", (q - .8, y0, 12.9), (q - 4.6, y0, 13.8), .28)
        p.side("yellow", s.box(q - 5.2, 13.1, q - 3.9, 14), y0 - .45, y0 + .45)
        # Signal lights on a stage at each end.
        for x, z, o, reach in ((x0 + 2.2, 7.2, -1, 3.6 if not low else 2.9), (x1 - 2.4, 8.95, 1, 2.6)):
            p.box("iron", x - 1.1, x + 1.1, y0 - reach, y0 + reach, z, z + .18)
            for y, r in ((-reach + .85, .8), (0, .8), (reach - .85, .8)):
                p.box("iron", x + o * .1 - .2, x + o * .1 + .2, y0 + y - r * .85, y0 + y + r * .85, z + .1, z + 1.95, False)
                if y:   # The red stop lights.
                    for h in (.75, 1.45):
                        p.quad("red", *[(x + o * .33, y0 + y + q * r * .7, z + h + e) for q, e in ((-1, 0), (1, 0), (1, .2), (-1, .2))], (o, 0, 0))
            for y in (-reach + .6, reach - .6):
                p.box("seam", x - .12, x + .12, y0 + y - .12, y0 + y + .12, WEST if o < 0 else EAST, z, False)
            p.rail([(x - o * 1, y0 - reach), (x + o * 1, y0 - reach), (x + o * 1, y0 + reach), (x - o * 1, y0 + reach)], z + .18, 1.8)
            p.box("red", x - .3, x + .3, y0 - 1.9, y0 - 1, (WEST if o < 0 else EAST) + .1, (WEST if o < 0 else EAST) + 1, False)
    for side, kind in zip((-1, 1), kinds):
        if kind != "fall":
            gate(p, kind, y0, side, half)
            continue
        # The low rounded housing under the access bridge, and the pivot of the falling gate.
        out = y0 + side * (half - .15)
        roof = [(y0 + side * 2.4, WEST), (out, WEST), (out, 6.2), (out - side * .5, 6.9), (y0 + side * 2.4, 7.1)]
        p.rim("pale", s.Polygon(roof), lambda y, z: (HOUSE[0], y, z), lambda y, z: (HOUSE[1], y, z))
        for x, o in ((HOUSE[0], -1), (HOUSE[1], 1)):
            p.flat("pale", s.Polygon(roof), lambda y, z: (x, y, z), (o, 0, 0))
        if not far:
            for x in np.arange(26, 34, 2.2):
                p.box("concrete", x, x + .3, out, out + side * .45, -4, 4.2)
            p.side("iron", s.Polygon([(FALL + x, z) for x, z in ((-3.7, 6.8), (3.8, 6.8), (1.3, 1.5), (-1.1, 1.5))]), y0 + side * 3.1, y0 + side * (half - .3))
    if far:   # The housings of both sides as one block.
        big = "big" in kinds
        shape = circle(38.2, -2.7, 12.1, 4.6, 5) if big else circle(31.1, -.8, 9.2, 4.6, 4)
        p.side("iron", shape, y0 - (half - .3 if kinds[0] == "big" else 3.5), y0 + (half - .3 if kinds[1] == "big" else 3.5))
        p.box("yellow", 22.5, 31, y0 - (4.8 if kinds[0] == "big" else 3.4), y0 + (4.8 if kinds[1] == "big" else 3.4), 9.4, 11.3, False)
        a = [46.3 if k == "big" else 38.6 for k in kinds if k != "fall"]
        p.box("seam", min(a), 57.8 if "big" in kinds else 51, y0 - (half - .3 if kinds[0] != "fall" else 2.4), y0 + (half - .3 if kinds[1] != "fall" else 2.4), WEST - .1, 11.05, False)


def falling_gate(p, y0, y1):
    """Held above the water between two piers: a half drum with a flat face down. It is dark, as in 26."""
    a = np.linspace(0, np.pi, 9)
    if p.far:
        a = a[[1, 3, 5, 7]]
    base = 6.6 if p.far else 7.05
    top = s.Polygon([(FALL - 4.7, base), (FALL + 4.7, base), *zip(FALL + 4.9 * np.cos(a), 7.3 + (CROWN - 7.3) * np.sin(a))])
    ends = (y0, y1)
    p.rim("iron", top, lambda x, z: (x, y0, z), lambda x, z: (x, y1, z))
    for y, o in () if p.far else zip(ends, (-1, 1)):
        p.flat("iron", top, lambda x, z: (x, y, z), (0, o, 0))
    if not p.far:
        p.box("yellow", FALL - 4.9, FALL + 4.9, y0, y1, 6.6, 7.05)
        for y in np.linspace(y0, y1, 5)[1:-1]:
            line = np.c_[FALL + 4.96 * np.cos(a), 7.3 + (CROWN - 7.23) * np.sin(a)]
            for q, r in zip(line, line[1:]):
                p.quad("seam", (q[0], y - .1, q[1]), (r[0], y - .1, r[1]), (r[0], y + .1, r[1]), (q[0], y + .1, q[1]), ((q[0] + r[0]) / 2 - FALL, 0, (q[1] + r[1]) / 2 - 7))
        for x in (FALL - 3.1, FALL, FALL + 3.1):
            p.box("concrete", x - .3, x + .3, y0, y1, 6.35, 6.6)


def bridge(p, x, y0, y1):
    """A closed service bridge: pale cladding behind red steel triangles, with a railed walk on the roof."""
    z0, z1 = TRUSS
    w = 2.6
    if p.far:
        p.plan("pale", s.box(x - w, y0, x + w, y1), z0, z1 - .5, "", True)
        p.box("red", x - w - .25, x + w + .25, y0, y1, z1 - .5, z1, False)
        return
    p.box("pale", x - w + .3, x + w - .3, y0 + .2, y1 - .2, z0 + .5, z1 - .4)
    p.box("concrete", x - w, x + w, y0, y1, z1 - .15, z1)
    n = round((y1 - y0) / 4.5)
    y = np.linspace(y0, y1, 2 * n + 1)
    for o in (-1, 1):
        e = x + o * (w - .02)
        for z in (z0 + .2, z1 - .35):
            p.box("red", e - .2, e + .2, y0, y1, z - .2, z + .2)
        for k in range(2 * n):
            a, b = (z0 + .3, z1 - .5) if k % 2 == 0 else (z1 - .5, z0 + .3)
            p.bar("red", (e, y[k], a), (e, y[k + 1], b), .3, .26)
        for q in (y0 + .2, y1 - .2):
            p.box("red", e - .2, e + .2, q - .2, q + .2, z0, z1)
        p.rail([(e, y0), (e, y1)], z1, 5)
    for q in (y0, y1):    # Both ends of the roof walk are shut.
        p.box("seam", x - w, x + w, q - .06, q + .06, z1, z1 + 1.5)
    for q in np.arange(y0 + 2.2, y1, 4.5):
        p.box("iron", x - w, x + w, q - .15, q + .15, z0 + .1, z0 + .5)


def build(far):
    p = Part(far)
    for n in RINGS:
        pier(p, n)
    for y in ((118.05, 150.4), (155.25, 188.75), (193.8, 228.3), (-294.6, -261.7)):
        falling_gate(p, *y)
    bridge(p, 19.4, 117.9, 228.6)
    bridge(p, 20.6, -297.6, -261.4)
    # Bearings at the banks. A path goes through the southern one. The bridge at the northern one runs on as a ramp.
    for y0, y1 in ((-301, -297.6), (-307.6, -305.6)):
        p.plan("concrete", s.box(17.5, y0, 23.7, y1), BED, 10.2, "")
    p.box("concrete", 17.5, 23.7, -307.6, -297.6, 10.2, TRUSS[1])
    ramp = [(228.6, 11.15), (239, 10.4), (251, 9.2), (261, 8.4), (279, 6.95)][::2 if far else 1]
    side = s.Polygon([(228.6, 3), *ramp, (279, 3)])
    p.rim("concrete", side, lambda y, z: (17.8, y, z), lambda y, z: (23.2, y, z))
    for x, o in ((17.8, -1), (23.2, 1)):
        p.flat("concrete", side, lambda y, z: (x, y, z), (o, 0, 0))
        for (a, h), (b, k) in [] if far else zip(ramp, ramp[1:]):
            q = x - o * .15
            p.box("seam", q - .06, q + .06, a, a + .12, h - .1, h + 1.1, False)
            for z in (.55, 1.1):
                p.bar("seam", (q, a, h + z), (q, b, k + z))
    p.box("concrete", 23.4, 28.4, 231, 236, 3, 14.4, False)
    p.box("concrete", 16.8, 22, 226.6, 229.6, BED, TRUSS[0], False)
    p.box("concrete", FALL - 5.3, FALL + 5.3, -296.4, -294.6, BED, 8, False)
    p.box("concrete", FALL - 5.3, FALL + 5.3, 228.3, 230, BED, 8, False)
    c, t = np.cos(TURN), np.sin(TURN)
    dx, dy = START[0] - ORIGIN[0], START[1] - ORIGIN[1]
    for name, parts in p.m.tris.items():
        if parts:
            v = np.concatenate(parts)
            x, y = v[..., 0], -v[..., 2]
            p.m.tris[name] = [np.stack([x * c - y * t + dx, v[..., 1], -(x * t + y * c + dy)], -1)]
    turn = np.array([[c, 0, -t], [0, 1, 0], [t, 0, c]])
    normals = np.concatenate(p.normals) @ turn
    path = Path(__file__)
    path = path.with_name(path.stem + ("-far" if far else "") + ".glb")
    p.m.save(path)
    if not far:
        shade(path, np.concatenate(p.m.tris["steel"]), normals)


def shade(path, corners, normals):
    """Give the steel, which is the first material, its normals. kit.py writes flat faces only."""
    raw = path.read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    doc, blob = json.loads(raw[20:20 + size]), raw[28 + size:]
    both = np.c_[corners.reshape(-1, 3).round(3), normals.reshape(-1, 3).round(2)].astype("<f4")
    unique, index = np.unique(both, axis=0, return_inverse=True)
    part, count = doc["meshes"][0]["primitives"][0], len(unique)
    parts = [unique[:, :3].tobytes(), unique[:, 3:].tobytes(), index.reshape(-1).astype("<u2").tobytes()]
    # Replace the first two views with these three, and move the others along.
    old = [doc["bufferViews"][k] for k in range(2)]
    start = old[1]["byteOffset"] + old[1]["byteLength"]
    start += -start % 4
    head, views = b"", []
    for k, data in enumerate(parts):
        views.append({"buffer": 0, "byteOffset": len(head), "byteLength": len(data), "target": 34963 if k == 2 else 34962})
        head += data + b"\0" * (-len(data) % 4)
    rest = doc["bufferViews"][2:]
    for view in rest:
        view["byteOffset"] += len(head) - start
    doc["bufferViews"] = views[:1] + views[2:] + rest + views[1:2]
    doc["accessors"][0].update(count=count, min=unique[:, :3].min(0).tolist(), max=unique[:, :3].max(0).tolist())
    doc["accessors"][1].update(count=len(index.reshape(-1)), componentType=5123)
    doc["accessors"].append({"bufferView": len(doc["bufferViews"]) - 1, "componentType": 5126, "count": count, "type": "VEC3"})
    part["attributes"]["NORMAL"] = len(doc["accessors"]) - 1
    blob = head + blob[start:]
    doc["buffers"][0]["byteLength"] = len(blob)
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    path.write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A) + text
                     + struct.pack("<II", len(blob), 0x004E4942) + blob)


build(False)
build(True)
