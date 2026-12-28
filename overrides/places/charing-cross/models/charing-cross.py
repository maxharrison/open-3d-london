"""Charing Cross station: the hotel in the Strand, the low glass roof behind it, and Embankment Place over the platforms.
A second model is the viaduct between the station and Hungerford Bridge.
OSM way/27038418 and its parts, from E530279 N180431, give the outline and all plans.
Plans here run along the tracks: x goes to the river and y to Villiers Street. Heights are metres above sea level.

The 1 m survey gives all roofs: the hotel at 41.2 with blocks up to 46.4, the glass ridges at 26.4, the two vaults with
crowns at 60.8 and 52.2, the four towers and the blocks towards the river. The tracks lie at 12.5 and the platforms at 13.6.
Photos 04, 05, 06, 12 and 14 show the hotel, 00 to 03, 10 and 11 the side towards the river, 07 the steps in Villiers
Street, and 08, 09 and 13 the platforms. No photo shows the back of the hotel, the side of Embankment Place towards
Craven Street or its end towards the hotel, so their windows are guessed."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

MATERIALS = {"glass": (0x4C5F69, 0, .08), "brick": (0xAE9F80, 0, .85), "stone": (0xD6CEBF, 0, .75), "white": (0xDDE0DE, .1, .5),
             "lead": (0x6C7377, .2, .6), "dark": (0x30383A, .2, .6), "jade": (0x7DB8AA, .1, .5), "ballast": (0x726C64, 0, .95)}
GROUND = 5.67                                  # The map puts y = 0 at 5.44 m, and all heights here are .23 m lower on it
DEEP = 2                                       # All walls reach down to this
FLOOR, BED = 13.6, 12.37                       # Platforms and track beds
STRAND = 13.3                                  # The forecourt of the hotel
CEILING = 19                                   # Over the platforms
WEST, EAST = -33.85, 20.45                     # The long sides of Embankment Place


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


def between(x0, x1, ys):
    return box(x0, min(ys), x1, max(ys))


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


def strips(m, axis, at, look, windows, lo, hi):
    """Rows of windows from afar: one thin band of glass for each row, with as much glass as the windows have."""
    for h0, h1 in sorted({(w.bounds[1], w.bounds[3]) for w in windows}):
        area = sum(w.area for w in windows if w.bounds[1] == h0)
        half, middle = area/(hi-lo)/2, (h0+h1)/2
        m.flat("glass", axis, at + look*.1, s.box(lo, middle-half, hi, middle+half), look)


# The hotel. Heights of its floors come from photo 12, between the canopy at 18.7 and the roof at 41.2 of the survey.
FRONT, BACK = -85, -71.6
SOUTH_END, NORTH_END = (-34.15, -22.3), (23.3, 35.4)
BAYS = [-22.3 + 3.8*(k+.5) for k in range(12)]
ENTRIES = [(-1.4, 2.4), (13.8, 17.6)]          # Pairs of arches that lead to the platforms, where OSM has its paths
SIDE_ENTRY = -27.9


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


def cornice(m, axis, at, look, lo, hi, far=False):
    """The large cornice at the top of the third floor, with its brackets, and the two edges above it."""
    if far:
        band(m, "stone", axis, at, look, lo, hi, 35.6, 36.6, .8, False)
        return
    band(m, "stone", axis, at, look, lo, hi, 35.45, 35.95, .3, False)
    band(m, "stone", axis, at, look, lo-.3, hi+.3, 35.95, 36.6, .85)
    for c in even(lo, hi, .95):
        band(m, "stone", axis, at, look, c-.16, c+.16, 35.45, 35.95, .7)


def rows(c):
    """The windows of one bay on every floor, as (floor, openings, panel round them)."""
    return [(1, [hole(c, .78, 19.6, 23.2, 6)], (1.5, 18.9, 23.9)),
            (2, [hole(c-.58, .4, 25.3, 27), hole(c+.58, .4, 25.3, 27)], (1.35, 24.7, 27.4)),
            (3, [hole(c, .68, 28.7, 31.4)], (1.2, 28.1, 32.2)),
            (4, [hole(c-.55, .38, 33, 35, 4), hole(c+.55, .38, 33, 35, 4)], (1.25, 32.7, 35.4))]


def dress(m, axis, at, look, c, plain=False):
    """The pale stone round the windows of one bay."""
    for floor, holes, (half, h0, h1) in rows(c):
        panel = s.box(c-half, h0, c+half, h1).difference(s.union_all(holes))
        if floor in (1, 3):                    # Brick shows between the frame and the columns beside it
            x = .78 if floor == 1 else .68
            panel = s.union_all([s.box(c-half, h1-.65, c+half, h1), s.box(c-half, h0, c-half+.36, h1), s.box(c+half-.36, h0, c+half, h1),
                                 hole(c, x+.2, holes[0].bounds[1], holes[0].bounds[3]+.2, 6 if floor == 1 else 0)]).difference(holes[0])
        lo, hi = sorted((at, at + look*.14))
        m.flat("stone", axis, hi if look > 0 else lo, panel, look)
        if not plain:
            m.rim("stone", axis, lo, hi, panel.simplify(.01))
    if plain:
        return
    band(m, "stone", axis, at, look, c-1.45, c+1.45, 23.75, 24.05, .5)
    band(m, "stone", axis, at, look, c-1.1, c+1.1, 27.75, 28.65, .55)       # The small balcony of the tall window
    band(m, "stone", axis, at, look, c-1.35, c+1.35, 31.9, 32.25, .4)
    band(m, "stone", axis, at, look, c-1, c+1, 24.75, 25.25, .35)


def attic(c, k):
    return [hole(c, .85 if k % 3 == 1 else .55, 36.95, 38.45)]


def hotel_front(m, far):
    """The side towards the Strand, between the two end pavilions."""
    lo, hi = SOUTH_END[1], NORTH_END[0]
    doors = [y for pair in ENTRIES for y in pair]
    floor = [hole(y, 1.3, STRAND, 17, 8 if not far else 0) for y in BAYS]
    gates = [f for f, y in zip(floor, BAYS) if y in doors]
    shops = [f for f, y in zip(floor, BAYS) if y not in doors]
    main = s.box(lo, DEEP, hi, 39)
    if far:
        m.wall("brick", "x", FRONT, -1, main, gates, .5, None)
        for h0, h1 in ((24.1, 24.5), (27.45, 27.8), (32.3, 32.65), (38.8, 39.05)):
            m.flat("stone", "x", FRONT-.1, s.box(lo, h0, hi, h1), -1)
        for h0, h1, w in ((19.6, 23.2, 1.3), (25.3, 27, 1.6), (28.7, 31.4, 1.3), (33, 35, 1.5)):
            for y in BAYS:
                m.flat("glass", "x", FRONT-.12, s.box(y-w/2, h0, y+w/2, h1), -1)
        for y in BAYS:
            m.flat("stone", "x", FRONT-.05, s.box(y-1.15, 19.2, y+1.15, 35.4), -1)
        strips(m, "x", FRONT, -1, [h for k, y in enumerate(BAYS) for h in attic(y, k)], lo, hi)
    else:
        # The doors have no glass, so people walk through them.
        cut = s.union_all(gates)
        upper = s.box(lo, 18.7, hi, 39)
        openings = [h for y in BAYS for _, holes, _ in rows(y) for h in holes] + [h for k, y in enumerate(BAYS) for h in attic(y, k)]
        m.wall("brick", "x", FRONT, -1, upper, openings, .3)
        m.wall("stone", "x", FRONT, -1, s.box(lo, DEEP, hi, 18.7).difference(cut), shops, .35)
        for gate in gates:
            frame = gate.buffer(1, join_style="mitre").difference(gate)
            m.rim("stone", "x", FRONT, FRONT+.8, frame, "holes")
        for y in BAYS:
            dress(m, "x", FRONT, -1, y)
            for x, w in ((FRONT+.2, 1),):      # Cross bars of the shop windows
                if y not in doors:
                    m.flat("dark", "x", x, s.box(y-1.3, 15.6, y+1.3, 15.75), -1)
                    m.flat("dark", "x", x, s.box(y-.05, STRAND, y+.05, 15.6), -1)
            m.flat("white", "x", FRONT+.26, s.box(y-.04, 19.6, y+.04, 22.4), -1)
            m.flat("white", "x", FRONT+.26, s.box(y-.78, 21.4, y+.78, 21.48), -1)
            m.flat("white", "x", FRONT+.26, s.box(y-.68, 30, y+.68, 30.08), -1)
        for h0, h1, out in ((24.2, 24.55, .2), (27.45, 27.75, .2), (32.35, 32.7, .2)):
            band(m, "stone", "x", FRONT, -1, lo, hi, h0, h1, out, False)
        for k, y in enumerate(BAYS):
            half = .85 if k % 3 == 1 else .55
            ring = hole(y, half+.16, 36.8, 38.6).difference(hole(y, half, 36.95, 38.45))
            m.flat("white", "x", FRONT-.05, ring, -1)
            m.flat("white", "x", FRONT+.26, s.box(y-.04, 36.95, y+.04, 38.45), -1)
        band(m, "stone", "x", FRONT, -1, lo, hi, 38.85, 39.1, .25, False)
    cornice(m, "x", FRONT, -1, lo, hi, far)
    # The top floor stands back by 1.9 m.
    m.level("lead", box(FRONT, lo, -83.1, hi), 39)
    top = [hole(y, .8 if k % 2 else .5, 39.4, 40.45) for k, y in enumerate(BAYS)]
    m.wall("brick", "x", -83.1, -1, s.box(lo, 39, hi, 41.2), () if far else top, .2)
    if far:
        strips(m, "x", -83.1, -1, top, lo, hi)
    band(m, "stone", "x", -83.1, -1, lo, hi, 40.95, 41.25, .2, False)


def hotel_blocks(m, far):
    """The two pavilions, the wing along Villiers Street and all roofs."""
    # Roofs.
    m.level("lead", box(-83.1, SOUTH_END[1], BACK, NORTH_END[0]), 41.2)
    m.slab("lead", box(-79, -20.5, -76.8, 23), 41.2, 42.7)
    for (y0, y1), x1, core in ((SOUTH_END, -66.5, box(-83.1, -32.6, -66.9, -21.5)), (NORTH_END, BACK, box(-81.6, 23.9, -73.6, 33.3))):
        south = y0 < 0
        inner = -21.4 if south else 18.2
        plan = box(FRONT-.35, y0, x1, y1)
        middle = (y0+y1)/2
        m.level("lead", plan, 41.5)
        m.slab("brick", core, 41.5, 45, "lead")
        if not far:
            m.slab("stone", box(core[0][0]-.2, core[0][1]-.2, core[1][0]+.2, core[2][1]+.2), 44.7, 45.1, "lead")
        # The side towards the Strand: three windows close together on each floor.
        at = FRONT-.35
        spots = [middle-2.1, middle, middle+2.1]
        openings = [hole(c, .62, h0, h1) for c in spots for h0, h1 in ((25.1, 27.1), (28.7, 31.4), (33, 35), (36.95, 38.45), (39.5, 40.8))]
        gate = [s.box(SIDE_ENTRY-2.2, DEEP, SIDE_ENTRY+2.2, 17.6)] if south else [s.box(middle-2.2, DEEP, middle+2.2, 17.6)]
        face = s.box(y0, DEEP, y1, 41.5)
        if far:
            m.wall("brick", "x", at, -1, face, gate[:1] if south else (), .5, None)
            strips(m, "x", at, -1, openings, middle-2.9, middle+2.9)
            m.flat("stone", "x", at-.05, s.box(middle-3.2, 24.7, middle+3.2, 35.4), -1)
        else:
            m.wall("brick", "x", at, -1, face.difference(gate[0]), openings, .3)
            for h0, h1 in ((24.7, 27.4), (28.2, 32.2), (32.8, 35.4)):
                panel = s.box(middle-3.2, h0, middle+3.2, h1).difference(s.union_all(openings))
                m.flat("stone", "x", at-.12, panel, -1)
                m.rim("stone", "x", at-.12, at, panel)
                for c in (middle-3.05, middle-1.05, middle+1.05, middle+3.05):
                    band(m, "stone", "x", at-.12, -1, c-.16, c+.16, h0, h1-.4, .16)
                band(m, "stone", "x", at, -1, middle-3.3, middle+3.3, h1-.4, h1, .4)
                band(m, "stone", "x", at, -1, middle-3.3, middle+3.3, h0-.1, h0+.35, .4)
            for c in spots:
                for h0, h1 in ((36.8, 38.6), (39.35, 40.95)):
                    m.flat("white", "x", at-.05, hole(c, .78, h0, h1).difference(hole(c, .62, h0+.15, h1-.15)), -1)
            for o in openings:
                a, h0, b, h1 = o.bounds
                m.flat("white", "x", at+.26, s.box(a, (h0+h1)/2-.04, b, (h0+h1)/2+.04), -1)
                m.flat("white", "x", at+.26, s.box((a+b)/2-.04, h0, (a+b)/2+.04, h1), -1)
            for c in (y0+.95, y1-.95):         # Raised brick strips at the corners
                for h in np.arange(19.6, 35, .92):
                    band(m, "brick", "x", at, -1, c-.95, c+.95, h, h+.72, .16)
            m.plate("stone", "x", at-.4, at, [(middle-1.6, 41.4), (middle+1.6, 41.4), (middle, 42.3)], (-1,))
        for h0, h1 in ((24.1, 24.55), (27.45, 27.8), (32.3, 32.7), (38.8, 39.1), (41.2, 41.55)):
            if far:
                m.flat("stone", "x", at-.15, s.box(y0, h0, y1, h1), -1)
            else:
                band(m, "stone", "x", at, -1, y0, y1, h0, h1, .25)
        cornice(m, "x", at, -1, y0, y1, far)
        # The outer side, and the inner side towards the glass roof.
        look, side = (-1, y0) if south else (1, y1)
        side_windows(m, "y", side, look, FRONT-.35, x1, 41.5, far, even(FRONT+1, x1-.8, 4.4), 18.9)
        if south:
            m.wall("brick", "y", inner, 1, s.box(BACK, FLOOR, x1, 41.5), () if far else [hole(c, .6, h, h+2) for c in (-69.4,) for h in (28.6, 32.5, 36.4)], .2)
            m.wall("brick", "x", x1, 1, s.box(y0, DEEP, inner, 41.5), [s.box(SIDE_ENTRY-2.2, FLOOR, SIDE_ENTRY+2.2, 17.6)], .5, None)
            if not far:
                for c in even(y0+.6, inner-.6, 3):
                    for h in (28.6, 32.5, 36.4):
                        m.flat("glass", "x", x1+.05, hole(c, .6, h, h+2), 1)
            m.level("lead", box(BACK, y1, x1, inner), 41.5)
    # The back of the main block, over the glass roof. Its windows are guessed.
    spots = [] if far else [hole(c, .6, h, h+2.1) for c in even(-20.5, 17.5, 3.8) for h in (28.6, 32.4, 36.2)]
    gates = [s.box(a-1.3, FLOOR, b+1.3, 17.2) for a, b in ENTRIES]
    m.wall("brick", "x", BACK, 1, s.box(-21.4, DEEP, 18.2, 41.2).difference(s.union_all(gates)), spots, .2)
    if far:
        strips(m, "x", BACK, 1, [hole(c, .6, h, h+2.1) for c in even(-20.5, 17.5, 3.8) for h in (28.6, 32.4, 36.2)], -21.4, 18.2)
    # The ways through the hotel.
    for a, b, x1 in ((*ENTRIES[0], BACK), (*ENTRIES[1], BACK), (SIDE_ENTRY-.9, SIDE_ENTRY+.9, -66.5)):
        p, q, x0 = a-1.3, b+1.3, FRONT+(.8 if a != SIDE_ENTRY-.9 else -.35)
        roof = 17.2 if x1 == BACK else 17.6
        m.quad("stone", (x0, p, FLOOR-1), (x1, p, FLOOR-1), (x1, p, roof), (x0, p, roof), (0, 1, 0))
        m.quad("stone", (x0, q, FLOOR-1), (x1, q, FLOOR-1), (x1, q, roof), (x0, q, roof), (0, -1, 0))
        m.level("white", box(x0, p, x1, q), roof, -1)
        if x1 == BACK and not far:             # The back of the pier between the two arches
            m.flat("stone", "x", FRONT+.8, s.box(p, FLOOR-1, q, roof).difference(s.union_all([hole(c, 1.3, STRAND-1, 17, 8) for c in (a, b)])), 1)
    wing(m, far)


def side_windows(m, axis, at, look, lo, hi, top, far, spots, base):
    """A plainer side of the hotel, with the same floors and edges as the front."""
    sizes = [(19.8, 22.9, .6), (25.2, 27.1, .55), (28.7, 31.4, .6), (33, 35, .55), (36.95, 38.45, .55)]
    openings = [hole(c, w, h0, h1) for c in spots for h0, h1, w in sizes if h0 > base-.1]
    face = s.box(lo, DEEP, hi, top)
    if far:
        m.flat("brick", axis, at, face, look)
        strips(m, axis, at, look, openings, lo, hi)
    else:
        m.wall("brick", axis, at, look, face, openings, .25)
        for o in openings:
            x0, h0, x1, h1 = o.bounds
            m.flat("stone", axis, at+look*.06, s.box(x0-.25, h0-.2, x1+.25, h1+.35).difference(o), look)
            m.flat("white", axis, at-look*.2, s.box(x0, (h0+h1)/2-.05, x1, (h0+h1)/2+.05), look)
    for h0, h1 in ((18.7, 19.1), (24.1, 24.55), (32.3, 32.7)):
        if far:
            m.flat("stone", axis, at+look*.12, s.box(lo, h0, hi, h1), look)
        elif h0 > base-.5:
            band(m, "stone", axis, at, look, lo, hi, h0, h1, .2, False)
    band(m, "stone", axis, at, look, lo, hi, 35.8, 36.6, .7, False)


def wing(m, far):
    """The wing along Villiers Street. It gets higher towards the river."""
    x0, x1, xm, y0, y1 = BACK, -26.9, -51.9, 18.2, NORTH_END[1]
    side_windows(m, "y", y1, 1, x0, x1, 39, far, even(x0+.5, x1-.5, 3.7), 18.9)
    # Shops at the level of the street, which falls towards the river.
    if not far:
        for c in even(x0+.5, x1-.5, 7.4):
            ground = np.interp(c, (-72, -27), (9.6, 7.5))
            band(m, "stone", "y", y1, 1, c-3.2, c+3.2, 13.1, 13.9, .3)
            for q in (-3.05, 0, 3.05):
                band(m, "stone", "y", y1, 1, c+q-.2, c+q+.2, ground-2, 13.1, .2)
            m.flat("glass", "y", y1+.05, s.box(c-2.8, ground+.5, c+2.8, 12.9), 1)
            m.flat("glass", "y", y1+.05, s.box(c-2.2, 14.9, c-.9, 17.4), 1)
            m.flat("glass", "y", y1+.05, s.box(c+.9, 14.9, c+2.2, 17.4), 1)
    m.level("lead", box(x0, y1-1.7, x1, y1), 39)
    for a, b, h in ((x0, xm, 41.2), (xm, x1, 44.6)):
        top = [hole(c, .6, 39.5, 40.6) for c in even(a+.5, b-.5, 3.7)] + ([hole(c, .6, 42, 43.5) for c in even(a+.5, b-.5, 3.7)] if h > 42 else [])
        m.wall("brick", "y", y1-1.7, 1, s.box(a, 39, b, h), () if far else top, .2)
        if far:
            strips(m, "y", y1-1.7, 1, top, a, b)
        band(m, "stone", "y", y1-1.7, 1, a, b, h-.25, h+.05, .2, False)
        m.level("lead", box(a, y0, b, y1-1.7), h)
        # The side over the glass roof.
        inner = [hole(c, .6, k, k+2) for c in even(max(a, -64)+.5, b-.5, 3.8) for k in (28.6, 32.4, 36.2, 40.6) if k < h-3]
        m.wall("brick", "y", y0, -1, s.box(a, FLOOR, b, h), () if far else inner, .2)
        if far:
            strips(m, "y", y0, -1, inner, a, b)
    m.flat("brick", "x", xm, s.box(y0, 41.2, y1-1.7, 44.6), -1)
    m.slab("brick", box(xm, y0+.05, -43.7, 28.6), 44.6, 46.4, "lead")
    ends = [hole(c, .6, k, k+2) for c in even(y0+.8, y1-2.5, 3.8) for k in (28.6, 32.4, 36.2, 40.6)]
    m.wall("brick", "x", x1, 1, s.Polygon([(y0, DEEP), (y1, DEEP), (y1, 39), (y1-1.7, 39), (y1-1.7, 44.6), (y0, 44.6)]), () if far else ends, .2)
    if far:
        strips(m, "x", x1, 1, ends, y0, y1-1.7)
    for y in (18.4, 31.2)[:0 if far else 2]:   # Chimneys
        m.slab("brick", box(-30.6, y, -28.9, y+2.3), 44.6, 47.9, "stone")


def canopy(m, far):
    """The iron canopy over the doors, with its white pattern, as in photos 04 and 05."""
    x0, y0, y1 = -89, SOUTH_END[1], NORTH_END[0]
    m.slab("white", box(x0, y0, FRONT, y1), 17.3, 17.95, "lead", True)
    for look in (-1, 1):
        at = x0+.1 - .05*look*-1
        m.flat("dark", "x", x0+.1+look*.04, s.box(y0, 17.95, y1, 18.95), look)
    m.level("dark", box(x0+.06, y0, x0+.14, y1), 18.95)
    if far:
        m.flat("white", "x", x0+.02, s.box(y0, 18.2, y1, 18.6), -1)
        return
    for c in even(y0, y1, 1.27):
        for look in (-1, 1):
            m.flat("white", "x", x0+.1+look*.08, s.Point(c, 18.42).buffer(.4, quad_segs=2).difference(s.Point(c, 18.42).buffer(.13, quad_segs=1)), look)
    for c in even(y0, y1, 3.8):
        m.slab("dark", box(x0+.02, c-1.95, x0+.18, c-1.85), 17.95, 19.1)
    for c in [y0+.3, *[(a+b)/2 for a, b in zip(BAYS, BAYS[1:])], y1-.3]:     # Curved brackets on the wall
        t = np.linspace(0, np.pi/2, 5)
        arc = [(FRONT-.1 - 2.8*(1-np.cos(a)), 14.9 + 2.3*np.sin(a)) for a in t]
        for a, b in zip(arc, arc[1:]):
            m.bar("dark", (a[0], c, a[1]), (b[0], c, b[1]), .12, .16, (0, 1, 0))
        m.slab("dark", box(x0+.2, c-.07, FRONT, c+.07), 17.05, 17.3, None, True)


def porch(m, far, y0, y1, middle, deck, top, x0):
    """One of the two entrances at the ends of the canopy, with a room of glass and iron on it."""
    south = middle < 0
    half, spring = (2.4, 15.6) if south else (2.5, 16)
    t = np.linspace(0, np.pi, 4 if far else 11)
    arch = s.Polygon([(middle-half, DEEP), (middle+half, DEEP), *zip(middle + half*np.cos(t), spring + 1.6*np.sin(t))])
    side = [] if far else [s.box(c-.75, DEEP, c+.75, 17) for c in ((y0+2.6, y1-2.6) if not south else ())]
    face = s.box(y0, DEEP, y1, deck)
    solid = s.union_all([arch, *side])
    m.flat("stone", "x", x0, face.difference(solid), -1)
    if not far:
        m.rim("stone", "x", x0, x0+.9, s.box(y0-9, DEEP-9, y1+9, 99).difference(solid), "holes")
        m.flat("stone", "x", x0+.9, face.difference(solid), 1)
    if not far:
        m.level("white", box(x0+.9, y0, FRONT-.35, y1), deck-.9, -1)
    if not south:                              # The glass doors of the hotel
        m.flat("glass", "x", FRONT-.3, s.box(middle-2.2, STRAND, middle+2.2, 17.6), -1)
        if not far:
            m.flat("lead", "x", FRONT-.36, s.union_all([s.box(middle+d-.06, STRAND, middle+d+.06, 17.6) for d in (-2.1, -.8, .8, 2.1)] + [s.box(middle-2.2, 16.1, middle+2.2, 16.4)]), -1)
    for y, look in ((y0, -1), (y1, 1)):
        m.wall("stone", "y", y, look, s.box(x0, DEEP, FRONT, deck))
        if not far:
            m.flat("stone", "y", y-look*.6, s.box(x0+.9, DEEP, FRONT-.35, deck), -look)
    reach = x0 - (0 if south else 1.8)
    m.slab("stone", box(reach, y0-.2, FRONT, y1+.2), deck, deck+.5, "lead", True)
    rail = deck+1.45
    for look in (-1, 1):
        m.flat("dark", "x", reach+.1+look*.04, s.box(y0-.1, deck+.5, y1+.1, rail), look)
    for y, look in ((y0-.1, -1), (y1+.1, 1)):
        for turn in (look,) if far else (-1, 1):
            m.flat("dark", "y", y-look*.05+turn*.04, s.box(reach+.1, deck+.5, FRONT-.3, rail), turn)
    # The room: arches of glass between iron posts, a dark band and a round dark roof.
    a, b = (-31.7, -24.4) if south else (y0+.7, y1-.7)
    w0, base, eaves = x0+1.2 if south else x0+.1, deck+.5, top-1.5
    bays = even(a+.3, b-.3, 1.75)
    if far:
        bays = [(a+b)/2]
    windows = [hole(c, (b-a)*.4 if far else .7, base+.7, eaves-.9, 0 if far else 6) for c in bays]
    m.wall("white", "x", w0, -1, s.box(a, base, b, eaves), windows, .15)
    for y, look in ((a, -1), (b, 1)):
        m.wall("white", "y", y, look, s.box(w0, base, FRONT, eaves), [] if far else [hole((w0+FRONT)/2, .75, base+.7, eaves-.9, 6)], .15)
    m.flat("dark", "x", w0-.08, s.box(a, eaves-.75, b, eaves-.15), -1)
    n = 3 if far else 7
    q = np.linspace(0, np.pi/2, n)
    curve = [(w0-.25 + 1.6*(1-np.cos(z)), eaves + 1.5*np.sin(z)) for z in q] + [(FRONT, top)]
    for (xa, ha), (xb, hb) in zip(curve, curve[1:]):
        m.quad("dark", (xa, a-.2, ha), (xa, b+.2, ha), (xb, b+.2, hb), (xb, a-.2, hb), (-1, 0, 1))
    for y, look in ((a-.2, -1), (b+.2, 1)):
        m.flat("dark", "y", y, s.Polygon([(FRONT, eaves), *curve]), look)
    m.level("dark", box(w0-.25, a-.2, FRONT, b+.2), eaves, -1)
    if far:
        return
    for c in [a+.1, *[(p+q)/2 for p, q in zip(bays, bays[1:])], b-.1]:
        m.slab("dark", box(w0-.14, c-.09, w0, c+.09), base, eaves-.15)
    for c in even(y0, y1, 1.2):
        m.flat("white", "x", reach+.02, s.Point(c, deck+.97).buffer(.38, quad_segs=2).difference(s.Point(c, deck+.97).buffer(.12, quad_segs=1)), -1)
    for y, look in ((y0-.1, -1), (y1+.1, 1)):
        for c in even(reach+.2, FRONT-.4, 1.2):
            m.flat("white", "y", y-look*.05+look*.08, s.Point(c, deck+.97).buffer(.38, quad_segs=2).difference(s.Point(c, deck+.97).buffer(.12, quad_segs=1)), look)
    for c in (y0+1, y1-1):                     # Heavy corner piers with grooves
        for h in np.arange(11.6, deck-1.6, .8):
            band(m, "stone", "x", x0, -1, c-1, c+1, h, h+.62, .18)
        band(m, "stone", "x", x0, -1, c-1.15, c+1.15, deck-.45, deck, .4)
    band(m, "stone", "x", x0, -1, y0, y1, deck-1.5, deck-1.2, .25)
    if south:
        m.plate("stone", "x", x0-.35, x0, [(middle-3.6, deck-.3), (middle+3.6, deck-.3), (middle, deck+1.3)], (-1,))
    for c in (middle-half-.45, middle+half+.45):                            # Round columns beside the arch
        m.turned("stone", x0-.3, c, [(.36, 11.5), (.32, spring-.5), (.5, spring)], 10)


def forecourt(m):
    """The map's ground dips in front of the hotel. This paving brings the forecourt level up to the doors."""
    m.hexa("stone", [(x, h, -y) for x, y, h in ((-93.7, -34.1, DEEP), (FRONT, -34.1, DEEP), (FRONT, 36, DEEP), (-93.7, 36, DEEP),
                                             (-93.7, -34.1, 13.08), (FRONT, -34.1, FLOOR-.05), (FRONT, 36, FLOOR-.05), (-93.7, 36, 13.4))], (0,))


