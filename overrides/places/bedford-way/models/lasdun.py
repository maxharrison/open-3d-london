"""The parts that both ends of the long range on Bedford Way share, in the manner of the Institute of Education between them.

u goes along Bedford Way from north-west to south-east, v points at the street, so the back has negative v, and z is above sea level, all in
metres. u = 0 and u = 146.3 are the ends of the Institute of Education."""

import numpy as np
import shapely as s

from frame import Place

FOOT = 20.0
BRONZE, GLASS, DARK, CONCRETE, PALE, ROOF, RAIL, HEDGE = "bronze", "glass", "dark", "concrete", "concrete:pale", "roof", "rail", "hedge"
LOOKS = {BRONZE: (0x54565A, .2, .6), GLASS: (0x3B464C, .1, .2), DARK: (0x26272A, .1, .6), CONCRETE: (0xA79E8B, 0, .95), PALE: (0x9E9C95, 0, .95),
         ROOF: (0x5E6062, 0, .9), RAIL: (0xD8D8D4, 0, .6), HEDGE: (0x4C5C3A, 0, .95)}
STOREY, PANEL = 3.25, 1.15
TOP = [47.5 - k * STOREY for k in range(8)]  # the tops of the bands of panels
BACK, SET, WALL = -17.85, -2.5, -2.9         # the back wall, the wall of the highest storey on the street, and the wall under the storeys above
UNDER = TOP[4] - PANEL                       # the underside of the storeys that stand out over the street
WIDE = 11.5


def cut(a, corner, b, d=.6):
    """A corner with its point cut off, as two places."""
    a, c, b = (np.array(p, float) for p in (a, corner, b))
    return [tuple(c + d * (p - c) / np.linalg.norm(p - c)) for p in (a, b)]


