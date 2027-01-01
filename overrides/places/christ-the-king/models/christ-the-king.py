"""The Church of Christ the King in Gordon Square, by Raphael Brandon, from 1850 to 1854: a cathedral in small, with a rose window over Byng
Place. Its nave and the spire on the crossing were never finished.

u goes along Byng Place from the west end of the nave to the chapel in the east, v goes from Byng Place into the church and z is above sea
level, all in metres. OSM gives the place, the survey the roofs and the widths. Two photos of the front on Byng Place, measured together
with the survey, give the heights of the walls and windows. The north side and the west end are not in any photo, so they are plainer."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 25, 20.9
STONE, WALL, SHADE, SLATE, LEAD, GLASS, BRICK = "stone", "stone:wall", "stone:shade", "slate", "lead", "glass", "brick"
LOOKS = {STONE: (0xCFC2A4, 0, .85), WALL: (0xC1A77E, 0, .9), SHADE: (0x8F846D, 0, .9), SLATE: (0x5A5652, 0, .75), LEAD: (0x777572, 0, .75),
         GLASS: (0x353D42, .1, .25), BRICK: (0xA79A80, 0, .9)}
MID = 11.9                                   # the middle line of nave and choir
UPPER, AISLE = 5.8, (0, 21.2)                # half the width of the high part, and the walls of the aisles in the south and the north
CROSS, ARM = 30.5, 4.6                       # the middle of the transept, and half the distance between its turrets
EAST = 53.3                                  # the east wall of the choir
PARAPET, RIDGE = 48.2, 53.1                  # the high part
LOW, LEAN = 37.6, 41.2                       # the parapet of the aisles, and the top of their roofs


class Church(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (529704.6, 182131.3), (529733.3, 182151.6), LEVEL)
        self.near = near

    def lancet(self, c, half, z0, top, steps=3):
        """The outline of a window with a pointed head."""
        rise = min(1.75 * half, top - z0 - .1)
        t = np.linspace(0, 1, steps + 1)[1:]
        arc = [(half * (1 - k ** 1.7), top - rise + rise * np.sin(k * np.pi / 2)) for k in t]
        return s.Polygon([(c - half, z0), (c + half, z0), (c + half, top - rise), *((c + x, z) for x, z in arc), *((c - x, z) for x, z in arc[-2::-1]), (c - half, top - rise)])

    def light(self, w, c, half, z0, top, d=0, frame=.2):
        """A pointed window in a moulded frame."""
        if not self.near:
            w.relief(GLASS, s.box(c - half * .8, z0, c + half * .8, top - half * .8), d + .05, d + .05, "none")
            return
        hole = self.lancet(c, half, z0, top)
        out = self.lancet(c, half + frame, z0, top + 1.4 * frame)
        w.relief(STONE, out.difference(hole), d, d + .16)
        w.relief(GLASS, hole, d + .02, d + .02, "none")

    def group(self, w, c, count, pitch, half, z0, top, d=0):
        """Some lights side by side, with thin columns between them."""
        for k in range(count):
            x = c + (k - (count - 1) / 2) * pitch
            self.light(w, x, half, z0, top, d)
        if self.near:
            for k in range(count + 1):
                x = c + (k - count / 2) * pitch
                w.box(STONE, x - .08, x + .08, z0, top - half, d, d + .26, (0, 4))
            w.box(STONE, c - count * pitch / 2 - .15, c + count * pitch / 2 + .15, z0 - .25, z0, d, d + .3, (4,))

    def corbels(self, w, a, b, top, parapet=1.0):
        """A parapet on a row of small blocks."""
        if not self.near:
            w.box(SHADE, a, b, top - parapet, top, -.3, .2, (3, 5))
            return
        w.box(SHADE, a, b, top - parapet, top, -.35, .16, (0,))
        w.box(STONE, a, b, top - parapet - .1, top - parapet + .08, 0, .28, (4,))
        n = max(1, round((b - a) / .62))
        for k in range(n):
            c = a + (k + .5) * (b - a) / n
            w.box(STONE, c - .13, c + .13, top - parapet - .38, top - parapet - .1, 0, .22, (4,))

    def spire(self, u, v, r, z0, z1, top, name=STONE):
        """A turret with eight sides, a row of small gables and a pointed roof. z1 is the foot of the roof."""
        n, t = 8, np.pi / 8
        if not self.near:
            self.lathe(name, u, v, [(r, z0), (r, z1), (0, top)], 6, t)
            return
        self.lathe(name, u, v, [(r, z0), (r, z1 - .1), (r * 1.15, z1), (r * .84, z1 + .35), (r * .5, z1 + .45 * (top - z1)), (r * .14, top - .4)], n, t)
        self.lathe(name, u, v, [(r * .14, top - .4), (.2, top - .25), (0, top)], 5)
        if r > .5:
            k = r / 1.1
            for a in np.arange(8) * np.pi / 4:   # small gables at the foot of the roof
                out, side = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
                p = np.array([u, v]) + out * r * .98
                q = [(*(p - side * .36 * k), z1), (*(p + side * .36 * k), z1), (*p, z1 + 1.35 * k)]
                back = (u + .3 * r * out[0], v + .3 * r * out[1], z1 + 1.35 * k)
                self.face(name, q, (*out, .1))
                self.face(name, [q[0], q[2], back], (*(-side), 1))
                self.face(name, [q[1], q[2], back], (*side, 1))
                self.face(SHADE, [(*(p + out * .02 - side * .14 * k), z1 + .08), (*(p + out * .02 + side * .14 * k), z1 + .08), (*(p + out * .02), z1 + .8 * k)], (*out, 0))

    def buttress(self, w, c, z1, half=.42, d=.75, slope=1.2):
        """A buttress with a small gable where it steps back."""
        if not self.near:
            w.box(WALL, c - half, c + half, FOOT, z1 - .6, 0, d * .7, (0, 4))
            return
        step = z1 - 4.2
        w.box(WALL, c - half, c + half, FOOT, step, 0, d, (0, 4))
        w.box(WALL, c - half * .85, c + half * .85, step, z1, 0, d * .55, (0, 4))
        w.gable(STONE, c - half * 1.15, c + half * 1.15, step, slope, 0, d + .06)
        w.box(STONE, c - half - .08, c + half + .08, 28.4, 28.6, 0, d + .1, (4,))

    def pitch(self, u0, v0, u1, v1, eave, top, name=SLATE, ends=None):
        """A roof with two slopes. Its ridge runs along the longer side, or along u if ends is "u"."""
        if ends == "u" or ends is None and u1 - u0 > v1 - v0:
            v = (v0 + v1) / 2
            for a, q in ((v0, -1), (v1, 1)):
                self.face(name, [(u0, a, eave), (u1, a, eave), (u1, v, top), (u0, v, top)], (0, q, 1))
        else:
            u = (u0 + u1) / 2
            for a, q in ((u0, -1), (u1, 1)):
                self.face(name, [(a, v0, eave), (a, v1, eave), (u, v1, top), (u, v0, top)], (q, 0, 1))

    def gable_wall(self, w, c, half, eave, top, thick=.6, d=0, name=STONE):
        """A gable that stands a little above the roof behind it."""
        shape = s.Polygon([(c - half, eave), (c + half, eave), (c, top)])
        w.relief(name, shape, d - thick, d)
        t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(shape))]
        v = w.map(np.array(t), d - thick)
        self.add(name, v if w.flip else v[:, ::-1])
        if self.near:
            for q in (-1, 1):
                w.beam(STONE, (c + q * (half + .05), eave), (c, top + .15), .26, thick + .3, d - thick / 2)

    def cross(self, u, v, z, side="u"):
        """A stone cross on a gable."""
        if not self.near:
            return
        self.box(STONE, u - .1, v - .1, u + .1, v + .1, z, z + 1.9, (0,))
        a = (.55, .09) if side == "u" else (.09, .55)
        self.box(STONE, u - a[0], v - a[1], u + a[0], v + a[1], z + 1.15, z + 1.37)


def high(m):
    """Nave and choir, with a slate roof, and pointed windows under the parapet."""
    for q in (-1, 1):
        v = MID + q * UPPER
        for u0, u1, cs, pins, pair in ((0, CROSS - 5.2, (2.8, 8.4, 14.0, 19.6), (5.6, 11.2, 16.8), True), (CROSS + 5.2, EAST, (38.8, 43.85, 48.9), (41.35, 46.4), False)):
            w = m.front((u0, v), (u1, v), (20, MID))
            w.relief(WALL, s.box(0, LOW - 1, u1 - u0, PARAPET - .5), 0, 0, "none")
            m.corbels(w, 0, u1 - u0, PARAPET)
            for u in cs:
                m.group(w, u - u0, 2 if pair else 1, 1.7, .52 if pair else .62, 42.3, 46.0)
            for u in pins:                   # a buttress with a small shrine and a pinnacle
                w.box(STONE, u - u0 - .5, u - u0 + .5, LOW, PARAPET - .2, 0, .32, (0, 4))
                if m.near:
                    w.box(STONE, u - u0 - .55, u - u0 + .55, 44.6, 44.85, 0, .75, (4,))
                    w.box(SHADE, u - u0 - .3, u - u0 + .3, 45.0, 46.6, .3, .34, (4,))
                    for x in (-.45, .45):
                        w.box(STONE, u - u0 + x - .09, u - u0 + x + .09, 44.8, 46.7, 0, .7, (0, 4))
                    w.gable(STONE, u - u0 - .62, u - u0 + .62, 46.7, 1.7, 0, .75)
                m.box(STONE, u - .45, v - .45, u + .45, v + .45, 47.5, 49.3, (0,))
                m.lathe(STONE, u, v, [(.62, 49.3), (.1, 51.9), (.2, 52.1), (0, 52.4)] if m.near else [(.55, 49.3), (0, 52.2)], 4, np.pi / 4)
    for u0, u1 in ((-.1, CROSS - 4), (CROSS + 4, EAST)):
        m.pitch(u0, MID - UPPER + .1, u1, MID + UPPER - .1, PARAPET - .6, RIDGE)
    # The west end is a plain wall, because the nave was to go on.
    w = m.front((0, MID - UPPER), (0, MID + UPPER), (20, MID))
    w.relief(BRICK, s.Polygon([(0, FOOT), (2 * UPPER, FOOT), (2 * UPPER, PARAPET), (UPPER, RIDGE + .3), (0, PARAPET)]), 0, .1, "all" if m.near else "none")
    m.group(w, UPPER, 3, 2.4, .8, 39, 45.5, .1)


def aisles(m):
    """The aisles, with their lean-to roofs, buttresses and pinnacles."""
    for q, v in zip((-1, 1), AISLE):
        wall = MID + q * UPPER
        for u0, u1, cs, pins in ((0, CROSS - 5.4, (3.2, 8.8, 14.4, 20.6), (6.0, 11.6, 17.5)), (CROSS + 5.4, EAST, (39.2, 44.3, 49.5), (41.7, 46.9))):
            w = m.front((u0, v), (u1, v), (20, MID))
            long = u1 - u0
            w.relief(WALL, s.box(0, FOOT, long, LOW - .5), 0, 0, "none")
            m.corbels(w, 0, long, LOW)
            if m.near:
                w.box(STONE, 0, long, 28.4, 28.6, 0, .14, (4,))
                w.box(STONE, 0, long, FOOT, 26.3, 0, .18, (0, 4))
            m.face(SLATE, [(u0, v, LOW - .5), (u1, v, LOW - .5), (u1, wall, LEAN), (u0, wall, LEAN)], (0, q, 1))
            for u in cs:
                c = u - u0
                if u < CROSS:
                    m.light(w, c, .75, 30.4, 36.0)
                    continue
                if not m.near:
                    m.light(w, c, 1.7, 30.4, 36.2)
                    continue
                out, hole = m.lancet(c, 2.0, 30.4, 36.5, 5), m.lancet(c, 1.65, 30.4, 36.05, 5)
                w.relief(STONE, out.difference(hole), 0, .18)
                eyes = [m.lancet(c + x, .55, 30.5, 34.1) for x in (-.75, .75)] + [s.Point(c, 34.85).buffer(.52, quad_segs=3)]
                w.relief(STONE, hole.difference(s.union_all(eyes)), .04, .04, "none")
                for e in eyes:
                    w.relief(GLASS, e, .02, .02, "none")
                w.reveal(STONE, eyes[2], .02, .1)
                w.box(STONE, c - .1, c + .1, 30.4, 33.3, .04, .2, (0, 4))
                w.box(STONE, c - 2.1, c + 2.1, 30.1, 30.4, 0, .28, (4,))
            for u in pins:
                m.buttress(w, u - u0, LOW - .2)
                if u > CROSS:
                    m.spire(u, v - q * .1, .55, LOW - .3, 39.6, 43.6)
        if q > 0:
            continue
        for u, y in ((52.2, v + .1), (EAST - .1, v + .9)):   # two pinnacles at the corner
            m.spire(u, y, .62, FOOT, 39.6, 43.9)
    m.sides(WALL, s.box(0, 0, .6, AISLE[1]), FOOT, LOW)
    for q, v in zip((-1, 1), AISLE):         # the ends of the aisles
        a, b = sorted((v, MID + q * UPPER))
        w = m.front((EAST, a), (EAST, b), (40, MID))
        long, c = b - a, (b - a) / 2
        w.relief(WALL, s.box(0, FOOT, long, 38.2), 0, 0, "none")
        m.gable_wall(w, c, c, 38.2, 42.6, .5, 0, WALL)
        out, hole = m.lancet(c + .2, 1.95, 29.8, 38.4, 5), m.lancet(c + .2, 1.6, 29.8, 37.9, 5)
        if q < 0:
            if m.near:
                w.relief(STONE, out.difference(hole), 0, .2)
                w.relief(GLASS, hole, .02, .02, "none")
                for x in (-.53, .53):
                    w.box(STONE, c + .2 + x - .08, c + .2 + x + .08, 29.8, 36.3, .02, .14, (0, 4))
                w.box(STONE, c - 1.9, c + 2.3, 29.5, 29.8, 0, .3, (4,))
            else:
                m.light(w, c + .2, 1.6, 29.8, 37.9)
        else:
            m.light(w, c, .8, 31, 35.5)


def transept(m):
    """The two arms of the transept. Each has two turrets, three tiers of windows and a gable. The one in the south has the rose window."""
    for q, v in ((-1, -1.1), (1, 25.2)):
        w = m.front((CROSS - 5.4, v), (CROSS + 5.4, v), (CROSS, MID))
        c = 5.4
        w.relief(WALL, s.box(0, FOOT, 2 * c, 44.9), 0, 0, "none")
        w.relief(STONE, s.box(0, 44.9, 2 * c, PARAPET), 0, 0, "none")
        m.gable_wall(w, c, 4.4, PARAPET, 54.1)
        for z in (26.3, 28.6, 37.5, 44.9) if m.near else ():
            w.box(STONE, 0, 2 * c, z - .22, z, 0, .2, (4,))
        m.group(w, c, 3, 2.35, .72, 38.3, 44.3)
        m.group(w, c, 3, 2.35, .72, 30.4, 36.6)
        if q < 0:
            rose(m, w, c, 48.05, 3.1)
        else:
            m.group(w, c, 3, 2.1, .6, 46.2, 50.4)
        if m.near:
            for x, z, r in ((0, 52.6, .36), (-1.15, 51.35, .26), (1.15, 51.35, .26)):
                hole = s.Point(c + x, z).buffer(r, quad_segs=3)
                w.relief(SHADE, hole, .02, .02, "none")
                w.relief(STONE, hole.buffer(.16).difference(hole), 0, .12)
        m.cross(CROSS, v + .3 * -q, 54.1)
        for x in (-ARM, ARM):
            u, y = CROSS + x, v - q * .55
            m.spire(u, y, 1.12, FOOT, 49.7, 55.7)
            if m.near:
                for z in (28.6, 37.5, 44.9, 48.3):
                    m.lathe(STONE, u, y, [(1.1, z - .25), (1.3, z - .1), (1.1, z + .1)], 8, np.pi / 8)
                for a in np.arange(8) * np.pi / 4:   # small arches below the pointed roof
                    p = np.array([u, y]) + 1.045 * np.array([np.cos(a), np.sin(a)])
                    side = np.array([-np.sin(a), np.cos(a)])
                    f = m.front(p, p + side, (u, y))
                    f.relief(SHADE, m.lancet(0, .2, 48.55, 49.75, 2), .02, .02, "none")
        # The long sides of the arm, above the aisles.
        a, b = sorted((v, MID + q * 5.5))
        for r in (-1, 1):
            u = CROSS + r * 5.0
            f = m.front((u, a), (u, b), (CROSS, MID))
            f.relief(WALL, s.box(0, FOOT, b - a, PARAPET - .5), 0, 0, "none")
            m.corbels(f, 0, b - a, PARAPET)
            for y in (MID + q * 8.2, MID + q * 10.6):
                m.light(f, y - a, .55, 42.3, 46.0)
        m.pitch(CROSS - 5.0, a + .4, CROSS + 5.0, b, PARAPET - .6, 52.7, ends="v")


def rose(m, w, c, z, r):
    """The rose window: twelve leaves round a small middle."""
    if not m.near:
        w.relief(GLASS, s.Point(c, z).buffer(r * .85, quad_segs=2), .06, .06, "none")
        return
    whole = s.Point(c, z).buffer(r, quad_segs=6)
    glass = whole.buffer(-.42)
    w.relief(STONE, whole.difference(glass), 0, .26)
    w.relief(GLASS, glass, .03, .03, "none")
    inner = r - .42
    for k in range(12):
        a = k * np.pi / 6
        d = np.array([np.cos(a), np.sin(a)])
        at = np.array([c, z])
        w.relief(STONE, s.LineString([at + .55 * d, at + .72 * inner * d]).buffer(.06, cap_style="flat"), .12, .12, "none")
        a += np.pi / 12
        d = np.array([np.cos(a), np.sin(a)])
        eye = s.Point(*(at + .8 * inner * d)).buffer(.46, quad_segs=2)
        w.relief(STONE, eye.difference(eye.buffer(-.1)), .12, .12, "none")
        w.relief(STONE, s.Point(*(at + .42 * d)).buffer(.17, quad_segs=1).difference(s.Point(*(at + .42 * d)).buffer(.1, quad_segs=1)), .12, .12, "none")
    ring = s.Point(c, z).buffer(.6, quad_segs=3)
    w.relief(STONE, ring.difference(ring.buffer(-.1)), .13, .13, "none")


def crossing(m):
    """The stump of the tower, with a turret at each corner, rows of blind arches and a low roof."""
    a, b, top = 4.7, 5.3, 56.0
    shape = s.box(CROSS - a, MID - b, CROSS + a, MID + b)
    m.sides(STONE, shape, 46, top)
    c = np.array([CROSS, MID])
    ring = np.asarray(s.geometry.polygon.orient(shape).exterior.coords)
    for p, q in zip(ring, ring[1:]):
        m.face(SLATE, [(*p, top), (*q, top), (*c, 58.2)], (*((p + q) / 2 - c), 9))
        w = m.front(p, q, c)
        long = w.length
        if m.near:
            w.box(STONE, 0, long, top - .3, top + .1, 0, .2, (4,))
            n = 7
            for k in range(n):
                x = 1.5 + (k + .5) * (long - 3) / n
                hole = m.lancet(x, .38, 51.0, 55.3)
                w.relief(SHADE, hole, .02, .02, "none")
                w.relief(STONE, m.lancet(x, .5, 51.0, 55.55).difference(hole), 0, .14)
        else:
            w.relief(SHADE, s.box(2, 52, long - 2, 54.6), .05, .05, "none")
    for x in (-1, 1):
        for y in (-1, 1):
            r = 1.45
            m.lathe(STONE, CROSS + x * a, MID + y * b, [(r, 46), (r, 56.4), (0, 56.45)], 8 if m.near else 6, np.pi / 8)
            if m.near:
                m.lathe(STONE, CROSS + x * a, MID + y * b, [(r, 49.6), (r + .15, 49.75), (r, 49.9)], 8, np.pi / 8)


def east(m):
    """The east front of the choir, high above the chapel."""
    w = m.front((EAST, MID - UPPER), (EAST, MID + UPPER), (40, MID))
    c = UPPER
    w.relief(WALL, s.box(0, FOOT, 2 * c, PARAPET), 0, 0, "none")
    m.gable_wall(w, c, c - .7, PARAPET, 53.9)
    if m.near:
        w.box(STONE, 0, 2 * c, 47.6, 47.85, 0, .2, (4,))
        w.box(STONE, 0, 2 * c, 39.4, 39.7, 0, .2, (4,))
    m.group(w, c, 3, 2.3, .78, 39.9, 46.9)
    for x, top in ((-1.75, 50.3), (0, 52.0), (1.75, 50.3)):
        m.light(w, c + x, .5, 48.2, top)
    m.cross(EAST - .3, MID, 53.9, "v")
    for q in (-1, 1):
        v = MID + q * UPPER
        m.spire(EAST - .5, v, 1.15, FOOT, 50.0, 55.7)
        if m.near:
            m.lathe(STONE, EAST - .5, v, [(1.13, 39.4), (1.33, 39.55), (1.13, 39.75)], 8, np.pi / 8)
        w.box(WALL, c + q * (c - .6) - .5, c + q * (c - .6) + .5, FOOT, 46.4, 0, 1.0, (0, 4))
        if m.near:
            w.gable(STONE, c + q * (c - .6) - .6, c + q * (c - .6) + .6, 46.4, 1.5, 0, 1.05)


def chapel(m):
    """The chapel behind the altar, with a slate roof, two dormers and a small spire of lead."""
    end, half, eave, ridge = 64.8, 4.4, 34.4, 39.3
    v0, v1 = MID - half, MID + half
    for v, q in ((v0, -1), (v1, 1)):
        w = m.front((EAST, v), (end, v), (60, MID))
        long = end - EAST
        w.relief(WALL, s.box(0, FOOT, long, eave - .4), 0, 0, "none")
        m.corbels(w, 0, long, eave, .8)
        if m.near:
            w.box(STONE, 0, long, 28.9, 29.1, 0, .14, (4,))
        for x in (1.9, 5.7, 9.5):
            m.group(w, x, 2, 1.45, .48, 29.4, 32.9)
        for x in (3.8, 7.6):
            m.buttress(w, x, eave - .9, .4, .7, 1.4)
    m.pitch(EAST, v0 + .2, end, v1 - .2, eave - .3, ridge)
    w = m.front((end, v0), (end, v1), (60, MID))
    w.relief(WALL, s.box(0, FOOT, 2 * half, eave), 0, 0, "none")
    m.gable_wall(w, half, half - .3, eave, ridge + .7)
    m.group(w, half, 2, 1.7, .6, 29.4, 33.6)
    if m.near:
        hole = s.Point(half, 36.2).buffer(.95, quad_segs=4)
        w.relief(GLASS, hole, .02, .02, "none")
        w.relief(STONE, hole.buffer(.3).difference(hole), 0, .2)
        for a in (0, np.pi / 3, 2 * np.pi / 3):
            d = np.array([np.cos(a), np.sin(a)])
            w.relief(STONE, s.LineString([(half, 36.2) - .95 * d, (half, 36.2) + .95 * d]).buffer(.05, cap_style="flat"), .08, .08, "none")
    m.cross(end - .3, MID, ridge + .6, "v")
    for v in (v0, v1):
        m.spire(end - .3, v, .8, FOOT, 38.6, 42.2)
    if m.near:
        for u in (59.0, 61.2):
            for q in (-1, 1):
                w = m.front((u - .7, MID + q * 3.1), (u + .7, MID + q * 3.1), (u, MID))
                w.box(LEAD, 0, 1.4, 35.6, 37.0, -1.4, 0, (0,))
                w.gable(LEAD, -.15, 1.55, 37.0, .6, -1.9, .12)
                for x in (.38, 1.02):
                    w.relief(GLASS, m.lancet(x, .2, 35.9, 36.9, 2), .02, .02, "none")
    m.box(LEAD, 59.5, MID - .6, 60.7, MID + .6, 38.6, 41.0, (0,))
    m.lathe(SLATE, 60.1, MID, [(1.15, 40.95), (.45, 42.1), (.1, 43.0), (0, 43.8)] if m.near else [(1.1, 40.95), (0, 43.5)], 4, np.pi / 4)


def low(m):
    """The low rooms on the north side, and the porch on Gordon Square."""
    m.block(WALL, s.box(20.8, AISLE[1] - .1, 54.5, 29.7), FOOT, 29.1, LEAD)
    m.block(WALL, s.box(25.8, 24, 35.2, 29.7), 28, 31.1, LEAD)
    m.block(WALL, s.box(54.4, 16.8, 66.6, 25.5), FOOT, 29.2, LEAD)
    m.sides(WALL, s.box(55, 22.7, 66.6, 25.5), 29, 34)     # the edge of the house next door
    m.face(SLATE, [(55, 22.6, 33.9), (66.6, 22.6, 33.9), (66.6, 25.5, 39.8), (55, 25.5, 39.8)], (0, -1, 1))
    m.face(WALL, [(55, 25.5, 33.9), (66.6, 25.5, 33.9), (66.6, 25.5, 39.8), (55, 25.5, 39.8)], (0, 1, 0))
    for u, q in ((55, -1), (66.6, 1)):
        m.face(WALL, [(u, 22.7, 33.9), (u, 25.5, 33.9), (u, 25.5, 39.8)], (q, 0, 0))
    m.sides(WALL, s.box(66.5, 21.5, 70.6, 25.5), FOOT, 32.6)
    m.pitch(66.5, 21.4, 70.6, 25.6, 32.5, 35.3, ends="u")
    w = m.front((70.6, 21.5), (70.6, 25.5), (60, 23))
    m.gable_wall(w, 2, 2, 32.6, 35.6, .4)
    m.light(w, 2, .85, 24.6 if m.near else 25, 29.6)
    back = m.front((66.5, 21.5), (66.5, 25.5), (70, 23))
    back.relief(WALL, s.Polygon([(0, 32.5), (4, 32.5), (2, 35.3)]), 0, 0, "none")
    w = m.front((66.6, 16.9), (66.6, 21.5), (60, 20))
    m.light(w, 2.3, .4, 26, 28.2)


HERE, POINT = Path(__file__).parent, (529723, 182162)
for near, end in ((True, ""), (False, "-far")):
    m = Church(near)
    high(m)
    aisles(m)
    transept(m)
    crossing(m)
    east(m)
    chapel(m)
    low(m)
    m.finish(HERE / f"christ-the-king{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