# The tracks. OSM gives the middle of each at x = -10 and x = 92, and the buffer stops.
TRACKS = [(17, 16, -13.1), (6.9, 7.4, -13.4), (3.6, 3.8, -13.3), (-9.6, -7.8, -18), (-13, -11.2, -25.3), (-29.1, -28.6, -27.9)]
END = 92.1
SIDE = 1.62                                    # From the middle of a track to its platform


def track(k, x):
    return float(np.interp(x, (-10, END), TRACKS[k][:2]))


def pit(low, high, far):
    """The bed of one track, or of two side by side. low and high are their numbers."""
    x0 = max(TRACKS[k][2] for k in (low, high)) - 2
    edge = lambda k, sign: [(x, track(k, x) + sign*SIDE) for x in ((x0, END) if far else (x0, -10, END))]
    return s.Polygon([*edge(low, -1), *edge(high, 1)[::-1]])


PITS = [(0, 0), (2, 1), (4, 3), (5, 5)]


ARCHES, LANE = (-16.6, -12.4), (57.9, 62.9)     # Two ways under the platforms, as in OSM


def podium(m, far):
    """The floor of the station on its brick base, with the two ways through it at street level."""
    base = s.box(BACK, WEST, END, EAST).union(s.box(FRONT, SOUTH_END[0], BACK, NORTH_END[1])).difference(s.box(FRONT, 23.3, BACK, 40))
    pits = s.union_all([pit(*p, far) for p in PITS])
    floor = s.set_precision(base.difference(pits), .001)
    m.level("stone", floor, FLOOR)
    for part in s.get_parts(pits):
        m.level("ballast", part, BED)
        part = s.geometry.polygon.orient(part)
        c = np.asarray(part.exterior.coords)
        for p, q in zip(c, c[1:]):             # The faces of the platforms look at the tracks
            if min(p[0], q[0]) > END-.1:
                continue
            m.quad("ballast", (*p, BED), (*q, BED), (*q, FLOOR), (*p, FLOOR), (p[1]-q[1], q[0]-p[0], 0))
    roofs = {ARCHES: 10.6, LANE: 10.9}
    for look, y in ((-1, WEST), (1, EAST)):
        gaps = s.union_all([s.box(a, 0, b, h) for (a, b), h in roofs.items()])
        x0 = BACK if look < 0 else -26.9
        m.flat("brick", "y", y, s.box(x0, DEEP, END, FLOOR).difference(gaps), look)
        if not far:
            for (a, b), h in roofs.items():
                band(m, "stone", "y", y, look, a-.6, b+.6, h, h+.6, .15)
    m.flat("brick", "x", END, s.box(WEST, DEEP, EAST, BED-.2), 1)
    m.flat("ballast", "x", END, s.box(WEST, BED-.2, EAST, FLOOR).difference(s.union_all([s.box(track(a, END)-SIDE, BED, track(b, END)+SIDE, 99) for a, b in PITS])), 1)
    for (a, b), h in roofs.items():
        for x, look in ((a, 1), (b, -1)):
            m.flat("brick", "x", x, s.box(WEST, DEEP, EAST, h), look)
        m.level("white", box(a, WEST, b, EAST), h, -1)
    if far:
        return
    for k in range(6):
        x0 = TRACKS[k][2]
        for a, b in ((x0+.5, -10), (-10, END)):
            ya, yb = track(k, a), track(k, b)
            for q in (-.72, .72):
                m.bar("lead", (a, ya+q, BED+.1), (b, yb+q, BED+.1), .1, .17)
            for x in np.arange(a+.4, b, 1.5):
                y = track(k, x)
                m.level("dark", box(x-.14, y-1.28, x+.14, y+1.28), BED+.02)
        y = track(k, x0)
        for q in (-.85, .85):                  # Buffer stops
            m.slab("dark", box(x0-.15, y+q-.12, x0+.15, y+q+.12), BED, BED+1.3)
        m.slab("white", box(x0+.15, y-1.2, x0+.35, y+1.2), BED+.7, BED+1.15)
        for sign in (-1, 1):                   # The pale edge of the platform
            if (k, sign) not in {q for a, b in PITS for q in ((a, -1), (b, 1))}:
                continue
            for a, b in ((x0, -10), (-10, END)):
                p = [(x, track(k, x)+sign*(SIDE+w), FLOOR+.02) for x, w in ((a, .05), (b, .05), (b, .4), (a, .4))]
                m.quad("white", *p, (0, 0, 1))
    for y in np.arange(-31, 18, 2.05):         # Ticket gates
        if abs(y+10) > 1.5:
            m.slab("lead", box(-33.2, y-.14, -31.4, y+.14), FLOOR, FLOOR+1.05)


