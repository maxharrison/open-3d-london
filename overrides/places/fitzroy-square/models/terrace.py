"""The houses of Fitzroy Square, drawn bay by bay. The four scripts beside this file say what stands where. Robert Adam designed the
square. The east and the south side have fronts of Portland stone, from 1792 to 1798. The north and the west side followed until
1835 in painted stucco.

u goes along a side from left to right, seen from the square, and v goes into the houses. d is the way out from the front. Heights
count from 28.2 m above the sea, the pavement. All are in metres. OSM gives the plan of every house. The 1 m survey gives the
parapets, the ridges, the chimneys and the low parts at the back. The heights of the windows and bands come from a photo of no 4
that was straightened, fitted between the pavement and the parapet of the survey. The other photos give the order of the bays.
The backs are not in any photo, so their windows are guesses."""

import numpy as np
import shapely as s
from kit import Front, Model

FOOT = -3.4
FLOOR = .32                                             # the ground floor above the pavement
DEEP = .2                                               # from the wall to the panes
BAND, STRING, FRIEZE, CORNICE, ATTIC, TOP = 4.65, 9.5, 11.9, 13.0, 14.85, 15.3


def arch(c, half, lo, spring, steps=8, rise=None):
    """The outline of an opening with a round head."""
    t = np.linspace(0, np.pi, steps+1)
    return s.Polygon([(c-half, lo), (c+half, lo), *((c+half*np.cos(q), spring+(rise or half)*np.sin(q)) for q in t)])


