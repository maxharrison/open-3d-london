"""Shakespeare's Globe on Bankside, in two models: the theatre with its yard, the terrace and the steps to the river,
and the brick buildings around it with the Swan and the Sam Wanamaker Playhouse.

x runs east, y north, in metres from the point 532156, 180515, and heights are metres above sea level. The corners of
the walls are those of OSM. Roofs and the terrace are measured in the survey: the terrace and the yard lie at 6.1 m, which
is 1.8 m above the street. Rails, windows and braces of the timber frame are measured in the photo of June 2014."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

FOLDER = Path(__file__).parent
ORIGIN = (532156, 180515)
COLOURS = {"stucco": (0xc4c0b6, 0, .9), "oak": (0x5b5249, 0, .85), "thatch": (0x5e5643, 0, .95), "brick": (0x6a5046, 0, .9),
           "ledge": (0x807d74, 0, .85), "iron": (0x27282b, 0, .6), "red": (0x7c3a2e, 0, .6), "gold": (0xb4904a, .2, .45),
           "tiles": (0x5d4b44, 0, .9), "metal": (0x6d7072, 0, .7), "glass": (0x4a555c, 0, .25), "white": (0xc0bdb5, 0, .75)}
FOOT, YARD, STREET = 1.8, 6.1, 4.38

# The outer corners of the drum, anticlockwise from the east tower. None marks where a stair tower stands.
MIDDLE = np.array([-2.0, -2.1])
OUTER = np.array([(14.1, -2.1), (13.4, 2.5), (11.4, 6.9), (7.8, 10.7), (3.4, 13.1), (-.8, 14.0), (-7.0, 13.3), (-11.0, 11.4), (-14.8, 7.8),
                  (-17.2, 3.3), (-18.1, -1.5), (-17.5, -6.4), (-15.2, -11.1), (-12.1, -14.5), (-8.4, -16.9), (-2.6, -18.0), (2.1, -17.5),
                  (6.7, -15.5), (10.6, -12.0), (12.8, -8.2)])
REACH = np.linalg.norm(OUTER - MIDDLE, axis=1)
TOWERS = {5: [(-.8, 14.0), (-1.3, 18.5), (-7.5, 17.6), (-7.0, 13.3)], 19: [(12.8, -8.2), (17.5, -9.0), (18.5, -2.8), (14.1, -2.1)]}
# The bays that the brick buildings hide in the south.
HIDDEN = range(11, 19)
EAVE, RIDGE = 16.0, 19.5
RAILS = [7.95, 9.85, 11.5, 13.2, 14.7]
# The stage: the middle of its front edge, the way it faces and the way along it.
STAGE, FACE, ALONG = np.array([-1.3, -1.25]), np.array([.732, .681]), np.array([.681, -.732])
# The street walls of the terrace, and the steps between them.
WALL_WEST = [(-22.8, 16.5), (-8.6, 18.8), (6.1, 20.8), (7.4, 20.8), (8.4, 20.1), (8.8, 19.3), (9.0, 17.4)]
WALL_EAST = [(12.8, 17.6), (12.6, 19.0), (12.6, 20.1), (12.8, 20.9), (13.3, 21.6), (14.0, 21.9), (15.9, 22.0), (22.4, 21.2)]


class Globe(Model):
    def __init__(self):
        super().__init__(dict(COLOURS))

    def tri(self, name, *faces):
        """Faces of (x, y, height), anticlockwise from outside."""
        self.add(name, [[[x, h, -y] for x, y, h in f] for f in faces])

    def quad(self, name, a, b, c, d):
        self.tri(name, (a, b, c), (a, c, d))

    def facing(self, name, up, *points):
        """A quad that faces up, or down if up is -1, whatever the order of its corners."""
        a, b, c = (np.array(p) for p in points[:3])
        self.quad(name, *(points if np.cross(b - a, c - a)[2] * up > 0 else points[::-1]))

    def slab(self, name, ring, h, base=None, side=None):
        """A level floor, with sides down to base."""
        self.prism(side or name, ring, h - .01 if base is None else base, h, name)

    def band(self, name, path, h0, h1, closed=False):
        """Upright walls along a path with the outside on the right."""
        p = [*path, path[0]] if closed else path
        for a, b in zip(p, p[1:]):
            self.quad(name, (*a, h0), (*b, h0), (*b, h1), (*a, h1))

    def post(self, name, x, y, h0, h1, r, n=4, top=None, turn=.5):
        t = (np.arange(n) + turn) * 2 * np.pi / n
        ring = [(x + r * np.cos(a), y + r * np.sin(a)) for a in t]
        self.band(name, ring, h0, h1, True)
        for k in range(1, n - 1):
            self.tri(top or name, ((*ring[0], h1), (*ring[k], h1), (*ring[k + 1], h1)))

    def hip(self, name, ring, h0, h1, inset, flat=None):
        """A roof that rises from the ring to a smaller one inside it."""
        ring = s.geometry.polygon.orient(s.Polygon(ring))
        inner = ring.buffer(-inset, join_style="mitre")
        for p in s.get_parts(ring.difference(inner)):
            for t in s.get_parts(s.constrained_delaunay_triangles(p)):
                c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
                self.tri(name, [(x, y, h0 + (h1 - h0) * min(1, ring.exterior.distance(s.Point(x, y)) / inset)) for x, y in c])
        for p in s.get_parts(inner):
            if p.area > .01:
                for t in s.get_parts(s.constrained_delaunay_triangles(p)):
                    self.tri(flat or name, [(x, y, h1) for x, y in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]])


class Flat(Front):
    """A piece of a wall. The way from a to b has the outside on its right. Windows cut it, close() draws it."""
    def __init__(self, model, a, b, h0, h1, wall="stucco"):
        a, b = np.asarray(a, float), np.asarray(b, float)
        w = b - a
        super().__init__(model, a, b, a + np.array([-w[1], w[0]]))
        self.h0, self.h1, self.wall, self.holes = h0, h1, wall, []

    def close(self, shape=None):
        shape = shape or s.box(0, self.h0, self.length, self.h1)
        self.relief(self.wall, shape.difference(s.union_all(self.holes)) if self.holes else shape, 0, 0, "none")

    def flat(self, name, x0, x1, h0, h1, d=.03):
        self.relief(name, s.box(x0, h0, x1, h1), d, d, "none")

    def bar(self, name, x0, x1, h0, h1, d=.07, skip=(4,)):
        self.box(name, x0, x1, h0, h1, 0, d, skip)

    def brace(self, x, h, dx, dh, w=.17, wing=False):
        """A curved oak brace from (x, h) that ends dx along and dh up. It leaves the post flat, or upright as a wing."""
        t = np.linspace(0, 1, 6)
        flat, steep = .4 * t + .6 * np.sin(t * np.pi / 2), .4 * t + .6 * (1 - np.cos(t * np.pi / 2))
        p, q = (steep, flat) if wing else (flat, steep)
        self.relief("oak", s.LineString(np.stack([x + dx * p, h + dh * q], 1)).buffer(w / 2, cap_style="flat", join_style="mitre"), .05, .05, "none")

    def window(self, x, w, h0, h1, lights=1, rows=1, frame="white", glass="glass", deep=.18, sill=True):
        d = -deep
        shape = s.box(x - w / 2, h0, x + w / 2, h1)
        self.holes.append(shape)
        self.relief(glass, shape, d, d, "none")
        self.reveal(frame, shape, d)
        for k in range(1, lights):
            c = x - w / 2 + w * k / lights
            self.box(frame, c - .05, c + .05, h0, h1, d, d + .07, (0, 1, 4))
        for k in range(1, rows):
            c = h0 + (h1 - h0) * k / rows
            self.relief(frame, s.box(x - w / 2, c - .05, x + w / 2, c + .05), d + .06, d + .06, "none")
        if sill:
            self.bar(frame, x - w / 2 - .1, x + w / 2 + .1, h0 - .12, h0, .1)


def frame(m, a, b, foot, top, far=False, bays=2, windows=True, door=None, gable=None, seen=None):
    """A white wall with its oak frame. bays is the number of panels between two corner posts. gable adds a pointed top."""
    f = Flat(m, a, b, foot, top)
    n = f.length
    if far:
        shape = None if not gable else s.Polygon([(0, foot), (n, foot), (n, top), (n / 2, gable), (0, top)])
        f.close(shape)
        for h in (9.85, 11.5, 13.2):
            f.flat("oak", 0, n, h - .1, h + .1, .06)
        for x in ([0.12, n / 2, n - .12] if bays == 2 else [.12, n - .12]):
            f.flat("oak", x - .12, x + .12, YARD, top, .07)
        if windows and not gable:
            for k in range(bays):
                x = n * (k + .5) / bays
                f.flat("iron", x - .3, x + .3, 11.65, 12.5, .08)
        return
    for x in (.0, n):
        f.bar("oak", max(0, x - .15), min(n, x + .15), YARD, top, .1, (0, 1, 4))
    for k in range(1, bays):
        f.bar("oak", n * k / bays - .1, n * k / bays + .1, YARD, top, .06, (0, 1, 4))
    for h in RAILS:
        if h < top - .3:
            f.bar("oak", 0, n, h - .1, h + .1, .06, (3, 4, 5))
    f.bar("oak", 0, n, top - .3, top, .08, (3, 4, 5))
    for x, q in ((.15, 1), (n - .15, -1)):
        # Braces: arches over the second rail, wings under the eave, and small ones at the foot.
        f.brace(x, 11.25, q * 1.25, -1.35)
        f.brace(x, 14.75, q * 1.15, 1.05, wing=True)
        if not (door and abs(door - x) < 2.6):
            f.brace(x, 7.75, q * 1.0, -1.45)
    if windows:
        for k in range(bays):
            x = n * (k + .5) / bays
            f.window(x, .56, 11.68, 12.45, 2, 1, "oak", "iron", .12, False)
            for q in (-.42, .42):
                f.bar("oak", x + q - .06, x + q + .06, 11.6, 13.1, .05, (0, 1, 4))
            f.bar("oak", x - .42, x + .42, 12.45, 12.57, .05, (3, 4, 5))
    if door:
        f.bar("oak", door - 1.25, door + 1.25, YARD, 8.9, .06, (0, 4))
        f.flat("iron", door - 1.05, door + 1.05, YARD, 8.7, .08)
        for x in (door - .55, door, door + .55):
            f.flat("oak", x - .05, x + .05, YARD, 8.7, .1)
    if gable:
        shape = s.Polygon([(0, foot), (n, foot), (n, top), (n / 2, gable), (0, top)])
        for h, half in ((9.9, .75), (13.3, .75), (16.2, .7)):
            if h != 9.9:
                f.window(n / 2, half * 2, h + .1, h + 1.1, 4, 1, "oak", "iron", .12, False)
        f.window(n / 2, 1.5, 9.95, 10.95, 4, 1, "oak", "iron", .12, False)
        rise = gable - top
        for h in (16.1, 17.4):
            half = (gable - h) / rise * n / 2
            f.bar("oak", n / 2 - half, n / 2 + half, h - .09, h + .09, .06, (3, 4, 5))
        for q in (0, n):
            a_, b_ = (q, top), (n / 2, gable)
            f.relief("oak", s.LineString([a_, b_]).buffer(.16, cap_style="flat").intersection(shape), .06, .06, "none")
        f.bar("oak", n / 2 - .09, n / 2 + .09, 17.4, gable - .3, .06, (0, 1, 4))
        f.close(shape)
    else:
        f.close()


def around(r, corners=None):
    """The corners of the drum, moved so that their distance from the middle is r less than that of the wall."""
    return MIDDLE + (OUTER - MIDDLE) * ((REACH + r) / REACH)[:, None]


def rings(m, name, profile, skip=()):
    """A surface round the drum through the given (metres out from the wall, height), going up on the outside."""
    p = [(around(r), h) for r, h in profile]
    for k in range(20):
        if k in skip:
            continue
        j = (k + 1) % 20
        for (a, h), (b, g) in zip(p, p[1:]):
            m.quad(name, (*a[k], h), (*a[j], h), (*b[j], g), (*b[k], g))


def thatch(m, far=False):
    """The roof of water reed on the drum, thick at the eaves and rounded at the ridge."""
    if far:
        rings(m, "thatch", [(.75, 15.6), (.8, 16.0), (-1.2, 18.3), (-2.9, RIDGE), (-4.7, 18.2), (-6.1, 16.4), (-6.0, 15.9)])
    else:
        rings(m, "thatch", [(-.1, 15.55), (.72, 15.5), (.88, 15.75), (.7, 16.2), (-.4, 17.5), (-1.7, 18.75), (-2.6, 19.35), (-3.0, RIDGE), (-3.4, 19.35),
                            (-4.4, 18.55), (-5.5, 17.3), (-6.1, 16.45), (-6.25, 16.05), (-6.1, 15.85), (-3.9, 16.3)])
        # Iron spikes on the ridge.
        top = around(-3.0)
        for a, b in zip(top, np.roll(top, -1, 0)):
            for t in (0, .5):
                m.post("iron", *(a + (b - a) * t), RIDGE - .1, RIDGE + .35, .05, 3)
    # The roofs of the stair towers run on into it.
    for k, ring in TOWERS.items():
        a, b, c, d = np.array(ring, float)
        out = ((b + c) - (a + d)) / 2
        out /= np.linalg.norm(out)
        side = (b - c) / np.linalg.norm(b - c)
        half = np.linalg.norm(b - c) / 2 + .55
        front, back = (b + c) / 2 + out * .55, (a + d) / 2 - out * 3.2
        profile = [(1, 15.6), (1.02, 15.95), (.55, 17.8), (0, 19.75)] if not far else [(1, 15.6), (1.02, 15.95), (0, 19.75)]
        for q in (1, -1):
            for (u, h), (v, g) in zip(profile, profile[1:]):
                p = [(*(front + side * q * half * u), h), (*(back + side * q * half * u), h), (*(back + side * q * half * v), g), (*(front + side * q * half * v), g)]
                if u == 1:
                    m.quad("thatch", *(p if q < 0 else p[::-1]))
                else:
                    m.facing("thatch", 1, *p)
        # The edge of the thatch over the gable.
        under = [(half * .93, 15.5), (0, 19.1)]
        for q in (1, -1):
            e = front + side * q * half * 1.02, front + side * q * under[0][0]
            p = [(*e[1], 15.5), (*e[0], 15.75), (*front, 19.75), (*front, 19.05)]
            m.quad("thatch", *(p if q < 0 else p[::-1]))
            p = [(*(front + side * q * half), 15.6), (*(back + side * q * half), 15.6), (*(back + side * q * (half - .75)), 15.7), (*(front + side * q * (half - .75)), 15.7)]
            m.facing("thatch", -1, *p)


def theatre(far=False):
    m = Globe()
    # The floor of the terrace and of the yard.
    floor = [*WALL_WEST, *WALL_EAST, (22.4, 12), (26.3, 8.5), (26.3, 2.5), (20.5, -7), (17.0, -9.5), (12.8, -9.5), (6, -17), (-4, -19), (-14, -15), (-18, -8.6),
             (-24.6, -8.6), (-25.0, 9), (-22.8, 12)]
    m.prism("brick", floor, FOOT, YARD, "ledge")
    terrace(m, far)
    # The drum outside.
    doors = {3: 2.4, 7: 2.6, 0: 2.6}
    for k in range(20):
        a, b = OUTER[k], OUTER[(k + 1) % 20]
        if k in TOWERS:
            continue
        if k in HIDDEN:
            Flat(m, a, b, FOOT, EAVE).close()
        else:
            frame(m, a, b, FOOT, EAVE, far, door=doors.get(k))
    for k, (a, b, c, d) in TOWERS.items():
        for p, q, gable in ((a, b, None), (b, c, 19.3), (c, d, None)):
            if k == 19 and p == a:
                Flat(m, p, q, FOOT, EAVE).close()
                continue
            frame(m, p, q, FOOT, 15.6 if gable else EAVE, far, windows=not gable, gable=gable, door=2.2 if (k, p) == (5, a) and not far else None)
    thatch(m, far)
    inside(m, far)
    stage(m, far)
    if not far:
        # The white flagpole on the north tower, without a flag.
        m.post("stucco", -4.7, 18.9, 14.2, 25.5, .09, 6)
        m.post("gold", -4.7, 18.9, 25.5, 25.75, .16, 6)
        for h in (15.3, 17.2):
            m.post("iron", -4.6, 18.5, h, h + .1, .4)
    return m


def inside(m, far):
    """Three galleries round the yard, with oak posts, rails and balusters, over the dark of the seats."""
    wall, inner = around(-.35), around(-3.9)
    open_bays = [k for k in range(20) if k not in range(10, 14)]
    for k in range(20):
        j = (k + 1) % 20
        a, b = inner[j], inner[k]            # seen from the yard, so the other way round
        if k not in open_bays:
            continue
        if far:
            f = Flat(m, a, b, YARD, 16.4, "oak")
            for h0, h1 in ((7.7, 9.7), (11.1, 13.1), (14.5, 16.0)):
                f.flat("iron", .15, f.length - .15, h0, h1, .04)
            f.close()
            continue
        f = Flat(m, a, b, YARD, 16.3, "oak")
        n = f.length
        f.box("stucco", 0, n, YARD, 7.3, -.12, 0, (0, 4))
        for h in (9.75, 13.15):
            f.box("oak", 0, n, h, h + .42, -.25, .08, (3, 5))
        for h in (7.3, 11.05, 14.45):
            f.box("oak", 0, n, h, h + .12, -.14, .05, (3, 5))
        for h0, h1 in ((10.17, 11.05), (13.57, 14.45)):
            for x in np.linspace(.3, n - .3, 7):
                f.box("oak", x - .055, x + .055, h0, h1, -.1, .02, (0, 1, 4))
        f.box("oak", -.14, .14, YARD, 16.4, -.2, .12, (0, 1, 4))
        f.brace(.14, 9.0, .75, .75, .14, True)
        f.brace(n - .14, 9.0, -.75, .75, .14, True)
        # Seats that rise towards the outer wall, and the wall behind them.
        for h in (YARD + 1.2, 10.17, 13.57):
            p, q = wall[j], wall[k]
            m.quad("oak", (*a, h), (*b, h), (*q, h + 1.7), (*p, h + 1.7))
            m.quad("iron", (*p, h + 1.7), (*q, h + 1.7), (*q, h + 3.4), (*p, h + 3.4))
        for h in (9.75, 13.15):
            m.quad("oak", (*b, h), (*a, h), (*wall[j], h + 1.4), (*wall[k], h + 1.4))


def stage(m, far):
    """The stage in the south west: its floor, the painted wall behind it, two pillars like marble, and the roof over it."""
    def at(n, t, h=None):
        p = STAGE + FACE * n + ALONG * t
        return (*p, h) if h is not None else p
    floor = YARD + 1.45
    ring = [at(0, -6.9), at(-12.5, -6.9), at(-12.5, 6.9), at(0, 6.9)]
    m.prism("oak", ring, YARD - .1, floor)
    # The wall behind the stage, with three doors and a gallery over them.
    a, b = at(-10.2, 7.6), at(-10.2, -7.6)
    f = Flat(m, a, b, floor, 16.4, "oak")
    n = f.length
    for x, w, h in ((n / 2, 2.6, 3.0), (n / 2 - 4.3, 1.5, 2.6), (n / 2 + 4.3, 1.5, 2.6)):
        f.flat("iron", x - w / 2, x + w / 2, floor, floor + h, .05)
    for k in range(5):
        x = n / 2 + (k - 2) * 2.5
        f.flat("iron", x - 1.0, x + 1.0, 12.3, 14.3, .05)
    if not far:
        f.box("red", .6, n - .6, 11.1, 11.5, 0, .5, (4,))
        f.box("gold", .6, n - .6, 11.5, 11.62, 0, .55, (4,))
        f.box("red", .6, n - .6, 14.6, 15.0, 0, .35, (4,))
        for k in range(17):
            x = 1.2 + k * (n - 2.4) / 16
            f.box("oak", x - .05, x + .05, 11.62, 12.4, .35, .45, (0, 1, 4))
        f.box("oak", .8, n - .8, 12.4, 12.5, .3, .5)
        for k in range(6):
            x = n / 2 + (k - 2.5) * 2.5
            for h0, h1, r in ((floor, 11.1, .17), (11.62, 14.6, .13)):
                f.lathe("red", x, .3, [(r * 1.3, h0), (r * 1.3, h0 + .3), (r, h0 + .4), (r * .85, h1 - .3)], 6)
                f.lathe("gold", x, .3, [(r * .9, h1 - .3), (r * 1.5, h1 - .05), (r * 1.5, h1)], 6)
    f.close()
    # Curtains of plain wall that join it to the galleries.
    for p, q in ((around(-3.9)[10], at(-10.2, -7.6)), (at(-10.2, 7.6), around(-3.9)[14])):
        Flat(m, p, q, YARD, 16.4, "oak").close()
    # The two pillars.
    for t in (-4.85, 4.65):
        x, y = at(-3.3, t)
        if far:
            m.post("red", x, y, floor, 15.2, .42, 6)
            continue
        m.post("ledge", x, y, floor, floor + .7, .62, 4, turn=.38)
        g = Flat(m, (x - 1, y), (x + 1, y), 0, 1)
        g.lathe("gold", 1, 0, [(.55, floor + .7), (.5, floor + .95)], 12)
        g.lathe("red", 1, 0, [(.42, floor + .95), (.44, floor + 2.6), (.36, 14.1)], 12)
        g.lathe("gold", 1, 0, [(.36, 14.1), (.44, 14.2), (.4, 14.5), (.62, 14.9), (.62, 15.1)], 12)
    # The roof: a ceiling, low lead roofs in front and at the sides, and the thatched gable with its ridge to the yard.
    c = [(.35, -7.2), (.35, 7.2), (-10.4, 7.2), (-10.4, -7.2)]
    low, high = 15.15, 16.15
    inner = [(-2.8, -4.9), (-2.8, 4.9), (-10.4, 4.9), (-10.4, -4.9)]
    m.quad("stucco", *[at(*q, low) for q in c])
    for k in (0, 1, 3):
        a, b, d, e = c[k], c[(k + 1) % 4], inner[(k + 1) % 4], inner[k]
        m.quad("ledge", at(*b, low + .3), at(*a, low + .3), at(*e, high), at(*d, high))
        m.quad("oak", at(*b, low), at(*a, low), at(*a, low + .3), at(*b, low + .3))
        if not far and k == 0:
            m.quad("gold", at(.36, 7.2, low + .1), at(.36, -7.2, low + .1), at(.36, -7.2, low + .22), at(.36, 7.2, low + .22))
    half, back, top = 5.35, -14.0, 21.0
    rows = [(half, high - .15), (half + .05, high + .25), (half * .52, 18.9), (0, top)]
    for q in (1, -1):
        for (u, h), (v, g) in zip(rows, rows[1:]):
            p = [at(-2.4, q * u, h), at(back, q * u, h), at(back, q * v, g), at(-2.4, q * v, g)]
            m.quad("thatch", *(p[::-1] if q > 0 else p))
        p = [at(-2.4, q * half, high - .15), at(-2.4, q * (half + .05), high + .25), at(-2.4, 0, top), at(-2.4, 0, top - .75)]
        m.quad("thatch", *(p[::-1] if q > 0 else p))
        p = [at(back, q * half, high - .15), at(back, 0, high - .15), at(back, 0, top)]
        m.tri("thatch", p if q > 0 else p[::-1])
    a, b = at(-2.8, 4.9), at(-2.8, -4.9)
    f = Flat(m, a, b, high - .3, high)
    shape = s.Polygon([(0, high - .3), (9.8, high - .3), (9.8, high), (4.9, top - .55), (0, high)])
    if not far:
        f.window(4.9, 1.7, 17.2, 18.5, 2, 1, "oak", "iron", .12, False)
        for h in (high, 18.8):
            w = (top - .55 - h) / (top - .55 - high) * 4.9
            f.bar("oak", 4.9 - w, 4.9 + w, h - .1, h + .12, .08)
        for q in (0, 9.8):
            f.relief("oak", s.LineString([(q, high), (4.9, top - .55)]).buffer(.18, cap_style="flat").intersection(shape), .07, .07, "none")
        for x in (3.2, 6.6):
            f.bar("oak", x - .08, x + .08, high, 18.8, .06)
        m.post("gold", *at(-2.5, 0), top - .1, top + .7, .09)
    f.close(shape)


def terrace(m, far):
    """The brick wall on the street with its coping, the steps, and the iron gates, which are shut."""
    top = 7.25
    for path in (WALL_WEST, WALL_EAST):
        m.band("brick", path[::-1], STREET - 2, top)
        inner = np.asarray(s.LineString(path).offset_curve(-.4, join_style="mitre").coords)
        m.band("brick", inner, YARD, top)
        ring = s.LineString(path).buffer(-.46, single_sided=True, join_style="mitre")
        lip = s.LineString(path).buffer(.07, cap_style="flat", join_style="mitre").union(ring)
        for g in s.get_parts(lip):
            m.prism("ledge", np.asarray(g.exterior.coords)[:-1], top, top + .14)
    # The end of the wall in the west, where a gate leads to the exhibition.
    m.post("brick", -22.8, 16.3, STREET - 2, top + .3, .45, 4, "ledge")
    f = Flat(m, (-22.8, 16.4), (-24.6, 16.2), STREET - 2, top, "brick")
    f.close()
    # The steps, narrow at the gate and wide on the street.
    count = 10
    left = s.LineString([(9.0, 17.4), (8.8, 19.3), (8.4, 20.1), (7.4, 20.8), (6.6, 21.6)])
    right = s.LineString([(12.8, 17.6), (12.6, 19.0), (12.6, 20.1), (12.8, 20.9), (13.3, 21.6)])
    def edge(t):
        return np.array(left.interpolate(t, normalized=True).coords[0]), np.array(right.interpolate(t, normalized=True).coords[0])
    rise = (YARD - STREET) / count
    bulge = .7
    def curve(t, n=6):
        a, b = edge(t)
        w = b - a
        o = np.array([-w[1], w[0]]) / np.linalg.norm(w)
        return [a + w * k / n + o * (.04 + bulge * t * 4 * (k / n) * (1 - k / n)) for k in range(n + 1)]
    if far:
        # A smooth ramp, because people walk on this file.
        a, b = curve(0, 4), curve(1, 4)
        for k in range(4):
            c = [(*a[k], YARD), (*a[k + 1], YARD), (*b[k + 1], STREET), (*b[k], STREET)]
            m.quad("ledge", *(c if _up(a[k], a[k + 1], b[k + 1]) else c[::-1]))
        m.quad("iron", (12.8, 17.5, YARD), (9.0, 17.3, YARD), (9.0, 17.3, 9.2), (12.8, 17.5, 9.2))
        m.quad("iron", (9.0, 17.25, YARD), (12.8, 17.45, YARD), (12.8, 17.45, 9.2), (9.0, 17.25, 9.2))
    else:
        for i in range(count):
            h = YARD - rise * (i + 1)
            a, b = curve(i / count), curve((i + 1) / count)
            for k in range(6):
                flat = [(*b[k], h), (*b[k + 1], h), (*a[k + 1], h), (*a[k], h)]
                m.quad("ledge", *(flat if _up(b[k], b[k + 1], a[k + 1]) else flat[::-1]))
                m.quad("ledge", (*a[k + 1], h), (*a[k], h), (*a[k], h + rise), (*a[k + 1], h + rise))
        gates(m)
    for x, y in ((9.0, 17.3), (12.8, 17.5)):
        m.post("brick", x, y, STREET - 2, 7.9, .42, 4, "ledge")
        if not far:
            m.post("ledge", x, y, 7.9, 8.1, .55, 4)
            m.post("ledge", x, y, 8.1, 8.55, .3, 6)
    # The wooden kiosk by the gate.
    ring = [(7.7, 11.3), (9.3, 13.4), (12.9, 10.4), (11.6, 8.4)]
    m.prism("oak", ring, YARD - .1, 8.7, "ledge")


def _up(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0


def gates(m):
    """Two iron gates with bars, rails and small animals, drawn as leaves, under a curved top."""
    f = Flat(m, (12.45, 17.48), (9.35, 17.32), 0, 1)
    n = f.length
    top = lambda x: 9.0 + 1.0 * np.sin(np.pi * x / n)
    for k in range(13):
        x = n * k / 12
        f.box("iron", x - .05, x + .05, YARD + .05, top(x), -.05, .05, (0,))
    for h in (YARD + .15, 7.4, 8.7):
        f.box("iron", 0, n, h, h + .1, -.05, .05)
    f.box("iron", n / 2 - .09, n / 2 + .09, YARD, 10.4, -.07, .07, (0,))
    for i in range(3):
        for k in range(12):
            x, h = n * (k + .5) / 12, 7.75 + i * .55 + (k % 2) * .25
            if h < top(x) - .2:
                f.relief("iron", s.Polygon([(x - .13, h), (x, h - .16), (x + .13, h), (x, h + .16)]), 0, 0, "none")
                f.m.tris["iron"].append(f.m.tris["iron"][-1][:, ::-1])
    for k in range(12):
        x0, x1 = n * k / 12, n * (k + 1) / 12
        f.beam("iron", (x0, top(x0)), (x1, top(x1)), .1, .1, 0)


# The buildings around, as corners.
SWAN = [(29.3, 14.2), (29.7, 19.1), (41.3, 18.4), (41.0, 12.7)]
BAY = [(30.9, 18.9), (31.0, 21.1), (40.7, 20.5), (40.6, 18.3)]
WING = [(20.4, 12.7), (20.8, 19.9), (22.4, 21.2), (31.0, 20.6), (30.9, 19.0), (29.6, 19.0), (29.2, 14.2), (24.3, 14.5), (24.1, 11.0), (21.7, 11.1)]
EAST = [(40.6, 19.7), (46.4, 19.4), (47.6, 18.3), (47.2, 11.8), (45.3, 11.9), (41.0, 12.4), (41.3, 18.4), (40.6, 18.5)]
GABLE = [(30.9, 7.4), (31.3, 13.3), (45.4, 12.5), (45.0, 6.3)]
TOWER = [(23.9, 7.8), (24.3, 14.5), (31.3, 14.1), (30.9, 7.4)]
STACK = [(20.3, -23.9), (20.7, -18.2), (25.9, -18.5), (25.5, -24.3)]
PLAYHOUSE = [(29.4, -9.8), (30.1, -8.3), (31.9, -6.1), (33.2, -5.2), (35.0, -4.5), (36.8, -4.2), (38.8, -4.4), (40.4, -5.0), (42.2, -6.1), (43.9, -8.2),
             (44.9, -10.6), (45.3, -24.5), (29.5, -25.0), (29.1, -11.3)]
FOYER = [(25.0, -9.6), (26.0, 7.7), (45.0, 6.4), (45.8, 7.0), (45.0, -5.4), (43.3, -7.2), (42.2, -6.1), (40.4, -5.0), (38.8, -4.4), (36.8, -4.2), (35.0, -4.5),
         (33.2, -5.2), (31.9, -6.1), (30.1, -8.3), (29.4, -9.8)]
HALL = [(17.5, -9.0), (18.0, -5.6), (20.0, -5.7), (20.7, 3.7), (25.7, 3.3), (25.0, -9.6)]
SOUTH = [(-20.6, -22.1), (-12.1, -14.5), (-8.4, -16.9), (-2.6, -18.0), (2.1, -17.5), (6.7, -15.5), (10.6, -12.0), (12.8, -8.2), (17.5, -9.0), (29.4, -9.8),
         (29.0, -12.5), (29.4, -23.3), (25.6, -23.4), (25.9, -18.5), (20.7, -18.2), (20.2, -24.5), (-11.1, -22.7), (-14.0, -25.4), (-15.3, -24.3), (-18.2, -27.4),
         (-35.6, -29.4), (-36.2, -23.5), (-35.3, -23.4), (-35.7, -20.6), (-32.3, -20.2), (-33.7, -5.5), (-30.3, -5.1), (-28.5, -23.0)]
SOUTH_WEST = [(-26.3, -4.6), (-25.3, -13.4), (-21.3, -12.9), (-18.2, -16.6), (-16.3, -15.0), (-14.7, -16.7), (-20.6, -22.1), (-28.5, -23.0), (-30.3, -5.1)]
WEST = [(-26.3, -4.6), (-23.5, -4.2), (-23.1, -7.2), (-22.4, -7.2), (-19.9, -8.3), (-17.5, -6.4), (-15.2, -11.1), (-17.8, -13.4), (-16.3, -15.0), (-18.2, -16.6),
        (-21.3, -12.9), (-25.3, -13.4)]
ATTIC = [(-17.8, -13.4), (-14.6, -10.5), (-11.5, -13.9), (-14.7, -16.7)]
WHITE = [(-31.9, 15.0), (-32.0, 16.2), (-25.3, 17.2), (-25.2, 16.2), (-22.8, 16.5), (-22.2, 10.7), (-24.4, 10.4), (-24.2, 8.5), (-25.6, 8.3), (-24.1, -4.3),
         (-33.7, -5.5), (-35.3, 5.3), (-36.0, 5.1), (-37.5, 14.1)]


def outline(ring):
    """The sides of a ring with the outside on the right."""
    c = np.asarray(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)
    return list(zip(c, c[1:]))


def walls(m, name, ring, h, far, rows=(), pitch=2.6, w=1.1, only=None, cornice=None, frame_="white", least=2.0):
    """Brick walls with rows of windows (bottom, top). only picks sides by the direction they face, such as "nw"."""
    for a, b in outline(ring):
        f = Flat(m, a, b, FOOT, h, name)
        way = "e" if f.out[0] > .75 else "w" if f.out[0] < -.75 else "n" if f.out[1] > 0 else "s"
        n = int((f.length - .6) / pitch)
        if f.length > least and (only is None or way in only):
            for h0, h1 in rows:
                for k in range(n):
                    x = f.length / 2 + (k - (n - 1) / 2) * pitch
                    if far:
                        f.flat("glass", x - w / 2, x + w / 2, h0, h1, .05)
                    else:
                        f.window(x, w, h0, h1, 2, 3, frame_)
        f.close()
        if cornice and not far:
            for q in cornice:
                f.bar("ledge", 0, f.length, q - .14, q + .14, .12)


def swan(m, far):
    """The pub and the offices over it: brick with white windows, a long glazed bay to the river and a tiled mansard."""
    # The low wing in the west: brick at the street, glass above, under a dark roof with a wide edge.
    walls(m, "brick", WING, 7.3, far)
    for a, b in outline(WING):
        f = Flat(m, a, b, 7.3, 9.8, "white")
        if f.out[1] > .3 or f.out[0] < -.3:
            n = max(1, round(f.length / 1.4))
            for k in range(n):
                x0, x1 = f.length * k / n + .1, f.length * (k + 1) / n - .1
                if far:
                    if k == 0:
                        f.flat("glass", .2, f.length - .2, 7.7, 9.5, .05)
                elif x1 - x0 > .3:
                    f.window((x0 + x1) / 2, x1 - x0, 7.6, 9.6, 1, 1)
        f.close()
        f.box("iron", -.1, f.length + .1, 6.9, 7.35, 0, .2, (4,)) if not far else None
    big = np.asarray(s.Polygon(WING).buffer(.7, join_style="mitre").exterior.coords)[:-1]
    m.prism("iron", big, 9.8, 10.15)
    m.tri("iron", *[[(x, y, 9.8) for x, y in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3][::-1]] for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(big)))])
    # The main block.
    rows = [(4.9, 7.0), (8.2, 10.5)]
    walls(m, "brick", SWAN, 12.4, far, rows, 1.9, 1.2, "nws", (7.6, 11.0, 12.3))
    m.hip("tiles", SWAN, 12.4, 17.2, 2.6)
    # The glazed bay on the river, with a balcony over it. The board on it stays blank.
    walls(m, "brick", BAY, 7.7, far, [(4.8, 7.1)], 1.62, 1.35, "n")
    for i, (a, b) in enumerate(outline(BAY)):
        f = Flat(m, a, b, 7.7, 11.2, "white")
        if f.length > 5 and f.out[1] > 0:
            if far:
                f.flat("glass", .3, f.length - .3, 8.2, 10.5, .05)
            else:
                for k in range(8):
                    f.window((k + .5) * f.length / 8, f.length / 8 - .16, 8.2, 10.5, 1, 2)
        f.close()
        f.box("white", -.1, f.length + .1, 11.2, 11.9, -.2, .12, (0,))
    m.prism("ledge", np.asarray(s.Polygon(BAY).buffer(-.25, join_style="mitre").exterior.coords)[:-1], 11.0, 11.4)
    f = Flat(m, (39.4, 18.7), (32.2, 19.15), 11.4, 14.6, "white")
    if far:
        f.flat("glass", .4, f.length - .4, 11.8, 14.2, .05)
    else:
        for k in range(7):
            f.window((k + .5) * f.length / 7, .85, 11.7, 14.2, 2, 3)
    f.close()
    m.prism("tiles", [(32.2, 18.8), (32.0, 16.4), (39.2, 15.9), (39.4, 18.35)], 11.2, 14.55)
    m.prism("ledge", [(32.1, 19.25), (32.0, 16.4), (39.2, 15.9), (39.5, 18.8)], 14.55, 14.75)
    # The east wing, and dormers with white round heads.
    walls(m, "brick", EAST, 12.4, far, rows, 1.75, 1.05, "ne", (7.6, 11.0, 12.3))
    m.hip("tiles", EAST, 12.4, 14.6, 1.6)
    for x, y in ((30.6, 18.4), (41.9, 18.1), (43.9, 18.0)) if far else ((30.4, 18.3), (41.6, 18.2), (43.1, 18.1), (44.7, 18.0)):
        f = Flat(m, (x + .75, y + .5), (x - .75, y + .6), 12.4, 14.5, "white")
        if far:
            f.flat("glass", .3, 1.2, 12.8, 14.0, .05)
        else:
            f.window(.75, .95, 12.75, 14.1, 2, 3)
        f.close()
        m.prism("white", [(x + .75, y + .48), (x - .75, y + .58), (x - .8, y - 1.6), (x + .7, y - 1.7)], 12.4, 14.5)
        m.hip("metal", [(x + .9, y + .6), (x - .9, y + .7), (x - .9, y - 1.6), (x + .8, y - 1.7)], 14.5, 14.95, .5)
    # The big gable behind, with stripes of stone and chimneys, its ridge to the river.
    walls(m, "brick", GABLE, 14.6, far, [(8.2, 10.3), (11.4, 13.2)], 2.4, 1.0, "e")
    ax, ay, bx, by = 38.35, 12.95, 37.95, 6.85
    for (p, q), turn in (((GABLE[1], GABLE[0]), 1), ((GABLE[3], GABLE[2]), 1)):
        near, away = ((ax, ay), (bx, by)) if q is GABLE[0] else ((bx, by), (ax, ay))
        c = [(*p, 14.6), (*q, 14.6), (*away, 22.0), (*near, 22.0)]
        m.quad("tiles", *c)
    for (p, q), peak in (((GABLE[2], GABLE[1]), (ax, ay)), ((GABLE[0], GABLE[3]), (bx, by))):
        f = Flat(m, p, q, 14.6, 15, "brick")
        n = f.length
        shape = s.Polygon([(0, 14.6), (n, 14.6), (n, 15.1), (n / 2 + .9, 22.5), (n / 2 - .9, 22.5), (0, 15.1)])
        f.close(shape)
        for h in np.arange(15.4, 22, .85 if not far else 1.7):
            f.relief("ledge", shape.intersection(s.box(0, h, n, h + .18)), .05, .05, "none")
        f.relief("brick", shape, -.4, 0, "all", False)
        g = Flat(m, q, p, 0, 1, "brick")
        g.relief("brick", s.Polygon([(n - x, h) for x, h in shape.exterior.coords]), -.4, -.4, "none")
    for q in (-.75, .75):
        for x, y in ((ax + q, ay - .3), (bx + q, by + .5)):
            m.post("brick", x, y, 20.5, 24.0, .62, 4, "ledge")
    # The square tower with its painted frieze between two dark ledges.
    tower(m, TOWER, 23.6, far)


def tower(m, ring, h, far):
    for a, b in outline(ring):
        f = Flat(m, a, b, FOOT, h, "brick")
        if not far:
            for x0, x1 in ((0, .9), (f.length - .9, f.length)):
                f.bar("brick", x0, x1, 8, h, .12, (4,))
            f.bar("brick", 0, f.length, h - 1.2, h, .12)
        f.flat("glass", f.length / 2 - .9, f.length / 2 + .9, 14.8, 16.8, .04)
        f.close()
    c = lambda d: np.asarray(s.Polygon(ring).buffer(d, join_style="mitre").exterior.coords)[:-1]
    for d, h0, h1, name in ((.75, h, h + .35, "iron"), (.15, h + .35, h + 2.3, "ledge"), (.85, h + 2.3, h + 2.65, "iron")):
        m.prism(name, c(d), h0, h1)
        if d > .5:
            m.tri(name, *[[(x, y, h0) for x, y in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3][::-1]]
                          for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(c(d))))])


def playhouse(m, far):
    """The brick shell of the playhouse, round in the north, with a steep tiled roof."""
    walls(m, "brick", PLAYHOUSE, 14.0, far, (), cornice=(8.2, 13.6))
    low, high = np.array([37.1, -17.6]), np.array([37.0, -10.6])
    for a, b in outline(PLAYHOUSE):
        near = lambda p: (37.05, float(np.clip(p[1], low[1], high[1])), 20.4)
        out = Flat(m, a, b, 0, 1).out * .35
        p, q = a + out, b + out
        r, t = near(a), near(b)
        m.quad("tiles", (*p, 13.8), (*q, 13.8), t, r)
        f = Flat(m, a, b, 0, 1)
        if f.length > 8 and not far:
            # Blind arches in the long walls.
            for k in range(int(f.length / 2.6)):
                x = (k + .5) * f.length / int(f.length / 2.6)
                f.relief("ledge", f.opening(x, .95, 5.0, 11.8, True, 6).difference(f.opening(x, .78, 4.9, 11.6, True, 6)), 0, .07, "none")
                f.flat("glass", x - .4, x + .4, 9.4, 10.9, .03)
    if not far:
        for y in (-12, -16):
            m.post("metal", 37.05, y, 20.0, 21.3, .5, 6)


def rest(m, far):
    """The glass foyer on New Globe Walk, the folded metal roofs round the drum, the stage house stack and the white
    exhibition building in the west."""
    for a, b in outline(FOYER):
        f = Flat(m, a, b, FOOT, 11.4, "brick")
        if f.out[0] > .9 and f.length > 8:
            if far:
                f.flat("glass", .5, f.length - .5, 4.0, 10.8, .05)
            else:
                n = 7
                for k in range(n):
                    f.window((k + .5) * f.length / n, f.length / n - .2, 4.1, 10.8, 2, 3, "metal", sill=False)
                f.box("metal", 2.5, 9.0, 8.0, 8.25, 0, 1.6, (4,))
        f.close()
    m.hip("metal", FOYER, 11.4, 13.6, 4.0)
    m.post("metal", 37.0, 1.6, 13.4, 15.8, 1.9, 8)
    for a, b in outline(HALL):
        Flat(m, a, b, FOOT, 9.0, "brick").close()
        f = Flat(m, a, b, 6.2, 8.8, "glass")
        if f.out[0] < -.8 or f.out[1] > .8:
            f.flat("glass", .3, f.length - .3, 6.3, 8.6, .04)
            for x in np.arange(.3, f.length, 1.5) if not far else ():
                f.bar("metal", x - .05, x + .05, 6.2, 8.8, .1)
    ring = HALL
    m.hip("metal", ring, 9.0, 10.8, 2.6)
    for part, h0, h1, inset in ((SOUTH, 12.6, 15.0, 3.2), (SOUTH_WEST, 14.6, 16.8, 3.6), (WEST, 12.6, 15.0, 2.6)):
        walls(m, "brick", part, h0, far, [(5.0, 7.0), (8.6, 10.6)] if part is SOUTH else (), 3.0, 1.2, "s", least=6)
        m.hip("metal", part, h0, h1, inset)
        if not far:
            for a, b in outline(part):
                f = Flat(m, a, b, 0, 1)
                f.box("metal", 0, f.length, h0 - .25, h0 + .05, 0, .2, (4,))
    m.prism("white", ATTIC, 12, 16.6)
    m.hip("tiles", np.asarray(s.Polygon(ATTIC).buffer(.5, join_style="mitre").exterior.coords)[:-1], 16.5, 19.0, 2.4)
    # The stack in the south: brick below, a black box on top.
    m.prism("brick", STACK, FOOT, 19.4, "iron")
    m.prism("iron", np.asarray(s.Polygon(STACK).buffer(.12, join_style="mitre").exterior.coords)[:-1], 19.4, 25.0)
    # The white building, with a parapet, long low windows, and a skylight in the middle.
    walls(m, "white", WHITE, 13.2, far, [(9.4, 10.6)], 3.4, 1.9, "nw", frame_="metal", least=4)
    inner = np.asarray(s.Polygon(WHITE).buffer(-.35, join_style="mitre").exterior.coords)[:-1]
    m.prism("metal", inner, 12.0, 12.8)
    ring = s.geometry.polygon.orient(s.Polygon(WHITE))
    for t in s.get_parts(s.constrained_delaunay_triangles(ring.difference(s.Polygon(inner)))):
        m.tri("white", [(x, y, 13.2) for x, y in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]])
    m.band("white", [tuple(p) for p in np.asarray(s.geometry.polygon.orient(s.Polygon(inner)).exterior.coords)[::-1]], 12.8, 13.2)
    m.hip("glass", [(-34.0, 3.4), (-30.0, -.4), (-26.2, 3.4), (-30.2, 7.2)], 12.8, 14.6, 2.6)
    f = Flat(m, (-25.4, 17.15), (-31.9, 16.2), 0, 1)
    f.flat("iron", .6, f.length - .6, STREET, 7.2, .06)


def buildings(far=False):
    m = Globe()
    swan(m, far)
    playhouse(m, far)
    rest(m, far)
    return m


theatre().save(FOLDER / "shakespeares-globe.glb")
theatre(True).save(FOLDER / "shakespeares-globe-far.glb")
buildings().save(FOLDER / "globe-buildings.glb")
buildings(True).save(FOLDER / "globe-buildings-far.glb")