def shed(m, far):
    """The low glass roof between the hotel and Embankment Place: seven ridges along the tracks and two across them."""
    m.level("lead", box(BACK, WEST, -64.7, 18.2), 27)
    m.flat("lead", "x", -64.7, s.box(WEST, 24.5, 18.2, 27), 1)
    lines = [-31.9, -24.7, -17.9, -10.5, -2.7, 4.5, 11.8, 18.2]
    ridges = [[(-64.7, a, 24.7), (-40.4, a, 24.2), (-40.4, b, 24.2), (-64.7, b, 24.7), (-62.6, (a+b)/2, 26.4), (-43.5, (a+b)/2, 26.3)] for a, b in zip(lines, lines[1:])]
    a, b = -31.9, 18.2
    for x0, x1, h in ((-39.4, -30.8, 25.9), (-30.2, -21.2, 25.9)):
        c = (x0+x1)/2
        ridges.append([(x0, b, 23.4), (x0, a, 23.4), (x1, a, 23.2), (x1, b, 23.2), (c, b-2, h), (c, a+2, h)])
    for A, B, C, D, E, F in ridges:
        faces = [(A, B, F, E), (C, D, E, F), (D, A, E), (B, C, F)]
        for f in faces:
            v = np.array(f)
            n = np.cross(v[1]-v[0], v[2]-v[0])
            n *= np.sign(n[2])
            n /= np.linalg.norm(n)
            for up in ((1,) if far else (1, -1)):
                q = v + n*(0 if up > 0 else -.2)
                q = [q[k] for k in (0, 1, 2, 3 if len(f) > 3 else 2)]
                m.quad("glass", *q, n*up)
            if far:
                continue
            long = v[1]-v[0]
            size = np.linalg.norm(long)
            for t in np.linspace(0, 1, max(2, round(size/2.4))+1)[1:-1]:    # Bars down the slope
                p = v[0] + long*t
                if len(f) > 3:
                    u = np.clip(((p - v[3]) @ (v[2]-v[3]))/((v[2]-v[3]) @ (v[2]-v[3])), 0, 1)
                    q = v[3] + (v[2]-v[3])*u
                else:
                    q = v[2]
                w = long/size*.06
                m.quad("white", p-w+n*.05, p+w+n*.05, q+w+n*.05, q-w+n*.05, n)
        if not far:
            m.bar("lead", E, F, .3, .2)
    # The gutters between them.
    m.level("lead", box(-40.4, WEST, -39.4, 18.2), 23.6)
    m.level("lead", box(-30.8, WEST, -30.2, 18.2), 23.15)
    m.level("lead", box(-64.7, WEST, -21.2, -31.9), 24)
    if not far:
        for y in lines[1:-1]:
            m.bar("lead", (-64.7, y, 24.75), (-40.4, y, 24.3), .5, .15)
            m.bar("dark", (-64.7, y, 23.9), (-40.4, y, 23.6), .3, .5)
        for x in (-64.6, -40, -30.5):
            m.bar("dark", (x, WEST, 22.9), (x, 18.2, 22.9), .3, .7)
        for x in (-40, -30.5):                 # Round white columns in the concourse
            for y in lines[1:-1:2]:
                m.turned("white", x, y, [(.32, FLOOR), (.32, 22.6)], 10)
    # The brick wall towards Craven Street, seen from both sides, and the end of the wing beside the steps.
    outer = s.box(-66.5, FLOOR, -21.2, 24.3)
    niches = [] if far else [hole(c, 1.7, 15, 21.5, 6) for c in even(-66, -21.5, 5)]
    m.wall("brick", "y", WEST, -1, outer, niches, .3, "brick")
    m.wall("brick", "y", WEST+.8, 1, outer, niches, .3, "brick")
    m.slab("lead", box(-26.9, 18.2, -22, 35.3), 24.3, 24.6, None, True)
    m.flat("stone", "x", -22, s.box(EAST, DEEP, 35.3, 24.3), 1)
    m.flat("stone", "y", 35.3, s.box(-26.9, DEEP, -22, 24.3), 1)
    m.flat("stone", "y", 18.25, s.box(-26.9, 19.5, -21.2, 24.3), -1)
    if not far:
        for h in (11.5, 15.5, 19.8):
            m.flat("glass", "y", 35.35, s.box(-26.2, h, -22.7, h+2.4), 1)