class Side:
    """One side of the square. corner is the place of u = 0, seen from the point of the entry. ground is the map's ground along the
    pavement as (u, height). squeeze makes all floors a little lower."""
    def __init__(self, corner, along, inward, far, wall, door, ground, squeeze=1.0):
        self.m = Model({"stucco:wall" if wall[1] else "stone:wall": (wall[0], 0, .85), "white": (0xDAD6CB, 0, .8), "shade": (wall[2], 0, .9), "glass": (0x3C4449, .1, .2),
                        "iron": (0x232528, .1, .6), "slate": (0x565A60, 0, .75), "brick": (0x7D6A55, 0, .9), "door": (door, 0, .6)})
        self.wall = next(iter(self.m.materials))
        self.corner, self.u, self.v = (np.array(q, float) for q in (corner, along, inward))
        self.far, self.ground_, self.k = far, ground, squeeze

    def plan(self, u, v):
        return self.corner + self.u*u + self.v*v

    def at(self, u, v, h):
        e, n = self.plan(u, v)
        return np.array([e, h, -n])

    def ground(self, u):
        return float(np.interp(u, *zip(*self.ground_)))

    def quad(self, name, a, b, c, d, look):
        """A face with four corners (u, v, height) that looks the given way (u, v, up)."""
        p = [self.at(*q) for q in (a, b, c, d)]
        to = self.at(*look) - self.at(0, 0, 0)
        t = np.array([[p[0], p[1], p[2]], [p[0], p[2], p[3]]])
        t = t if np.dot(np.cross(p[2]-p[0], p[3]-p[1]), to) > 0 else t[:, ::-1]
        self.m.add(name, t[np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1) > 1e-6])

    def box(self, name, u0, u1, v0, v1, h0, h1, top=None):
        self.m.prism(name, [self.plan(*q) for q in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], h0, h1, top)

    def ring(self, name, ring, h0, h1, top=None):
        self.m.prism(name, [self.plan(*q) for q in ring], h0, h1, top)

    def panel(self, u0, u1, out=0.):
        return Panel(self, u0, u1, out)

    # The street
    def street(self, u0, u1, doors, deep=1.9):
        """The sunk areas between the paths to the doors. The map cannot be cut, so a dark floor behind the railing stands for them."""
        f = Front(self.m, self.plan(0, 0), self.plan(1, 0), self.plan(0, 5))
        edges = [u0, *(q for c in doors for q in (c-.95, c+.95)), u1]
        for a, b in zip(edges[::2], edges[1::2]):
            if b-a < .5:
                continue
            base = max(self.ground(q) for q in np.linspace(a, b, 6)) + .12
            if self.far:
                f.box("iron", a, b, FOOT, base+1, 0, deep, (4,))
                continue
            f.box("white", a, b, FOOT, base, deep-.18, deep+.04)
            f.box("iron", a, b, FOOT, base-.05, 0, deep-.1, (0, 2, 4))
            f.box("iron", a, b, base+.92, base+.97, deep-.1, deep-.05, (0,))
            n = max(2, round((b-a)/.24))
            for k in range(n):
                q = a+(k+.5)*(b-a)/n
                f.box("iron", q-.014, q+.014, base, base+1.08, deep-.09, deep-.06, (0, 1, 3, 5))
            for q in (a+.03, b-.03):                    # the railing beside the path
                f.box("iron", q-.02, q+.02, base+.92, base+.97, 0, deep-.05, (0,))
                for d in np.arange(.2, deep, .26):
                    f.box("iron", q-.014, q+.014, base, base+1.05, d-.014, d+.014, (0, 1, 2, 4))
        for c in doors:
            low = self.ground(c)
            start, end = deep+.75, .45
            if self.far:
                for a, b, h0, h1 in ((start, end, low, FLOOR), (end, 0, FLOOR, FLOOR)):
                    self.quad("shade", (c-.95, -a, h0), (c+.95, -a, h0), (c+.95, -b, h1), (c-.95, -b, h1), (0, 0, 1))
                for k in (-1, 1):
                    q = c+.95*k
                    self.quad("white", (q, -start, FOOT), (q, 0, FOOT), (q, 0, FLOOR), (q, -end, FLOOR), (k, 0, 0))
                continue
            n = max(1, round((FLOOR-low)/.17))
            for k in range(n):
                a = start-(k*(start-end)/n)
                f.box("shade", c-.95, c+.95, FOOT, low+(k+1)*(FLOOR-low)/n, 0 if k == n-1 else a-(start-end)/n-.02, a, (0, 4))

    # The roof
    def roof(self, u0, u1, line, ends=(True, True), lower="brick"):
        """A roof that keeps its section of (v, height) from u0 to u1, with the back wall and brick ends."""
        for (a, h), (b, g) in zip(line, line[1:]):
            self.quad("slate", (u0, a, h), (u1, a, h), (u1, b, g), (u0, b, g), (0, h-g, b-a+1e-6))
        back, high = line[-1]
        self.quad("brick", (u0, back, FOOT), (u1, back, FOOT), (u1, back, high), (u0, back, high), (0, 1, 0))
        top = TOP*self.k
        for u, look, on in ((u0, -1, ends[0]), (u1, 1, ends[1])):
            if on:
                p = s.Polygon([(0, FOOT), (0, top), (.4, top), *line, (back, FOOT)]).buffer(0)
                for q in s.get_parts(p):
                    for t in s.get_parts(s.constrained_delaunay_triangles(q)):
                        c = np.array([self.at(u, *x) for x in list(t.exterior.coords)[:3]])
                        to = self.at(look, 0, 0) - self.at(0, 0, 0)
                        self.m.add(lower, [c if np.dot(np.cross(c[1]-c[0], c[2]-c[0]), to) > 0 else c[::-1]])
        n = max(1, round((u1-u0)/3.6))
        g = Front(self.m, self.plan(u0, back), self.plan(u1, back), self.plan(u0, back-3))
        for k in range(n):
            c = (k+.5)*(u1-u0)/n
            for h0, h1 in ((1.2, 3.2), (5.3, 7.6), (9.8, 11.4), (12.9, 14.1)):
                if h1 < high-.3:
                    g.relief("glass", s.box(c-.55, h0, c+.55, h1), .03, .03, "none")
                    if not self.far:
                        g.relief("white", s.box(c-.65, h0-.1, c+.65, h1+.08).difference(s.box(c-.55, h0, c+.55, h1)), .02, .02, "none")
                        g.relief("white", s.union(s.box(c-.55, (h0+h1)/2-.03, c+.55, (h0+h1)/2+.03), s.box(c-.02, h0, c+.02, h1)), .05, .05, "none")

    def stack(self, u, v, top, long=2.2, wide=.8, low=12):
        self.box("brick", u-wide/2, u+wide/2, v-long/2, v+long/2, low, top)
        if self.far:
            return
        self.box("shade", u-wide/2-.06, u+wide/2+.06, v-long/2-.06, v+long/2+.06, top-.3, top-.08)
        n = round(long/.42)
        for k in range(n):
            q = v-long/2+(k+.5)*long/n
            self.box("brick", u-.12, u+.12, q-.12, q+.12, top, top+.55)

    def dormers(self, u0, u1, n, h0, h1, v=.9):
        """Windows in the steep part of a slate roof."""
        f = Front(self.m, self.plan(u0, v), self.plan(u1, v), self.plan(u0, 5))
        for k in range(n):
            c = (k+.5)*(u1-u0)/n
            if not self.far:
                f.box("slate", c-.68, c+.68, h0-.1, h1+.12, -1.6, 0, (0, 4))
                f.relief("white", s.box(c-.6, h0, c+.6, h1), .02, .02, "none")
            f.relief("glass", s.box(c-.5, h0+.1, c+.5, h1-.1), .04, .04, "none")
            if not self.far:
                f.relief("white", s.union(s.box(c-.5, (h0+h1)/2-.03, c+.5, (h0+h1)/2+.03), s.box(c-.02, h0, c+.02, h1)), .06, .06, "none")

    def save(self, path):
        self.m.save(path)


