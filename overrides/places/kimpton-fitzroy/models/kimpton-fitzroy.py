"""The Kimpton Fitzroy, the former Hotel Russell, on the east side of Russell Square. Charles Fitzroy Doll built it from 1892 to 1900.

u = 0 is the north end of the outline on the square and v = 0 the line of the railings. OSM gives the plan. The survey gives the
roofs, the chimneys and the place of the walls. The photos give the fronts: three of them were measured together with the survey.
The south side stands behind trees in every photo, so it repeats the north side."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 24.8, 21
C = 34.15                                   # the middle of the front
WALL = 4.25                                 # the front wall, and the north wall of the end pavilion below
NORTH = 1.8
TERRA, DARK, BRICK, SLATE, GREEN, GLASS, SASH, IRON = "terracotta", "terracotta:dark", "brick", "slate", "green", "glass", "sash", "iron"
LOOKS = {TERRA: (0xC4A07E, 0, .8), DARK: (0x98775C, 0, .85), BRICK: (0x945945, 0, .9), SLATE: (0x3F444A, 0, .75), GREEN: (0x74AE90, 0, .7),
         GLASS: (0x3C464C, .1, .2), SASH: (0xDCDAD2, 0, .7), IRON: (0x202327, .1, .6)}
# The storeys: the ledges of the turrets, and the bottom and top of the windows.
LEDGES = (31.7, 35.85, 39.25, 42.7)
CORNICE = 46.45
UPPER = (49.35, 52.2)
FIRST, SECOND, THIRD, FOURTH = (33.0, 35.4), (36.9, 38.55), (39.65, 41.95), (43.1, 45.2)
FIFTH, SIXTH, SEVENTH = (47.4, 48.85), (49.95, 51.45), (52.7, 54.1)
FLOORS = (FIRST, SECOND, THIRD, FOURTH, FIFTH, SIXTH, SEVENTH)
EAVE = 55.7
# The long sides: a place on the wall and the way along it, from the square to Herbrand Street.
SIDES = {"north": ((.33, 13.42), (.3081, .9513)), "south": ((64.97, .148), (.2952, .9554))}


def mirror(u):
    return 2 * C - u


class Hotel(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (530133.75, 182097.4), (530175.07, 182046.63), LEVEL)
        self.near = near

    # Walls.
    def strips(self, w, s0, s1, rows, d=0):
        """A flat wall made of bands: (bottom, top, material). From afar, thin bands join the one below."""
        if not self.near and rows:
            thick = [list(rows[0])]
            for z0, z1, name in rows[1:]:
                if z1 - z0 < 1.3 and len(rows) > 5 and z1 < CORNICE or thick[-1][2] == name:
                    thick[-1][1] = z1
                else:
                    thick.append([z0, z1, name])
            rows = thick
        for z0, z1, name in rows:
            w.relief(name, s.box(s0, z0, s1, z1), d, d, "none")

    def lights(self, w, c, half, z0, z1, d, rail=.5, plain=False):
        """White sash with two panes of glass."""
        if not self.near:
            w.relief(GLASS, s.box(c - half, z0, c + half, z1), d, d, "none")
            return
        w.relief(SASH, s.box(c - half, z0, c + half, z1), d, d, "none")
        if plain:
            w.relief(GLASS, s.box(c - half + .08, z0 + .08, c + half - .08, z1 - .08), d + .02, d + .02, "none")
            return
        m = z0 + (z1 - z0) * rail
        for a, b in ((z0 + .09, m - .04), (m + .04, z1 - .07)):
            w.relief(GLASS, s.box(c - half + .08, a, c + half - .08, b), d + .02, d + .02, "none")

    def pair(self, w, c, floor, half=.62, d=0, name=TERRA, rail=.5, deep=False):
        """Two lights in one stone frame. They lie on the frame, or behind it if deep is set."""
        z0, z1 = floor
        if not self.near:
            self.lights(w, c, half, z0, z1, d + .06)
            return
        if not deep:
            w.box(name, c - half - .2, c + half + .2, z0 - .14, z1 + .2, d, d + .1, (4,))
            for a in (-1, 1):
                self.lights(w, c + a * (half + .08) / 2, (half - .08) / 2, z0, z1, d + .12, rail)
            return
        out = s.box(c - half - .2, z0 - .14, c + half + .2, z1 + .2)
        panes = [s.box(c + a, z0, c + b, z1) for a, b in ((-half, -.08), (.08, half))]
        w.relief(name, out.difference(s.union_all(panes)), d, d + .12)
        for a in (-1, 1):
            self.lights(w, c + a * (half + .08) / 2, (half - .08) / 2, z0, z1, d + .02, rail)

    def row(self, w, s0, s1, floors):
        """From afar, a row of windows is one band. It is lower than the windows, so that the wall keeps its tone."""
        for z0, z1 in floors:
            w.relief(GLASS, s.box(s0, z0 + .35, s1, z1 - .15), .05, .05, "none")

    def arched(self, w, c, half, z0, top, d=0, name=TERRA, front=True):
        """A tall dark window with a round head in a moulded frame."""
        steps = 5
        hole = w.opening(c, half, z0, top, True, steps) if self.near else s.box(c - half, z0, c + half, top - .3 * half)
        if self.near:
            ring = w.opening(c, half + .28, z0, top + .28, True, steps).difference(hole)
            w.relief(name, ring, d, d + .14, "all" if front else "none")
            w.relief(IRON, hole, d + .02, d + .02, "none")
            w.relief(GLASS, w.opening(c, half - .1, z0 + .1, top - .1, True, steps), d + .04, d + .04, "none")
            w.box(IRON, c - half, c + half, top - half - .1, top - half + .02, d, d + .07, (4,))
        else:
            w.relief(GLASS, hole, d + .05, d + .05, "none")

    def ledge(self, w, s0, s1, z, depth=.2, high=.24, d=0, name=TERRA, ends=True):
        if self.near:
            w.box(name, s0, s1, z - high, z, d, d + depth, (4,) if ends else (3, 4, 5))

    def cornice(self, w, s0, s1, d=0, ends=True, top=CORNICE):
        """The main cornice with its blocks, over a carved frieze."""
        if not self.near:
            w.box(TERRA, s0, s1, top - .5, top, d - .1, d + .75, (3, 4, 5))
            return
        w.sweep(TERRA, [(d, top - .85), (d + .14, top - .72), (d + .14, top - .38), (d + .72, top - .3), (d + .8, top), (d, top)], s0, s1, ends)
        w.row(DARK, s0, s1, .9, .3, top - .66, top - .34, d + .14, d + .6)

    def carving(self, w, c, half, z, d=0, r=.17, lumps=False):
        """A panel of carved leaves."""
        if self.near:
            if not lumps:
                w.box(DARK, c - half, c + half, z - r, z + r, d, d + .06, (4,))
                return
            for k in np.linspace(-1, 1, 3):
                w.bump(DARK, c + k * half * .7, z + .05 * (-1) ** round(k), r * (1.15 if abs(k) < .1 else .9), d, .1, 5)

    # Balconies.
    def balustrade(self, w, s0, s1, z, d, top=.92):
        """A balustrade of terracotta on the edge of a balcony."""
        if not self.near:
            w.box(TERRA, s0, s1, z, z + top, d - .2, d, (3, 5))
            return
        w.box(TERRA, s0, s1, z, z + .2, d - .22, d, (0, 4))
        w.box(TERRA, s0, s1, z + top - .2, z + top, d - .26, d + .04)
        n = max(1, round((s1 - s0) / .72))
        for k in range(n):
            c = s0 + (k + .5) * (s1 - s0) / n
            w.box(TERRA, c - .08, c + .08, z + .2, z + top - .2, d - .18, d - .04, (0, 1))
        for c in np.linspace(s0, s1, max(2, round((s1 - s0) / 3.2) + 1)):
            w.box(TERRA, c - .16, c + .16, z, z + top + .02, d - .28, d + .05, (0,))

    def iron(self, w, s0, s1, z, d=1.0, back=0):
        """An iron balcony on brackets. z is the top of its floor."""
        if not self.near:
            w.box(IRON, s0, s1, z - .2, z + .7, back, d, (3, 4, 5))
            return
        w.box(IRON, s0, s1, z - .2, z, back, d, () if back else (4,))
        w.box(IRON, s0, s1, z + .92, z + 1.02, d - .1, d)
        w.box(IRON, s0, s1, z + .08, z + .16, d - .08, d - .02, (0, 4))
        n = max(2, round((s1 - s0) / .9))
        for k in range(n + 1):
            c = s0 + .06 + k * (s1 - s0 - .12) / n
            w.box(IRON, c - .05, c + .05, z + .1, z + .94, d - .09, d - .01, (0, 1, 4))
        for c in (s0 + .05, s1 - .05):
            w.box(IRON, c - .04, c + .04, z + .92, z + 1.02, back, d, (0, 2, 4))
        if s1 - s0 > 4:
            for c in np.arange(s0 + 1.2, s1 - .6, 2.6):
                w.box(DARK, c - .11, c + .11, z - .5, z - .2, back, d - .35, (1, 4))

    def arcade(self, w, s0, s1, n, d, z=LEDGES[0], top=LEDGES[1], shields=True):
        """An open gallery: round arches on thin columns, with a balustrade below and a second one on its roof."""
        rail, spring = z + .92, z + 2.65
        if not self.near:
            w.box(TERRA, s0, s1, spring + .3, top + .92, 0, d, (3, 4, 5))
            w.box(TERRA, s0, s1, z - .32, rail, 0, d, (3, 4, 5))
            return
        pitch = (s1 - s0) / n
        half = pitch / 2 - .13
        steps = 5
        holes = [w.opening(s0 + (k + .5) * pitch, half, z, spring + half * 1.05, True, steps) for k in range(n)]
        face = s.box(s0, spring - .02, s1, top - .15)
        w.relief(TERRA, face.difference(s.union_all(holes)), d - .3, d, "all")
        for k in range(n + 1):
            c = s0 + k * pitch
            w.lathe(TERRA, c, d - .15, [(.15, rail), (.11, rail + .55), (.1, spring - .3), (.18, spring)], 5)
            if shields and 0 < k < n:
                w.relief(SASH, s.Polygon([(c - .2, spring + .85), (c, spring + .55), (c + .2, spring + .85), (c + .2, spring + 1.15), (c - .2, spring + 1.15)]), d + .05, d + .05, "none")
        w.box(TERRA, s0, s1, top - .22, top, 0, d + .16, (4,))
        self.balustrade(w, s0, s1, z, d + .02)
        self.balustrade(w, s0, s1, top, d + .06)
        w.box(TERRA, s0, s1, z - .32, z, 0, d + .16, (4,))

    def corbel(self, w, c, z=LEDGES[0] - .32, d=1.0, half=.17):
        """The scroll under a balcony, on top of a fluted column."""
        if not self.near:
            return
        rows = [(.25, z - 1.3), (.45, z - .8), (d - .03, z - .5), (d, z)]
        for (d0, z0), (d1, z1) in zip(rows, rows[1:]):
            w.m.hexa(TERRA, [w.at(c + a, h, k) for h, k in ((z0, d0), (z1, d1)) for a, k in ((-half, k), (half, k), (half, 0), (-half, 0))], (0, 1, 4))
        w.lathe(TERRA, c, .26, [(.34, 26.4), (.28, 26.9), (.28, 27.6), (.22, 27.7), (.21, 29.4), (.36, 29.9)], 5, half=True)

    # Turrets.
    def octagon(self, u, v, a, faces, dome=TERRA):
        """A corner turret with eight sides and an onion dome. a is half its width. faces lists the ways, in degrees from u, that have windows."""
        k, n = 1 / np.cos(np.pi / 8), 8
        start = np.pi / 8
        self.lathe(TERRA, u, v, [(a * k, LEDGES[0] if self.near else FOOT), (a * k, EAVE - .7)], n, start)
        if self.near:
            for z in (*LEDGES, *UPPER):
                self.lathe(TERRA, u, v, [(a * k, z - .3), (a * k + .2, z - .05), (a * k, z + .1)], n, start)
        r = a * k
        self.lathe(TERRA, u, v, [(r, CORNICE - .95), (r + .15, CORNICE - .8), (r + .15, CORNICE - .4), (r + .75, CORNICE - .32), (r + .8, CORNICE), (r, CORNICE + .02)]
                   , n, start) if self.near else None
        if self.near:
            self.lathe(TERRA, u, v, [(a * 1.12, FOOT), (a * 1.12, 26.5), (a * 1.04, 26.6), (a * 1.04, 29.85), (a * 1.1, 29.95), (a * 1.04, 30.15), (a * 1.04, LEDGES[0])], 14, start)
        e = EAVE - .7
        if self.near:
            self.lathe(DARK, u, v, [(r, e), (r + .1, e + .1), (r + .1, e + .7), (r + .22, e + .8)], n, start)
        shape = [(r + .22, e + .8), (r + .12, e + 1.5), (.9 * r, e + 2.1), (.6 * r, e + 2.65), (.24 * r, e + 3.0), (.15, e + 3.4)]
        self.lathe(dome, u, v, shape if self.near else [(r, e), (.95 * r, e + 2), (0, e + 3.4)], n, start)
        if self.near:
            self.lathe(dome, u, v, [(.15, e + 3.4), (.26, e + 3.7), (.12, e + 3.95), (.2, e + 4.25), (.16, e + 4.5), (0, e + 4.7)], 6)
        for way in faces:
            t = np.radians(way)
            out, along = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
            p = np.array([u, v]) + a * out
            w = self.front(p, p + along, (u, v))
            for z0, z1 in FLOORS if self.near else [(33, 54)]:
                self.lights(w, 0, .33 if self.near else .22, z0 + .05, z1 - .05, .02)
            if self.near and way % 90:
                w.relief(IRON, s.box(-.24, 26.9, .24, 29.3), .09, .12)

    def spire(self, u, v):
        """A round turret with a pointed roof of green tiles."""
        r, n = 2.25, 12 if self.near else 6
        z = CORNICE - .1
        self.lathe(TERRA, u, v, [(r, z), (r, EAVE - 1.0)], n)
        for q in UPPER if self.near else ():
            self.lathe(TERRA, u, v, [(r, q - .25), (r + .14, q - .1), (r + .14, q), (r, q + .08)], n)
        self.lathe(DARK, u, v, [(r, EAVE - 1.0), (r + .1, EAVE - .9), (r + .1, EAVE - .2), (r + .25, EAVE)] if self.near else [(r, EAVE - 1), (r + .25, EAVE)], n)
        cone = [(r + .25, EAVE), (1.95, EAVE + .8), (1.45, EAVE + 2.6), (.6, EAVE + 5.5)]
        self.lathe(GREEN, u, v, cone if self.near else [cone[0], cone[2], cone[3]], n)
        self.lathe(IRON, u, v, [(.6, EAVE + 5.5), (.28, EAVE + 6.6), (.09, EAVE + 7.3), (.08, EAVE + 8.5), (.17, EAVE + 8.6), (0, EAVE + 8.8)] if self.near
                   else [(.6, EAVE + 5.5), (0, EAVE + 8.3)], 6)
        for way in (-135, -90, -45):
            t = np.radians(way)
            out, along = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
            p = np.array([u, v]) + r * np.cos(np.pi / n) * out
            w = self.front(p, p + along, (u, v))
            for z0, z1 in ((47.4, 48.7), (50.2, 51.6), (53.1, 54.5)) if self.near else [(47.4, 54.5)]:
                self.lights(w, 0, .34 if self.near else .22, z0, z1, .06)
        if self.near:                        # the dormer in the green roof
            w = self.front((u, v - 1.75), (u + 1, v - 1.75), (u, v))
            w.box(IRON, -.38, .38, EAVE + .5, EAVE + 2.0, -.9, .1)
            self.lights(w, 0, .26, EAVE + .65, EAVE + 1.8, .13)
            w.gable(IRON, -.5, .5, EAVE + 2.0, .4, -1.1, .2)

    # Gables. All shapes are lists of (distance from the middle, height above the eaves) for the right half.
    def gable(self, w, c, half, crown, thick=.4, d=0, bands=.38):
        """A tall gable with stripes and a moulded edge."""
        if not self.near:
            half = [half[k] for k in (0, 3, 5, len(half) - 5, len(half) - 1)] if len(half) == 13 else [*half[::3], half[-1]]
        shape = s.Polygon([*((c + x, z) for x, z in half), *((c - x, z) for x, z in reversed(half) if x > 0)])
        z0, z1 = shape.bounds[1], shape.bounds[3]
        if self.near:
            edge = shape.difference(shape.buffer(-.16, join_style="mitre")).difference(s.box(c - 9, z0 - 1, c + 9, z0 + .05))
            for k in range(int((crown - z0) / bands) + 1):
                band = s.box(c - 9, z0 + k * bands, c + 9, min(crown, z0 + (k + 1) * bands))
                w.relief(TERRA if k % 2 else BRICK, shape.intersection(band), d, d, "none")
            w.relief(TERRA, shape.intersection(s.box(c - 9, crown, c + 9, z1 + 1)), d, d, "none")
            w.relief(TERRA, edge, d - thick - .05, d + .1)
        else:
            w.relief(TERRA, shape, d - thick, d)
        t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(shape))]
        v = w.map(np.array(t), d - thick)
        self.add(DARK, v if w.flip else v[:, ::-1])

    def finial(self, w, c, z, d=-.2):
        if self.near:
            w.lathe(TERRA, c, d, [(.16, z - .1), (.1, z + .15), (.24, z + .4), (.12, z + .6), (.2, z + .8), (0, z + 1.05)], 6)

    def oculus(self, w, c, z, r=.36, d=0):
        if self.near:
            ring = s.Point(c, z).buffer(r, quad_segs=3)
            w.relief(DARK, s.Point(c, z).buffer(r + .3, quad_segs=3).difference(ring), d, d + .18)
            w.relief(SASH, ring, d + .03, d + .03, "none")
            w.relief(GLASS, ring.buffer(-.08), d + .05, d + .05, "none")

    # Roofs and chimneys.
    def range(self, name, a, b, profile, ends=True):
        """A roof that keeps its section from a to b. The outside of the building is on the right."""
        self.sweep(name, [a, b], profile, ends=ends)

    def stack(self, u0, v0, u1, v1, z0, top, turn=None):
        """A striped chimney with a heavy cap."""
        ring = np.array([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], float)
        if turn is not None:                 # u and v count along a side and into it
            o, way = np.array(turn[0]), np.array(turn[1])
            across = np.array([way[1], -way[0]]) * (1 if turn is SIDES["north"] else -1)
            ring = o + ring[:, :1] * way + ring[:, 1:] * across
        shape = s.geometry.polygon.orient(s.Polygon(ring))
        if not self.near and (top < 59.5 or top == 63.0):
            return
        if not self.near:
            self.block(DARK, shape, z0, top)
            return
        body = top - .95
        n = int((body - z0) / .6)
        for k in range(n):
            self.sides(TERRA if k % 2 else BRICK, shape, z0 + k * (body - z0) / n, z0 + (k + 1) * (body - z0) / n)
        path = np.asarray(shape.exterior.coords)[:-1]
        self.sweep(DARK, path, [(0, body), (.2, body + .3), (.2, body + .42), (.06, body + .45), (.06, top)], True)
        self.flat(DARK, shape.buffer(.06, join_style="mitre"), top)

    def gable_roof(self, c, half, ridge, front, back, eave=EAVE - .2):
        """The roof behind a gable, that runs back into the main roof."""
        for q in (-1, 1):
            self.face(SLATE, [(c + q * half, front, eave), (c, front, ridge), (c, back, ridge), (c + q * half, back, eave)], (q, 0, 1))


CROWNS = {                                   # the right half of the three kinds of gable on the square
    1: [(3.5, EAVE), (3.42, EAVE + .3), (3.1, EAVE + 1.0), (2.55, EAVE + 1.55), (2.1, EAVE + 1.8), (2.1, EAVE + 2.6), (1.55, EAVE + 2.7), (1.15, EAVE + 3.1),
        (.95, EAVE + 3.9), (1.0, EAVE + 4.05), (.75, EAVE + 4.5), (.35, EAVE + 4.8), (0, EAVE + 4.85)],
    2: [(4.35, EAVE), (4.3, EAVE + .35), (3.9, EAVE + 1.1), (3.2, EAVE + 1.8), (2.35, EAVE + 2.2), (2.35, EAVE + 3.5), (1.75, EAVE + 3.6), (1.2, EAVE + 4.3),
        (.95, EAVE + 5.2), (1.05, EAVE + 5.35), (0, EAVE + 6.35)]}


def front(m):
    """The front on the square."""
    w = m.front((0, WALL), (1, WALL), (0, 20))
    m.strips(w, 3, mirror(3), [(FOOT, 31.7, TERRA), (31.7, 35.6, BRICK), (35.6, CORNICE, TERRA)])
    if not m.near:
        m.strips(w, 3, mirror(3), [(CORNICE, 49.0, TERRA), (49.0, 49.75, BRICK), (49.75, 51.7, TERRA), (51.7, 52.45, BRICK), (52.45, EAVE, TERRA)])
    for side in (lambda u: u, mirror):
        go = lambda a, b: sorted((side(a), side(b)))
        # The upper walls of the three bays, and the dark slots between them.
        for a, b in ((4.4, 11.95), (13.0, 21.75), (22.85, 28.6)):
            m.strips(w, *go(a, b), [(CORNICE, 49.0, BRICK), (49.0, 49.15, TERRA), (49.15, 49.75, BRICK), (49.75, 51.7, TERRA), (51.7, 52.45, BRICK), (52.45, 54.3, TERRA),
                                    (54.3, 54.6, BRICK), (54.6, 54.9, TERRA), (54.9, 55.2, BRICK), (55.2, EAVE, TERRA)] if m.near else [])
            for q in (a, b) if m.near else ():
                x = side(q)
                m.box(TERRA, x - .12, WALL - .12, x + .12, WALL + 2.5, CORNICE, EAVE - .1, (0,))
                if m.near:
                    m.lathe(TERRA, x, WALL - .12, [(0, 48.6), (.15, 49.0), (.15, EAVE), (.26, EAVE + .2), (0, EAVE + .8)], 5)
            m.ledge(w, *go(a, b), EAVE, .22)
            m.ledge(w, *go(a, b), 52.5, .08, .12)
            m.ledge(w, *go(a, b), 49.75, .08, .12)
        for a, b in ((11.95, 13.0), (21.75, 22.85)):
            p, q = go(a, b)
            if not m.near:
                m.strips(w, p, q, [(49.2, EAVE, SLATE)], .05)
                continue
            m.strips(w, p, q, [(CORNICE, 49.2, BRICK)])
            m.face(SLATE, [(p, WALL + 1.2, 49.2), (q, WALL + 1.2, 49.2), (q, WALL + 1.9, 53), (p, WALL + 1.9, 53)], (0, -1, .1))
            m.face(SLATE, [(p, WALL + .3, 51.6), (q, WALL + .3, 51.6), (q, WALL + 2.6, 56.6), (p, WALL + 2.6, 56.6)], (0, -1, 1))
            m.flat(TERRA, s.box(p, WALL, q, WALL + 1.3), 49.2)
            c = (p + q) / 2
            hole = w.opening(c, .4, 49.2, 51.1, True, 6)
            w.relief(TERRA, s.box(p, 49.2, q, 51.6).difference(hole), -.3, 0)
            if m.near:
                m.lathe(TERRA, c, WALL - .05, [(.1, 51.6), (.26, 51.8), (.1, 52.0), (.18, 52.2), (0, 52.5)], 6)
                x = side(a if a < 20 else b) + (.25 if side is not mirror else -.25) * (1 if a < 20 else -1)
                m.box(IRON, x - .08, WALL - .2, x + .08, WALL - .02, 36.9, 48.9)
                m.box(IRON, x - .22, WALL - .35, x + .22, WALL, 48.5, 49.1)
        # Windows. The numbers are the middles of the pairs.
        for a, b in ((5.5, 11.1), (13.5, 14.8), (20.1, 21.4), (23.3, 27)) if not m.near else ():
            m.row(w, *go(a, b), (FOURTH, FIFTH, SIXTH, SEVENTH))
        for u in (6.1, 8.3, 10.45, 14.15, 20.8, 23.95, 26.3) if m.near else ():
            for z in (SECOND, THIRD, FOURTH, FIFTH, SIXTH, SEVENTH):
                if u == 20.8 and z[0] < 40:
                    continue
                m.pair(w, side(u), z, .6, rail=.62 if z in (SECOND, THIRD) else .5)
            m.carving(w, side(u), .8, 45.55, 0)
        for u in (15.7, 19.2) if m.near else ():
            m.lights(w, side(u), .3, *SEVENTH, .02)
        # The gallery on the first floor, and the windows behind it.
        d = WALL - 3.2
        m.arcade(w, *go(4.6, 15.95), 8, d)
        m.arcade(w, *go(18.95, C - 6.4), 6, d)
        for u in (5.9, 8.4, 10.9, 13.4, 20.1, 22.7, 25.3) if m.near else ():
            m.lights(w, side(u), .5, 32.7, 34.6, .03)
        p, q = go(15.95, 18.95)
        w.box(TERRA, p, q, LEDGES[0] - .3, LEDGES[1], 0, d, (4,))
        m.pair(w, (p + q) / 2, FIRST, .72, d, rail=.6)
        m.ledge(w, p, q, LEDGES[0], .16, .3, d)
        m.ledge(w, p, q, LEDGES[1], .16, .3, d)
        for a, b in ((7.0, 16.4), (18.6, C - 6.4)):
            for z in (LEDGES[2], LEDGES[3]):
                m.iron(w, *go(a if a > 8 else 4.7, b), z)
        # The ground floor.
        for u in (5.95, 8.55, 11.15, 13.75, 17.45, 20.6, 23.15, 25.7):
            m.arched(w, side(u), .72 if u != 17.45 else .6, 26.75, 30.6)
        for u in (4.75, 7.25, 9.85, 12.45, 15.05, 19.3, 21.9, 24.45, 27.1):
            m.corbel(w, side(u), d=d + .1)
        m.ledge(w, *go(4.4, C - 6.3), 26.55, .3, .5)
        # The bay that rises through four storeys.
        bay(m, side(17.5))
        # The cornice, in the parts between the turret, the bay and the middle.
        m.cornice(w, *go(4.4, 15.3), ends=False)
        m.cornice(w, *go(19.7, C - 6.2), ends=False)
        # Gables.
        for c, kind in ((8.43, 1), (17.4, 2), (26.35, 1)):
            x = side(c)
            m.gable(w, x, CROWNS[kind], EAVE + (2.6 if kind == 1 else 3.5))
            if kind == 1:
                m.oculus(w, x, EAVE + .95)
                m.finial(w, x, EAVE + 4.85)
                m.ledge(w, x - 2.2, x + 2.2, EAVE + 2.65, .2, .2)
            else:
                m.ledge(w, x - 2.4, x + 2.4, EAVE + 2.25, .15, .2)
                m.ledge(w, x - 2.45, x + 2.45, EAVE + 3.55, .2, .2)
                for q in (-1.4, 0, 1.4) if m.near else ():
                    hole = w.opening(x + q, .27, EAVE + .4, EAVE + 1.55, True, 6)
                    w.relief(TERRA, w.opening(x + q, .47, EAVE + .4, EAVE + 1.75, True, 6).difference(hole), 0, .1)
                    w.relief(SASH, hole, .02, .02, "none")
                    w.relief(GLASS, hole.buffer(-.07), .04, .04, "none")
                m.carving(w, x, .5, EAVE + 4.6)
            half, ridge = (3.5, 57.7) if kind == 1 else (4.35, 58.8)
            m.gable_roof(x, half, ridge, WALL + .3, 10.5)


def bay(m, c):
    """A bay with slanting sides, and the small roofs on its shoulders."""
    half, wide, v = 1.25, 2.55, 2.9
    path = [(c - wide, WALL), (c - half, v), (c + half, v), (c + wide, WALL)]
    shape = s.Polygon([*path, (c, WALL + .5)])
    top = 49.6
    m.sweep(TERRA, path, [(0, LEDGES[1] - .05), (0, top)])
    m.flat(TERRA, shape, LEDGES[1] - .05, False)
    m.flat(TERRA, shape, top)
    if m.near:
        for z in (*LEDGES[1:], top):
            m.sweep(TERRA, path, [(0, z - .3), (.18, z - .12), (.18, z), (0, z + .08)])
        m.sweep(TERRA, path, [(0, CORNICE - .85), (.14, CORNICE - .72), (.14, CORNICE - .38), (.7, CORNICE - .3), (.78, CORNICE), (0, CORNICE + .01)])
    else:
        m.sweep(TERRA, path, [(0, CORNICE - .5), (.7, CORNICE - .4), (.7, CORNICE), (0, CORNICE + .01)])
    w = m.front(path[1], path[2], (c, 10))
    for z in (SECOND, THIRD, FOURTH, FIFTH):
        m.pair(w, half, z, .72, rail=.6)
    m.carving(w, half, .9, 45.4)
    if m.near:
        w.row(DARK, 0, 2 * half, .62, .24, CORNICE - .66, CORNICE - .34, .14, .58)
    for a, b in ((path[0], path[1]), (path[2], path[3])):
        q = m.front(a, b, (c, 10))
        for z in (SECOND, THIRD, FOURTH, FIFTH):
            if m.near:
                m.lights(q, q.length / 2, .33, *z, .02)
        if m.near:
            q.row(DARK, .1, q.length - .1, .55, .22, CORNICE - .66, CORNICE - .34, .14, .56)
    if not m.near:
        m.box(TERRA, c - 1.4, v + .1, c + 1.4, WALL + .1, top, 51.7, (0,))
        return
    # A window stands on the bay, between two half domes.
    m.box(TERRA, c - .95, v + .1, c + .95, WALL + .1, top, 51.9, (0,))
    w = m.front((c, v + .1), (c + 1, v + .1), (c, 10))
    m.pair(w, 0, (50.05, 51.35), .62)
    if m.near:
        w.gable(TERRA, -1.05, 1.05, 51.9, .5, -1.2, .12, True)
        m.lathe(TERRA, c, WALL - .3, [(.3, 51.9), (.35, 52.6), (.16, 52.9), (.2, 53.6), (0, 54.0)], 6)
    for q in (-1, 1):
        side = [(c + q * .95, v), (c + q * half, v), (c + q * wide, WALL), (c + q * .95, WALL)]
        mid = [(c + q * .95, v + .25), (c + q * (half + .1), v + .35), (c + q * (wide - .45), WALL)]
        high = [(c + q * .95, WALL - .3), (c + q * 1.05, WALL - .2), (c + q * 1.1, WALL)]
        for low, up, z0, z1 in ((side[:3], mid, top, 50.7), (mid, high, 50.7, 51.8)):
            for k in range(2):
                m.face(DARK, [(*low[k], z0), (*low[k + 1], z0), (*up[k + 1], z1), (*up[k], z1)], (q * .6, -1, .8))


def middle(m):
    """The middle of the front: two tall piers with a bow window between them, the door, the great arch and the two green spires."""
    e1, e2, v = 6.3, 2.13, 2.58
    w = m.front((0, v), (1, v), (0, 20))
    for q in (-1, 1):
        a, b = sorted((C + q * e1, C + q * e2))
        m.box(TERRA, a, v, b, WALL + .5, FOOT, CORNICE, (0,))
        m.strips(w, a + .75, b - .75, [(37.0, 45.0, BRICK)], .02)
        x = (a + b) / 2
        for z in (37.3, 40.9, 43.8) if m.near else ():
            tall_window(m, w, x, z)
        if not m.near:
            for z in (37.3, 40.9, 43.8):
                m.lights(w, x, .3, z, z + 1.6, .04)
        path = [(a, WALL + .3), (a, v), (b, v), (b, WALL + .3)]
        if m.near:
            for z in (LEDGES[0], LEDGES[1], 43.3):
                m.sweep(TERRA, path, [(0, z - .35), (.2, z - .15), (.2, z), (0, z + .08)])
            m.sweep(TERRA, path, [(0, 35.9), (.12, 35.9), (.12, 36.85), (0, 36.95)])
            m.sweep(TERRA, path, [(0, CORNICE - .85), (.14, CORNICE - .72), (.14, CORNICE - .38), (.7, CORNICE - .3), (.78, CORNICE), (0, CORNICE + .01)])
            w.row(DARK, a, b, .75, .26, CORNICE - .66, CORNICE - .34, .14, .58)
            for r in (a + .06, b - .74):
                w.box(TERRA, r, r + .68, 37.0, CORNICE - .8, 0, .1, (0, 1, 4))
                w.relief(DARK, s.Point(r + .34, 37.0).buffer(.42, quad_segs=3).intersection(s.box(r - 1, 37.0, r + 2, 39)), .1, .25)
            m.carving(w, x, .4, 45.35)
            m.pair(w, x, FIRST, .68, rail=.6, deep=True)
            m.pair(w, x, (30.0, 31.0), .66, deep=True)
            m.pair(w, x, (26.7, 28.35), .66, deep=True)
            w.relief(DARK, s.box(x - .8, 28.75, x + .8, 29.45), 0, .08)
            m.carving(w, x, .65, 29.1, .08, .16, True)
            m.ledge(w, a, b, 29.95, .1, .18)
            for r in (a + .52, b - .52):
                statue(m, w, r)
        else:
            m.sweep(TERRA, path, [(0, CORNICE - .5), (.7, CORNICE - .4), (.7, CORNICE), (0, CORNICE + .01)])
            for z in (FIRST, (26.7, 28.35)):
                m.lights(w, x, .66, *z, .04)
        m.spire(C + q * 4.16, 5.25)
    # The bow windows between the piers, with an iron balcony on two floors.
    t = np.linspace(-1, 1, 6 if m.near else 4)
    bow = [(C + e2 * x, 4.35 - 1.0 * (1 - x * x) ** .5) for x in t]
    m.sweep(TERRA, bow, [(0, LEDGES[1]), (0, CORNICE - .4)])
    if m.near:
        for z in (39.0, 42.5):
            m.sweep(TERRA, bow, [(0, z - .3), (.12, z - .2), (.12, z), (0, z + .05)])
        m.sweep(TERRA, bow, [(0, CORNICE - 1.0), (.12, CORNICE - .85), (.12, CORNICE - .5), (.5, CORNICE - .42), (.55, CORNICE - .15), (0, CORNICE - .14)])
    m.flat(TERRA, s.Polygon([*bow, (C, 6)]), CORNICE - .15)
    for a, b in zip(bow, bow[1:]):
        f = m.front(a, b, (C, 10))
        for z0, z1 in ((36.9, 38.55), (39.9, 41.95), (43.2, 45.0)):
            half = f.length / 2 - .1
            if m.near:
                m.lights(f, f.length / 2, half, z0, z1, .03, .62)
    back = m.front((0, WALL), (1, WALL), (0, 20))
    for z in LEDGES[2:] if m.near else ():
        m.iron(back, C - e2, C + e2, z, WALL - v - .1)
    # The gallery of three arches over the door.
    m.arcade(back, C - e2, C + e2, 3, WALL - v - .15)
    m.pair(back, C, (32.7, 34.8), 1.4)
    # The door: a round arch in a deep frame, at the top of the steps.
    face = m.front((0, v + .1), (1, v + .1), (0, 20))
    half, top, sill = 1.45, 30.1, 25.65
    door = face.opening(C, half, sill, top, True, 12 if m.near else 4)
    lip = face.opening(C, half + .5, sill, top + .5, True, 12)
    wall = s.box(C - e2, FOOT, C + e2, LEDGES[0] - .3)
    face.relief(TERRA, wall.difference(door), -.9, 0, "all" if m.near else "holes")
    m.flat(TERRA, s.box(C - half, v + .1, C + half, v + 1.05), sill)
    inner = m.front((0, v + 1.0), (1, v + 1.0), (0, 20))
    inner.relief(IRON, door, 0, 0, "none")
    if m.near:
        face.relief(DARK, lip.difference(door), 0, .16)
        inner.relief(GLASS, inner.opening(C, half - .12, 28.55, top - .12, True, 12), .03, .03, "none")
        for k in range(6):
            for r in range(3):
                x = C - half + .1 + k * (2 * half - .2) / 6
                inner.relief(GLASS, s.box(x + .06, 25.85 + r * .88, x + (2 * half - .2) / 6 - .06, 26.63 + r * .88), .03, .03, "none")
        for q in (-1, 1):
            face.lathe(TERRA, C + q * (half + .25), .2, [(.24, 25.7), (.24, 26.4), (.17, 26.5), (.15, 28.2), (.26, 28.5), (.26, 28.65)], 8)
            m.carving(face, C + q * 1.5, .5, 30.9, 0, .28, True)
        m.carving(face, C, .3, 30.95, .1, .34, True)
    # The great arch between the spires.
    v = 3.2
    w = m.front((0, v), (1, v), (0, 20))
    t = np.linspace(0, np.pi, 17 if m.near else 6)
    hole = s.Polygon([(C - 2.85, 46.3), (C + 2.85, 46.3), *zip(C + 2.85 * np.cos(t), 48.5 + 3.0 * np.sin(t))])
    w.relief(TERRA, s.box(C - 3.6, 46.35, C + 3.6, 52.9).difference(hole), -.6, 0, "all")
    m.flat(TERRA, s.box(C - 4.2, v - .6, C + 4.2, v + 2.2), CORNICE - .1)
    inner = m.front((0, v + 1.9), (1, v + 1.9), (0, 20))
    m.strips(inner, C - 3.6, C + 3.6, [(46.3, 47.3, TERRA), (47.3, 48.9, TERRA), (48.9, 50.2, BRICK), (50.2, 52.4, TERRA), (52.4, 54.3, BRICK)])
    for z in ((47.4, 48.7), (50.5, 52.0)):
        for q in (-1.05, 0, 1.05) if m.near else (0,):
            m.lights(inner, C + q, .4, *z, .03)
    if m.near:
        ring = s.Polygon([(C - 3.2, 48.2), (C - 2.85, 48.2), *zip(C + 2.85 * np.cos(t[::-1]), 48.5 + 3.0 * np.sin(t)), (C + 2.85, 48.2), (C + 3.2, 48.2), *zip(C + 3.2 * np.cos(t), 48.5 + 3.35 * np.sin(t))])
        w.relief(DARK, ring.buffer(0), 0, .18)
        m.ledge(w, C - 3.6, C + 3.6, 52.9, .22)
        m.ledge(w, C - 3.6, C + 3.6, 52.1, .1, .12)
        w.bump(DARK, C, 51.9, .4, .1, .3)
        for q in (-1, 1):
            w.relief(BRICK, s.Point(C + q * 2.65, 51.5).buffer(.36, quad_segs=3), .02, .02, "none")
    small = [(2.75, 52.9), (2.7, 53.35), (2.3, 53.6), (1.65, 54.4), (1.5, 55.9), (1.85, 56.0), (1.85, 56.25), (.8, 56.3), (.8, 57.65), (.9, 57.8), (.42, 58.3), (0, 59.05)]
    m.gable(w, C, small, 52.95, .6)
    if m.near:
        m.ledge(w, C - 1.95, C + 1.95, 56.2, .15, .2)
        m.ledge(w, C - .95, C + .95, 57.75, .12, .14)
        m.carving(w, C, .5, 57.0, 0, .22, True)
        for q in (-1, 1):
            m.lights(w, C + q * .5, .28, 53.3, 54.6, .02)
            m.carving(w, C + q * 1.85, .5, 53.7, 0, .22, True)
            w.bump(TERRA, C + q * 1.4, 56.6, .42, -.25, .5)
    # The slate roof behind it.
    base, high = s.box(C - 5.9, 5.6, C + 5.9, 17.4), s.box(C - 4.2, 8, C + 4.2, 16.6)
    skirt(m, base, high, 54.5, 61.2)


def skirt(m, base, high, z0, z1, name=SLATE):
    """A roof with four steep sides and a flat top. Both shapes are boxes."""
    a, b = (np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:-1] for q in (base, high))
    for q in (a, b):
        q[:] = np.roll(q, -np.argmin(q.sum(1)), 0)
    for k in range(4):
        j = (k + 1) % 4
        way = a[j] - a[k]
        m.face(name, [(*a[k], z0), (*a[j], z0), (*b[j], z1), (*b[k], z1)], (way[1], -way[0], .5))
    m.flat(name, high, z1)


def statue(m, w, c):
    """A queen under a canopy."""
    w.lathe(DARK, c, .18, [(.1, 31.9), (.3, 32.5), (.36, 32.9)], 6)
    w.lathe(TERRA, c, .2, [(.3, 32.9), (.24, 33.6), (.17, 34.1), (.23, 34.35), (.09, 34.5), (.13, 34.7), (0, 34.9)], 6)
    w.lathe(DARK, c, .18, [(.3, 34.95), (.4, 35.1), (.4, 35.45), (.1, 35.7)], 6)


def ends(m):
    """The pavilions at the two ends of the front, each with a large gable, a chimney and two turrets."""
    north = m.front((NORTH, 0), (NORTH, 1), (20, 0))
    o, way = (np.array(x) for x in SIDES["south"])
    south = m.front(o, o + way, (0, 20))
    m.octagon(3.04, 4.84, 1.7, (180, 225, 270))
    m.octagon(2.9, 18.6, 1.7, (180, 225, 135), SLATE)
    m.octagon(mirror(3.04), 4.84, 1.7, (270, 315, 0))
    second = o + way * 19 - np.array([way[1], -way[0]]) * 1.0
    m.octagon(*second, 1.7, (0, 315, 45), SLATE)
    for w, shift in ((north, 0), (south, .55)):
        q = lambda v: v + shift
        a, b = q(4.6), q(17.6)
        m.strips(w, a, b, [(FOOT, 31.7, TERRA), (31.7, 35.6, BRICK), (35.6, 36.9, TERRA), (36.9, 45.2, BRICK), (45.2, CORNICE, TERRA)])
        rows = [(CORNICE, 48.9, BRICK), (48.9, 49.75, BRICK), (49.75, 51.6, TERRA), (51.6, 52.5, BRICK), (52.5, 54.1, TERRA), (54.1, 55.0, DARK)]
        m.strips(w, a, b, rows if m.near else [(CORNICE, 54.1, BRICK), (54.1, 55.0, DARK)])
        for z in (39.0, 40.6, 42.3, 44.4) if m.near else ():
            m.strips(w, a, q(9.9), [(z, z + .22, TERRA)], .02)
        for z in (50.0, 50.6, 51.2, 52.9, 53.5) if m.near else ():
            m.strips(w, a, q(9.9), [(z, z + .28, BRICK)], .02)
        if not m.near:
            m.row(w, q(10.7), q(14.8), FLOORS[1:2] + FLOORS[3:])
        for v in (11.3, 14.2) if m.near else ():
            for z in FLOORS[1:]:
                m.pair(w, q(v), z, .62, rail=.62 if z in (SECOND, THIRD) else .5)
            m.carving(w, q(v), 1.2, 54.55, 0, .25)
            m.carving(w, q(v), .8, 45.5)
        m.carving(w, q(8.0), 1.2, 54.55, 0, .25)
        for v in (9.85, 13.0) if m.near else ():
            w.box(TERRA, q(v) - .13, q(v) + .13, 36.9, 60.0 if v < 10 else 58.9, 0, .16, (0, 4))
        m.ledge(w, a, b, 52.5, .08, .12)
        m.ledge(w, a, b, 49.75, .08, .12)
        m.arcade(w, q(6.4), q(16.9), 8, 1.0)
        for v in (11.3, 14.2) if m.near else ():
            m.lights(w, q(v), .5, 32.7, 34.7, .03)
        for z in LEDGES[2:]:
            m.iron(w, q(6.4), q(17), z)
        for v in (8.3, 11.4, 14.5):
            m.arched(w, q(v), .8, 26.75, 30.7)
        for v in (6.75, 9.85, 12.95, 16.2):
            m.corbel(w, q(v), d=1.1)
        m.ledge(w, a, b, 26.55, .3, .5)
        m.cornice(w, a, b, ends=False)
        # The large gable. Its middle is not the middle of the wall, because the chimney stands beside it.
        half = [(4.9, 55.0), (4.75, 55.6), (4.2, 56.7), (3.4, 57.7), (2.3, 58.7), (1.65, 59.0), (1.65, 59.4), (1.2, 59.6), (.95, 60.1), (.95, 60.6), (.7, 61.1), (.3, 61.4), (0, 61.45)]
        m.gable(w, q(11.5), half, 58.6)
        m.oculus(w, q(11.4), 56.5, .5)
        m.finial(w, q(11.4), 61.4)
        m.ledge(w, q(6.6), q(16.3), 55.1, .16, .16)
        m.ledge(w, q(9.8), q(13), 58.4, .16, .16)
    # The chimneys that stand on the end walls.
    m.stack(NORTH, 6.2, 3.4, 9.7, 50, 62.7)
    m.stack(6.75, .02, 10.2, 1.6, 50, 62.7, SIDES["south"])


def long_side(m, name, last, first, count):
    """A side street, from the second turret to the end at Herbrand Street."""
    o, way = (np.array(x) for x in SIDES[name])
    w = m.front(o, o + way, o + (np.array([way[1], -way[0]]) if name == "north" else np.array([-way[1], way[0]])) * 5)
    m.strips(w, first - 1, last, [(FOOT, 31.7, TERRA), (31.7, 35.6, BRICK), (35.6, 36.2, TERRA), (36.2, 45.2, BRICK), (45.2, CORNICE, TERRA), (CORNICE, 49.0, BRICK), (49.0, 49.4, TERRA)])
    step = (last - first - .6) / count
    if not m.near:
        m.row(w, first + .6, last - .6, (FIRST, *FLOORS[1:4], FIFTH))
        w.box(SASH, first + 1, last - 1, 50, 53, -1.7, -.55, (0, 4))
    for k in range(count):
        c = first + .3 + (k + .5) * step
        for z in (FIRST, *FLOORS[1:4], FIFTH) if m.near else ():
            m.pair(w, c, z, .55, rail=.6 if z != FIFTH else .5)
        m.carving(w, c, .7, 45.5)
        if m.near or k % 2:
            m.arched(w, c, .62 if m.near else .95, 26.9, 30.6, front=False)
        if m.near:
            w.box(TERRA, c - step / 2 - .22, c - step / 2 + .22, 26.5, 31.4, 0, .3, (0, 4))
        for z, d in ((49.45, -.1), (51.6, -.75)) if m.near else ():       # two rows of dormers
            x = c + (.35 if z > 50 else 0)
            w.box(SASH, x - .62, x + .62, z, z + 1.45, d - 1.0, d, (0,))
            w.box(SASH, x - .75, x + .75, z + 1.45, z + 1.6, d - 1.2, d + .14)
            for q in (-.4, 0, .4):
                w.relief(GLASS, s.box(x + q - .16, z + .2, x + q + .16, z + 1.3), d + .02, d + .02, "none")

    m.balustrade(w, first, last, LEDGES[0], .75)
    w.box(TERRA, first, last, LEDGES[0] - .3, LEDGES[0], 0, .85, (4,))
    for z in LEDGES[1:]:
        m.iron(w, first, last, z, .9)
    m.cornice(w, first - .5, last, ends=False)
    m.ledge(w, first, last, 49.4, .14, .2)
    m.ledge(w, first, last, 26.55, .2, .5)
    return w


def north_end(m, w):
    """The end at Herbrand Street: a bay with a gable over a porch, and a plain bay of brick."""
    a, b, e = 25.6, 30.6, 36.05
    m.strips(w, a, e, [(FOOT, 33.3, TERRA), (33.3, 45.4, BRICK), (45.4, CORNICE, TERRA)])
    m.strips(w, a, b, [(CORNICE, 49.6, BRICK), (49.6, 51.5, TERRA), (51.5, 52.4, BRICK), (52.4, 54.2, TERRA), (54.2, 54.6, BRICK)])
    m.strips(w, b, e, [(CORNICE, 49.0, BRICK), (49.0, 49.4, TERRA)])
    c = (a + b) / 2
    for z in (FOURTH, FIFTH, SIXTH, SEVENTH):
        m.pair(w, c, z, .62)
    if m.near:
        m.iron(w, a, b, LEDGES[3])
    # The porch rises through three storeys.
    w.box(TERRA, a + .1, b - .1, FOOT, 40.2, 0, .5, (0, 4))
    m.strips(w, a + .5, b - .5, [(33.4, 36.0, BRICK), (36.6, 39.2, BRICK)], .52)
    m.pair(w, c, (33.8, 35.7), .75, .52)
    m.pair(w, c, (36.9, 38.8), .75, .52)
    m.arched(w, c, .95, 25.0, 29.2, .5, DARK)
    for z in (31.7, 33.3, 36.4, 40.2):
        m.ledge(w, a + .1, b - .1, z, .2, .25, .5)
    m.gable(w, c, [(x * .72, 54.6 + (z - EAVE) * .7) for x, z in CROWNS[1]], 56.4)
    m.finial(w, c, 58)
    side_roof(m, w, c, 2.5)
    for v in (a, b):
        w.box(TERRA, v - .15, v + .15, CORNICE, 55, -2, .15)
    for z in (36.6, 39.9, 43.1):
        m.lights(w, 33.2, .36, z, z + 1.7, .11)
        if m.near:
            w.box(TERRA, 32.65, 33.75, z - .18, z + 1.9, 0, .09, (4,))
    m.oculus(w, 33.2, 34.6, .4)
    for v in (32.3, 34.1):
        m.arched(w, v, .42, 29.2, 31.9, front=False)
    m.cornice(w, a, e, ends=False)
    m.ledge(w, b, e, 33.4, .16)


def south_end(m, w):
    """The tower at the south-east corner. Only its foot and one side show in the photos."""
    out = m.plan([(530216.24, 182072.04), (530219.05, 182064.28)])
    o, way = (np.array(x) for x in SIDES["south"])
    foot = [o + 42 * way + np.array([way[1], -way[0]]) * .3, out[1] + (-.15, -.1), out[0] + (-.1, -.15), out[0] + (-.6, -5.5)]
    shape = s.geometry.polygon.orient(s.Polygon(foot))
    for z0, z1, name in ((FOOT, 32.5, TERRA), (32.5, 54.9, BRICK), (54.9, 55.5, TERRA), (55.5, 58.2, BRICK), (58.2, 58.7, TERRA)) if m.near else ((FOOT, 32.5, TERRA), (32.5, 58.7, BRICK)):
        m.sides(name, shape, z0, z1)
    m.flat(SLATE, shape, 58.4)
    ring = np.asarray(shape.exterior.coords)
    for a, b in zip(ring, ring[1:]):
        f = m.front(a, b, shape.centroid.coords[0])
        if f.length < 3:
            continue
        for x in (f.length * .28, f.length * .72) if m.near else (f.length / 2,):
            for z in (33.8, 37.2, 40.6, 44.0, 47.4, 50.8, 55.9)[:: 1 if m.near else 2]:
                if b[0] - a[0] < 0 and a[1] < 46 or z < 50 and np.hypot(*(b - out[0])) > 9 and a[1] < 44 and b[1] < 44:
                    continue
                m.lights(f, x, .4, z, z + 1.6, .11)
                if m.near:
                    f.box(TERRA, x - .56, x + .56, z - .16, z + 1.76, 0, .09, (4,))
        if m.near:
            f.box(TERRA, 0, f.length, 32.3, 32.6, 0, .15, (4,))
            f.box(TERRA, 0, f.length, 54.9, 55.3, 0, .2, (4,))


def back(m):
    """The plain brick range on Herbrand Street, the yard, all roofs and the chimneys."""
    e0, e1 = m.plan([(530177.56, 182119.08), (530216.24, 182072.04)])
    w = m.front((e0[0], 47.4), (e1[0], 47.6), (40, 0))
    long = e1[0] - e0[0]
    m.strips(w, .45, long, [(FOOT, 28.5, TERRA), (28.5, 49.5, BRICK)] if m.near else [(FOOT, 49.5, BRICK)])
    m.ledge(w, .3, long, CORNICE, .3, .4)
    m.ledge(w, .3, long, 49.5, .12, .25)
    if not m.near:
        m.row(w, 2, long - 1.5, [(z, z + 1.4) for z in (29.6, 33.4, 37.8, 42.4, 47.0)])
    for k in range(17 if m.near else 0):
        for z in (26.0, 29.6, 33.4, 36.9, 40.0, 43.3, 47.0):
            m.lights(w, 2 + k * (long - 3.5) / 16, .5, z, z + 1.6, .03, plain=True)
    yard = s.Polygon([(29.6, 17.4), (56, 17.4), (60.2, 33), (57.6, 35.3), (21.4, 35.3), (19.4, 26), (22.6, 21.2), (29.6, 21.2)])
    o, way = np.array(SIDES["north"][0]), np.array(SIDES["north"][1])
    p, q = np.array(SIDES["south"][0]), np.array(SIDES["south"][1])
    body = s.Polygon([(NORTH, WALL), (66.2, WALL), p + 42.5 * q, (71.5, 47.5), o + 36.05 * way, o + 5 * way]).difference(yard)
    m.flat(SLATE, body, 48.95)
    ring = np.asarray(s.geometry.polygon.orient(yard, -1).exterior.coords)[:-1]
    m.sweep(BRICK, ring, [(0, 28), (0, 49)], True)
    if m.near:
        for a, b in zip(ring, np.roll(ring, -1, 0)):
            f = m.front(a, b, 2 * a - (40, 26))
            for x in np.arange(1.8, f.length - 1, 3.8):
                for z in (40.6, 44.6):
                    m.lights(f, x, .5, z, z + 1.6, .03, plain=True)
    m.flat(SLATE, yard, 29)
    for u0, v0, u1, v1, z in ((30.4, 17.4, 50.4, 35.3, 38.2), (50.4, 17.4, 56.4, 30, 32.6)):
        m.block(BRICK, s.box(u0, v0, u1, v1), 28, z, SLATE)
    # The main roof along the square. It is one roof from gable to gable, below the slate block in the middle.
    m.range(SLATE, (NORTH + .3, WALL), (66.0, WALL), [(-.5, EAVE - .3), (-6.85, 58.95), (-13.0, 55.0), (-13.15, 48.5)])
    # The two long sides and Herbrand Street.
    m.range(SLATE, o + 36 * way, o + 5 * way, [(0, 49.3), (-1.9, 53.9), (-7, 57.1), (-12.2, 54.4), (-12.4, 48.5)])
    m.range(SLATE, p + 12 * q, p + 43 * q, [(0, 49.3), (-1.9, 53.9), (-7, 57.0), (-12.2, 54.4), (-12.4, 48.5)])
    m.range(SLATE, (72, 47.55), (9, 47.35), [(0, 49.4), (-6, 54.2), (-12, 50.8), (-12.1, 48.5)])
    m.block(SLATE, s.box(22.4, 13, 29.8, 21.0), 48, 58.9)
    m.block(SLATE, s.Polygon([(16.5, 15), (22.5, 15), (22.5, 21.3), (19.5, 25)]), 40, 48.95)
    # Chimneys: first those of the front, in pairs, then those of the sides, by the distance along the side and into the building.
    for u0, v0, u1, v1, top in ((11.4, 5.8, 13.2, 9.8, 62.4), (21.6, 6.6, 23, 10.2, 63.1), (27.6, 7.3, 28.9, 12.4, 66.1)):
        m.stack(u0, v0, u1, v1, 55.6, top)
        m.stack(mirror(u1), v0, mirror(u0), v1, 55.6, top)
    for a, n0, n1, top in ((24.8, 3.3, 6.6, 60.0), (18.0, 2.6, 6.6, 61.0), (12.4, 2.6, 6.4, 60.9), (6.6, 3.6, 7.0, 60.5), (17.9, 9.0, 12.2, 59.2), (12.6, 9.6, 12.2, 59.2)):
        m.stack(a - .65, n0, a + .65, n1, 54, top, SIDES["north"])
    for a, n0, n1, top in ((19.0, 2.6, 6.6, 63.1), (28.2, 2.4, 5.4, 60.9), (37.8, 2.4, 5.8, 60.8), (24.0, 9.6, 12.2, 59.4), (33.2, 8.6, 11.2, 59.2)):
        m.stack(a - .65, n0, a + .65, n1, 54, top, SIDES["south"])
    m.stack(64, 11.9, 65.4, 13.8, 55, 63.0)


def railings(m):
    """The low wall, the piers and the iron bars along the pavement, and the steps to the door."""
    gap = 3.35                                # half the width of the steps between the piers
    runs = [((1.7, 17.2), (.2, 13.2)), ((.2, 13.2), (.2, .2)), ((.2, .2), (C - gap, .2)), ((C + gap, .2), (65.3, .2)), ((65.3, .2), (65.9, 3.6))]
    for a, b in runs:
        f = m.front(a, b, (34, 20))
        long = f.length
        f.box(TERRA, 0, long, FOOT, 25.15 if m.near else 26.4, -.35, 0, (0,))
        if not m.near:
            continue
        n = max(1, round(long / 3.3))
        for k in range(n + 1):
            c = k * long / n
            f.box(TERRA, c - .3, c + .3, FOOT, 26.6, -.5, .1, (0,))
        for z in (25.3, 26.25):
            f.box(IRON, 0, long, z, z + .1, -.22, -.12, (4,))
        for c in np.arange(.6, long - .4, .6):
            f.box(IRON, c - .05, c + .05, 25.15, 26.3, -.22, -.12, (0, 1, 4))
    # The steps. In the simple file they are a ramp.
    top, foot, v1 = 25.65, 24.62, 2.7
    for q in (-1, 1):                        # low walls beside the steps
        a, b = sorted((C + q * gap, C + q * (gap - .3)))
        m.box(TERRA, a, .2, b, 2.7, FOOT, 26.45, (0,))
    if m.near:
        n = 7
        for k in range(n):
            z = foot + (k + 1) * (top - foot) / n
            m.box(SASH, C - gap + .3, .15 + k * (v1 - .5) / n, C + gap - .3, v1, FOOT, z, (0, 4))
        for u in (C - gap, C + gap):
            m.lathe(IRON, u, .4, [(.3, 26.6), (.3, 26.8), (.16, 27.1), (.2, 27.5), (.07, 27.8), (.07, 28.9), (.13, 29.0)], 6)
            m.lathe(SASH, u, .4, [(.13, 29.0), (.26, 29.3), (.2, 29.55)], 6)
            m.lathe(IRON, u, .4, [(.24, 29.55), (.1, 29.85), (0, 30.15)], 6)
    else:
        m.face(SASH, [(C - gap, 0, foot), (C + gap, 0, foot), (C + gap, v1 - .3, top), (C - gap, v1 - .3, top)], (0, 0, 1))
        m.face(SASH, [(C - gap, v1 - .3, top), (C + gap, v1 - .3, top), (C + gap, v1 + .1, top), (C - gap, v1 + .1, top)], (0, 0, 1))


def tall_window(m, w, x, z):
    """A narrow window in the brick of the piers, under a small gable or a plain head."""
    m.lights(w, x, .32, z, z + 1.6, .05)
    w.surround(TERRA, s.box(x - .32, z, x + .32, z + 1.6), .2, 0, .14)
    if z == 40.9:
        w.gable(TERRA, x - .75, x + .75, z + 1.95, .42, 0, .22)
        w.box(TERRA, x - .75, x + .75, z + 1.8, z + 1.95, 0, .22)


def side_roof(m, w, c, half, eave=54.5, ridge=56.6):
    """The roof behind the gable on Bernard Street."""
    for q in (-1, 1):
        f = np.array([w.at(c + q * half, eave, -.3), w.at(c, ridge, -.3), w.at(c, ridge, -7), w.at(c + q * half, eave, -7)])[[[0, 1, 2], [0, 2, 3]]]
        up = np.cross(f[0][1] - f[0][0], f[0][2] - f[0][0])[1] > 0
        m.add(SLATE, f if up else f[:, ::-1])


HERE, POINT = Path(__file__).parent, (530176, 182082)
for near, end in ((True, ""), (False, "-far")):
    m = Hotel(near)
    front(m)
    middle(m)
    ends(m)
    north_end(m, long_side(m, "north", 25.6, 7.0, 7))
    south_end(m, long_side(m, "south", 42.0, 20.9, 8))
    back(m)
    railings(m)
    m.finish(HERE / f"kimpton-fitzroy{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