def lane(m, far):
    """The low roof over Hungerford Lane, on the side of Craven Street."""
    m.slab("lead", box(-76.1, -37.9, -33.5, WEST), 17.6, 18.2, None, True)
    m.plate("brick", "y", -37.95, -37.6, s.box(-69, DEEP, -33.5, 17.7), (-1, 1))


# Embankment Place. Circles through the survey's sections give both vaults, with their middle at y = -6.25.
MIDDLE = -6.25
BIG = dict(r=22.07, h=38.73, spring=49.7, x0=-21.2, x1=45.7)
LOW = dict(r=22.1, h=30.15, spring=41.2, x0=45.7, x1=77.1)


def arc(v, r, n, spring=None):
    """Points (y, height) over a circle of a vault, from its spring line on one side to the other."""
    a = np.arcsin(((spring or v["spring"]) - v["h"])/r)
    return [(MIDDLE - r*np.cos(t), v["h"] + r*np.sin(t)) for t in np.linspace(a, np.pi-a, n+1)]


def vault(m, far, v, looks):
    n = 8 if far else 24
    pts = arc(v, v["r"], n)
    x0, x1 = v["x0"], v["x1"]
    for (a, ha), (b, hb) in zip(pts, pts[1:]):
        m.quad("lead", (x0, a, ha), (x1, a, ha), (x1, b, hb), (x0, b, hb), (0, (a+b)/2-MIDDLE, (ha+hb)/2-v["h"]))
    # The white edge, whose underside leans in to the glass.
    for look in looks:
        end = x1 if look > 0 else x0
        glass = end - look*4.4
        outer, inner = arc(v, v["r"]+.3, n), arc(v, v["r"]-2.7, n)
        for k in range(n):
            a, b, c, d = outer[k], outer[k+1], inner[k+1], inner[k]
            m.quad("white", (end, *a), (end, *b), (glass, *c), (glass, *d), (look, 0, -.3))
            if not far:
                m.quad("white", (end, *a), (end, *b), (end-look*.9, *b), (end-look*.9, *a), (0, a[0]-MIDDLE, a[1]-v["h"]))
        if look > 0 and v is LOW:
            continue
        # Glass and floors behind the white edge.
        low = 45.4
        pane = s.Polygon([(inner[0][0], low), *inner, (inner[-1][0], low)])
        glazing(m, far, "x", glass, look, pane, [45.6, 49.9, 54.2], 2.2)
    if far:
        return
    rib = arc(v, v["r"]+.1, 12)
    for x in np.arange(x0+4.2, x1-2, 4.2):     # Raised ribs
        for a, b in zip(rib, rib[1:]):
            up = (0, (a[0]+b[0])/2-MIDDLE, (a[1]+b[1])/2-v["h"])
            m.quad("dark", (x-.09, *a), (x+.09, *a), (x+.09, *b), (x-.09, *b), up)


def glazing(m, far, axis, at, look, pane, floors, pitch):
    """A wall of glass with dark floors and thin posts."""
    m.flat("glass", axis, at, pane, look)
    a, _, b, top = pane.bounds
    for h in floors[::2] if far else floors:
        m.flat("dark", axis, at+look*.12, s.box(a, h-.55, b, h+.45).intersection(pane), look)
    if far:
        return
    for y in np.arange(a+pitch/2, b, pitch):
        m.flat("dark", axis, at+look*.08, s.box(y-.06, 0, y+.06, 99).intersection(pane), look)
    for h in floors:
        m.flat("white", axis, at+look*.2, s.box(a, h+.45, b, h+.57).intersection(pane), look)