class Panel(Front):
    """A piece of the front, which may stand out a little. It takes windows and doors, and draws its wall at the end."""
    def __init__(self, side, u0, u1, out):
        super().__init__(side.m, side.plan(0, -out), side.plan(1, -out), side.plan(0, 9))
        self.side, self.u0, self.u1, self.depth = side, u0, u1, out
        self.far, self.k, self.holes, self.sunk, self.name = side.far, side.k, [], [], side.wall

    def z(self, *h):
        return [q*self.k for q in h]

    def bars(self, shape, cols, rows, d):
        x0, y0, x1, y1 = shape.bounds
        for k in range(1, cols):
            x = x0+(x1-x0)*k/cols
            self.relief("white", s.box(x-.018, y0, x+.018, y1).intersection(shape), d, d, "none")
        for k in range(1, rows):
            y, half = y0+(y1-y0)*k/rows, .035 if 2*k == rows else .018
            self.relief("white", s.box(x0, y-half, x1, y+half).intersection(shape), d, d, "none")

    def sash(self, shape, cols=3, rows=4, deep=DEEP):
        """Panes in an opening, with thin white bars."""
        if self.far:
            self.relief("glass", s.box(*shape.bounds) if shape.area > .9*s.box(*shape.bounds).area else shape.simplify(.12), .04, .04, "none")
            return
        self.holes.append(shape)
        self.relief("glass", shape, -deep, -deep, "none")
        self.relief("white", shape.difference(shape.buffer(-.06, join_style="mitre")), -deep+.02, -deep+.02, "none")
        self.bars(shape, cols, rows, -deep+.03)

    def rect(self, c, half, lo, hi, cols=3, rows=4):
        lo, hi = self.z(lo, hi)
        self.sash(s.box(c-half, lo, c+half, hi), cols, rows)

    def low(self, c, half=.56):
        """A window with a round head on the ground floor, in a wall with joints."""
        lo, spring = self.z(1.05, 3.12)
        self.sash(arch(c, half, lo, spring), 3, 5)
        if not self.far:
            self.relief(self.name, arch(c, half+.12, spring, spring).difference(arch(c, half, spring-1, spring)), 0, .05)
            self.box("white", c-half-.1, c+half+.1, lo-.12, lo, -.02, .08, (4,))

    def door(self, c, colour="iron", half=.74):
        """A door between two narrow lights, below a round fan light."""
        spring = self.z(3.12)[0]
        if self.far:
            self.relief("white", arch(c, half, FLOOR, spring, 4), .03, .03, "none")
            self.relief(colour, s.box(c-.48, FLOOR, c+.48, 2.8), .05, .05, "none")
            return
        hole = arch(c, half, FLOOR, spring)
        self.holes.append(hole)
        d = -.28
        self.relief("white", hole, d, d, "none")
        self.relief(colour, s.box(c-.48, FLOOR, c+.48, 2.72), d+.05, d+.05, "none")
        for k in (-1, 1):
            for h0, h1 in ((.5, 1.1), (1.25, 1.95), (2.05, 2.55)):
                self.relief(colour, s.box(c+k*.23-.16, h0, c+k*.23+.16, h1), d+.05, d+.09)
            self.box("white", *sorted((c+k*.5, c+k*.6)), FLOOR, 2.8, d, d+.12, (0, 1, 4))
        self.box("white", c-half, c+half, 2.75, spring-.05, d, d+.14, (4,))
        fan = arch(c, half-.07, spring, spring)
        self.relief("glass", fan, d+.03, d+.03, "none")
        for q in np.radians(np.linspace(0, 180, 8)[1:-1]):
            self.relief("white", s.LineString([(c+r*np.cos(q), spring+r*np.sin(q)) for r in (.2, half-.07)]).buffer(.014, cap_style="flat"), d+.05, d+.05, "none")
        ring = arch(c, .22, spring, spring).difference(arch(c, .18, spring-1, spring))
        self.relief("white", ring, d+.05, d+.05, "none")

    def tall(self, c, half=.55, blind=False):
        """A window of the first floor. blind puts it under a sunk arch."""
        self.rect(c, half, 5.0, 8.12, 3, 6)
        if blind:
            spring, lo = self.z(8.25, 4.95)
            shape = arch(c, half+.36, lo, spring)
            self.sunk.append(shape)
            if not self.far:
                for k in (-1, 1):                       # the small mouldings where the arch starts
                    self.box(self.name, *sorted((c+k*(half+.34), c+k*(half+.75))), spring-.12, spring+.04, -.02, .1, (4,))

    def upper(self, c, half=.55):
        self.rect(c, half, 9.95, 11.25, 3, 4)

    def attic(self, c, half=.55):
        self.rect(c, half, 13.42, 14.3, 3, 2)

    def venetian(self, c, wide=3.6, fan=True, order="corinthian"):
        """Three tall lights between slender columns, below a beam and a wide window like a fan."""
        lo, hi, top = self.z(5.0, 8.12, 8.65)
        half, side = wide/2, .27*wide
        edges = [c-half, c-half+side, c+half-side, c+half]
        for a, b, n in zip(edges, edges[1:], (2, 3, 2)):
            self.sash(s.box(a+.14, lo, b-.14, hi), n, 6, .3)
        if not self.far:
            for x in edges:
                self.column(self.name, x, lo+.85*self.k, hi, .13, .02, order, sides=8)
                self.box(self.name, x-.17, x+.17, lo, lo+.85*self.k, -.1, .17, (4,))
            self.box(self.name, c-half-.2, c+half+.2, hi, hi+.12, -.05, .12, (4,))
            self.box(self.name, c-half-.2, c+half+.2, top-.14, top, -.05, .2, (4,))
        if fan:
            spring = top+.12
            shape = arch(c, half, spring, spring, 12, 1.65*self.k)
            if self.far:
                self.relief("glass", shape.simplify(.15), .04, .04, "none")
            else:
                for a, b in ((c-half, c-half*.42), (c-half*.36, c+half*.36), (c+half*.42, c+half)):
                    self.sash(shape.buffer(-.1).intersection(s.box(a, 0, b, 99)), 3, 3, .25)
                rim = arch(c, half+.2, spring, spring, 12, 1.65*self.k+.2).difference(shape)
                self.relief(self.name, rim, 0, .06)

    def lunette(self, c, half=1.05):
        lo = self.z(13.42)[0]
        shape = arch(c, half, lo, lo, 10, .92)
        if self.far:
            self.sash(shape)
            return
        for a, b in ((c-half, c-.42), (c-.36, c+.36), (c+.42, c+half)):
            self.sash(shape.intersection(s.box(a, 0, b, 99)), 2, 2)

    def roundel(self, c, h, r=.42, glass=False):
        """A round panel with a figure, or a round window."""
        h = self.z(h)[0]
        disc = s.Point(c, h).buffer(r, quad_segs=3 if self.far else 5)
        if glass:
            self.sash(disc, 2, 2)
        elif not self.far:
            self.bump(self.name, c, h, r*.55, .02, .08, 6)
        if not self.far:
            self.relief(self.name, s.Point(c, h).buffer(r+.1, quad_segs=5).difference(disc), 0, .08)

    def flutes(self, a, b, h0=12.12, h1=12.85, pitch=.34):
        """The carved part of the frieze: upright grooves."""
        if self.far:
            return
        h0, h1 = self.z(h0, h1)
        n = round((b-a)/pitch)
        for k in range(n):
            x = a+(k+.5)*(b-a)/n
            self.relief("shade", s.box(x-.07, h0, x+.07, h1), .012, .012, "none")

    def balcony(self, a, b, out=.7):
        """An iron balcony on a thin slab of stone."""
        lo, tall = self.z(4.78, .95)
        self.box(self.name if not self.far else "iron", a, b, lo, lo+.12, 0, out, (4,))
        if self.far:
            return
        for h in (lo+.2, lo+tall):
            self.box("iron", a, b, h, h+.04, out-.08, out-.04, (0,))
        for x in (a+.03, b-.03):
            self.box("iron", x-.015, x+.015, lo+tall, lo+tall+.04, 0, out-.04, (4,))
            for d in (.2, .42):
                self.box("iron", x-.013, x+.013, lo+.12, lo+tall, d, d+.026, (0, 1, 2, 4))
        n = max(3, round((b-a)/.19))
        for k in range(n+1):
            x = a+.03+k*(b-a-.06)/n
            self.box("iron", x-.012, x+.012, lo+.12, lo+tall, out-.075, out-.045, (0, 1, 3, 5))

    def finish(self, top=TOP, joints=True, cornice=.42, attic=ATTIC, string=STRING):
        """The wall, the bands and the cornices."""
        a, b, k = self.u0, self.u1, self.k
        top *= k
        face = s.box(a, FOOT, b, top)
        if self.far:
            self.relief(self.name, face, 0, 0, "none")
            for h0, h1 in ((CORNICE*k, CORNICE*k+.35), (BAND*k, BAND*k+.3)):
                self.relief("shade" if h0 > 9 else self.name, s.box(a, h0, b, h1), .05, .05, "none")
        else:
            holes = s.union_all(self.holes)
            sunk = s.union_all(self.sunk)
            self.relief(self.name, face.difference(sunk).difference(holes), 0, 0, "none")
            for q in self.sunk:                         # the blind arches lie .1 m deeper
                self.relief(self.name, q.difference(holes), -.1, -.1, "none")
                self.reveal(self.name, q, -.1)
            for q in self.holes:
                self.reveal(self.name, q, -.32)
            if joints:                                  # the joints between the blocks of the ground floor
                free = holes.buffer(.14)
                for h in np.arange(.75, 4.5, .42)*k:
                    self.relief("shade", s.box(a, h-.02, b, h+.02).difference(free), .008, .008, "none")
            self.box(self.name, a, b, BAND*k-.05, BAND*k+.28, -.02, .1, (4,))
            self.box(self.name, a, b, string*k, string*k+.12, -.02, .06, (4,))
            self.box(self.name, a, b, FRIEZE*k, FRIEZE*k+.12, -.02, .08, (4,))
            self.cornice(self.name, a, b, CORNICE*k-.12, CORNICE*k+.33, cornice)
            self.cornice(self.name, a, b, attic*k-.05, attic*k+.16, .2)
            self.box(self.name, a, b, top-.08, top, -.4, .05, (0, 2, 4))
        for u, look in ((a, -1), (b, 1)) if self.depth else ():     # the sides of a part that stands out
            self.side.quad(self.name, (u, -self.depth, FOOT), (u, .4, FOOT), (u, .4, top), (u, -self.depth, top), (look, 0, 0))
        self.side.quad(self.name, (a, .4, top-.6), (b, .4, top-.6), (b, .4, top), (a, .4, top), (0, 1, 0))
        if self.far:
            self.side.quad(self.name, (a, -self.depth, top), (b, -self.depth, top), (b, .4, top), (a, .4, top), (0, 0, 1))


RIDGES = [(.4, 14.95), (3, 16.3), (5.8, 15.05), (9, 16.1), (12.6, 15.0)]       # the roofs in the east and the south


def six(side, u0, u1, doors=(2, 3), colour=("iron", "door"), blocks=True):
    """Two houses with three plain bays each. doors are bays, counted from the left."""
    p = side.panel(u0, u1)
    w = (u1-u0)/6
    for k in range(6):
        c = u0+(k+.5)*w
        if k in doors:
            p.door(c, colour[doors.index(k)])
        else:
            p.low(c)
        p.tall(c)
        p.upper(c)
        p.attic(c)
    p.flutes(u0+.2, u1-.2, 12.2, 12.75, .62)
    p.balcony(u0+.15, u1-.15)
    p.finish(joints=blocks)
    return [u0+(k+.5)*w for k in doors]


def rear(side, blocks):
    """The low parts behind the houses, from OSM and the survey, as (outline, height)."""
    for ring, h in blocks:
        side.ring("brick", ring, FOOT, h, "slate")
