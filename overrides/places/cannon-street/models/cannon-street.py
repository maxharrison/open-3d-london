"""Cannon Street station: the office block over the entrance, the white offices over Upper Thames Street, and the old brick
walls towards the river with a roof garden on them. OSM way/140208745 and its parts, from E532591 N180780, give all plans.
Plans here run along the tracks: x goes across them to the east and y to Cannon Street in the north. Heights are metres
above sea level.

The 1 m survey gives the roofs: 51.2 on the block in the north, 46.1 and 53.8 on the white offices, 30.6 in the garden.
OSM gives the tracks, the platforms, the steps and the ways through at street level. Photos 08 and 09 show the entrance with
the first floor of its steel frame, 00, 01 and 05 to 07 the curved end towards the river, 03 to 05 the brick walls, 04 and 11
the garden, 13 the platforms. No photo shows the front above its first floor, the sides of the northern block, or the inside
of the hall, so those are guessed. The two towers and the bridge are models of their own."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

MATERIALS = {"glass": (0x45545D, 0, .08), "white": (0xD3D5D2, .1, .55), "steel": (0x767877, .2, .55), "brick": (0x9A7C5F, 0, .86),
             "stone": (0xA9A498, 0, .8), "dark": (0x363B3E, .2, .6), "green": (0x43602B, 0, .95), "ballast": (0x70665F, 0, .94)}
GROUND = 5.87                                  # The map puts y = 0 here
DEEP = 1.5                                     # All walls reach down to this
BED, FLOOR = 13.68, 14.9                       # As on the bridge
PLAZA = 12.9                                   # The paving behind the steps in Cannon Street
SOFFIT, CEILING = 20.4, 19.2                   # Under the northern block, and over the platforms
ROOF, WHITE, BAR, GARDEN = 51.2, 46.1, 53.8, 30.6


class Shape(Model):
    """Shapes on planes across the x axis or the y axis. A flat shape there is a list of (along, height)."""
    def tri(self, name, points, want):
        v = np.asarray(points, float)
        n = np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0])
        v[n @ np.asarray(want, float) < 0] = v[n @ np.asarray(want, float) < 0][:, ::-1]
        self.add(name, v)

    def quad(self, name, a, b, c, d, want):
        """Four points (x, y, height). want is the way out as (x, y, up)."""
        q = [(p[0], p[2], -p[1]) for p in (a, b, c, d)]
        self.tri(name, [[q[0], q[1], q[2]], [q[0], q[2], q[3]]], (want[0], want[2], -want[1]))

    @staticmethod
    def to(axis, at, points):
        p = np.asarray(points, float)
        k = np.full(p.shape[:-1], at)
        return np.stack([k, p[..., 1], -p[..., 0]] if axis == "x" else [p[..., 0], p[..., 1], -k], -1)

    def flat(self, name, axis, at, shape, look):
        """A flat shape that looks along the axis (1) or against it (-1)."""
        shape = shape if hasattr(shape, "geom_type") else s.Polygon(shape)
        for part in s.get_parts(shape):
            if part.geom_type != "Polygon" or part.area < 1e-4:
                continue
            t = [np.asarray(q.exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(part))]
            self.tri(name, self.to(axis, at, t), (look, 0, 0) if axis == "x" else (0, 0, -look))

    def rim(self, name, axis, lo, hi, shape, rings="all"):
        """The edges of a shape between two planes, facing away from its solid part."""
        shape = shape if hasattr(shape, "geom_type") else s.Polygon(shape)
        for part in s.get_parts(shape):
            part = s.geometry.polygon.orient(part)
            for ring in {"all": [part.exterior, *part.interiors], "holes": part.interiors}[rings]:
                c = np.asarray(ring.coords)
                for p, q in zip(c, c[1:]):
                    n = (q[1]-p[1], p[0]-q[0])
                    if np.hypot(*n) < 1e-6:
                        continue
                    v = [self.to(axis, k, w) for k, w in ((lo, p), (hi, p), (hi, q), (lo, q))]
                    self.tri(name, [[v[0], v[1], v[2]], [v[0], v[2], v[3]]], (0, n[1], -n[0]) if axis == "x" else (n[0], n[1], 0))

    def plate(self, name, axis, lo, hi, shape, ends=(-1, 1), edge=None):
        """A shape with a thickness."""
        for look, at in ((-1, lo), (1, hi)):
            if look in ends:
                self.flat(name, axis, at, shape, look)
        self.rim(edge or name, axis, lo, hi, shape)

    def wall(self, name, axis, at, look, shape, holes=(), deep=.3, pane="glass"):
        """A wall with openings. Each has sides of a certain depth and glass behind them, or stays open without a pane."""
        shape = shape if hasattr(shape, "geom_type") else s.Polygon(shape)
        cut = shape.difference(s.union_all(list(holes))) if len(holes) else shape
        self.flat(name, axis, at, cut, look)
        back = at - look*deep
        for hole in holes:
            hole = hole.intersection(shape)
            if hole.is_empty:
                continue
            frame = hole.buffer(1, join_style="mitre").difference(hole)
            self.rim(name, axis, *sorted((back, at)), frame, "holes")
            if pane:
                self.flat(pane, axis, back, hole, look)

    def slab(self, name, ring, lo, hi, top=None, under=False):
        """An upright block over a plan."""
        self.prism(name, ring, lo, hi, top)
        if under:
            for q in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring))):
                self.tri(name, [[(x, lo, -y) for x, y in np.asarray(q.exterior.coords)[:3]]], (0, -1, 0))

    def level(self, name, shape, h, up=1):
        """A flat floor or ceiling."""
        shape = shape if hasattr(shape, "geom_type") else s.Polygon(shape)
        for q in s.get_parts(s.constrained_delaunay_triangles(shape)):
            self.tri(name, [[(x, h, -y) for x, y in np.asarray(q.exterior.coords)[:3]]], (0, up, 0))

    def turned(self, name, x, y, rings, n=12, a0=0, a1=2*np.pi):
        """A round body from rings of (radius, height)."""
        t = np.linspace(a0, a1, n+1)
        rows = [[(x + r*np.cos(a), y + r*np.sin(a), h) for a in t] for r, h in rings]
        for (r0, h0), (r1, h1), low, high in zip(rings, rings[1:], rows, rows[1:]):
            for k in range(n):
                m = (t[k]+t[k+1])/2
                way = (np.cos(m)*(h1-h0), np.sin(m)*(h1-h0), r0-r1)
                if r1 > 1e-6 and r0 > 1e-6:
                    self.quad(name, low[k], low[k+1], high[k+1], high[k], way)
                else:
                    three = (low[k], low[k+1], high[k]) if r1 < 1e-6 else (low[k], high[k+1], high[k])
                    self.tri(name, [[(p[0], p[2], -p[1]) for p in three]], (way[0], way[2], -way[1]))

    def bar(self, name, a, b, width, depth, out=(0, 0, 1)):
        self.beam(name, (a[0], a[2], -a[1]), (b[0], b[2], -b[1]), width, depth, (out[0], out[2], -out[1]))


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def hole(c, half, h0, h1, arch=0):
    """The outline of a window. arch is the number of straight pieces in its round head."""
    if not arch:
        return s.box(c-half, h0, c+half, h1)
    t = np.linspace(0, np.pi, arch+1)
    return s.Polygon([(c-half, h0), (c+half, h0), *zip(c + half*np.cos(t), h1-half + half*np.sin(t))])


def even(lo, hi, pitch):
    """The middles of evenly spaced bays."""
    n = max(1, round((hi-lo)/pitch))
    return [lo + (k+.5)*(hi-lo)/n for k in range(n)]


def band(m, name, axis, at, look, lo, hi, h0, h1, out, sides=True):
    """A straight moulding on a wall."""
    a, b = sorted((at, at + look*out))
    shape = s.box(lo, h0, hi, h1)
    m.flat(name, axis, at + look*out, shape, look)
    if sides:
        m.rim(name, axis, a, b, shape)
    else:                                      # Only its top and its underside
        for h, up in ((h1, 1), (h0, -1))[:1 if m.far else 2]:
            p = [(a, lo), (b, lo), (b, hi), (a, hi)] if axis == "x" else [(lo, a), (hi, a), (hi, b), (lo, b)]
            m.quad(name, *[(*q, h) for q in p], (0, 0, up))


def ribbon(m, p, q, lo, hi, look, first=None, step=4.1, tall=1.75, name="white", post=3.2):
    """An upright wall from p to q with a long band of glass on each floor. look is a point (x, y) far outside."""
    p, q = np.array(p, float), np.array(q, float)
    size = np.hypot(*(q-p))
    along = (q-p)/size
    out = np.array([along[1], -along[0]])
    out *= np.sign(np.dot(out, np.array(look) - (p+q)/2))
    at = lambda t, h, d=0: (*(p + along*t + out*d), h)
    def quad(name, a, b, h0, h1, d):
        m.quad(name, at(a, h0, d), at(b, h0, d), at(b, h1, d), at(a, h1, d), (*out, 0))
    levels = np.arange(lo+1.2 if first is None else first, hi-tall-.4, step)
    if m.far:
        quad(name, 0, size, lo, hi, 0)
        for h in levels:
            quad("glass", .4, size-.4, h, h+tall, .1)
        return
    edges = [lo, *[x for h in levels for x in (h, h+tall)], hi]
    for a, b in zip(edges[::2], edges[1::2]):
        quad(name, 0, size, a, b, 0)
    for h in levels:
        quad("glass", 0, size, h, h+tall, -.3)
        for y, up in ((h, 1), (h+tall, -1)):
            m.quad(name, at(0, y), at(size, y), at(size, y, -.3), at(0, y, -.3), (0, 0, up))
        for t in even(0, size, post):
            quad("dark", t-.05, t+.05, h, h+tall, -.24)


# The tracks. OSM gives the middle of each at the bridge and at the buffer stops.
SOUTH = -131.45
TRACKS = [(11.75, 14.1, 74.3), (8.3, 11.5, 74.3), (.85, 3.3, 74.5), (-2.65, .8, 74.5), (-10.05, -8.5, 60.9), (-13.35, -11.4, 60.8), (-21.87, -20.5, 60.6)]
PITS = [(1, 0), (3, 2), (5, 4), (6, 6)]        # Tracks that lie in one bed
SIDE = 1.62
WALL_W, WALL_E = -24.6, 20.4                   # The hall between its walls
# Ways through at street level, as (from y, to y, height).
STEELYARD, THAMES, DRIVE = (-122, -118, 8.4), (-7.2, 16.5, 12.2), (83.6, 89.4, 13.2)
SIDE_DOOR = (90.9, 94.1)                       # The entrance from Dowgate Hill, with its steps


def track(k, y):
    a, b, end = TRACKS[k]
    return float(np.interp(y, (SOUTH, end), (a, b)))


def pit(low, high):
    end = max(TRACKS[k][2] for k in (low, high)) + 2
    return s.Polygon([(track(low, SOUTH)-SIDE, SOUTH), (track(high, SOUTH)+SIDE, SOUTH), (track(high, end)+SIDE, end), (track(low, end)-SIDE, end)])


def platforms(m):
    """The floor of the hall, the track beds and the concourse."""
    far = m.far
    deck = s.union_all([s.box(-24.85, SOUTH, 22.15, -122.6), s.box(-31.9, -122.6, 29.7, 37.4), s.box(-31.3, 37.4, 36.8, 100.2)])
    pits = s.union_all([pit(*p) for p in PITS])
    stairs = s.box(-31.3, SIDE_DOOR[0], -13.1, SIDE_DOOR[1])
    m.level("stone", s.set_precision(deck.difference(pits).difference(stairs), .001), FLOOR)
    for part in s.get_parts(pits):
        m.level("ballast", part, BED)
        c = np.asarray(s.geometry.polygon.orient(part).exterior.coords)
        for p, q in zip(c, c[1:]):
            if min(p[1], q[1]) > SOUTH+.1 or max(p[1], q[1]) > SOUTH+.1:
                m.quad("ballast", (*p, BED), (*q, BED), (*q, FLOOR), (*p, FLOOR), (p[1]-q[1], q[0]-p[0], 0))
    m.flat("ballast", "y", SOUTH, s.box(-24.85, 8, 22.15, FLOOR).difference(s.union_all([s.box(track(a, SOUTH)-SIDE, BED, track(b, SOUTH)+SIDE, 99) for a, b in PITS])), -1)
    # Steps up from Dowgate Hill.
    y0, y1 = SIDE_DOOR
    for y, look in ((y0, 1), (y1, -1)):
        m.flat("white", "y", y, s.box(-31.3, 8, -13.1, FLOOR), look)
    m.level("stone", box(-31.3, y0, -22.8, y1), 9.35)
    if far:
        m.quad("stone", (-22.8, y0, 9.35), (-22.8, y1, 9.35), (-13.1, y1, FLOOR), (-13.1, y0, FLOOR), (-1, 0, 1))
        return
    steps(m, "x", -22.8, -13.1, y0, y1, 9.35, FLOOR, 32)
    for k, (_, _, end) in enumerate(TRACKS):
        a, b = track(k, SOUTH), track(k, end-.5)
        for d in (-.72, .72):
            m.bar("white", (a+d, SOUTH, BED+.1), (b+d, end-.5, BED+.1), .11, .17)
        for y in np.arange(SOUTH+.5, end-.6, 1.5):
            x = track(k, y)
            m.level("dark", box(x-1.25, y-.14, x+1.25, y+.14), BED+.03)
        x = track(k, end)
        for d in (-.85, .85):
            m.slab("dark", box(x+d-.12, end-.15, x+d+.12, end+.15), BED, BED+1.35)
        m.slab("white", box(x-1.2, end-.35, x+1.2, end-.15), BED+.75, BED+1.2)
    for low, high in PITS:                     # Pale edges
        for k, sign in ((low, -1), (high, 1)):
            end = TRACKS[k][2]
            a, b = (track(k, y) + sign*SIDE for y in (SOUTH, end))
            m.quad("white", (a, SOUTH, FLOOR+.02), (b, end, FLOOR+.02), (b+sign*.35, end, FLOOR+.02), (a+sign*.35, SOUTH, FLOOR+.02), (0, 0, 1))
    for x in np.arange(-17, 18, 2.05):         # Ticket gates
        m.slab("steel", box(x-.14, 78.6, x+.14, 80.4), FLOOR, FLOOR+1.05)


def steps(m, axis, a, b, c0, c1, low, high, n):
    """A flight that rises from a to b along the axis, between c0 and c1."""
    for k in range(n):
        p, q = a+(b-a)*k/n, a+(b-a)*(k+1)/n
        h0, h1 = low+(high-low)*k/n, low+(high-low)*(k+1)/n
        way = np.sign(a-b)
        if axis == "x":
            m.quad("stone", (p, c0, h0), (p, c1, h0), (p, c1, h1), (p, c0, h1), (way, 0, 0))
            m.level("stone", box(min(p, q), c0, max(p, q), c1), h1)
        else:
            m.quad("stone", (c0, p, h0), (c1, p, h0), (c1, p, h1), (c0, p, h1), (0, way, 0))
            m.level("stone", box(c0, min(p, q), c1, max(p, q)), h1)


def hall(m):
    """The inside: walls, a pale ceiling with lights, and round columns on the platforms."""
    far = m.far
    top = CEILING
    m.level("white", s.box(WALL_W, SOUTH+.5, WALL_E, 37.4).union(s.box(-24.85, SOUTH+.5, 22.15, -122.6)), top, -1)
    m.level("white", box(WALL_W, 37.4, 21.2, 100.2), SOFFIT, -1)
    m.flat("white", "y", 37.4, s.box(WALL_W, top, 21.2, SOFFIT), 1)
    door = s.box(SIDE_DOOR[0], 8, SIDE_DOOR[1], 17.8)
    m.flat("white", "x", WALL_W, s.box(-122.6, FLOOR, 100.2, SOFFIT).difference(door), 1)
    m.flat("white", "x", WALL_E, s.box(-122.6, FLOOR, 75, SOFFIT), -1)
    m.flat("white", "y", 75, s.box(WALL_E, FLOOR, 21.2, SOFFIT), 1)
    m.flat("white", "x", 21.2, s.box(75, FLOOR, 100.2, SOFFIT), -1)
    for y, look in ((SIDE_DOOR[0], 1), (SIDE_DOOR[1], -1)):
        m.flat("white", "y", y, s.box(-31.3, FLOOR, WALL_W, 17.8), look)
    m.level("white", box(-31.3, SIDE_DOOR[0], WALL_W, SIDE_DOOR[1]), 17.8, -1)
    rows = ((-17.6, -16.4), (-6.2, -3.8), (4.8, 7.4), (15.2, 17.2))
    ys = np.arange(-116, 60, 9.2)
    for a, b in rows:
        for y in ys[9:10] if far else ys:
            x = np.interp(y, (SOUTH, 60), (a, b))
            if far:
                m.slab("steel", box(x-.4, y-.4, x+.4, y+.4), FLOOR, top)
            else:
                m.turned("steel", x, y, [(.42, FLOOR), (.42, top)], 10)
                m.turned("white", x, y, [(.6, top-.5), (.6, top)], 10)
    if far:
        return
    for y in ys:                               # Beams and lights
        for look in (-1, 1):
            m.flat("white", "y", y+look*.35, s.box(WALL_W, top-.45, WALL_E, top), look)
        m.level("white", box(WALL_W, y-.35, WALL_E, y+.35), top-.45, -1)
    for x in (-18, -5.5, 6, 16.5):
        for y in (*np.arange(-111, 30, 9.2), *np.arange(42, 98, 9.2)):
            m.level("dark", box(x-.5, y-2, x+.5, y+2), (top if y < 37 else SOFFIT)-.03, -1)
    for x in (-12, 5, 14):                     # Boards over the gates
        m.slab("dark", box(x-3, 82, x+3, 82.3), 17.6, 19, None, True)


def street(m):
    """The outer walls at street level, with the three ways through."""
    far = m.far
    ways = [STEELYARD, THAMES, DRIVE]
    gaps = s.union_all([s.box(a, 0, b, h) for a, b, h in ways])
    door = s.box(SIDE_DOOR[0], 0, SIDE_DOOR[1], 12.6)
    sides = {-1: [(-32, -122.6, -20, "brick"), (-31.6, -20, 41, "stone"), (-31.3, 41, 100, "stone")],
             1: [(29.7, -122.6, -56, "brick"), (30, -56, 37.4, "stone"), (36.8, 37.4, 104, "stone")]}
    for look, parts in sides.items():
        for x, a, b, name in parts:
            wall = s.box(a, DEEP, b, FLOOR if name == "brick" else CEILING if b < 38 else SOFFIT).difference(gaps)
            m.flat(name, "x", x, wall.difference(door) if look < 0 else wall, look)
            if name != "stone":
                continue
            # Panels and dark windows, guessed.
            for y in even(a+1, b-1, 7):
                if all(y+2.6 < p or y-2.6 > q for p, q, _ in (*ways, (*SIDE_DOOR, 0))):
                    m.flat("glass", "x", x+look*.06, s.box(y-2.4, 15.2, y+2.4, 17.6), look)
                    if not far:
                        m.flat("dark", "x", x+look*.05, s.box(y-2.5, 10.1, y+2.5, 12.9), look)
    m.level("white", box(29.7, 37.35, 36.8, 37.45), SOFFIT, -1)
    m.flat("stone", "y", 37.4, s.box(30, DEEP, 36.8, SOFFIT), -1)
    for k, (a, b, h) in enumerate(ways):
        x0, x1 = (-32, 29.7) if k == 0 else (-31.6, 30) if k == 1 else (-31.3, 36.8)
        for y, look in ((a, 1), (b, -1)):
            m.flat("brick" if k == 0 else "stone", "y", y, s.box(x0, DEEP, x1, h), look)
        m.level("dark" if k == 1 else "white", box(x0, a, x1, b), h, -1)
        if k == 1 and not far:                 # Beams and lights over the road
            for x in np.arange(-28, 30, 5.6):
                for look in (-1, 1):
                    m.flat("steel", "x", x+look*.3, s.box(a, h-.6, b, h), look)
                m.level("steel", box(x-.3, a, x+.3, b), h-.6, -1)
                m.level("white", box(x+2.5, a+4, x+2.9, b-4), h-.05, -1)
    if not far:                                # Blind arches at the foot of the old walls, as beside the tower in photo 00
        for x, look, end in ((-32, -1, -20), (29.7, 1, -60)):
            for y in ARCHES:
                if y < end-4:
                    a = hole(y, 2.9, 3.5, 10.6, 10)
                    ring = hole(y, 3.5, 3.5, 11.2, 10).difference(a)
                    m.flat("brick", "x", x+look*.18, ring, look)
                    m.rim("brick", "x", *sorted((x, x+look*.18)), ring)
    # The end towards the river, below the tracks and between the towers.
    m.flat("brick", "y", -122.6, s.box(-32, DEEP, 29.7, FLOOR), -1)
    # The small towers on the side of Dowgate Hill and of Allhallows Lane.
    m.slab("steel", box(-34.2, 29.6, -31.3, 41.4), DEEP, 21.6)
    m.slab("steel", box(29.7, -57.6, 31.1, -40.9), DEEP, 20.2)


def entrance(m):
    """The open space under the front: steps, the glass lobby in the east and the white rotunda of the Underground, as in 09."""
    far = m.far
    y0, y1 = 100.2, 125
    east = [(21.2, y0), (21.4, 106), (22.6, 111.5), (25.4, 116.5), (29.6, 120.2), (34, 122), (37.8, 122.6)]
    west = [(-9, y0), (-9, 107.5), (-10.4, 112), (-13.4, 116), (-18, 119.2), (-24, 121.4), (-31.3, 122.4)]
    floor = [(-31.3, y0-.6), (37.8, y0-.6), (37.8, 122.4), (-31.3, 122.4)]    # A little under the platforms, so that no gap opens
    m.level("stone", floor, PLAZA)
    if far:
        m.quad("stone", (-31.3, y1, 11), (37.8, y1, 11), (37.8, 122.4, PLAZA), (-31.3, 122.4, PLAZA), (0, 1, 1))
        # People walk on this file. Whoever gets below the steps stops here, and not in the paving behind them.
        m.flat("stone", "y", 122.4, s.box(-31.3, DEEP, 37.8, PLAZA), 1)
        m.quad("stone", (-9, 106.2, PLAZA), (21.2, 106.2, PLAZA), (21.2, y0, FLOOR), (-9, y0, FLOOR), (0, 1, 1))
    else:
        steps(m, "y", y1, 122.4, -31.3, 37.8, 11.1, PLAZA, 12)
        steps(m, "y", 106.2, y0, -9, 21.3, PLAZA, FLOOR, 13)
    m.flat("stone", "y", y1, s.box(-31.3, DEEP, 37.8, 11.1), 1)
    for x, look in ((-31.3, -1), (37.8, 1)):
        m.flat("stone", "x", x, s.box(y0, DEEP, y1, 11.1 if look < 0 else PLAZA), look)
    m.flat("stone", "y", y0, s.box(36.8, DEEP, 37.8, SOFFIT), -1)
    m.flat("stone", "y", y0, s.box(-31.3, DEEP, 37.8, FLOOR), 1)
    m.flat("stone", "x", -31.3, s.box(y0, 11, 122.4, 17.4), -1)
    m.flat("glass", "x", 37.8, s.box(y0, PLAZA, 122.6, SOFFIT), 1)
    if far:
        # The first two points stay, so that no gap opens beside the steps.
        east, west = ([*line[:2], line[3], *line[5:]] for line in (east, west))
    for line, top, name, look in ((east, SOFFIT, "glass", (0, 125)), (west, 17.4, "white", (5, 125))):
        for p, q in zip(line, line[1:]):
            way = np.array([q[1]-p[1], p[0]-q[0]])
            way = way*np.sign(np.dot(way, np.array(look)-p))
            m.quad(name, (*p, PLAZA), (*q, PLAZA), (*q, top), (*p, top), (*way, 0))
            if far:
                continue
            n = way/np.hypot(*way)
            u = (np.array(q)-p)
            put = lambda t, d, h: (*(np.array(p) + u*t + n*d), h)
            if name == "white":                # Windows in the white wall
                m.quad("glass", put(.12, .06, 14.1), put(.88, .06, 14.1), put(.88, .06, 16.4), put(.12, .06, 16.4), (*n, 0))
                m.quad("dark", put(0, .05, PLAZA), put(1, .05, PLAZA), put(1, .05, 13.2), put(0, .05, 13.2), (*n, 0))
            else:                              # Joints in the glass
                for t in (0, .5):
                    m.quad("steel", put(t-.008, .04, PLAZA), put(t+.008, .04, PLAZA), put(t+.008, .04, top), put(t-.008, .04, top), (*n, 0))
                for h in (15.4, 17.9):
                    m.quad("steel", put(0, .04, h), put(1, .04, h), put(1, .04, h+.08), put(0, .04, h+.08), (*n, 0))
                m.turned("steel", *(np.array(p)+n*.5), [(.2, PLAZA), (.2, SOFFIT)], 8)
    m.level("dark", [(-31.3, y0), *west], 17.4)
    m.level("white", box(-31.3, y0, 37.8, y1), SOFFIT, -1)
    m.flat("white", "y", y0, s.box(-31.3, FLOOR, WALL_W, SOFFIT).union(s.box(WALL_W, 17.4, -9, SOFFIT)), 1)
    m.flat("white", "y", y0+.02, s.box(21.2, FLOOR, 36.8, SOFFIT), 1)
    if far:
        return
    for x in np.arange(-30, 37, 1.1):          # The slatted ceiling and its rows of lights
        m.level("steel", box(x-.12, y0, x+.12, y1-.6), SOFFIT-.03, -1)
    for x in np.arange(-26.9, 34, 6.88):
        for y in np.arange(102, 122, 3.4):
            m.slab("white", box(x-.1, y, x+.1, y+2), SOFFIT-.16, SOFFIT-.05, None, True)
    # A round door in the lobby, and handrails on the steps.
    m.turned("dark", 23.7, 114.8, [(1.7, PLAZA), (1.7, 15.6), (0, 15.6)], 14)
    m.turned("glass", 23.7, 114.8, [(1.75, PLAZA+.2), (1.75, 15.2)], 14)
    for x in (-8.2, 1.2, 11, 20.4):
        for h in (.55, 1):
            m.bar("steel", (x, 106.6, PLAZA+h), (x, y0, FLOOR+h), .08, .08, (1, 0, 0))
        for y, h in ((106.6, PLAZA), (103.4, (PLAZA+FLOOR)/2), (y0, FLOOR)):
            m.bar("steel", (x, y, h-.1), (x, y, h+1), .08, .08, (1, 0, 0))


def rod(m, name, a, b, r, n=8):
    """A round tube between two points."""
    a, b = np.array(a, float), np.array(b, float)
    along = (b-a)/np.linalg.norm(b-a)
    u = np.cross(along, (0, 0, 1) if abs(along[2]) < .9 else (0, 1, 0))
    u /= np.linalg.norm(u)
    v = np.cross(along, u)
    t = np.arange(n+1)*2*np.pi/n
    for p, q in zip(t, t[1:]):
        e, f = u*np.cos(p)+v*np.sin(p), u*np.cos(q)+v*np.sin(q)
        m.quad(name, a+e*r, a+f*r, b+f*r, b+e*r, e+f)


FLOORS = [21, *[21 + 4.2*k for k in range(1, 8)]]


def north(m):
    """The office block over the entrance. Its front hangs behind a frame of steel tubes with slanting rods."""
    far = m.far
    x0, x1, y0, y1 = -31.3, 37.8, 37.4, 125
    face = y1 - 1.5
    ribbon(m, (x0, y0), (x0, face), SOFFIT, ROOF, (-99, 80), 21.6, 4.2, 2.7, "steel", 3)
    ribbon(m, (36.8, y0), (36.8, 105.9), SOFFIT, ROOF, (99, 80), 21.6, 4.2, 2.7, "steel", 3)
    ribbon(m, (x1, 105.9), (x1, face), SOFFIT, ROOF, (99, 110), 21.6, 4.2, 2.7, "steel", 3)
    ribbon(m, (x0, y0), (36.8, y0), CEILING, ROOF, (0, -99), 21.6, 4.2, 2.7, "steel", 3)
    m.level("dark", [(x0, y0), (36.8, y0), (36.8, 105.9), (x1, 105.9), (x1, face), (x0, face)], ROOF)
    for a, b, c, d in ((-4, 60, 9, 70), (-4, 90, 8, 106)):  # From the survey
        m.slab("steel", box(a, b, c, d), ROOF, 52.7)
    # The glass front with thin dark floors and posts.
    m.flat("glass", "y", face, s.box(x0, SOFFIT, x1, ROOF), 1)
    for h in FLOORS:
        m.flat("dark", "y", face+.1, s.box(x0, h-.35, x1, h+.35), 1)
    lines = np.linspace(x0+.5, x1-.5, 11)
    y = y1-.45
    if far:
        for h in FLOORS:                       # Flat bars stand for the tubes
            m.flat("steel", "y", y, s.box(x0, h-.35, x1, h+.35), 1)
        for x in lines:
            m.flat("steel", "y", y, s.box(x-.35, 21, x+.35, 50.4), 1)
        for k in range(0, 7, 2):
            for a, b in zip(lines, lines[1:]):
                m.flat("steel", "y", y-.05, s.Polygon([(b, FLOORS[k]), (b, FLOORS[k]+.3), (a, FLOORS[k+1]), (a, FLOORS[k+1]-.3)]), 1)
        return
    for x in np.arange(x0+1.15, x1, 1.72):
        m.flat("steel", "y", face+.12, s.box(x-.045, SOFFIT, x+.045, ROOF), 1)
    for k, h in enumerate(FLOORS):
        r = .36 if k == 0 else .27
        rod(m, "steel", (x0, y, h), (x1, y, h), r, 10)
        for x in (x0, x1):                     # The end of each tube
            t = np.arange(10)*2*np.pi/10
            m.flat("steel", "x", x, s.Polygon([(y+r*np.cos(a), h+r*np.sin(a)) for a in t]), -1 if x < 0 else 1)
    for x in lines:
        rod(m, "steel", (x, y, 21), (x, y, 50.6), .25, 10)
        for h in FLOORS:                       # Ties back to the building
            m.slab("steel", box(x-.1, face, x+.1, y), h-.12, h+.12, None, True)
            if h < 50:
                rod(m, "dark", (x, y, h+2), (x, y, h+2.3), .29, 10)
    for k in range(7):                         # Rods that rise to the west, with thick ends
        for a, b in zip(lines, lines[1:]):
            p, q = np.array((b-.75, y, FLOORS[k]+.45)), np.array((a+.75, y, FLOORS[k+1]-.45))
            rod(m, "steel", p, q, .075, 6)
            for e, f in ((p, q), (q, p)):
                rod(m, "steel", e, e+(f-e)/np.linalg.norm(f-e)*.7, .17, 6)
    m.flat("dark", "y", face+.4, s.box(x0, SOFFIT-.05, x1, 20.75), 1)
    m.level("dark", box(x0, face, x1, y1-.1), SOFFIT, -1)
    # The low edge of the roof.
    for a, b in (((x0, y0), (x0+.4, face)), ((36.4, y0), (36.8, 105.9)), ((x0, face-.4), (x1, face)), ((x0, y0), (36.8, y0+.4))):
        m.slab("steel", box(*a, *b), ROOF, ROOF+.45)


def offices(m):
    """The white offices over Upper Thames Street, with bands of windows, and the higher part along their north side."""
    far = m.far
    low, base = 22.3, 12.2
    slant = (-31.6, -13.3), (29.9, -55.5)
    ribbon(m, *slant, low, WHITE, (-60, -90), 23.2)
    for a, b, lo in ((slant[1], (29.9, -40.9), CEILING), ((29.9, -33.7), (29.95, 20.3), CEILING), ((29.95, 20.3), (29.9, 29.5), CEILING)):
        ribbon(m, a, b, lo, BAR if a[1] > 20 else WHITE, (99, 0), 23.2)
    m.slab("white", box(29.8, -40.9, 32, -33.7), CEILING, 47.7, "steel", True)
    ribbon(m, (-31.6, -13.3), (-31.9, 20.3), CEILING, WHITE, (-99, 0), 23.2)
    ribbon(m, (-32.2, 26.7), (-32.2, 29.55), CEILING, BAR, (-99, 28), 23.2)
    m.slab("white", box(-33.95, 20.3, -31.9, 26.7), DEEP, BAR, "steel")
    ribbon(m, (-32.2, 29.55), (29.9, 29.55), CEILING, BAR, (0, 99), 23.2)
    # The roofs. The high part comes forward around the glass roof of the court.
    court = box(-6.3, -15.3, 4.1, 10.8)
    step = [(-31.9, 20.35), (-20.4, 20.35), (-6.3, 10.8), (4.1, 10.8), (17.8, 20.3), (29.95, 20.3)]
    roof = s.Polygon([*slant, (29.9, 20.3), *step[::-1][1:]]).difference(s.Polygon(court))
    m.level("dark", roof, WHITE)
    m.level("dark", [*step, (29.9, 29.55), (-32.2, 29.55), (-32.2, 26.7)], BAR)
    for p, q in zip(step, step[1:]):
        ribbon(m, p, q, WHITE, BAR, (0, -99), 47.4, 4.1, 1.75)
    n = 4 if far else 8
    t = np.linspace(0, np.pi, n+1)
    bow = [(-1.1-5.2*np.cos(a), WHITE+.1+1.6*np.sin(a)) for a in t]
    for (a, ha), (b, hb) in zip(bow, bow[1:]):
        m.quad("glass", (a, -15.3, ha), (a, 10.8, ha), (b, 10.8, hb), (b, -15.3, hb), ((a+b)/2+1.1, 0, 2))
    m.flat("white", "y", -15.3, s.Polygon(bow), -1)
    # The strip of roof between the garden and the slanting front.
    m.level("steel", [(-31.9, -20.05), (29.7, -61.8), (29.9, -55.5), (-31.6, -13.3)], low)
    m.quad("white", (29.8, -61.8, CEILING), (29.9, -55.5, CEILING), (29.9, -55.5, low), (29.8, -61.8, low), (1, 0, 0))
    m.quad("white", (-31.9, -20.05, FLOOR), (-31.6, -13.3, FLOOR), (-31.6, -13.3, low), (-31.9, -20.05, low), (-1, 0, 0))
    m.quad("dark", (-31.9, -20.05, low), (29.7, -61.8, low), (29.7, -61.8, GARDEN+.2), (-31.9, -20.05, GARDEN+.2), (.56, .83, 0))
    # The glass roof over the platforms between the two buildings, from OSM. The survey sees through it.
    a, b = 29.55, 37.4
    mid = (a+b)/2
    for p, q, w in ((a, mid, -1), (b, mid, 1)):
        for up in ((1,) if far else (1, -1)):
            d = 0 if up > 0 else -.15
            m.quad("glass", (-31.4, p, CEILING+.2+d), (30, p, CEILING+.2+d), (30, q, 20.7+d), (-31.4, q, 20.7+d), (0, w*.3*up, up))
    for x, look in ((-31.4, -1), (30, 1)):
        m.flat("white", "x", x, [(a, CEILING), (b, CEILING), (b, CEILING+.2), (mid, 20.7), (a, CEILING+.2)], look)
    for x0, y0, x1, y1, h in ((-27, -6, -13, 9, 47.8), (8, -5, 21, 12, 47.9), (7.5, -23, 16.5, -16.5, 50)):
        m.slab("steel", box(x0, y0, x1, y1), WHITE, h)
    if far:
        return
    for x in np.arange(-30, 30, 2.4):
        for p, q, w in ((a, mid, -1), (b, mid, 1)):
            m.quad("white", (x-.05, p, CEILING+.24), (x+.05, p, CEILING+.24), (x+.05, q, 20.74), (x-.05, q, 20.74), (0, w*.3, 1))
    m.bar("steel", (-31.4, mid, 20.75), (30, mid, 20.75), .3, .2)
    for y in np.arange(-13, 10, 2.6):          # Ribs on the court
        for (p, hp), (q, hq) in zip(bow, bow[1:]):
            m.quad("white", (p, y-.06, hp+.05), (p, y+.06, hp+.05), (q, y+.06, hq+.05), (q, y-.06, hq+.05), ((p+q)/2+1.1, 0, 2))
    for p, q in (slant, ((29.7, -55), (29.7, -41)), ((29.7, -33.5), (29.7, 20)), ((-31.4, -13), (-31.6, 20))):
        v = np.array(q)-p                      # The edge of the roof, and a rail on it
        n = np.array([-v[1], v[0]])/np.hypot(*v)*.35
        n *= np.sign(np.dot(n, np.array([0, 0])-p))
        p, q = np.array(p), np.array(q)
        m.slab("white", [tuple(k) for k in (p, q, q+n, p+n)], WHITE, WHITE+.5)
    m.slab("steel", box(23, -28, 24.4, 6), WHITE, 48.6)
    for a, b in ((-24, 24), (-9, 25.5), (8, 24), (20, 25)):
        m.slab("steel", box(a, b-1.6, a+5, b+1.6), BAR, BAR+1.3)


ARCHES = [-110.7 + 10.1*k for k in range(9)]
OUTER = [(-24.9, -125), (-22.8, -125), (-20.8, -127.4), (-18.6, -129.6), (-15.8, -131.8), (-11.7, -134.2), (-7.2, -135.7), (-2.9, -136.3), (.6, -136.3),
         (4.6, -135.7), (8.1, -134.6), (11.6, -133), (14.3, -131.3), (16.3, -129.7), (18.1, -127.9), (20.1, -125.3), (22.2, -125.3)]
INNER_W = [(-24.9, -122.8), (-22.5, -123), (-19.7, -126.8), (-17.7, -128.8), (-15.5, -130.4), (-13, -131.9), (-9.7, -133.4), (-6.3, -134.3), (-6.2, -131.4)]
INNER_E = [(3.2, -131.6), (3.1, -134.4), (6.4, -133.6), (10.2, -131.8), (13.6, -129.7), (16, -127.5), (18.2, -125.4), (19.7, -122.9), (22.2, -122.8)]
TIP = [(-31.9, -117.4), (-27, -117.4), (-6.2, -131.4), (-1.4, -134.7), (3.2, -131.6), (24.2, -117.3), (29.7, -117.3)]


def walls(m):
    """The old brick walls beside the tracks, with their row of round windows."""
    top = 30.3
    for x, look, end in ((-32, -1, -20.05), (29.7, 1, -61.8)):
        face = s.box(-122.6, FLOOR, end, top)
        spots = [y for y in ARCHES if y < end-4]
        arches = [hole(y, 3.25, 16.6, 25.8, 4 if m.far else 12) for y in spots]
        eye = s.Point(-119.2, 23.6).buffer(1.05, quad_segs=1 if m.far else 4)
        if m.far:
            m.flat("brick", "x", x, face, look)
            for a in (*arches, eye):
                m.flat("glass", "x", x+look*.1, a, look)
        else:
            m.wall("brick", "x", x, look, face, [*arches, eye], .6)
            for a, y in zip(arches, spots):
                ring = hole(y, 3.85, 16.6, 26.4, 12).difference(a)
                m.flat("brick", "x", x+look*.12, ring, look)
                m.rim("brick", "x", *sorted((x, x+look*.12)), ring)
                c = 22.55                      # Dark bars in the window
                bars = [s.box(y+d-.06, 16.6, y+d+.06, 26) for d in (-1.6, 0, 1.6)] + [s.box(y-4, h-.06, y+4, h+.06) for h in (19.5, c)]
                m.flat("dark", "x", x-look*.52, s.union_all(bars).intersection(a), look)
            m.flat("dark", "x", x-look*.5, s.box(-119.25, 22.5, -119.15, 24.7).union(s.box(-120.3, 23.55, -118.1, 23.65)), look)
            band(m, "steel", "x", x, look, -122.6, end, 28.5, 28.75, .12)
            band(m, "stone", "x", x, look, -122.6, end, 30.1, 30.42, .1)
            band(m, "stone", "x", x, look, -122.6, end, 13.2, 13.6, .15)
        w = x-look*.6
        m.level("stone", box(min(x, w), -122.6, max(x, w), end), top)
        m.flat("brick", "x", w, s.box(-122.6, 29.6, end, top), -look)
        # The still water behind the wall, as in photo 04.
        v = x-look*2.6
        m.level("glass", box(min(v, w), -117.3, max(v, w), end-(1.8 if look < 0 else 0)), 30)
        m.flat("white", "x", v, s.box(-117.3, 30, end-(1.8 if look < 0 else 0), GARDEN+.25), look)


def sweep(m, name, line, lo, hi, inset=0):
    """An upright band along a line in plan that runs from west to east. Its outside is in the south."""
    for p, q in zip(line, line[1:]):
        p, q = np.array(p, float), np.array(q, float)
        n = np.array([q[1]-p[1], p[0]-q[0]])/np.hypot(*(q-p))
        a, b = p-n*inset, q-n*inset
        m.quad(name, (*a, lo), (*b, lo), (*b, hi), (*a, hi), (*n, 0))


def riverside(m):
    """The curved end between the towers: a white band, two floors of glass and the point of the garden, as in 00 and 05."""
    far = m.far
    outer = OUTER[::2] if far else OUTER
    west, east = (INNER_W[:1]+INNER_W[1:-1:2]+INNER_W[-1:], INNER_E[:1]+INNER_E[1:-1:2]+INNER_E[-1:]) if far else (INNER_W, INNER_E)
    h0, h1, h2 = 18.9, 22.3, 26.5
    sweep(m, "white", outer, h0, h1+.35)
    deck = s.Polygon([*outer, (22.2, -122.6), (-24.9, -122.6)])
    m.level("steel", deck, h1)
    m.level("white", deck.difference(s.box(-24.85, SOUTH+.5, 22.15, -122.6)), h0, -1)
    m.flat("white", "y", SOUTH+.5, s.box(-24.85, h0, 22.15, CEILING), 1)
    for line in (west, east):
        sweep(m, "glass", line, h1, 24.2, 0 if far else .25)
        sweep(m, "white", line, 24.2, h2+.3)
        if not far:
            sweep(m, "dark", line, h1, h1+.5)
            m.level("white", s.LineString(line).buffer(.3, cap_style="flat", join_style="mitre", single_sided=True), 24.2, -1)
    for line in (west, east):                  # Their terraces
        back = [(-31.9, -117.4), (-31.9, -122.8)] if line is west else [(29.7, -122.8), (29.7, -117.3)]
        m.level("stone", s.make_valid(s.Polygon([*back, *line] if line is west else [*line, *back])), h2)
    for x0, x1 in ((-31.9, -24.9), (22.2, 29.7)):                             # Behind the towers
        m.flat("white", "y", -122.7, s.box(x0, FLOOR, x1, h2+.3), -1)
    sweep(m, "glass", TIP[2:5], h1, h2)
    sweep(m, "glass", TIP, h2, 29.1)
    sweep(m, "white", TIP, 29.1, GARDEN+.35)
    m.quad("white", (*INNER_W[-2], h1), (*INNER_W[-1], h1), (*INNER_W[-1], h2+.3), (*INNER_W[-2], h2+.3), (1, 0, 0))
    if far:
        return
    def posts(line, lo, hi, d, step, name="dark", wide=.05):
        path = s.LineString(line)
        for t in np.arange(step/2, path.length, step):
            p, q = (np.array(path.interpolate(t+e).coords[0]) for e in (-wide, wide))
            n = np.array([q[1]-p[1], p[0]-q[0]])/np.hypot(*(q-p))
            m.quad(name, (*(p+n*d), lo), (*(q+n*d), lo), (*(q+n*d), hi), (*(p+n*d), hi), (*n, 0))
    posts(west[1:-1], h1, 24.2, -.2, 1.9)
    posts(east[1:-1], h1, 24.2, -.2, 1.9)
    posts(TIP[1:6], h2, 29.1, .06, 2.4)
    posts(OUTER, h0, h1+.35, .03, 2.4, "steel", .03)
    # Rails on the terraces and round the garden.
    for line, h in ((OUTER, h1+.35), (west[1:-1], h2+.3), (east[1:-1], h2+.3), (TIP, GARDEN+.35)):
        rail(m, line, h)


def rail(m, line, h, step=3):
    for (xa, ya), (xb, yb) in zip(line, line[1:]):
        for k in (.45, .85):
            m.bar("steel", (xa, ya, h+k), (xb, yb, h+k), .09, .09)
    path = s.LineString(line)
    for t in np.arange(0, path.length, step):
        x, y = path.interpolate(t).coords[0]
        m.slab("steel", box(x-.05, y-.05, x+.05, y+.05), h, h+.9)


def garden(m):
    """The roof garden, from photos 03 and 04: paving, lawns, hedges, shrubs and a few dark huts."""
    far = m.far
    plan = s.Polygon([(-31.9, -20.05), (29.7, -61.8), *TIP[::-1]])
    inner = s.box(-29.4, -200, 27.1, 0)
    lawns = [s.Polygon(p) for p in ([(-14, -109), (-2, -119), (13, -109), (13, -88), (4, -82), (-14, -86)], [(-14, -80), (2, -77), (14, -82), (18, -76), (18, -64), (-2, -58), (-14, -62)],
                                    [(-24, -104), (-18, -106), (-18, -72), (-24, -72)])]
    m.level("stone", plan.intersection(inner).difference(s.union_all(lawns)), GARDEN)
    for x0, x1 in ((-32, -29.4), (27.1, 29.7)):
        m.level("steel", box(x0, -122.6, x1, -117.3), 29.6)
    for lawn in lawns:
        m.level("green", lawn, GARDEN+.05)
    # The screen and the machines at the north end.
    m.slab("steel", [(-27, -62), (-19, -62), (-14.5, -47), (-14.5, -33.5), (-27, -25)], GARDEN, 32.7)
    for x, y in ((-24.3, -69.5), (-24.3, -110)):
        m.slab("dark", box(x-1.7, y-1.7, x+1.7, y+1.7), GARDEN, 33.4)
        m.turned("steel", x, y, [(2.3, 33.4), (.1, 34.2)], 4, np.pi/4, 2.25*np.pi)
    hedges = [(-17, -107, -15, -70, 31.7), (-3, -76, 12, -74.3, 31.5), (14, -108, 15.5, -84, 31.7), (19, -100, 21, -88, 31.5), (19.5, -80, 21.5, -66, 31.6),
              (-12, -56, 2, -54.5, 31.6), (-10, -70.5, -4, -69, 31.4)]
    for a, b, c, d, h in hedges:
        m.slab("green", box(a, b, c, d), GARDEN, h)
    # Shrubs and small trees. Their places are guessed.
    rng = np.random.default_rng(4)
    spots = []
    zone = plan.intersection(s.box(-22, -200, 25, -40)).buffer(-3)
    while len(spots) < 58:
        x, y = rng.uniform(-22, 24), rng.uniform(-124, -48)
        if zone.contains(s.Point(x, y)) and not s.union_all(lawns).buffer(-2.5).contains(s.Point(x, y)):
            spots.append((x, y, rng.uniform(.6, 1.35)))
    for x, y, r in spots[::6] if far else spots:
        if far:
            m.turned("green", x, y, [(r*1.3, GARDEN), (0, GARDEN+2.2*r)], 4)
        else:
            m.turned("green", x, y, [(r*.75, GARDEN), (r, GARDEN+r*.6), (r*.7, GARDEN+r*1.35), (0, GARDEN+r*1.65)], 7, r, r+2*np.pi)
    if far:
        return
    for x, y, h in ((-8, -87, 3.6), (17, -103, 4.2), (6, -57, 3.4)):          # Trees
        m.slab("dark", box(x-.12, y-.12, x+.12, y+.12), GARDEN, GARDEN+h*.5)
        m.turned("green", x, y, [(.5, GARDEN+h*.35), (1.7, GARDEN+h*.6), (1.4, GARDEN+h*.85), (0, GARDEN+h)], 8)
    for x, y in ((21, -106), (23, -98), (22.5, -70), (-6, -113), (23.5, -84)):  # Tables with benches
        m.slab("brick", box(x-.9, y-.4, x+.9, y+.4), GARDEN+.65, GARDEN+.75, None, True)
        for d in (-.85, .85):
            m.slab("brick", box(x-.9, y+d-.15, x+.9, y+d+.15), GARDEN+.35, GARDEN+.45, None, True)
        m.slab("brick", box(x-.15, y-.8, x+.15, y+.8), GARDEN, GARDEN+.4)
    rail(m, [(-29.4, -117.3), (-29.4, -22.5)], GARDEN+.25)
    rail(m, [(27.1, -117.3), (27.1, -60.5)], GARDEN+.25)
    rail(m, [(-29, -22.4), (27, -60.2)], GARDEN+.2)


def station(far):
    m = Shape(MATERIALS)
    m.far = far
    for part in (platforms, hall, street, entrance, north, offices, walls, riverside, garden):
        part(m)
    # Turn from the tracks to the grid.
    a = np.radians(-14.95)
    c, z = np.cos(a), np.sin(a)
    for parts in m.tris.values():
        for k, part in enumerate(parts):
            x, y = part[..., 0], -part[..., 2]
            parts[k] = np.stack([c*x - z*y, part[..., 1] - GROUND, -(z*x + c*y)], -1)
    m.save(Path(__file__).with_name("cannon-street-far.glb" if far else "cannon-street.glb"))


station(False)
station(True)