def riverside(m, far):
    """The great window towards the river: round columns, white rods, the round bay and the stone ends, as in 00, 10 and 11."""
    glass = LOW["x1"] - 4.4
    terrace = 28.5
    inner = arc(LOW, LOW["r"]-2.7, 8 if far else 24)
    half = MIDDLE - inner[0][0]
    pane = s.Polygon([(MIDDLE-half, terrace), *inner, (MIDDLE+half, terrace)])
    m.level("stone", box(LOW["x1"]-5, WEST, LOW["x1"], EAST), terrace)
    floors = [33, 37.4, 41.8, 46.2]
    glazing(m, far, "x", glass, 1, pane, floors, 1.55)
    for side in (-1, 1):
        at = lambda d: MIDDLE + side*d - (side > 0)*.45
        # A strip of dark glass between the column and the stone end.
        a, b = sorted((at(half-.6), at(27.6)))
        m.flat("glass", "x", glass, s.box(a, terrace, b, LOW["spring"]), 1)
        p, q = sorted((at(20), at(24)))
        for h in () if far else np.arange(terrace+1, 40, 1.35):
            m.flat("dark", "x", glass+.1, s.box(p, h, q, h+.35), 1)
        # The stone end: a round hole, and a top that slopes down to the arch.
        shape = s.Polygon([(at(27.2), terrace), (at(27.2), 45.9), (at(24.6), 45.9), (at(18.6), 40.9), (at(16.6), 40.9), (at(16.6), 39.9), (at(23.7), 39.9), (at(23.7), terrace)])
        port = s.Point(at(24.3), 43.4).buffer(.85, quad_segs=4)
        m.plate("stone", "x", 74.2, LOW["x1"], shape if far else shape.difference(port), (1, -1))
        m.flat("dark", "x", 74.9 if not far else LOW["x1"]+.05, port if not far else port.simplify(.8), 1)
        m.turned("white", 75.3, at(18.15), [(1.65, terrace), (1.65, 39.9)], 6 if far else 20)
    if far:
        m.turned("glass", 71.5, MIDDLE, [(6.8, terrace), (6.8, 35.4)], 5, -np.pi/2, np.pi/2)
        m.turned("jade", 71.5, MIDDLE, [(7.1, 35.4), (7.1, 36.6), (0, 36.6)], 5, -np.pi/2, np.pi/2)
        for k in range(3):
            for side in (-1, 1):
                rod(m, pane, side, 47.2 - 5.8*k, .34, True)
        return
    # White rods on two slopes, which cross under the crown. They hang in front of the glass.
    for side in (-1, 1):
        for k in range(8):
            rod(m, pane, side, 47.2 - 2.9*k, .17)
    # The round bay: a white grid, a drum of glass and a green gallery.
    x, n = 71.5, 18
    span = -np.pi/2, np.pi/2
    m.turned("glass", x, MIDDLE, [(6.5, terrace), (6.5, 35.4)], n, *span)
    m.turned("jade", x, MIDDLE, [(6.55, 35.2), (7.2, 35.6), (7.2, 35.95), (0, 35.95)], n, *span)
    m.turned("jade", x, MIDDLE, [(7.15, 36.75), (7.2, 36.9), (7.05, 36.9)], n, *span)
    m.turned("jade", x, MIDDLE, [(6.6, 34.2), (6.6, 34.4)], n, *span)
    for t in np.linspace(*span, n+1):
        way = (np.cos(t), np.sin(t), 0)
        p = lambda r, h: (x + r*np.cos(t), MIDDLE + r*np.sin(t), h)
        m.bar("jade", p(6.55, 31.6), p(6.55, 35.2), .12, .14, way)
        m.bar("jade", p(7.12, 35.9), p(7.12, 36.8), .09, .09, way)
        m.bar("white", p(7.05, terrace), p(7.05, 31.7), .2, .3, way)
    for h in (terrace+.9, terrace+1.95, 31.5):
        t = np.linspace(*span, n+1)
        ring = [(x + r*np.cos(a), MIDDLE + r*np.sin(a)) for r, q in ((7.2, t), (6.85, t[::-1])) for a in q]
        m.slab("white", ring, h-.12, h+.13, None, True)


def rod(m, pane, side, start, width, thin=False):
    """A rod that rises from the middle to one side, cut off at the arch."""
    line = s.LineString([(MIDDLE - side*5, start-4.3), (MIDDLE + side*30, start+25.8)])
    drum = s.box(MIDDLE-7, 0, MIDDLE+7, 37)
    for part in s.get_parts(line.intersection(pane.buffer(-.1)).difference(drum)):
        if part.length > 1.5:
            (a, ha), (b, hb) = part.coords[0], part.coords[-1]
            if thin:
                m.flat("white", "x", LOW["x1"]-2.6, s.LineString(part.coords).buffer(width/2, cap_style="flat"), 1)
            else:
                m.bar("white", (LOW["x1"]-2.6, a, ha), (LOW["x1"]-2.6, b, hb), width, .17, (1, 0, 0))


def tall(lo, hi, pitch, h0, h1, half=.62):
    return [hole(c, half, h0, h1) for c in even(lo, hi, pitch)]


def flanks(m, far):
    """The stone sides beside the vaults, their flat roofs and the ceiling over the platforms."""
    for side, y, base in ((-1, WEST, FLOOR), (1, EAST, FLOOR)):
        spring = MIDDLE + side*19.15
        shut = 5.1, 49.9
        low = 28.5 if side > 0 else FLOOR
        # Between the towers: tall slots, a row of small windows and a row of bays with round heads, from photo 10.
        parts = [(-21.2, -8.8, 49.7), (*shut, 49.7)]
        for a, b, top in parts:
            face = s.box(a, low if a > 0 else (17 if side > 0 else FLOOR), b, top)
            openings = tall(a+.6, b-.6, 2.15, 30, 38.6) + tall(a+.6, b-.6, 2.15, 40.9, 42.6, .75)
            if side < 0:
                openings += tall(a+.6, b-.6, 2.15, 19.5, 27.5)
            dormers = even(a+.5, b-.5, 6.3)
            openings += [hole(c, 2.5, 45, 48.6) for c in dormers]
            if far:
                m.flat("stone", "y", y, face, side)
                strips(m, "y", y, side, openings, a+.5, b-.5)
            else:
                m.wall("stone", "y", y, side, face, openings, .5)
                for c in dormers:              # Curved white hoods over the bays
                    t = np.linspace(.12*np.pi, .88*np.pi, 7)
                    bow = [(c - 3.0*np.cos(q), 47.9 + 1.5*np.sin(q)) for q in t]
                    for p, q in zip(bow, bow[1:]):
                        lo, hi = sorted((y+side*.9, y-side*.3))
                        for up in (1, -1):
                            m.quad("white", (p[0], lo, p[1]), (p[0], hi, p[1]), (q[0], hi, q[1]), (q[0], lo, q[1]), (0, 0, up))
                    m.flat("dark", "y", y-side*.42, s.union_all([s.box(c+d-.08, 45, c+d+.08, 48.6) for d in (-1.25, 0, 1.25)]), side)
                band(m, "stone", "y", y, side, a, b, 43.6, 44, .25, False)
            m.level("lead", between(a, b, (y, spring)), top)
            m.flat("lead", "y", spring, s.box(a, 45, b, top), -side)
        # The parts on both sides of the towers by the river.
        for a, b, top in ((63.5, 74.2, 41.2), (74.2, 77.1, 28.5)):
            if top > 30:
                face = s.box(a, 28.5 if side > 0 else FLOOR, b, 45.6)
                openings = tall(a+.4, b-.3, 2.1, 30, 39.5) + ([] if side > 0 else tall(a+.4, b-.3, 2.1, 19.5, 27.5))
                if far:
                    m.flat("stone", "y", y, face, side)
                    strips(m, "y", y, side, openings, a+.5, b-.5)
                else:
                    m.wall("stone", "y", y, side, face, openings, .5)
                m.level("lead", between(a, b, (y, spring)), top)
                m.flat("stone", "y", y-side*1.6, s.box(a, top, b, 45.6), -side)
                m.level("stone", between(a, b, (y, y-side*1.6)), 45.6)
                m.flat("stone", "x", a, s.box(sorted((y, spring))[0], 40, sorted((y, spring))[1], top), -1)
        m.flat("stone", "y", y, s.box(74.2, 28.5 if side > 0 else FLOOR, 77.1, 28.6 if side > 0 else 28.5), side)
        m.level("lead", between(45.7, 49.9, (y, spring)), 45.4)
        # The step from the high to the low part.
        m.flat("stone", "x", 45.7, s.box(*[sorted((y, spring))[0], 45.4, sorted((y, spring))[1], 49.7]), 1)
    # The end over the glass roof. No photo shows it.
    face = s.box(WEST, CEILING, EAST, 45.4).union(s.box(WEST, 45, MIDDLE-19.15, 49.7)).union(s.box(MIDDLE+19.15, 45, EAST, 49.7))
    openings = [hole(c, .75, h, h+2.6) for h in (28, 32.4, 36.8, 41.2) for c in even(WEST+1, EAST-1, 2.6)]
    m.wall("stone", "x", -21.2, -1, face, () if far else openings, .4)
    if far:
        for h in (28, 32.4, 36.8, 41.2):
            m.flat("glass", "x", -21.3, s.box(WEST+1.5, h, EAST-1.5, h+2), -1)
    m.level("lead", box(-21.2, -26, -16, 13.5), 45.4)
    m.level("lead", box(41, -26, 45.8, 13.5), 45.4)
    # The dark box with the machines on the roof.
    m.slab("dark", box(17.3, -25.6, 40.6, -18.1), 49.7, 62, "lead")
    if not far:
        for h in np.arange(55, 61.5, 1.1):
            band(m, "lead", "y", -25.6, -1, 17.5, 40.4, h, h+.25, .12, False)
            band(m, "lead", "y", -18.1, 1, 17.5, 40.4, h, h+.25, .12, False)
        for y in (-1.5, 2.5):                  # The walkway on the crown
            hh = BIG["h"] + np.sqrt(BIG["r"]**2 - (y-MIDDLE)**2)
            m.bar("dark", (-19, y, hh+1.1), (44, y, hh+1.1), .1, .1)
            for x in np.arange(-19, 45, 4.2):
                m.bar("dark", (x, y, hh-.1), (x, y, hh+1.1), .1, .1, (1, 0, 0))
    # Over the platforms.
    m.level("white", box(-21.2, WEST, 77.1, EAST), CEILING, -1)
    for y, look in ((WEST+.8, 1), (EAST-.55, -1)):
        m.flat("brick", "y", y, s.box(-21.2, FLOOR, END, CEILING), look)
    beams = np.arange(-15.5, 77, 9.2)
    for x in beams:
        if far:
            continue
        for look in (-1, 1):
            m.flat("white", "x", x+look*.6, s.box(WEST+.8, CEILING-.8, EAST-.55, CEILING), look)
        m.level("white", box(x-.6, WEST+.8, x+.6, EAST-.55), CEILING-.8, -1)
    for x in beams[4:5] if far else beams:     # Round white columns with a dark collar, as in photo 09
        for y in (np.interp(x, (-10, END), p) for p in ((12, 11.7), (-3, -2), (-21, -19.9))):
            if far:
                m.turned("white", x, y, [(.85, FLOOR), (.85, CEILING)], 4)
            elif x > -10:
                m.turned("white", x, y, [(.85, FLOOR), (.85, 17.5)], 12)
                m.turned("dark", x, y, [(.95, 17.5), (.95, 17.9)], 12)
                m.turned("white", x, y, [(.9, 17.9), (1.5, CEILING-.8)], 12)


