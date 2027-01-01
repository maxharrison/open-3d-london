"""All Saints in Margaret Street, by William Butterfield, 1850 to 1859: a church of red brick with bands of black brick and pale stone,
a tower with a tall slate spire, and two houses for the clergy in front of it, round a small courtyard.

u runs along the street to the east from the south-west corner of the church, v goes north from its south wall, and heights count
from the pavement, 27.5 m above the sea. OSM gives the three outlines. The 1 m survey gives the ridges and eaves of the nave, the
aisles and the houses. It lost the tower: a dark square in it only shows the place. A camera fitted to a photo from the street
gives the tower a width of 7.4 m. The spire is known to be 69 m high (227 feet), and the photos divide that height: the slates
start at 34 m and end near 64 m, about 1 m either way. The houses have their windows from the same photo.
Not in any photo, so guessed and kept plain: the north, west and east walls of the church, and the backs of the houses."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"brick": (0x926758, 0, .9), "brick:black": (0x37302F, 0, .9), "stone": (0xB79C6E, 0, .85), "slate": (0x5C6063, 0, .8), "white": (0xCFC9BB, 0, .8),
             "glass": (0x363D44, .1, .25), "lead": (0x8E9498, .1, .6), "iron": (0x27302C, .1, .6)}
BLACK = "brick:black"
CORNER = np.array([529209.8-529222, 181449.94-181460])   # u = 0, v = 0 from the point of the entry
EAST, NORTH = np.array([.9527, .3039]), np.array([-.3039, .9527])
LIFT = 1.02                                             # the map puts the ground at 26.48 m
FOOT = -3.1
TOWER = (.85, 8.25, -.05, 7.35)                         # its place as (u, u, v, v)
SLATES, POINT, CROSS = 34.0, 63.9, 69.0                 # the heights of the spire
# The spire: height, half its width, and half the width of the side that looks to the street. It turns from a square to eight sides.
SPIRE = [(34.0, 3.75, 3.7), (34.7, 3.62, 3.45), (36.2, 3.33, 2.42), (38.9, 3.03, 1.84), (42.8, 2.62, 1.2), (47.2, 2.17, .92), (51.3, 1.72, .71),
         (53.1, 1.49, .62), (57.3, .95, .39), (63.9, .16, .07)]
PALE = [36.4, 38.6, 41.0, 42.5, 45.7, 47.1, 49.8, 51.0, 54.7, 55.6, 57.5, 58.2, 59.4, 60.1, 61.2, 62.3]     # the white slates in it


class Church:
    def __init__(self, far):
        self.m, self.far = Model(MATERIALS), far

    def quad(self, name, a, b, c, d, look):
        """A face with four corners (u, v, height) that looks the given way."""
        p = np.array([[q[0], q[2], -q[1]] for q in (a, b, c, d)], float)
        t = np.array([[p[0], p[1], p[2]], [p[0], p[2], p[3]]])
        n = np.cross(p[2]-p[0], p[3]-p[1])
        t = t if np.dot(n, [look[0], look[2], -look[1]]) > 0 else t[:, ::-1]
        self.m.add(name, t[np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1) > 1e-6])

    def block(self, name, u0, u1, v0, v1, h0, h1, top=None, under=False):
        self.m.prism(name, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], h0, h1, top)
        if under:
            self.quad(name, (u0, v0, h0), (u1, v0, h0), (u1, v1, h0), (u0, v1, h0), (0, 0, -1))

    def ridge(self, u0, u1, v0, v1, eaves, top, along="u", over=.25, name="slate", ends=True):
        """Two slopes with their ridge along u or v."""
        if along == "u":
            m = (v0+v1)/2
            drop = over*(top-eaves)/(m-v0)
            for v, k in ((v0-over, -1), (v1+over, 1)):
                self.quad(name, (u0, v, eaves-drop), (u1, v, eaves-drop), (u1, m, top), (u0, m, top), (0, k*(top-eaves), abs(m-v0)))
        else:
            m = (u0+u1)/2
            drop = over*(top-eaves)/(m-u0)
            for u, k in ((u0-over, -1), (u1+over, 1)):
                self.quad(name, (u, v0, eaves-drop), (u, v1, eaves-drop), (m, v1, top), (m, v0, top), (k*(top-eaves), 0, abs(m-u0)))

    def wall(self, a, b, style, ground=FOOT):
        return Wall(self, a, b, style, ground)

    def save(self, path):
        for parts in self.m.tris.values():
            for part in parts:
                e = CORNER + part[..., :1]*EAST - part[..., 2:]*NORTH
                part[..., 1] += LIFT
                part[..., 0], part[..., 2] = e[..., 0].copy(), -e[..., 1]
        self.m.save(path)


def pointed(c, half, lo, spring, k=1.0, steps=5):
    """The outline of a window with a pointed head. k is the radius of its arcs as a part of the width."""
    r = 2*half*k
    top = np.arccos((r-half)/r)
    t = np.linspace(0, top, steps+1)
    right = [(c+half-r+r*np.cos(q), spring+r*np.sin(q)) for q in t]
    return s.Polygon([(c-half, lo), (c+half, lo), *right, *[(2*c-x, y) for x, y in right[::-1][1:]]])


class Wall(Front):
    """A wall from a to b, with the outside on the right hand. It takes windows, and draws the brick with its bands at the end."""
    def __init__(self, church, a, b, style, ground):
        a, b = np.array(a, float), np.array(b, float)
        t = b-a
        super().__init__(church.m, a, b, a + t/2 + np.array([-t[1], t[0]]))
        self.far, self.style, self.ground, self.holes = church.far, style, ground, []

    def light(self, shape, deep=.2, cols=1, rows=1, name="glass", frame=None):
        if self.far:
            self.relief(name, s.box(*shape.bounds), .04, .04, "none")
            return
        self.holes.append(shape)
        self.relief(name, shape, -deep, -deep, "none")
        if frame:
            self.relief(frame, shape.difference(shape.buffer(-.07, join_style="mitre")), -deep+.03, -deep+.03, "none")
        x0, y0, x1, y1 = shape.bounds
        for k in range(1, cols):
            x = x0+(x1-x0)*k/cols
            self.relief(frame or "stone", s.box(x-.03, y0, x+.03, y1).intersection(shape), -deep+.05, -deep+.05, "none")
        for k in range(1, rows):
            y = y0+(y1-y0)*k/rows
            self.relief(frame or "iron", s.box(x0, y-.02, x1, y+.02).intersection(shape), -deep+.04, -deep+.04, "none")

    def sash(self, c, half, lo, hi, cols=3):
        """A white window of the houses, with a sill and a fan of black brick over it."""
        shape = s.Polygon([(c-half, lo), (c+half, lo), (c+half, hi-.12), (c, hi), (c-half, hi-.12)])
        self.light(shape, .14, cols, 4, frame="white")
        if not self.far:
            self.box("white", c-half-.15, c+half+.15, lo-.2, lo, -.05, .1, (4,))
            self.relief(BLACK, pointed(c, half+.18, hi, hi+.05, .9).difference(shape), .02, .02, "none")

    def tracery(self, c, half, lo, spring, k=1.0):
        """A church window with two lights and a round eye, in a frame of stone."""
        shape = pointed(c, half, lo, spring, k)
        if self.far:
            self.relief("stone", s.simplify(shape.buffer(.2, join_style="mitre"), .1), .03, .03, "none")
            self.relief("glass", s.simplify(shape, .1), .05, .05, "none")
            return
        top = shape.bounds[3]
        self.holes.append(shape)
        lights = [pointed(c+j*half/2, half/2-.07, lo+.06, spring-.12*half, 1) for j in (-1, 1)]
        eye = s.Point(c, spring+.62*(top-spring)*.72).buffer(half*.34, quad_segs=3)
        open_ = s.union_all([*lights, eye])
        self.relief("glass", open_, -.22, -.22, "none")
        self.relief("stone", shape.difference(open_), -.16, -.16, "none")
        self.relief("stone", pointed(c, half+.2, lo-.02, spring, k).difference(shape), 0, .07)

    def finish(self, shape, bands=(), checks=()):
        """The wall in its outline. bands are extra ones as (material, bottom, top)."""
        holes = s.union_all(self.holes) if self.holes else s.Polygon()
        x0, y0, x1, y1 = shape.bounds
        rows = {"house": [(BLACK, y, y+.3) for y in np.arange(.55, y1, .74)], "church": [], "tower": [], "plain": [(BLACK, y, y+.2) for y in np.arange(1, y1, 1.6)]}[self.style]
        if self.far:
            rows = [(m, a+(b-a)*.5-.35, a+(b-a)*.5+.35) for m, a, b in rows[::3]]
        rows = [(m, s.box(x0, a, x1, b).intersection(shape)) for m, a, b in (*rows, *(q for q in bands if not self.far or q[2]-q[1] > .3))]
        dark = s.union_all([q for _, q in rows]) if rows else s.Polygon()
        if self.far:
            self.relief("brick", shape, 0, 0, "none")
            for m, q in rows:
                self.relief(m, q, .02, .02, "none")
            return
        self.relief("brick", shape.difference(dark).difference(holes), 0, 0, "none")
        for m, q in rows:
            self.relief(m, q.difference(holes), 0, 0, "none")
        for q in self.holes:
            self.reveal("stone" if self.style in ("church", "tower") else "brick", q, -.22)
        for u, v, h in checks:                          # single stones in the brick
            self.relief("stone", s.box(u-.11, v-.09, u+.11, v+h-.09).difference(holes.buffer(.15)), .01, .01, "none")


def spire(c):
    m, u, v = c.m, (TOWER[0]+TOWER[1])/2, (TOWER[2]+TOWER[3])/2
    table = np.array(SPIRE)
    at = lambda h: (np.interp(h, table[:, 0], table[:, 1]), np.interp(h, table[:, 0], table[:, 2]))
    ring = lambda h: [(u+x, v+y) for a, b in [at(h)] for x, y in ((a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b), (-b, -a), (b, -a))]
    cuts = sorted({*table[:, 0]} | ({q for p in PALE for q in (p-.2, p+.2)} if not c.far else {q for p in PALE[:12:2] for q in (p-.1, p+.6)}))
    for a, b in zip(cuts, cuts[1:]):
        pale = any(p-.25 < (a+b)/2 < p+.25 for p in PALE) if not c.far else any(p-.1 < (a+b)/2 < p+.6 for p in PALE[:12:2])
        name = "white" if pale else "lead" if b < 34.8 else "slate"
        p, q = ring(a), ring(b)
        for k in range(8):
            j = (k+1) % 8
            c.quad(name, (*p[k], a), (*p[j], a), (*q[j], b), (*q[k], b), ((p[k][0]+p[j][0])/2-u, (p[k][1]+p[j][1])/2-v, .3))
    c.block("iron", u-.14, u+.14, v-.14, v+.14, POINT-.2, POINT+.5)
    c.block("iron", u-.05, u+.05, v-.05, v+.05, POINT+.5, CROSS)
    if c.far:
        return
    for h, half in ((POINT+1.9, .55), (POINT+4.1, .35)):                 # the cage and the cross
        for x, y in ((half, .035), (.035, half)):
            c.block("iron", u-x, u+x, v-y, v+y, h, h+.07, under=True)
    for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        a, b, e = (u+.1*x, POINT+.4, -(v+.1*y)), (u+.55*x, POINT+1.95, -(v+.55*y)), (u, POINT+3.3, -v)
        m.beam("iron", a, b, .05, .05, (y, 0, x))
        m.beam("iron", b, e, .05, .05, (y, 0, x))
    lo, eaves, top = 52.0, 53.4, 55.1                   # eight small windows with pointed roofs
    for k in range(8):
        t = k*np.pi/4
        x, y = np.cos(t), np.sin(t)
        a, r = at(lo)[0], .27
        p = [(u+x*(a+d)-y*w, v+y*(a+d)+x*w) for d, w in ((.42, -r), (.42, r), (-.35, r), (-.35, -r))]
        for q in p[:2]:
            m.prism("iron", [(q[0]+i*.05, q[1]+j*.05) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], lo, eaves)
        tip = (u+x*(a-.35), v+y*(a-.35), top)
        for i in range(4):
            p0, p1 = p[i], p[(i+1) % 4]
            mid = ((p0[0]+p1[0])/2-(p[0][0]+p[2][0])/2, (p0[1]+p1[1])/2-(p[0][1]+p[2][1])/2)
            c.quad("white" if i == 0 else "slate", (*p0, eaves), (*p1, eaves), tip, tip, (*mid, .3))
        m.prism("stone", p, lo-.12, lo)


def tower(c):
    u0, u1, v0, v1 = TOWER
    sides = [((u0, v0), (u1, v0), True), ((u1, v0), (u1, v1), True), ((u1, v1), (u0, v1), False), ((u0, v1), (u0, v0), False)]
    w = u1-u0
    for k, (a, b, seen) in enumerate(sides):
        f = c.wall(a, b, "tower")
        for x in (w*.35, w*.65):
            shape = pointed(x, .72, 22.4, 28.4, .95)
            if c.far:
                f.relief("glass", s.simplify(shape, .1), .04, .04, "none")
                continue
            f.holes.append(shape)
            f.relief(BLACK, shape, -.6, -.6, "none")
            for j in np.arange(22.7, 28.4, .42):        # the sound boards
                f.box("slate", x-.72, x+.72, j, j+.12, -.6, -.3, (0, 3, 5))
            f.box("stone", x-.06, x+.06, 22.4, 28.6, -.35, -.15, (0, 1, 4))
            f.relief("stone", pointed(x, .72, 28.3, 28.4, .95).difference(s.union_all([pointed(x+j*.36, .28, 28, 28.5) for j in (-1, 1)])), -.25, -.25, "none")
            f.relief("stone", pointed(x, .9, 22.4, 28.4, .95).difference(shape), 0, .08)
        if seen and k == 1:
            f.light(s.box(w*.34, 16.2, w*.47, 17.5), .25)
            f.light(s.box(w*.53, 16.2, w*.66, 17.5), .25)
            f.light(s.box(w*.42, 11.8, w*.58, 13.2), .25)
        shape = s.box(0, FOOT, w, SLATES-.35)
        bands = [("stone", h, h+.22) for h in (3.2, 5.6, 7.6, 9.4, 10.6, 11.2, 14.2, 15.4, 18.4, 19.6, 20.8)] + [(BLACK, h, h+.16) for h in np.arange(4.2, 21.6, 1.1)] + [
            (BLACK, 30.9, 31.2), ("stone", 32.9, 33.1), (BLACK, 32.2, 32.5)]
        f.finish(shape, bands)
        f.box("stone", 0, w, 21.8, 22.0, 0, .15, (4,))
        f.box("stone", 0, w, 33.4, 33.65, 0, .16, (4,))
        if not c.far:
            f.row("brick", w*.2, w*.8, .3, .15, 30.55, 30.85, 0, .1)     # small brackets over the windows
    c.block("lead", u0-.32, u1+.32, v0-.32, v1+.32, SLATES-.35, SLATES, under=True)
    # Buttresses on the corners, which end in small gables below the bells
    for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)):
        du, dv = (1 if x else -1), (1 if y else -1)
        cu, cv = (u1 if x else u0), (v1 if y else v0)
        for deep, top in ((.55, 15.0), (.42, 19.6), (.3, 23.4)):
            for (a, b, p, q) in ((cu-du*1.35, cu, cv, cv+dv*deep), (cu, cu+du*deep, cv-dv*1.35, cv)):
                a, b, p, q = min(a, b), max(a, b), min(p, q), max(p, q)
                c.block("brick", a, b, p, q, FOOT if deep > .5 else 12, top, BLACK)
        if not c.far:
            for a, b, p, q in ((cu-du*1.35, cu, cv, cv+dv*.42), (cu, cu+du*.42, cv-dv*1.35, cv)):
                a, b, p, q = min(a, b), max(a, b), min(p, q), max(p, q)
                along = "v" if b-a > .6 else "u"
                c.ridge(a, b, p, q, 23.4, 24.6, along, .06, BLACK)
                g = [((a, p), (b, p)), ((b, q), (a, q))] if along == "v" else [((b, p), (b, q)), ((a, q), (a, p))]
                for i, j in g:
                    f = c.wall(i, j, "tower")
                    f.relief("stone", s.Polygon([(0, 23.4), (f.width, 23.4), (f.width/2, 24.6)]), 0, 0, "none")


def church(c):
    """The nave with its aisles, and the chancel."""
    # The south aisle, with two windows and a door to the courtyard
    f = c.wall((TOWER[1], 0), (22, 0), "church")
    at = lambda u: u-TOWER[1]
    for u in (14.7, 17.4):
        f.tracery(at(u), .85, 2.9, 5.0)
    door = pointed(at(20.4), .55, .1, 1.7)
    f.light(door, .3, name="iron")
    top = 7.35
    stripes = [("stone", .1, .3), (BLACK, .75, 1.0), ("stone", 1.5, 1.7), (BLACK, 2.15, 2.4), ("stone", 2.6, 2.75), ("stone", 3.4, 3.6), (BLACK, 3.9, 4.1), ("stone", 4.5, 4.7), (BLACK, 5.0, 5.2), (BLACK, 7.0, 7.35)]
    checks = [(u, h, .18) for j, h in enumerate(np.arange(5.55, 6.9, .34)) for u in np.arange(.3+(j % 2)*.3, f.width, .6)]
    f.finish(s.box(0, FOOT, f.width, top), stripes, checks)
    f.box("stone", 0, f.width, 2.45, 2.6, 0, .12, (4,))
    f.box("lead", 0, f.width, top, top+.18, -.1, .25, ())
    c.quad("lead", (TOWER[1], -.1, top+.15), (22, -.1, top+.15), (22, 5.6, 10.1), (TOWER[1], 5.6, 10.1), (0, -.4, 1))
    # The nave and the chancel over the aisles
    for u0, u1, eaves, peak, bays, half, spring in ((0, 22.2, 15.4, 21.2, (10.6, 14.4, 18.2), .95, 13.1), (22.2, 33.9, 15.9, 22.3, (25.4, 30.2), 1.15, 13.3)):
        for a, b, seen in (((u0, 5.6), (u1, 5.6), True), ((u1, 13.9), (u0, 13.9), False)):
            f = c.wall(a, b, "church")
            for u in bays:
                f.tracery(u-u0 if seen else u1-u, half, 10.9, spring)
            f.finish(s.box(0, 7, u1-u0, eaves), [("stone", 10.5, 10.75), (BLACK, 11.3, 11.6), ("stone", 12.1, 12.35), (BLACK, 12.9, 13.2), ("stone", 13.7, 13.95), (BLACK, 14.4, 14.7), ("stone", 15.0, 15.4)])
            f.box("lead", 0, u1-u0, eaves, eaves+.15, -.1, .3)
        c.ridge(u0, u1, 5.6, 13.9, eaves+.15, peak)
        if not c.far:                                   # the red tiles on the ridge
            c.block("brick", u0, u1, 9.68, 9.82, peak-.05, peak+.22)
    for u, look, top in ((0, -1, 21.2), (33.9, 1, 22.3)):          # the gables
        f = c.wall((u, 5.6), (u, 13.9), "church") if look > 0 else c.wall((u, 13.9), (u, 5.6), "church")
        w = f.width
        for x, half, spring in ((w/2, 1.6, 14.2),):
            f.tracery(x, half, 9.5, spring)
        f.finish(s.Polygon([(0, 0), (w, 0), (w, 15.4), (w/2, top+.1), (0, 15.4)]), [("stone", h, h+.25) for h in np.arange(8, 17, 1.6)] + [(BLACK, h, h+.25) for h in np.arange(8.8, 17, 1.6)])
        c.block("stone", u-.12, u+.12, 9.62, 9.88, top, top+1.4)
    c.quad("brick", (22.2, 5.6, 15.4), (22.2, 13.9, 15.4), (22.2, 9.75, 22.3), (22.2, 9.75, 22.3), (-1, 0, 0))
    # The pier between nave and chancel with its small spire
    c.block("brick", 21.6, 22.6, 4.9, 5.7, 8, 16.6, "stone")
    c.block("stone", 21.75, 22.45, 5.0, 5.7, 16.6, 18)
    peak = (22.1, 5.35, 20.2)
    for a, b, look in (((21.75, 5), (22.45, 5), (0, -1, .3)), ((22.45, 5), (22.45, 5.7), (1, 0, .3)), ((22.45, 5.7), (21.75, 5.7), (0, 1, .3)), ((21.75, 5.7), (21.75, 5), (-1, 0, .3))):
        c.quad("slate", (*a, 18), (*b, 18), peak, peak, look)
    # The north aisle, the low parts in the west and round the chancel
    c.m.prism("brick", [(-.18, 13.9), (35.4, 13.9), (35.4, 19.5), (-.18, 19.96)], FOOT, 8.2, "lead")
    c.quad("lead", (-.18, 20, 8.25), (30, 19.6, 8.25), (30, 13.9, 10.1), (-.18, 13.9, 10.1), (0, .4, 1))
    c.quad("brick", (30, 13.9, 8.2), (30, 19.6, 8.2), (30, 13.9, 10.1), (30, 13.9, 10.1), (1, 0, 0))
    c.block("brick", 0, 1, 5.6, 13.9, FOOT, 9)
    c.block("brick", 0, .9, 7.35, 13.9, FOOT, 10)
    c.block("brick", 22, 35.4, 0, 13.9, FOOT, 7.4, "lead")
    if not c.far:
        f = c.wall((35.4, 0), (35.4, 19.5), "plain")
        f.relief(BLACK, s.union_all([s.box(0, h, 19.5, h+.2) for h in np.arange(1, 7, 1.6)]), .01, .01, "none")


def porch(c):
    """The porch of the church in the corner by the tower, and the tall pinnacle beside it."""
    u0, u1, v0 = 9.4, 12.4, -3.3
    f = c.wall((u1, v0), (u1, 0), "church")
    w = f.width
    f.light(pointed(w/2, .85, .05, 2.0), .5, name="iron")
    f.finish(s.Polygon([(0, FOOT), (w, FOOT), (w, 3.4), (w/2, 5.9), (0, 3.4)]), [("stone", 3.3, 3.55), (BLACK, 1, 1.2), ("stone", 1.8, 2), (BLACK, 2.6, 2.8)])
    if not c.far:
        for x, h in ((w/2, 5.0), (w/2-.55, 4.15), (w/2+.55, 4.15)):
            f.relief("stone", s.Point(x, h).buffer(.38, quad_segs=4).difference(s.Point(x, h).buffer(.18, quad_segs=2)), 0, .06)
    f = c.wall((u0, v0), (u1, v0), "church")
    f.finish(s.box(0, FOOT, f.width, 3.4), [("stone", 1.8, 2), (BLACK, 1, 1.2)])
    c.ridge(u0, u1+.15, v0, 0, 3.4, 6, "u", .2, "lead")
    # The pinnacle: a pier, a ring of shafts and a small spire
    u, v = 13.2, -.75
    c.block("stone", u-.55, u+.55, v-.55, v+.75, FOOT, 7.2)
    c.block("stone", u-.65, u+.65, v-.65, v+.7, 7.2, 7.45, under=True)
    ring = lambda r, turn=0: [(u+r*np.cos(t), v+r*np.sin(t)) for t in turn+np.arange(8)*np.pi/4]
    c.m.prism("stone", ring(.42), 7.45, 10.6)
    c.m.prism("stone", ring(.52), 10.6, 10.8)
    p = ring(.42)
    for k in range(8):
        a, b = p[k], p[(k+1) % 8]
        c.quad("stone", (*a, 10.8), (*b, 10.8), (u, v, 13.6), (u, v, 13.6), (a[0]+b[0]-2*u, a[1]+b[1]-2*v, .3))
    c.block("iron", u-.04, u+.04, v-.04, v+.04, 13.4, 15.6)
    if not c.far:
        c.block("iron", u-.4, u+.4, v-.03, v+.03, 14.8, 14.87, under=True)


def gablet(c, a, b, base, top, window, back):
    """A small gable that stands on a wall from a to b, with its own roof that runs back into the main one."""
    f = c.wall(a, b, "house")
    w = f.width
    if window:
        f.sash(w/2, *window)
    f.finish(s.Polygon([(0, base), (w, base), (w, base+.35), (w/2, top), (0, base+.35)]))
    for x0, y0, x1, y1 in ((0, base+.35, w/2, top), (w, base+.35, w/2, top)):
        p = s.LineString([(x0, y0), (x1, y1)]).buffer(.12, cap_style="flat")
        f.relief("white", p, -.3, .06)
    a, b = np.array(a, float), np.array(b, float)
    t = (b-a)/w
    n = np.array([-t[1], t[0]])
    m = (a+b)/2
    for p, k in ((a, -1), (b, 1)):
        c.quad("slate", (*p, base+.35), (*m, top), (*(m+n*back), top), (*(p+n*back*.15), base+.35), (*(t*k), 1))


def west_house(c):
    """The house with the choir school. Its corner to the courtyard has no windows to the street."""
    top = 11.9
    walls = [((0, -11.84), (12.05, -11.5)), ((12.05, -11.5), (12.05, -6.95)), ((12.05, -6.95), (9.4, -6.95)), ((9.4, -6.95), (9.4, 0)), ((9.4, 0), (0, 0)), ((0, 0), (0, -11.84))]
    for k, (a, b) in enumerate(walls):
        f = c.wall(a, b, "house" if k < 4 else "plain")
        if k == 0:
            for lo, hi in ((.9, 3.1), (4.3, 6.3), (7.5, 9.2)):
                f.sash(3, .85, lo, hi)
            f.sash(7.6, .5, 7.3, 9.2, 2)
        if k == 1:
            f.sash(1.2, .3, 8.3, 10.2, 1)
            for lo, hi in ((1, 2.9), (5.4, 7)):
                f.sash(3.3, .3, lo, hi, 1)
        if k == 3:
            for lo, hi in ((1, 2.9), (5, 6.8), (8.3, 10.2)):
                f.sash(1.5, .7, lo, hi)
        f.finish(s.box(0, FOOT, f.width, top))
    c.m.prism("slate", [(0, -11.7), (12, -11.4), (12, -7), (9.4, -7), (9.4, 0), (0, 0)], top-.9, top-.35)
    for v, u in ((-10.4, 12.05), (-8.1, 12.05)):
        gablet(c, (u, v-1.1), (u, v+1.1), top, top+1.9, None, 5)
    gablet(c, (1.6, -11.8), (4.4, -11.72), top, top+2.1, (.62, top+.05, top+1.25), 6)
    # The roof: a ridge to the north, and one to the east corner
    c.ridge(.4, 9.2, -11, 0, top-.4, 15.7, "v", 0)
    for v, k in ((-11, -1), (0, 1)):
        c.quad("slate" if k < 0 else "brick", (.4, v, top-.4), (9.2, v, top-.4), (4.8, v, 15.7), (4.8, v, 15.7), (0, k, 0))
    c.ridge(4.8, 11.8, -11.2, -7.2, top-.4, 14.6, "u", 0)
    c.quad("brick", (11.8, -11.2, top-.4), (11.8, -7.2, top-.4), (11.8, -9.2, 14.6), (11.8, -9.2, 14.6), (1, 0, 0))
    for v in (-9, -2.5):
        c.block("brick", .05, 1.15, v-1.3, v+1.3, 10, 19.2)
        if not c.far:
            for k in range(5):
                c.block("brick", .45, .75, v-1.1+k*.5, v-.85+k*.5, 19.2, 19.75)


def east_house(c):
    """The clergy house, with its gable to the street."""
    f = c.wall((22, -11.4), (29.3, -11.4), "house")
    for lo, hi in ((.9, 2.8), (4.0, 5.8), (7.2, 8.9), (9.9, 11.6)):
        f.sash(3.6, .58, lo, hi)
    for lo, hi in ((2.4, 4.0), (5.4, 7.1), (8.3, 9.9)):
        f.sash(6.3, .34, lo, hi, 2)
    f.light(pointed(1.75, .5, .15, 1.75), .3, name="brick")
    f.finish(s.Polygon([(0, FOOT), (7.3, FOOT), (7.3, 12.1), (3.95, 16.9), (.3, 12), (0, 11.3)]))
    if not c.far:                                       # the net of dark brick in the gable, and its coping
        net = s.union_all([s.LineString([(x, 12.6), (x+j*5, 17.6)]).buffer(.06, cap_style="flat") for x in np.arange(-4, 13, .85) for j in (-1, 1)])
        f.relief(BLACK, net.intersection(s.Polygon([(.9, 12.7), (6.9, 12.7), (3.95, 16.5)])), .012, .012, "none")
    for x0, y0 in ((.2, 11.9), (7.3, 12.1)):
        f.relief("white", s.LineString([(x0, y0), (3.95, 17)]).buffer(.13, cap_style="flat"), -.35, .08)
    f = c.wall((29.3, -11.4), (35.7, -11.4), "house")
    for lo, hi in ((.9, 2.8), (4.0, 5.8), (7.2, 8.9), (10, 11.7)):
        f.sash(2.9, .62, lo, hi)
    f.finish(s.box(0, FOOT, 6.4, 12))
    gablet(c, (30.9, -11.42), (33.5, -11.42), 12, 14.9, None, 3)
    f = c.wall((22, .2), (22, -11.4), "house")          # to the courtyard
    for x in (2.4, 5.2):
        for lo, hi in ((1, 2.9), (4.4, 6), (7.4, 9)):
            f.sash(x, .7, lo, hi)
    f.sash(7.4, .3, 4.4, 6, 1)
    f.finish(s.box(0, FOOT, f.width, 10.9))
    c.block("brick", 21.4, 22.3, -9.6, -7.2, FOOT, 15.4)            # the chimney on the courtyard wall
    gablet(c, (21.98, -2.6), (21.98, -4.9), 10.9, 14, (.55, 11, 12.5), 3.5)
    for a, b, h in (((35.7, -11.4), (35.7, -4.3), 12), ((35.7, -4.3), (29.3, -4.3), 12), ((29.3, -4.3), (29.3, .2), 11.2), ((29.3, .2), (22, .2), 10.9)):
        f = c.wall(a, b, "plain")
        f.finish(s.box(0, FOOT, f.width, h))
    c.ridge(22, 29.6, -11.3, .2, 10.9, 16.4, "v", .15)
    c.quad("brick", (22, .2, 10.9), (29.6, .2, 10.9), (25.8, .2, 16.4), (25.8, .2, 16.4), (0, 1, 0))
    c.ridge(25.8, 35.7, -11.4, -4.3, 12, 16.3, "u", .1)
    c.quad("brick", (35.7, -11.4, 12), (35.7, -4.3, 12), (35.7, -7.85, 16.3), (35.7, -7.85, 16.3), (1, 0, 0))
    c.block("brick", 34.9, 35.7, -9.6, -7.0, 11, 18.4)
    if not c.far:
        for k in range(5):
            c.block("brick", 35.15, 35.45, -9.4+k*.5, -9.15+k*.5, 18.4, 18.95)


def yard(c):
    """The paving, the gate with its arch and the iron fence to the street. The map's ground is up to 1 m lower here."""
    c.m.prism("slate", [(9.4, -6.95), (12.05, -6.95), (12.05, -11.5), (22, -11.4), (22, 0), (9.4, 0)], FOOT, 0)
    a, b, front, back = 15.3, 18.7, -11.75, -10.25
    half, spring, lo = .95, 1.75, -.1
    hole = pointed((b-a)/2, half, FOOT, spring, .9)
    shape = s.Polygon([(0, FOOT), (b-a, FOOT), (b-a, 3.7), ((b-a)/2, 6.6), (0, 3.7)])
    for f in (c.wall((a, front), (b, front), "house"), c.wall((b, back), (a, back), "house")):
        if c.far:
            q = s.box((b-a)/2-half, FOOT, (b-a)/2+half, 2.7)
            f.relief("brick", shape.difference(q), 0, 0, "none")
            continue
        f.holes.append(hole)
        f.finish(shape)
        f.relief("brick", pointed((b-a)/2, half+.4, .4, spring, .9).difference(hole), 0, .08)
        f.relief(BLACK, s.Point((b-a)/2, 4.55).buffer(.62, quad_segs=4).difference(s.Point((b-a)/2, 4.55).buffer(.5, quad_segs=4)), .02, .02, "none")
    m = (a+b)/2
    ring = [(m-half, FOOT), (m-half, 2.7), (m+half, 2.7), (m+half, FOOT)] if c.far else [(m-(b-a)/2+x, h) for x, h in np.asarray(hole.exterior.coords)[1:-1]] + [(m-half, FOOT)]
    for (x0, h0), (x1, h1) in zip(ring, ring[1:]):      # inside the arch
        c.quad("brick", (x0, front, h0), (x1, front, h1), (x1, back, h1), (x0, back, h0), (m-(x0+x1)/2, 0, 1-(h0+h1)/2))
    for u, k in ((a, -1), (b, 1)):
        c.quad("brick", (u, front, FOOT), (u, back, FOOT), (u, back, 3.7), (u, front, 3.7), (k, 0, 0))
    c.quad("slate", (m-half, front, 0), (m+half, front, 0), (m+half, back, 0), (m-half, back, 0), (0, 0, 1))
    c.ridge(a, b, front-.12, back+.12, 3.7, 6.75, "v", .15, "white")
    for u0, u1 in ((12.05, a), (b, 22)):                # a low wall with a fence on it
        c.block("stone", u0, u1, -11.6, -11.3, FOOT, .75)
        if c.far:
            c.block("iron", u0, u1, -11.5, -11.4, .75, 1.7)
            continue
        c.block("iron", u0, u1, -11.48, -11.43, 1.5, 1.55, under=True)
        for u in np.arange(u0+.12, u1, .2):
            c.block("iron", u-.013, u+.013, -11.47, -11.445, .75, 1.75)


def build(far=False):
    c = Church(far)
    spire(c)
    tower(c)
    church(c)
    porch(c)
    west_house(c)
    east_house(c)
    yard(c)
    return c


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "all-saints-margaret-street.glb")
    build(True).save(here / "all-saints-margaret-street-far.glb")