class Lasdun(Place):
    def __init__(self, near, level):
        super().__init__(LOOKS, (529920.84, 182204.54), (530005.75, 182085.38), level)
        self.near = near

    def along_edges(self, path):
        path = np.asarray(path, float)
        for a, b in zip(path, path[1:]):
            way = b - a
            yield self.front(a, b, (a + b) / 2 + np.array([-way[1], way[0]]))

    def storey(self, path, top, panel=True, window=True):
        """One storey along a line in plan: a band of glass, and a band of bronze panels above it."""
        low, head = top - STOREY, top - PANEL
        if not self.near:
            if window:
                self.sweep(GLASS, path, [(0, low), (0, head)])
            if panel:
                self.sweep(BRONZE, path, [(0, head), (0, top)])
            return
        if window:
            self.sweep(GLASS, path, [(-.28, low), (-.28, head)])
            self.sweep(DARK, path, [(-.26, head - .62), (-.22, head - .62), (-.22, head - .52), (-.26, head - .52)])
        if panel:
            self.sweep(BRONZE, path, [(-.3, head), (0, head), (.04, head + .12), (.04, top - .08), (-.35, top)])
        for w in self.along_edges(path):
            long = w.length
            n = max(1, round(long / 1.22))
            for k in range(1, n) if long > 1.5 else ():
                c = k * long / n
                if window:
                    w.box(DARK, c - .05, c + .05, low, head, -.28, -.1, (0, 1, 4))
                if panel:
                    w.relief(DARK, s.box(c - .05, head + .12, c + .05, top - .08), .055, .055, "none")

    def upper(self, party, end):
        """The storeys that stand out over the street, from the wall of the next building round the free end."""
        line = lambda front: self.order([(party, BACK), *cut((party, BACK), (end, BACK), (end, front)), *cut((end, BACK), (end, front), (party, front)), (party, front)], end > party)
        path = line(SET)
        self.storey(path, TOP[0])
        self.flat(ROOF, s.Polygon(path), TOP[0] - .05)
        path = line(0)
        for top in TOP[1:4]:
            self.storey(path, top)
        self.storey(path, TOP[4], window=False)
        self.flat(ROOF, s.Polygon(path).intersection(s.box(-99, SET, 299, 0)), TOP[1] - .05)
        for front, low, high in ((0, FOOT, TOP[1]), (SET, TOP[1], TOP[0])):
            self.sweep(CONCRETE, self.order([(party, front), (party, BACK)], end > party), [(0, low), (0, high - .05)])

    def lower(self, party, end, front):
        """The storeys below them on the back and on the free end, as far as front."""
        path = self.order([(party, BACK), *cut((party, BACK), (end, BACK), (end, front)), (end, front)], end > party)
        self.storey(path, TOP[4], panel=False)
        for top in TOP[5:7]:
            self.storey(path, top)
        self.sweep(CONCRETE, path, [(0, FOOT), (0, TOP[7])])

    @staticmethod
    def order(path, right):
        """The outside of a path is on its right."""
        return path if right else path[::-1]

    def colonnade(self, a, b, door=None):
        """Fins of concrete with a low parapet and a wall of glass behind them. door is a place without a parapet."""
        self.flat(CONCRETE, s.box(a, WALL, b, 0), UNDER, False)
        self.sweep(GLASS if self.near else DARK, [(b, WALL), (a, WALL)], [(0, FOOT), (0, UNDER)])
        n = max(1, round((b - a) / 5.2))
        at = [a + .5 + k * (b - a - 1) / n for k in range(n + 1)]
        for c in at:
            self.box(CONCRETE, c - .45, WALL - .05, c + .45, -.12, FOOT, UNDER, (0, 1))
        for p, q in zip(at, at[1:]):
            if door and p < door < q:
                continue
            self.box(PALE, p + .45, -.75, q - .45, -.3, FOOT, 28.3)
            self.flat(ROOF, s.box(p + .45, WALL, q - .45, -.75), 28.0)
            if self.near:
                self.box(DARK, p + .5, -.32, q - .5, -.28, FOOT, 26.9, (0, 1))
                w = self.front((p, WALL), (q, WALL), (p, -9))
                for x in np.arange(1.7, w.length - .6, 1.25):
                    w.box(DARK, x - .05, x + .05, 28, UNDER, 0, .1, (0, 1))
                w.box(DARK, .45, w.length - .45, 30.5, 30.9, 0, .1, (1,))

    def closed_block(self, a, b):
        """The closed block that stands out to the pavement. Its top slopes down to the front of the storeys above."""
        front, high, low = 3.6, 34.4, 31.6
        for u, q in ((a, -1), (b, 1)):
            for points in ([(0, FOOT), (front, FOOT), (front, high), (0, low)], [(WALL, FOOT), (0, FOOT), (0, low), (WALL, low)]):
                self.face(CONCRETE, [(u, v, z) for v, z in points], (q, 0, 0))
        self.face(CONCRETE, [(a, front, FOOT), (b, front, FOOT), (b, front, high), (a, front, high)], (0, 1, 0))
        self.face(CONCRETE, [(a, front, high), (b, front, high), (b, 0, low), (a, 0, low)], (0, 0, 1))
        self.flat(ROOF, s.box(a, WALL, b, 0), low)
        self.sweep(DARK, [(b, WALL), (a, WALL)], [(0, FOOT), (0, UNDER)])
        self.flat(CONCRETE, s.box(a, WALL, b, 0), UNDER, False)
        # The planter along its foot.
        self.box(PALE, a, front - .1, b - .05, 3.98, FOOT, 27.0)
        self.box(HEDGE, a + .1, front, b - .15, 3.9, 27.0, 27.45)
        if self.near:
            for x in ((2 * a + b) / 3, (a + 2 * b) / 3):
                self.box(DARK, x - .05, front, x + .05, front + .015, 27.4, high - .05)
            for z in (27.6, 30.9):
                self.sweep(DARK, [(b + .012, .1), (b + .012, front + .012), (a - .012, front + .012), (a - .012, .1)], [(0, z), (0, z + .06)])

    def tower(self, a):
        """A tower for stairs and lifts, as at the Institute of Education."""
        high, low, b, back, mid = 60.3, 59.1, a + WIDE, -20.85, -11.3
        if self.near:                        # a slot in the back, dark above and closed with a panel below
            self.box(CONCRETE, a, back, a + 4.9, mid, FOOT, high)
            self.box(CONCRETE, a + 6.1, back, b, mid, FOOT, high)
            self.box(CONCRETE, a + 4.9, back + 1.2, a + 6.1, mid, FOOT, high - .4)
            self.box(ROOF, a + 4.9, back + .35, a + 6.1, back + 1.2, FOOT, 46.4)
            w = self.front((a + 4.9, back + 1.2), (a + 6.1, back + 1.2), (a + 5, 0))
            w.relief(DARK, s.box(0, 46.4, 1.2, high - .5), .02, .02, "none")
            for z in np.arange(46.9, high - .6, .7):
                w.box(BRONZE, 0, 1.2, z, z + .12, .02, .16, (2, 4))
        else:
            self.box(CONCRETE, a, back, b, mid, FOOT, high)
            w = self.front((a, back), (b, back), (a + 5, 0))
            w.relief(DARK, s.box(4.9, 46.4, 6.1, high - .5), .04, .04, "none")
        # Towards the street a wide box and a narrow one hang over the roof, with a lower part between them.
        self.box(CONCRETE, a + 7.7, mid, b, -4.6, 50.6, high, ())
        self.box(CONCRETE, a, mid, a + 2.9, -4.6, 48.6, high, ())
        self.box(CONCRETE, a + 2.9, mid, a + 7.7, -8.6, 47.4, low)
        w = self.front((a + 2.9, -4.6), (a + 2.9, -8.6), (a, -6))
        w.relief(DARK, s.box(1.6, 48.8, 4.0, high - .4), .03, .03, "none")
        if self.near:
            self.box(DARK, a + 8.4, mid, b - .7, -7.2, 47.4, 50.6, (0, 1))
            self.box(DARK, a + .5, mid, a + 2.9, -7.2, 47.4, 48.6, (0, 1))

    def stair(self, u0, u1, v0, z0, v1, z1):
        """Steps from the front at v0, z0 up to v1, z1. The simple file gets a ramp."""
        n = round((z1 - z0) / .16)
        if self.near:
            for k in range(n):
                self.box(PALE, u0, v1, u1, v0 + k * (v1 - v0) / n, z0 + k * (z1 - z0) / n - (4 if k == 0 else .05), z0 + (k + 1) * (z1 - z0) / n)
        else:
            run = (v0 - v1) / (z1 - z0) * .1
            self.face(PALE, [(u0, v0 + run, z0 - .1), (u1, v0 + run, z0 - .1), (u1, v1, z1), (u0, v1, z1)], (0, 1, 2))
            for u, q in ((u0, -1), (u1, 1)):
                self.face(PALE, [(u, v0 + run, z0 - .1), (u, v1, z1), (u, v1, FOOT), (u, v0 + run, FOOT)], (q, 0, 0))

    def slope(self, name, u, v0, z0, v1, z1, width, depth):
        """A bar that climbs with a stair. z is the height of its middle."""
        self.beam(name, (u, z0, -v0), (u, z1, -v1), width, depth, (0, 1, 0))