def tower(m, far, x0, x1, side, top, crown, foot):
    """One of the four towers: two stone slabs with sloping tops, dark glass between them and a green round roof."""
    y = lambda d: -38.2 + d if side < 0 else 25.25 - d
    long, wide = 6.6, 2.35
    slope = 15.3
    low = foot
    shape = s.Polygon([(y(0), low), (y(0), top), (y(long), top), (y(slope), top-7.7), (y(slope), 45), (y(4.6), 45), (y(4.6), low)])
    for a, b in ((x0, x0+wide), (x1-wide, x1)):
        if far:                                # Only the sides that show
            m.flat("stone", "x", a if a == x0 else b, shape, -1 if a == x0 else 1)
            for p, q, up in (((0, low), (0, top), 0), ((0, top), (long, top), 1), ((long, top), (slope, top-7.7), 1)):
                m.quad("stone", (a, y(p[0]), p[1]), (b, y(p[0]), p[1]), (b, y(q[0]), q[1]), (a, y(q[0]), q[1]), (0, side*(1-up), up))
        else:
            m.plate("stone", "x", a, b, shape)
            for h in np.arange(low+3, top-1, 5.2):                          # Joints in the stone
                band(m, "lead", "y", y(0), side, a, b, h, h+.1, .03, False)
    a, b = x0+wide, x1-wide
    c = (a+b)/2
    face = s.box(a, low, b, crown-1.2)
    m.flat("glass", "y", y(1.3), face, side)
    m.level("dark", between(a, b, (y(1.3), y(4.6))), low, -1)
    for h in np.arange(low+3.5, crown-9, 20 if far else 4.4):
        m.flat("dark", "y", y(1.2), s.box(a, h, b, h+1.5), side)
    # The round roof falls towards the vault.
    roof = [(-.4, crown-.5), (2, crown+.1), (4, crown-.1), (6, crown-1.5), (8, crown-3.3), (10, crown-5.5), (20.5, crown-5.6)]
    if far:
        roof = [roof[k] for k in (0, 2, 4, 5, 6)]
    for (p, hp), (q, hq) in zip(roof, roof[1:]):
        name = "jade" if q <= 10 else "lead"
        m.quad(name, (a, y(p), hp), (b, y(p), hp), (b, y(q), hq), (a, y(q), hq), (0, 0, 1))
        if q <= 10 and not far:
            m.quad("white", (a, y(p), hp-.3), (b, y(p), hp-.3), (b, y(q), hq-.3), (a, y(q), hq-.3), (0, 0, -1))
            for x in np.linspace(a+.1, b-.1, 5):                            # Fins on the green roof
                m.bar("jade", (x, y(p), hp+.15), (x, y(q), hq+.15), .12, .3)
    deep = sorted((y(10), y(20.5)))
    for x, look in ((a, -1), (b, 1)):          # The sides of the flat part, over the slabs
        m.flat("stone", "x", x, s.Polygon([(y(6.6), top-3), (y(6.6), crown-1.9), *([] if far else [(y(8), crown-3.3)]), (y(10), crown-5.5), (y(20.5), crown-5.6), (y(20.5), 45), (y(15), 45)]), look)
    if not far:
        m.flat("glass", "y", y(.2), s.box(a, crown-2.4, b, crown-.7), side)
        m.flat("dark", "y", y(.2), s.box(a, crown-2.5, b, crown-2.2), side)
    # A round green bay under the roof.
    n = 6 if far else 14
    turn = (np.pi, 2*np.pi) if side < 0 else (0, np.pi)
    r = (b-a)/2 - .1
    mid = y(1.4)
    if not far:
        m.turned("glass", c, mid, [(r-.25, crown-10.2), (r-.25, crown-5)], n, *turn)
        for h in (crown-10.6, crown-7.9, crown-5):
            m.turned("jade", c, mid, [(0, h-.3), (r, h-.3), (r, h+.35), (0, h+.35)], n, *turn)
        for t in np.linspace(*turn, 8):
            p = (c + (r-.1)*np.cos(t), mid + (r-.1)*np.sin(t))
            m.bar("jade", (*p, crown-10.4), (*p, crown-5), .12, .12, (np.cos(t), np.sin(t), 0))
    else:
        m.turned("jade", c, mid, [(0, crown-10.8), (r, crown-10.8), (r, crown-4.8), (0, crown-4.8)], 3, *turn)
    if low < FLOOR and side < 0:               # Posts beside the lane that runs under the tower
        for p in (x0, x1-.6):
            m.slab("stone", box(p, -38.2, p+.6, -37.6), DEEP, low)


def towers(m, far):
    for x0, x1, top, crown in ((-8.8, 5.1, 61.9, 63.5), (49.9, 63.5, 53.3, 55.3)):
        tower(m, far, x0, x1, -1, top, crown, 11)
        tower(m, far, x0, x1, 1, top, crown, 28.4 if x0 < 0 else 11)
        # The wall behind the towers, down to the lane and to the platforms.
        m.flat("stone", "y", WEST, s.box(x0, FLOOR, x1, 45.4), -1)
        if x0 > 0:
            m.flat("stone", "y", EAST, s.box(x0, FLOOR, x1, 45.4), 1)
            # The feet towards Villiers Street stand on both sides of the way under the platforms.
            for a, b in ((x0, LANE[0]), (LANE[1], x1)):
                m.slab("stone", box(a, EAST, b, 25.2), DEEP, 11)
        else:
            m.flat("stone", "y", EAST, s.box(x0, 17, x1, 45.4), 1)
        m.level("lead", between(x0, x1, (WEST, -25)), 45.4)
        m.level("lead", between(x0, x1, (EAST, 12.5)), 45.4)


def terraces(m, far):
    """The stone blocks towards the river, with terraces on them, and the bridge of offices over the tracks."""
    x0, x1, h = 77.1, 90, 28.5
    under = 17.2
    m.level("white", box(x0, WEST, 92.1, EAST), under, -1)
    m.flat("white", "x", x0, s.box(WEST, under, EAST, CEILING), -1)
    m.level("stone", box(x0, WEST, 82, EAST), h)
    curve = [(89.4, -12.7), (89.9, -9.6), (90.3, -6.5), (90.1, -3.7), (89.4, -.4)][::2 if far else 1]
    m.level("stone", [(82, -17.5), (89.3, -17.5), *curve, (89.3, 4.4), (82, 4.4)], 24)
    m.wall("stone", "x", 82, 1, s.box(-17.5, 24, 4.4, h), [s.box(-15.5, 25, 2.4, 26.9)] if far else [hole(c, 1.1, 24.6, 27.4) for c in even(-16.5, 3.4, 3.3)], .3)
    front = [(89.3, -17.5), *curve, (89.3, 4.4)]
    for (xa, ya), (xb, yb) in zip(front, front[1:]):
        out = (yb-ya, xa-xb, 0)
        for a, b, name, d in ((19.6, 20.6, "stone", 0), (20.6, 22.6, "glass", -.2), (22.6, 24.7, "stone", 0)):
            k = d/np.hypot(out[0], out[1])
            m.quad(name, *[(px+out[0]*k, py+out[1]*k, hh) for px, py, hh in ((xa, ya, a), (xb, yb, a), (xb, yb, b), (xa, ya, b))], out)
    for a, b, look in ((WEST, -17.5, 1), (4.4, EAST, -1)):
        side = b if look > 0 else a
        m.level("stone", box(82, a, x1, b), h)
        face = s.box(a, 19.5, b, h+.9)
        windows = [hole(c, 1.15, 20.8, 26.4) for c in even(a+1, b-1, 3.6)]
        m.wall("stone", "x", x1, 1, face, () if far else windows, .35)
        for w in windows if far else ():
            m.flat("glass", "x", x1+.1, w, 1)
        m.flat("stone", "x", x1-.4, s.box(a, h, b, h+.9), -1)
        m.level("stone", box(x1-.4, a, x1, b), h+.9)
        m.flat("stone", "y", side, s.box(82, 24, x1, h+.9), look)
        # A short round column with a stone cap at the inner corner.
        c = side + look*1.35
        m.turned("white", x1-.7, c, [(1.05, 24 if far else 19.6), (1.05, 26)], 4 if far else 14)
        m.slab("stone", box(x1-2, c-1.25, x1+.6, c+1.25), 26, 28.1, None, not far)
        if not far:
            for w in windows:
                m.flat("white", "x", x1-.3, s.box(w.bounds[0], 23.6, w.bounds[2], 23.75), 1)
            for k in range(6):                 # Plants on the terrace
                y = a + 1.5 + k*(b-a-3)/5
                m.turned("dark", x1-1.3, y, [(.55, h), (.85, h+.5), (.6, h+1.05), (0, h+1.25)], 6)
    # The long side walls of these blocks.
    for y, look in ((WEST, -1), (EAST, 1)):
        m.wall("stone", "y", y, look, s.box(x0, under, x1, h), () if far else [hole(c, 1, 20.8, 26.4) for c in (80, 83.5, 87)], .35)
    # The strip of offices over the tracks.
    a, b = -30.8, 17.5
    m.level("lead", box(89.2, a, 92.1, b), 19.55)
    m.wall("stone", "x", 92.1, 1, s.box(a, under, b, 19.55), [] if far else [hole(c, .95, 17.65, 19.05) for c in even(a+.3, b-.3, 2.4)], .25)
    if far:
        m.flat("glass", "x", 92.2, s.box(a+1, 17.75, b-1, 18.95), 1)
    for p, q, top in ((-33.3, -30.8, 24.8), (17.5, 19.8, 26.6)):            # Stone piers at both ends
        m.slab("stone", box(89.3, p, 93.4, q), DEEP, top)
        if not far:
            m.slab("lead", box(89.1, p-.2, 93.6, q+.2), top, top+.35)
    m.flat("stone", "x", x1, s.box(WEST, FLOOR, -33.3, 19.5), 1)
    m.flat("stone", "x", x1, s.box(19.8, DEEP, EAST, 19.5), 1)
    if far:
        return
    for (xa, ya), (xb, yb) in zip(front, front[1:]):                        # A railing on the curved terrace
        m.bar("lead", (xa-.1, ya, 25.5), (xb-.1, yb, 25.5), .1, .1)
        m.bar("lead", (xa-.1, ya, 24.7), (xa-.1, ya, 25.5), .1, .1, (1, 0, 0))


def villiers(m, far):
    """The low buildings along Villiers Street: offices over shops, the steps to the station and the round block."""
    x0, x1, y1 = -8.6, 55, 34.6
    # Offices on the shops, with a flat roof at 28.5. Photo 07 shows the corner, clad in grey metal; the rest is guessed.
    roof = [(x0, EAST), (49.9, EAST), (49.9, 25.3), (x1, 25.3), (x1, 33.8), (x0, 35.1)]
    m.level("lead", roof, h := 28.5)
    p = np.array([(x0, 35.1), (x1, 33.8)])
    face = s.box(x0, DEEP, x1, h+.5)
    y = 34.45
    shops = [hole(c, 2.4, 6.6 - .012*c, 10.2) for c in even(x0+.5, x1-.5, 5.7)]
    offices = [hole(c, 2.2, a, a+2.3) for c in even(x0+.5, x1-.5, 5.7) for a in (13.6, 17.6, 21.6, 25.2)]
    if far:
        m.flat("stone", "y", y, face, 1)
        for a in (13.6, 17.6, 21.6, 25.2):
            m.flat("glass", "y", y+.1, s.box(x0+1, a+.2, x1-1, a+2), 1)
        m.flat("glass", "y", y+.1, s.box(x0+1, 6.8, x1-1, 9.8), 1)
    else:
        m.wall("stone", "y", y, 1, face, shops + offices, .3)
        for w in offices:
            a, h0, b, h1 = w.bounds
            m.flat("dark", "y", y-.22, s.union_all([s.box((a+b)/2+d-.06, h0, (a+b)/2+d+.06, h1) for d in (-.75, .75)]), 1)
        band(m, "dark", "y", y, 1, x0, x1, 10.6, 11.4, .5, False)
        for c in even(x0+.5, x1-.5, 5.7):
            band(m, "lead", "y", y, 1, c+2.55, c+3.15, 5, h+.5, .2)
        for a in (12.6, 16.5, 20.5, 24.4):
            band(m, "lead", "y", y, 1, x0, x1, a, a+.25, .25, False)
    m.flat("stone", "x", x0, s.box(EAST, DEEP, y, h+.5), -1)
    m.wall("stone", "x", x1, 1, s.box(25.2, DEEP, y, h+.5), () if far else [hole(c, 1.2, a, a+2.3) for c in (28, 32) for a in (13.6, 17.6, 21.6, 25.2)], .3)
    m.flat("stone", "y", 25.25, s.box(49.9, 11, x1, h), -1)
    if not far:
        m.slab("lead", box(21, 21.5, 36, 27.2), h, 33)
    # Steps from the street to the platforms.
    a, b, low, high, n = -21.6, -18.4, 7.3, FLOOR, 18
    if far:
        m.hexa("lead", [(x, z, -yy) for x, yy, z in ((a, 24.3, DEEP), (b, 24.3, DEEP), (b, 35.2, DEEP), (a, 35.2, DEEP),
                                                   (a, 24.3, high), (b, 24.3, high), (b, 35.2, low), (a, 35.2, low))], (0,))
    else:
        for k in range(n):
            yy = 35.2 - (35.2-24.3)*k/n
            z = low + (high-low)*(k+1)/n
            m.quad("lead", (a, yy, z), (b, yy, z), (b, yy-.62, z), (a, yy-.62, z), (0, 0, 1))
            m.quad("white", (a, yy, z-.36), (b, yy, z-.36), (b, yy, z), (a, yy, z), (0, 1, 0))
        # The blue frame at the foot has a blank board.
        for x in (a+.1, b-.1):
            m.slab("dark", box(x-.12, 33.6, x+.12, 33.9), 7, 12)
        m.slab("white", box(a, 33.6, b, 33.95), 11.3, 12, None, True)
    m.level("stone", box(-22, EAST, -18.2, 24.35), FLOOR)
    m.plate("brick", "x", -18.4, -18, s.Polygon([(EAST, DEEP), (35.2, DEEP), (35.2, 9), (24.3, 15), (EAST, 15)]), (-1, 1))
    m.flat("stone", "y", EAST+.02, s.box(-21.2, 17.2, -8.8, 19.1), 1)
    # The lower glass roof between the steps and the offices, over the way to The Arches.
    m.slab("lead", box(-18.2, EAST, x0, 34.4), 16, 16.4, None, True)
    m.plate("stone", "y", 34, 34.4, s.box(-18.2, DEEP, x0, 16.1).difference(s.box(-16.9, 0, -10, 10.8)), (-1, 1))
    m.flat("glass", "y", 34.45, s.box(-17.4, 12, -9.4, 15.3), 1)
    if not far:
        for x in np.arange(-17.4, -9, 1.6):
            m.flat("white", "y", 34.5, s.box(x-.06, 12, x+.06, 15.3), 1)
    rotunda(m, far)


def rotunda(m, far):
    """The block with the round end, with bands of white and glass, from photos 02 and 10."""
    end = [(98.3, 22.4), (97.5, 27.7), (96.4, 29.9), (93.7, 32.5), (88.1, 33.8)]
    outer = [(63.7, EAST), (90, EAST), (90, 22), *end, (64.3, 34.2)]
    inner = [(66.6, EAST), (90, EAST), (90, 22.2), (96.6, 22.3), (95.4, 27.2), (93.6, 29.6), (91.6, 31.2), (88, 32), (67.7, 32.3)]
    walls = [2, 3, 4, 5, 6, 7]                 # The sides that show
    def ring(plan, name, lo, hi, inset=0, sides=None):
        plan = np.array(plan)
        for k in range(len(plan)) if sides is None else sides:
            p, q = plan[k], plan[(k+1) % len(plan)]
            out = np.array([q[1]-p[1], p[0]-q[0]])/np.hypot(*(q-p))
            p, q = p-out*inset, q-out*inset
            m.quad(name, (*p, lo), (*q, lo), (*q, hi), (*p, hi), (*out, 0))
    if far:                                    # White bands in front of one sheet of glass
        levels = [(DEEP, 6.6, "stone"), (6.6, 20.8, "glass"), *((lo, hi, "white") for lo, hi in ((9.4, 11.4), (13.2, 15), (16.8, 18.6), (20.8, 22)))]
    else:
        levels = [(DEEP, 6.6, "stone"), (6.6, 9.4, "glass"), (9.4, 11.4, "white"), (11.4, 13.2, "glass"), (13.2, 15, "white"),
                         (15, 16.8, "glass"), (16.8, 18.6, "white"), (18.6, 20.8, "glass"), (20.8, 22, "white")]
    for lo, hi, name in levels:
        ring(outer, name, lo, hi, .25 if name == "glass" else 0, walls if far else None)
        if name == "white" and not far:        # The undersides and tops of the white bands
            for h, up in ((lo, -1), (hi, 1)):
                gap = s.Polygon(outer).difference(s.Polygon(outer).buffer(-.3, join_style="mitre"))
                m.level("white", gap, h, up)
    m.level("lead", s.Polygon(outer).difference(s.Polygon(inner)), 22)
    ring(inner, "glass", 22, 26.4, 0, walls if far else None)
    if not far:
        ring(inner, "white", 23.9, 24.5, -.15)
    top = s.Polygon(outer).buffer(-.5, join_style="mitre").simplify(.7 if far else 0)
    if not far:
        m.level("white", top, 26.4, -1)
    ring(np.asarray(s.geometry.polygon.orient(top).exterior.coords)[:-1], "white", 26.4, 27)
    m.level("white", top, 27)
    m.slab("lead", box(68, 23.5, 87, 29.5), 27, 29.4)
    if far:
        return
    for plan, lo, hi, r in ((outer, 6.6, 9.4, .18), (outer, 11.4, 13.2, .18), (outer, 15, 16.8, .18), (outer, 18.6, 20.8, .18), (inner, 22, 26.4, -.05)):
        line = s.LineString(plan[2:] if plan is outer else plan[2:])
        for d in np.arange(.8, line.length, 2.2):
            p, q = (np.array(line.interpolate(d+e).coords[0]) for e in (-.06, .06))
            out = np.array([q[1]-p[1], p[0]-q[0]])/np.hypot(*(q-p))
            m.quad("white", (*(p-out*r), lo), (*(q-out*r), lo), (*(q-out*r), hi), (*(p-out*r), hi), (*out, 0))


# The viaduct between the station and Hungerford Bridge. It lies outside the outline of the station, so it is a model of
# its own. OSM gives the tracks, the survey the platforms and the edges as far as x = 130, and photos 01, 08 and 11 the
# stone wall, the platforms and the open space underneath. Between x = 130 and the bridge the sides are guessed.
LINES = [[(END, 16), (163.4, 17.1)], [(END, 7.4), (147.3, 8.3), (164.9, 9.9)], [(END, 3.8), (127.1, 4.4), (165.8, 6.4)],
         [(END, -7.8), (126.9, -4.9), (167.4, .3)], [(END, -11.2), (127.1, -8.2), (168.4, -3.7)],
         [(END, -28.6), (104.9, -26.7), (131.6, -20.7), (170.4, -11.2)]]
SILL = (167.5, -15.4), (158.1, 21.2)           # The end of the bridge
EDGE = [(92.2, -33.9), (125, -31), SILL[0]]    # The side towards Northumberland Avenue
KERB = 21.4                                    # The side towards Villiers Street
SOFFIT = 11.2
ROAD = lambda y: 113 + (23.5-y)*.233           # The middle of Embankment Place, which runs under the tracks


def viaduct(m, far):
    plan = s.Polygon([*EDGE, SILL[1], (93.5, KERB), (93.5, 17.4), (92.2, 17.4)])
    at = lambda k, x: float(np.interp(x, *zip(*LINES[k])))
    islands = []
    for low, high in ((5, 4), (3, 2), (1, 0)):
        xs = (92.2, 131, 150) if low == 5 else (92.2, 127, 150)
        islands.append(s.Polygon([(x, at(low, x)+SIDE) for x in xs] + [(x, at(high, x)-SIDE) for x in xs[::-1]]))
    walk = s.Polygon([(93.5, 18.2), (150, 18.9), (150, KERB), (93.5, KERB)])
    m.level("ballast", plan.difference(s.union_all([*islands, walk])), BED)
    for ring in (*islands, walk):
        m.level("lead", ring, FLOOR)
        c = np.asarray(s.geometry.polygon.orient(ring).exterior.coords)
        for p, q in zip(c, c[1:]):
            m.quad("ballast", (*p, BED), (*q, BED), (*q, FLOOR), (*p, FLOOR), (q[1]-p[1], p[0]-q[0], 0))
    # The open space under the first part, and the solid part behind the road.
    a, b = (131.7, -28.54), (ROAD(KERB)+6.5, KERB)
    under = plan.intersection(s.Polygon([(80, -40), (a[0], -40), a, b, (b[0], 40), (80, 40)]))
    m.level("dark", under, SOFFIT, -1)
    side(m, far, a, b, DEEP, SOFFIT, 7.5)
    for p, q in ((EDGE[0], EDGE[1]), (EDGE[1], a)):                         # The edge over the road
        m.quad("stone", (*p, SOFFIT), (*q, SOFFIT), (*q, 13.7), (*p, 13.7), (0, -1, 0))
    side(m, far, a, SILL[0], DEEP, FLOOR, 8)
    side(m, far, SILL[1], b, DEEP, FLOOR, 8)
    m.quad("stone", (93.5, KERB, SOFFIT), (b[0], KERB, SOFFIT), (b[0], KERB, FLOOR), (93.5, KERB, FLOOR), (0, 1, 0))
    for y in (-27, -15, -3, 9, 18):            # Round steel columns on both sides of the road
        for x in (99, ROAD(y)-6.5):
            if far:
                m.slab("dark", box(x-.4, y-.4, x+.4, y+.4), DEEP, SOFFIT)
            else:
                m.turned("dark", x, y, [(.45, DEEP), (.45, SOFFIT)], 10)
        if not far:
            m.slab("dark", box(92.5, y-.3, ROAD(y)+6.3, y+.3), SOFFIT-.7, SOFFIT, None, True)
    # The parapet of the walkway.
    m.slab("white", [(93.5, KERB-.3), (150, KERB-.3), (150, KERB), (93.5, KERB)], FLOOR, 14.8)
    stone_wall(m, far)
    p, q = np.array(EDGE[1]), np.array(EDGE[2])
    n = np.array([p[1]-q[1], q[0]-p[0]])/np.hypot(*(q-p))
    m.slab("brick", [tuple(v) for v in (p, q, q+n*.4, p+n*.4)], BED, 13.7, "stone")
    p, q = np.array(EDGE[0]), np.array(EDGE[1])
    m.quad("stone", (*(p+n*.4), BED), (*(q+n*.4), BED), (*(q+n*.4), 13.7), (*(p+n*.4), 13.7), n.tolist()+[0])
    m.quad("stone", (*p, 13.7), (*q, 13.7), (*(q+n*.4), 13.7), (*(p+n*.4), 13.7), (0, 0, 1))
    if far:
        return
    for k, line in enumerate(LINES):
        for (xa, ya), (xb, yb) in zip(line, line[1:]):
            for q in (-.72, .72):
                m.bar("lead", (xa, ya+q, BED+.1), (xb, yb+q, BED+.1), .1, .17)
        slope = lambda x: at(k, x+.5) - at(k, x-.5)
        for x in np.arange(END+.4, line[-1][0]-4.5, .75 if k in (3, 4) else 1.5):
            y, z = at(k, x), slope(x)
            m.quad("dark", *[(x+u-v*z, y+v+u*z, BED+.02) for u, v in ((-.14, -1.28), (.14, -1.28), (.14, 1.28), (-.14, 1.28))], (0, 0, 1))
    for ring in islands:                       # Pale edges, and lamps in the middle
        c = np.asarray(ring.exterior.coords)[:-1]
        for row, sign in ((c[:3], 1), (c[3:], -1)):
            for p, q in zip(row, row[1:]):
                m.quad("white", (*p, FLOOR+.02), (*q, FLOOR+.02), (q[0], q[1]+sign*.35, FLOOR+.02), (p[0], p[1]+sign*.35, FLOOR+.02), (0, 0, 1))
        for x in (102, 118, 134):
            y = (np.interp(x, c[:3, 0], c[:3, 1]) + np.interp(x, c[:2:-1, 0], c[:2:-1, 1]))/2
            m.slab("lead", box(x-.09, y-.09, x+.09, y+.09), FLOOR, 22)
            m.slab("dark", box(x-.2, y-1.1, x+.2, y+1.1), 21.85, 22.05, None, True)


def side(m, far, a, b, lo, hi, pitch):
    """A brick wall from a to b with blind arches. Its outside is on the right of the way."""
    a, b = np.array(a, float), np.array(b, float)
    long = np.hypot(*(b-a))
    along = (b-a)/long
    out = np.array([along[1], -along[0]])
    if np.dot(out, np.array([140, -5]) - (a+b)/2) > 0:
        out = -out
    put = lambda q, h, d=0: (*(a + along*q + out*d), h)
    m.quad("brick", put(0, lo), put(long, lo), put(long, hi), put(0, hi), (*out, 0))
    if far:
        return
    for c in even(1, long-1, pitch):
        for name, r, d in (("stone", 2.7, .06), ("glass", 2.2, .1)):
            v = np.asarray(hole(c, r, 4, 9.6+r-2.2, 8).exterior.coords)[:-1]
            p = [put(q, h, d) for q, h in v]
            for k in range(1, len(p)-1):
                m.tri(name, [[(q[0], q[2], -q[1]) for q in (p[0], p[k], p[k+1])]], (out[0], 0, -out[1]))


def stone_wall(m, far):
    """The white stone wall over Embankment Place, with a pier at each end, rings and a blank panel, as in photo 01."""
    a, b = np.array(EDGE[0], float) + (1.5, .13), np.array(EDGE[1], float)
    along = (b-a)/np.hypot(*(b-a))
    long = 27.2                                # It ends before the road
    out = np.array([along[1], -along[0]])
    def block(name, s0, s1, h0, h1, d0, d1, top=None):
        m.slab(name, [tuple(a + along*q + out*d) for q, d in ((s0, d1), (s1, d1), (s1, d0), (s0, d0))], h0, h1, top, h0 > 5)
    block("stone", 0, long, 10.7, 17.4, -.9, 0)
    block("dark", 0, long, 17.4, 17.65, -1, .15)
    for q in (0, long-3.4):                    # Piers down to the street, under a dark cap
        block("stone", q, q+3.4, DEEP, 17.9, -2.4, .5)
        block("jade", q-.1, q+3.5, 17.9, 18.6, -2.5, .6)
        block("dark", q-.5, q+3.9, 18.6, 19, -2.9, 1)
    if far:
        return
    face = lambda q, h, d: (*(a + along*q + out*d), h)
    for h0, h1 in ((11.7, 11.95), (16.4, 16.65)):
        block("lead", 3.4, long-3.4, h0, h1, 0, .12)
    for c in (6, long-6):
        t = np.linspace(0, 2*np.pi, 21)
        for p, q in zip(t, t[1:]):
            four = [face(c + r*np.cos(x), 14.2 + r*np.sin(x), .15) for r, x in ((1.05, p), (1.45, p), (1.45, q), (1.05, q))]
            m.quad("lead", *four, (*out, 0))
    for s0, s1, h0, h1 in ((8.6, long-8.6, 12.6, 12.8), (8.6, long-8.6, 15.6, 15.8), (8.6, 8.8, 12.8, 15.6), (long-8.8, long-8.6, 12.8, 15.6)):
        block("lead", s0, s1, h0, h1, 0, .12)


def save(m, far, name, origin=(0, 0), ground=0):
    """Turn from the tracks to the grid and write the file. origin is in metres east and north of the station's."""
    a = np.radians(-39.5)
    c, z = np.cos(a), np.sin(a)
    for parts in m.tris.values():
        for k, part in enumerate(parts):
            x, y = part[..., 0], -part[..., 2]
            parts[k] = np.stack([c*x - z*y - origin[0], part[..., 1] - ground, -(z*x + c*y - origin[1])], -1)
    m.save(Path(__file__).with_name(name + ("-far" if far else "") + ".glb"))


def station(far):
    m = Shape(MATERIALS)
    m.far = far
    podium(m, far)
    hotel_front(m, far)
    hotel_blocks(m, far)
    canopy(m, far)
    porch(m, far, *SOUTH_END, SIDE_ENTRY, 18.9, 24.3, -89.05)
    porch(m, far, 23.5, 35.7, 29.6, 18.9, 26.2, -88.9)
    forecourt(m)
    shed(m, far)
    lane(m, far)
    vault(m, far, BIG, (-1, 1))
    vault(m, far, LOW, (1,))
    riverside(m, far)
    flanks(m, far)
    towers(m, far)
    terraces(m, far)
    villiers(m, far)
    save(m, far, "charing-cross", ground=GROUND)


def approach(far):
    m = Shape(MATERIALS)
    m.far = far
    viaduct(m, far)
    save(m, far, "charing-cross-viaduct", (97, -87))


for far in (False, True):
    station(far)
    approach(far)
