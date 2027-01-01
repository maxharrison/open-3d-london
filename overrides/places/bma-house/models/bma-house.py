"""BMA House on Tavistock Square, by Edwin Lutyens from 1911, finished by Cyril Wontner Smith and Douglas Wood in the 1920s: brick and
Portland stone round a court, with a long front of giant columns.

u goes along Tavistock Square from left to right, v goes into the building and z is above sea level, all in metres. u = v = 0 is a corner of
the front in OSM. OSM gives the plan, the survey the roofs. Three photos of the front and one of Burton Street, measured together with the
plan, give the bays and the storeys, and one photo the front of the court. The other walls of the court and the back are guessed."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 22.87, 20.3
BRICK, STONE, SLATE, GLASS, SASH, DARK, LEAD = "brick", "stone", "slate", "glass", "sash", "dark", "lead"
LOOKS = {BRICK: (0xA26B52, 0, .9), STONE: (0xC8C1B2, 0, .85), SLATE: (0x5B5D57, 0, .8), GLASS: (0x3B464C, .1, .2), SASH: (0xDCDAD2, 0, .7),
         DARK: (0x26282A, 0, .6), LEAD: (0x6F7173, 0, .8)}
C = -2.7                                     # the middle of the front
WALL, ASHLAR = .9, 30.4                      # the brick wall of the front, and the top of the stone storey
CORNICE, EAVE, FLAT = 43.6, 46.9, 49.6
WING = 11.6                                  # from the middle of the front to the middle of each group of columns
FLOORS = ((25.2, 27.5), (31.3, 33.7), (35.7, 37.9), (39.3, 40.9), (44.0, 45.2))
# The high blocks on the left and on the right, and the lower ranges round the court, all anticlockwise.
LEFT = [(-56.2, WALL), (-42.7, WALL), (-42.6, 15.1), (-29.1, 15.1), (-29.2, WALL), (-9.8, WALL), (-9.8, 12.3), (-24.5, 12.35), (-24.4, 20.9),
        (-23.5, 30.25), (-53.4, 31.1), (-53.9, 23.1), (-51.6, 23.1), (-51.7, 16.4), (-56.1, 16.3)]
RIGHT = [(4.4, WALL), (24.1, WALL), (24.3, 14.2), (37.6, 14.2), (37.3, WALL), (53.9, WALL), (54.1, 14.05), (51.8, 14.05), (51.9, 29.95), (19.1, 30.0),
         (18.5, 20.6), (18.5, 12.3), (4.4, 12.3)]
COURT = [(-19.1, 12.3), (-10.7, 12.3), (-10.3, 36.0), (-16.0, 36.0), (-14.9, 64.0), (11.3, 64.0), (10.7, 36.1), (4.9, 36.2), (4.6, 12.3), (13.3, 12.3),
         (13.6, 20.6), (19.0, 20.6), (19.1, 30.0), (22.1, 30.0), (22.7, 65.5), (18.8, 65.5), (18.7, 82.3), (-22.9, 82.4), (-22.7, 75.2), (-27.8, 75.2),
         (-28.3, 30.3), (-24.0, 30.3), (-24.3, 20.9), (-19.0, 20.9)]


def inside(ring, d):
    """A ring moved in on all sides, except where it meets the front block."""
    p = np.array(ring, float)
    way = np.roll(p, -1, 0) - p
    way /= np.linalg.norm(way, axis=1)[:, None]
    left = np.stack([-way[:, 1], way[:, 0]], -1)
    before = np.roll(left, 1, 0)
    q = p + d * (left + before) / (1 + (left * before).sum(1))[:, None]
    q[p[:, 1] < 13, 1] = 12.3
    return [tuple(e) for e in q]


COURT = inside(COURT, .35)                   # the roofs are narrower in the survey than in OSM
LOW = 44.4                                   # the cornice of the ranges round the court


class House(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (529890.72, 182431.56), (529905.04, 182412.28), LEVEL)
        self.near = near

    def line(self, v):
        """The front as a wall where s = u + 60, at a depth v."""
        return self.front((-60, v), (60, v), (0, v + 5))

    def edge(self, ring, k):
        """The wall over one side of a ring."""
        a, b = np.array(ring[k]), np.array(ring[(k + 1) % len(ring)])
        way = b - a
        return self.front(a, b, (a + b) / 2 + np.array([-way[1], way[0]]))

    def pane(self, w, c, half, z0, z1, d=0, arch=False, cols=3, rows=2, frame=.09):
        """A window with a white frame. From afar only its glass."""
        if not self.near:
            w.relief(GLASS, w.opening(c, half, z0, z1, arch, 4), d + .05, d + .05, "none")
            return
        shape = w.opening(c, half, z0, z1, arch, 8)
        w.relief(SASH, shape, d + .02, d + .02, "none")
        x = np.linspace(c - half + frame / 2, c + half - frame / 2, cols + 1)
        z = np.linspace(z0 + frame / 2, z1 - frame / 2, rows + 1)
        inner = shape.buffer(-frame, join_style="mitre")
        for a, b in zip(x, x[1:]):
            for e, f in zip(z, z[1:]):
                w.relief(GLASS, inner.intersection(s.box(a + .03, e + .03, b - .03, f - .03)), d + .045, d + .045, "none")

    def rows(self, w, a, b, floors, pitch=3.0, half=.62, far=True):
        """Plain windows along a wall. From afar, each row is one low band."""
        for z0, z1 in floors:
            if not self.near:
                if far:
                    w.relief(GLASS, s.box(a + .7, z0 + .5, b - .7, z1 - .4), .05, .05, "none")
                continue
            n = max(1, round((b - a) / pitch))
            for k in range(n):
                self.pane(w, a + (k + .5) * (b - a) / n, half, z0, z1, cols=2)

    def surround(self, w, c, half, z0, z1, width=.4, d=.14, head=None, sill=.25):
        """A stone frame round a window, with a pointed or a round pediment."""
        if not self.near:
            w.relief(STONE, s.box(c - half - width, z0 - sill, c + half + width, z1 + .7).difference(s.box(c - half, z0, c + half, z1)), .03, .03, "none")
            return
        out = s.box(c - half - width, z0 - .02, c + half + width, z1 + width)
        w.relief(STONE, out.difference(s.box(c - half, z0, c + half, z1)), 0, d)
        w.box(STONE, c - half - width - .2, c + half + width + .2, z0 - sill, z0, 0, d + .16)
        if head:
            x, z = half + width + .28, z1 + width
            w.box(STONE, c - x + .2, c + x - .2, z, z + .25, 0, d + .1, (0,))
            w.pediment(STONE, c - x, c + x, z + .35, .42 * x, 0, d + .3, head == "arc", STONE)


def path_of(ring):
    return np.asarray(ring, float)


def roofs(m):
    """The walls and the mansard roofs of the high blocks and of the ranges."""
    skip = {"court": {0, 8, 16} if m.near else {0, 8}}
    for name, ring, top, inset, rise in (("left", LEFT, EAVE, 2.2, 2.7), ("right", RIGHT, EAVE, 2.2, 2.7), ("court", COURT, LOW, 4.0, 2.4)):
        for k in range(len(ring)):
            if k not in skip.get(name, ()):
                w = m.edge(ring, k)
                w.relief(BRICK, s.box(0, FOOT, w.length, top), 0, 0, "none")
        path = path_of(ring)
        m.sweep(SLATE, path, [(.05, top), (-inset, top + rise)], True)
        m.flat(LEAD, s.Polygon(ring).buffer(-inset, join_style="mitre", mitre_limit=20), top + rise)
        if not m.near:
            z = CORNICE if top == EAVE else LOW
            m.sweep(STONE, path, [(0, z - 2.2), (.35, z - .1), (-.05, z + .08)], True)
        elif name == "court":
            m.sweep(STONE, path, [(0, 42.3), (.06, 42.35), (.06, 42.75), (.02, 42.8), (.02, 43.3), (.16, 43.4), (.2, 43.65), (.48, 43.85), (.48, 44.1), (.58, 44.35), (-.2, LOW + .05)], True)
        else:
            m.sweep(STONE, path, [(0, 41.1), (.06, 41.15), (.06, 41.5), (.02, 41.55), (.02, 42.4), (.14, 42.5), (.18, 42.8), (.5, 43.0), (.5, 43.25), (.6, 43.55), (-.2, CORNICE + .05)], True)
            m.sweep(STONE, path, [(0, 45.75), (.1, 45.85), (.1, 46.0), (.3, 46.1), (.34, 46.3), (0, 46.35)], True)
            m.sweep(LEAD, path, [(0, 46.8), (.1, 46.85), (.1, 47.0), (-.2, 47.1)], True)
    # The raised roof over the north range.
    base = s.box(-18.8, 68.1, 14.8, 78.2)
    rows = [(np.asarray(s.geometry.polygon.orient(base.buffer(-d, join_style="mitre")).exterior.coords)[:-1], z) for d, z in ((0, 46.75), (2.6, 48.1))]
    for k in range(4):
        n = (k + 1) % 4
        way = (rows[0][0][k] + rows[0][0][n]) / 2 - (-2, 73.1)
        m.face(SLATE, [(*rows[0][0][k], 46.75), (*rows[0][0][n], 46.75), (*rows[1][0][n], 48.1), (*rows[1][0][k], 48.1)], (*way, 30))
    m.flat(LEAD, base.buffer(-2.6, join_style="mitre"), 48.1)
    # The low roofs in the gaps behind the front: two light wells and two yards beside the links.
    for name, box, z in (("w", (-24.5, 12.3, -19, 21), 31), ("e", (13.3, 12.3, 18.5, 20.7), 31.5), ("l", (-42.7, 8.8, -29.1, 15.2), 31.5), ("r", (24.1, 8.8, 37.6, 14.3), 28.6)):
        m.flat(LEAD, s.box(*box), z)
    for u, v, top in ((-20.3, 66.4, 48.6), (16.2, 66.4, 48.6), (-21.3, 47.0, 49.0), (16.9, 47.0, 49.0), (-21.3, 56.6, 49.0), (16.9, 56.6, 49.0)):
        m.box(BRICK, u - 1.0, v - .5, u + 1.0, v + .5, 45.0, top)
        if m.near:
            m.box(STONE, u - 1.12, v - .62, u + 1.12, v + .62, top - .3, top + .02)


def dormer(m, u, v, z, half=.72, tall=1.75):
    """A white dormer in the front slope of a roof."""
    w = m.line(v)
    x = u + 60
    w.box(SASH, x - half, x + half, z, z + tall, -2.4, 0, (0,))
    if m.near:
        w.box(SASH, x - half - .14, x + half + .14, z + tall, z + tall + .14, -2.4, .16)
    m.pane(w, x, half - .2, z + .15, z + tall - .15, .01)


def column(m, w, x, d, z0=31.35, z1=40.95, r=.45, shaft=BRICK):
    """A giant column with a leafy capital."""
    if not m.near:
        w.box(shaft, x - r * .9, x + r * .9, z0, z1 - 1.3, -.4, d + r * .8, (0, 1, 4))
        w.box(STONE, x - r * 1.1, x + r * 1.1, z1 - 1.3, z1, -.4, d + r, (1, 4))
        return
    w.box(STONE, x - r * 1.3, x + r * 1.3, z0, z0 + .14, d - r * 1.3, d + r * 1.3, (0,))
    w.lathe(STONE, x, d, [(r * 1.3, z0 + .14), (r * 1.3, z0 + .24), (r * 1.1, z0 + .3), (r * 1.16, z0 + .38), (r, z0 + .44)], 12)
    w.lathe(shaft, x, d, [(r, z0 + .4), (r, z0 + 3), (r * .86, z1 - 1.33)], 12)
    w.lathe(STONE, x, d, [(r * .86, z1 - 1.38), (r * .98, z1 - 1.32), (r * .88, z1 - 1.25), (r * 1.14, z1 - .84), (r * .92, z1 - .82), (r * 1.26, z1 - .42), (r * .98, z1 - .4), (r * 1.3, z1 - .12)], 12)
    w.box(STONE, x - r * 1.3, x + r * 1.3, z1 - .13, z1, d - r * 1.3, d + r * 1.3)
    for a in (-1, 1):                        # the scrolls at the corners
        w.box(STONE, x + a * r * 1.25 - .09, x + a * r * 1.25 + .09, z1 - .42, z1 - .12, d + r * .95, d + r * 1.4, (0,))


def pier(m, w, x0, x1, d, z0=31.35, z1=40.95):
    """A square pier of brick with a capital like that of the columns."""
    w.box(BRICK, x0, x1, z0, z1 - 1.3, -.3, d, (0, 1, 4))
    if not m.near:
        w.box(STONE, x0 - .05, x1 + .05, z1 - 1.3, z1, -.3, d + .08, (1, 4))
        return
    w.box(STONE, x0 - .12, x1 + .12, z0, z0 + .2, -.3, d + .12, (0, 1))
    w.box(STONE, x0 - .06, x1 + .06, z0 + .2, z0 + .42, -.3, d + .06, (0, 1))
    for z, e, up in ((1.36, .06, .1), (1.24, .02, .38), (.84, .1, .06), (.78, .04, .34), (.42, .16, .28), (.13, .22, .13)):
        w.box(STONE, x0 - e, x1 + e, z1 - z, z1 - z + up, -.3, d + e, (1,))
    n = max(2, round((x1 - x0) / .42))
    for k in range(n):                       # two rows of leaves
        x = x0 + (k + .5) * (x1 - x0) / n
        for z in (1.2, .76):
            w.box(STONE, x - .13, x + .13, z1 - z, z1 - z + .42, d, d + .13, (0, 1))


def zone(m, mid, lone=False):
    """A group of two columns and two piers with its cornice, on the front. mid is its middle."""
    v = -.15
    w = m.line(WALL)
    x = mid + 60
    inner = 1 if mid < C else -1
    if lone:                                 # the ends of the front have the columns only
        a, b = x - 3.0, x + 3.0
        ps = ()
    else:
        a, b = sorted((x - inner * 5.8, x + inner * 5.6))
        ps = (sorted((x - inner * 3.6, x - inner * 5.8)), sorted((x + inner * 3.2, x + inner * 4.4)), sorted((x + inner * 4.4, x + inner * 5.6)))
    w.box(STONE, a - .1, b + .1, FOOT, ASHLAR, 0, WALL - v, (0, 1))
    w.box(BRICK, a - .1, b + .1, ASHLAR, 31.35, 0, WALL - v - .08, (0, 1))
    for q in (-1, 1):
        column(m, w, x + q * 2.3, .45)
    for k, (e, f) in enumerate(ps):
        pier(m, w, e, f, .7 if k != 2 else .85)
    top = [(a - 60, WALL), (a - 60, 0), (b - 60, 0), (b - 60, WALL)]
    if m.near:
        m.sweep(STONE, top, [(-.95, 40.95), (0, 40.95), (0, 41.3), (.06, 41.35), (.06, 41.6), (.02, 41.65), (.02, 42.4), (.14, 42.5), (.18, 42.8), (.55, 43.0), (.55, 43.25), (.68, 43.6), (-.95, 43.75)])
        w.row(STONE, a, b, .62, .2, 42.72, 42.98, WALL + .1, WALL + .5)
        w.box(STONE, a - .16, b + .16, 30.2, ASHLAR + .02, 0, WALL - v + .1)
    else:
        m.sweep(STONE, top, [(-.95, 40.95), (0, 40.95), (0, 42.6), (.6, 43.2), (.6, 43.6), (-.95, 43.7)])
    f = m.line(v)                           # the stone storey: a large arch between two niches
    if m.near:
        fan(m, f, x, 1.3, 27.5)
        f.relief(DARK if lone else SASH, s.box(x - 1.3, 23, x + 1.3, 27.4), .02, .02, "none")
        f.relief(DARK, s.box(x - .8, 23, x + .8, 26.8), .04, .04, "none")
        for q in () if lone else (-1, 1):
            c = x + q * 3.5
            f.relief(STONE, f.opening(c, .82, 27.45, 28.5, True, 8).difference(f.opening(c, .68, 27.45, 28.36, True, 8)), 0, .08)
            f.relief(LEAD, f.opening(c, .68, 27.5, 28.36, True, 8), .015, .015, "none")
            for t in (-50, -25, 0, 25, 50):  # the shell in the head of the niche
                g = np.radians(t)
                f.relief(STONE, s.LineString([(c, 27.55), (c + .6 * np.sin(g), 27.55 + .72 * np.cos(g))]).buffer(.05, cap_style="flat"), .03, .03, "none")
            m.pane(f, c, .42, 25.2, 27.2, 0, False, 2, 3)
        f.box(STONE, x - .22, x + .22, 28.75, 29.5, 0, .2, (0,))
        breaks = [a - .1, *([x - 4.35, x - 2.65] if not lone else []), x - 1.55, x + 1.55, *([x + 2.65, x + 4.35] if not lone else []), b + .1]
        for p, q in zip(breaks[::2], breaks[1::2]):
            f.box(STONE, p, q, 27.2, 27.42, 0, .07)
        # A balcony before the middle window.
        f.box(STONE, x - 1.45, x + 1.45, 30.1, 30.35, 0, .55)
        for q in (-1.1, 1.1):
            f.box(STONE, x + q - .12, x + q + .12, 29.75, 30.1, 0, .42)
        f.balustrade(STONE, x - 1.3, x + 1.3, 30.35, 31.3, .4, .32, .075)
        for q in (-1, 1):
            f.box(STONE, x + q * 1.4 - .1, x + q * 1.4 + .1, 30.35, 31.32, 0, .55, (0,))
    else:
        f.relief(GLASS, s.box(x - 1.3, 24.6, x + 1.3, 28.8), .03, .03, "none")
        for q in () if lone else (-1, 1):
            f.relief(GLASS, s.box(x + q * 3.5 - .42, 25.2, x + q * 3.5 + .42, 28.0), .03, .03, "none")
    m.surround(w, x, .68, 31.6, 33.8, .4, .14, "arc" if not lone else "point")
    m.pane(w, x, .68, 31.6, 33.8, 0, False, 4, 4)
    m.pane(w, x, .82, 35.7, 37.9, 0, False, 4, 2)
    m.pane(w, x, .8, 39.2, 40.8, 0, False, 4, 2)
    if m.near:                               # an oval window in the attic
        t = np.linspace(0, 2 * np.pi, 17)[:-1]
        oval = lambda a, b: s.Polygon(np.stack([x + a * np.cos(t), 44.6 + b * np.sin(t)], -1))
        w.relief(SASH, oval(.72, .62), .04, .04, "none")
        for q in (-1, 1):
            for r in (-1, 1):
                w.relief(GLASS, oval(.6, .5).intersection(s.box(x + min(0, q * 2) + .04, 44.6 + min(0, r * 2) + .04, x + max(0, q * 2) - .04, 44.6 + max(0, r * 2) - .04)), .07, .07, "none")
        w.box(STONE, x - .14, x + .14, 45.2, 45.7, 0, .12)
        for q in (-2.3, 2.3) if lone else (-4.7, -2.3, 2.3, 4.7):
            w.box(BRICK, x + q - .55, x + q + .55, CORNICE, 45.75, 0, .14, (0, 1))
    else:
        w.relief(GLASS, s.box(x - .5, 44.2, x + .5, 45.0), .05, .05, "none")


def fan(m, w, x, half, z, ring=STONE):
    """A half-round window with bars like a fan."""
    full = lambda r: w.opening(x, r, z, z + r, True, 12)
    w.relief(ring, full(half + .22).difference(full(half)), 0, .08)
    w.relief(SASH, full(half), .02, .02, "none")
    edges = np.linspace(0, np.pi, 8)
    for r0, r1 in ((.12, .42), (.48, .92)):
        for a, b in zip(edges, edges[1:]):
            a, b = a + .035 / r1, b - .035 / r1
            t = (a, (a + b) / 2, b)
            w.relief(GLASS, s.Polygon([(x + half * r1 * np.cos(g), z + .04 + half * r1 * np.sin(g)) for g in t] + [(x + half * r0 * np.cos(g), z + .04 + half * r0 * np.sin(g)) for g in t[::-1]]), .045, .045, "none")


def tunnel(m, w, shape, d0, d1, name=STONE):
    """The sides and the vault of a passage, without a floor."""
    ring = np.asarray(s.geometry.polygon.orient(shape).exterior.coords)
    c = np.array(shape.centroid.coords[0])
    low = ring[:, 1].min()
    for p, q in zip(ring, ring[1:]):
        if p[1] < low + .01 and q[1] < low + .01:
            continue
        pts = [w.a + w.along * e[0] + w.out * d for e, d in ((p, d0), (q, d0), (q, d1), (p, d1))]
        look = c - (p + q) / 2
        side = w.along * look[0]
        m.face(name, [(*pts[0], p[1]), (*pts[1], q[1]), (*pts[2], q[1]), (*pts[3], p[1])], (*side, look[1]))


def centre(m):
    """The middle of the front: the entrance arch, a high window between two columns, and a broken round pediment."""
    a, b, x = -9.8 + 60, 4.4 + 60, C + 60
    v, back, upper = .2, 12.3, 1.5
    f, w = m.line(v), m.line(upper)
    arch = f.opening(x, 1.68, FOOT, 29.1, True, 14 if m.near else 4)
    f.relief(STONE, s.box(a, FOOT, b, ASHLAR).difference(arch), 0, 0, "none")
    tunnel(m, f, arch, 0, v - back)
    f.relief(BRICK, s.box(a, ASHLAR, b, 31.3), 0, 0, "none")
    m.flat(STONE, s.box(a - 60, v, b - 60, upper), 31.3)
    w.relief(BRICK, s.box(a, 31.3, b, 44.2), 0, 0, "none")
    rear = m.front((60, back), (-60, back), (0, 5))
    rear.relief(BRICK, s.box(120 - b, FOOT, 120 - a, 44.2).difference(rear.opening(120 - x, 1.68, FOOT, 29.1, True, 14 if m.near else 4)), 0, 0, "none")
    # The roof over the middle runs into the roofs beside it.
    for p, q, z0, z1, look in ((upper, 5.2, 44.2, FLAT - .02, -1), (back, 8.5, 44.2, FLAT - .02, 1)):
        m.face(SLATE, [(-12.4, p, z0), (7.0, p, z0), (7.0, q, z1), (-12.4, q, z1)], (0, look, 1))
    m.flat(LEAD, s.box(-12.4, 5.2, 7.0, 8.5), FLAT - .02)
    hip = [((C - 4.4, 5.2), (C + 4.4, 5.2), (C + 3.2, 6.2), (C - 3.2, 6.2), (0, -1)), ((C + 4.4, 8.5), (C - 4.4, 8.5), (C - 3.2, 7.5), (C + 3.2, 7.5), (0, 1)),
           ((C - 4.4, 8.5), (C - 4.4, 5.2), (C - 3.2, 6.2), (C - 3.2, 7.5), (-1, 0)), ((C + 4.4, 5.2), (C + 4.4, 8.5), (C + 3.2, 7.5), (C + 3.2, 6.2), (1, 0))]
    for p0, p1, p2, p3, look in hip:
        m.face(SLATE, [(*p0, FLAT - .05), (*p1, FLAT - .05), (*p2, 50.9), (*p3, 50.9)], (*look, 1))
    m.flat(LEAD, s.box(C - 3.2, 6.2, C + 3.2, 7.5), 50.9)
    for q in (-1, 1):                        # chimneys
        m.box(BRICK, C + q * 7 - 1.25, 5.3, C + q * 7 + 1.25, 6.8, 46, 51.4)
        if m.near:
            m.box(STONE, C + q * 7 - 1.4, 5.15, C + q * 7 + 1.4, 6.95, 51.0, 51.45)
        column(m, w, x + q * 2.8, .55)
        pier(m, w, *sorted((x + q * 3.45, x + q * 4.3)), .25)
        dormer(m, C + q * 4.1, 2.4, 44.8)
    # The columns carry a piece of cornice each, and the round pediment stands on both.
    for q in (-1, 1):
        ends = sorted((q * 2.2, q * 4.35))
        top = [(C + ends[0], upper), (C + ends[0], .4), (C + ends[1], .4), (C + ends[1], upper)]
        m.sweep(STONE, top, [(-1.0, 40.95), (0, 40.95), (0, 41.3), (.06, 41.35), (.06, 41.6), (0, 41.65), (0, 42.3), (.14, 42.4), (.5, 42.6), (.5, 42.8), (.6, 43.0), (-1.0, 43.05)] if m.near
                else [(-1.0, 40.95), (0, 40.95), (0, 42.4), (.5, 42.6), (.5, 43.0), (-1.0, 43.05)])
        long = sorted((q * 4.35, q * 7.1))
        w.box(STONE, x + long[0], x + long[1], 40.95, 42.5, 0, .1, (1,) if m.near else (0, 1, 4))
        w.box(STONE, x + long[0], x + long[1], 42.5, 43.0, 0, .5, (1,))
        if m.near:
            t = np.linspace(0, 2 * np.pi, 13)[:-1]
            w.relief(STONE, s.Polygon(np.stack([x + q * 5.05 + .42 * np.cos(t), 40.0 + .42 * np.sin(t)], -1)), 0, .05)
            w.relief(DARK, s.Polygon(np.stack([x + q * 5.05 + .3 * np.cos(t), 40.0 + .3 * np.sin(t)], -1)), .07, .07, "none")
            m.pane(w, x + q * 5.4, .55, 43.1, 43.95, .02)
    n = 18 if m.near else 6
    bow = lambda r, z, a0: [(x + r * np.cos(g), z + r * np.sin(g)) for g in np.linspace(a0, np.pi - a0, n + 1)]
    outer, inner = bow(4.9, 40.55, np.arcsin(2.4 / 4.9)), bow(3.5, 40.9, np.arcsin(2.05 / 3.5))
    band = s.Polygon(outer + inner[::-1])
    if m.near:
        w.relief(STONE, band, 0, .95)
        thick = s.Polygon(bow(4.9, 40.55, np.arcsin(2.4 / 4.9)) + bow(4.35, 40.55, np.arcsin(2.4 / 4.35))[::-1])
        w.relief(STONE, thick, .95, 1.35)
        w.relief(STONE, thick.intersection(s.box(x - 1.9, 40, x + 1.9, 50)), 1.35, 1.6)
        for g in np.linspace(.62, np.pi - .62, 15):
            p, q = ((x + r * np.cos(g), 40.6 + r * np.sin(g)) for r in (3.95, 4.33))
            w.relief(STONE, s.LineString([p, q]).buffer(.1, cap_style="flat"), .95, 1.2)
        w.relief(STONE, s.Polygon([(x - 2.35, 44.6), (x + 2.35, 44.6), (x + 2.35, 45.5), (x + 1.2, 45.9), (x - 1.2, 45.9), (x - 2.35, 45.5)]).difference(s.Polygon(outer)), -.5, .8)
        for q in (-1, 1):                    # round ends on the block above, and scrolls at the feet
            w.lathe(STONE, x + q * 2.35, .3, [(.32, 44.9), (.32, 45.7), (0, 45.8)], 8)
            w.relief(STONE, s.Point(x + q * 3.95, 44.1).buffer(.36, 3), 0, .7)
    else:
        w.relief(STONE, band, 0, 1.2)
    # The high window, with a smaller one and a round one above it.
    m.pane(w, x, 1.0, 32.1, 36.2, 0, False, 6, 6)
    t = np.linspace(0, 2 * np.pi, 21)[:-1]
    disc = lambda r: s.Polygon(np.stack([x + r * np.cos(t), 42.85 + r * np.sin(t)], -1))
    if not m.near:
        m.surround(w, x, 1.0, 32.1, 36.2, .5)
        w.relief(STONE, s.box(x - 1.1, 38.0, x + 1.1, 41.2).difference(s.box(x - .68, 39.2, x + .68, 40.8)), .03, .03, "none")
        m.pane(w, x, .68, 39.2, 40.8)
        w.relief(GLASS, s.box(x - .45, 42.4, x + .45, 43.3), .05, .05, "none")
    else:
        w.relief(STONE, s.box(x - 1.55, 31.35, x + 1.55, 36.9).difference(s.box(x - 1.0, 32.1, x + 1.0, 36.2)), 0, .16)
        w.relief(STONE, s.box(x - 1.32, 31.9, x + 1.32, 36.5).difference(s.box(x - 1.0, 32.1, x + 1.0, 36.2)), .16, .22)
        w.box(STONE, x - 1.55, x + 1.55, 36.9, 37.15, 0, .3, (0,))
        for q in (-1, 1):
            w.box(STONE, x + q * 1.72 - .16, x + q * 1.72 + .16, 35.9, 37.15, 0, .34)
        w.pediment(STONE, x - 1.95, x + 1.95, 37.25, .78, 0, .55, False, STONE)
        w.box(STONE, x - .95, x + .95, 37.6, 38.95, 0, .2, (0,))
        for q in (-1, 1):
            w.relief(STONE, s.Polygon([(x + q * .95, 38.1), (x + q * 1.35, 38.1), (x + q * 1.3, 38.5), (x + q * 1.05, 38.95), (x + q * .95, 38.95)]), 0, .17)
        w.box(STONE, x - 1.25, x + 1.25, 38.95, 39.12, 0, .3)
        w.relief(STONE, s.box(x - 1.1, 39.12, x + 1.1, 41.2).difference(s.box(x - .68, 39.2, x + .68, 40.8)), 0, .14)
        w.box(STONE, x - .22, x + .22, 40.85, 41.4, 0, .24)
        m.pane(w, x, .68, 39.2, 40.8, 0, False, 4, 3)
        w.relief(STONE, disc(.95).difference(disc(.5)), 0, .2)
        w.relief(STONE, disc(.82).difference(disc(.62)), .2, .28)
        w.relief(SASH, disc(.5), .02, .02, "none")
        for q in (-1, 0, 1):
            for r in (-1, 0, 1):
                w.relief(GLASS, disc(.44).intersection(s.box(x + q * .3 - .13, 42.85 + r * .3 - .13, x + q * .3 + .13, 42.85 + r * .3 + .13)), .045, .045, "none")
        w.box(STONE, x - .5, x + .5, 41.75, 42.05, 0, .24)
        w.box(STONE, x - .13, x + .13, 43.7, 44.2, 0, .3)
        dormer(m, C, 2.6, 45.0)
        # The stone storey: the band, the panel without its letters, the arch and the two small arches beside it.
        f.box(STONE, a, b, 30.1, ASHLAR + .02, 0, .12, (0, 1))
        f.box(STONE, x - 3.6, x + 3.6, 30.42, 31.3, 0, .1, (0,))
        for q in (-1, 1):
            f.box(STONE, x + q * 4.0 - .42, x + q * 4.0 + .42, 30.42, 31.3, 0, .16, (0,))
            f.relief(STONE, s.Point(x + q * 4.0, 30.87).buffer(.32, 3).difference(s.Point(x + q * 4.0, 30.87).buffer(.2, 3)), .16, .22)
        f.relief(STONE, f.opening(x, 2.05, 27.2, 29.47, True, 14).difference(f.opening(x, 1.68, 27.0, 29.1, True, 14)), 0, .07)
        for q in (-1, 1):
            for r0, r1 in ((2.05, 3.85), (5.85, 6.9)):
                f.box(STONE, *sorted((x + q * r0, x + q * r1)), 27.0, 27.2, 0, .07)
            e = x + q * 4.85
            f.relief(STONE, f.opening(e, 1.0, 27.2, 28.45, True, 10).difference(f.opening(e, .82, 27.0, 28.27, True, 10)), 0, .07)
            f.relief(DARK, f.opening(e, .82, 22.6, 28.27, True, 10), .02, .02, "none")
            f.box(STONE, e - .14, e + .14, 28.2, 28.8, 0, .16, (0,))
        f.box(STONE, x - .3, x + .3, 29.0, 30.1, 0, .28, (0,))
        for k in range(1, 5):                # ribs under the vault
            rib = f.opening(x, 1.68, 27.4, 29.1, True, 12).difference(f.opening(x, 1.5, 27.3, 28.92, True, 12))
            d = v - k * 2.4
            f.relief(STONE, rib, d - .4, d)
            g = m.front((60, v + k * 2.4 + .4), (-60, v + k * 2.4 + .4), (0, 0))
            g.relief(STONE, g.opening(120 - x, 1.68, 27.4, 29.1, True, 12).difference(g.opening(120 - x, 1.5, 27.3, 28.92, True, 12)), 0, 0, "none")
    # The wall to the forecourt.
    y = 120 - x
    for c in (-5.4, 0, 5.4) if m.near else ():
        for z0, z1 in ((32.0, 35.0), (36.6, 38.4), (39.6, 41.0)):
            m.surround(rear, y + c, .8, z0, z1, .25, .1)
            m.pane(rear, y + c, .8, z0, z1, 0, False, 4, 3)
    if m.near:
        rear.relief(STONE, rear.opening(y, 2.1, 27.2, 29.5, True, 14).difference(rear.opening(y, 1.68, 27.0, 29.1, True, 14)), 0, .08)
        rear.box(STONE, y - 7.0, y + 7.0, 30.4, 31.0, 0, .12, (1,))
        for c in (-4.9, 4.9):
            m.pane(rear, y + c, .8, 25.3, 28.2, 0, True, 4, 3)
        rear.box(STONE, y - 7.0, y + 7.0, 42.3, 44.25, 0, .3)
    else:
        for z0, z1 in ((32.4, 34.6), (36.8, 38.2)):
            rear.relief(GLASS, s.box(y - 6, z0, y + 6, z1), .05, .05, "none")


def front(m):
    """The rest of the front on the square: the plain bays, the links with their terraces and the two ends."""
    w = m.line(WALL)
    v = .3
    # The stone storey runs under everything.
    for a, b in ((-56.2, C - WING - 5.7), (C + WING + 5.7, 53.9)):
        f = m.line(v)
        a, b = a + 60, b + 60
        f.box(STONE, a, b, FOOT, ASHLAR, v - WALL - .1, 0, (0, 1))
        f.box(BRICK, a, b, ASHLAR, 31.2, v - WALL - .1, -.06, (0, 1))
        if m.near:
            f.box(STONE, a, b, 30.15, ASHLAR + .02, 0, .12)
            f.box(LEAD, a, b, 31.2, 31.27, v - WALL - .1, 0)
    for q in (-1, 1):
        zone(m, C + q * WING)
        zone(m, C + q * 44.4, True)
        f = m.line(v)
        at = lambda r: C + q * r + 60
        for r in (18.7, 21.2, 23.7):
            for z0, z1 in FLOORS[1:] if m.near else ():
                m.pane(w, at(r), .62, z0, z1)
            if m.near:
                w.box(STONE, at(r) - .11, at(r) + .11, 45.2, 45.6, 0, .1)
            dormer(m, C + q * r, WALL + .35, 47.1, .6)
        if not m.near:
            lo, hi = sorted((at(18.1), at(24.3)))
            for z0, z1 in ((31.8, 33.2), (36.2, 37.5), (39.6, 40.6), (44.2, 45.0)):
                w.relief(GLASS, s.box(lo, z0, hi, z1), .05, .05, "none")
        dormer(m, C + q * WING, WALL + .35, 47.1)
        dormer(m, C + q * 44.4, WALL + .2, 47.1)
        # The ends: plain windows beside the two columns.
        for r in (40.6, 48.2, 50.0) if m.near else ():
            for z0, z1 in FLOORS[1:]:
                m.pane(w, at(r), .6, z0, z1)
        if m.near:
            m.pane(f, at(18.9), .5, 25.3, 28.4, 0, True, 2, 3)
            m.pane(f, at(21.3), .45, 27.4, 28.3)
            for r in (25.1, 28.7, 32.1, 35.5, 38.9):
                for z0, z1 in ((25.3, 27.4), (28.1, 29.6)):
                    m.pane(f, at(r), .55, z0, z1)
                f.box(STONE, at(r) - 1.35 - .32, at(r) - 1.35 + .32, FOOT, 30.15, 0, .3, (0, 1))
        else:
            for z0, z1 in ((25.6, 27.2), (28.3, 29.5)):
                lo, hi = sorted((at(24.6), at(39.4)))
                f.relief(GLASS, s.box(lo, z0, hi, z1), .05, .05, "none")
        # The link: one high storey with three windows, and a terrace on top.
        u0, u1 = (-42.8, -29.1) if q < 0 else (24.0, 37.5)
        back = 9.0
        w.relief(BRICK, s.box(u0 + 60, 31.2, u1 + 60, 35.7), 0, 0, "none")
        m.flat(LEAD, s.box(u0, WALL, u1, back), 34.3)
        g = m.front((60, back), (-60, back), (0, 0))
        g.relief(BRICK, s.box(60 - u1, 28, 60 - u0, 34.9), 0, 0, "none")
        h = m.front((60, WALL + .3), (-60, WALL + .3), (0, 0))
        h.relief(BRICK, s.box(60 - u1, 34.2, 60 - u0, 35.7), 0, 0, "none")
        m.flat(STONE, s.box(u0, WALL, u1, WALL + .3), 35.7)
        h = m.line(back - .3)
        h.relief(BRICK, s.box(u0 + 60, 34.2, u1 + 60, 34.9), 0, 0, "none")
        m.flat(STONE, s.box(u0, back - .3, u1, back), 34.9)
        mid = (u0 + u1) / 2 + 60
        if m.near:
            w.sweep(STONE, [(0, 33.7), (.1, 33.75), (.1, 34.4), (.2, 34.5), (.45, 34.65), (.5, 34.85), (0, 34.95)], u0 + 60, u1 + 60)
            for c in (mid - 3.6, mid, mid + 3.6):
                w.relief(STONE, s.box(c - 1.0, 31.2, c + 1.0, 33.75).difference(s.box(c - .6, 31.3, c + .6, 33.6)), 0, .12)
                m.pane(w, c, .6, 31.3, 33.6, 0, False, 4, 4)
        else:
            w.box(STONE, u0 + 60, u1 + 60, 33.7, 34.9, 0, .3, (1,))
            w.relief(GLASS, s.box(mid - 4.2, 31.6, mid + 4.2, 33.3), .05, .05, "none")


def others(m):
    """Plain windows on the walls that no photo shows, and the garden fronts."""
    high = FLOORS[1:]
    for ring, sides in ((LEFT, {1: high[1:], 2: high, 3: high[1:], 9: FLOORS, 14: FLOORS}), (RIGHT, {1: high[1:], 2: high, 3: high[1:], 8: FLOORS, 7: FLOORS})):
        for k, floors in sides.items():
            w = m.edge(ring, k)
            m.rows(w, .8, w.length - .8, floors if m.near else floors[::2])
    if m.near:
        for ring, ks in ((LEFT, (1, 2, 3, 9)), (RIGHT, (1, 2, 3, 8))):
            for k in ks:                     # more dormers
                w = m.edge(ring, k)
                n = max(1, round(w.length / 4.5))
                for i in range(n):
                    c = (i + .5) * w.length / n
                    if k in (1, 3) and abs(c - w.length / 2) > w.length / 2 - 3:
                        continue
                    w.box(SASH, c - .7, c + .7, 47.1, 48.8, -2.6, -.4, (0,))
                    m.pane(w, c, .5, 47.25, 48.65, -.39)
    # The garden fronts, with arches below and plain windows above.
    for k in (13, 19):
        w = m.edge(COURT, k)
        n, long = 9, w.length
        if not m.near:
            for z0, z1 in ((25.8, 28.6), (33.2, 35.0), (37.6, 39.0)):
                w.relief(GLASS, s.box(2, z0, long - 2, z1), .05, .05, "none")
            w.box(STONE, 0, long, 30.2, 31.0, 0, .12, (0, 1))
            continue
        w.box(STONE, 0, long, 30.2, 30.9, 0, .1, (1,))
        w.box(STONE, 0, long, 31.5, 31.65, 0, .1, (1,))
        for i in range(n):
            c = (i + .5) * long / n
            m.pane(w, c, 1.1, 24.8, 29.0, 0, True, 6, 5)
            w.relief(STONE, s.Polygon([(c - .16, 29.0), (c + .16, 29.0), (c + .24, 30.2), (c - .24, 30.2)]), 0, .1)
            for e in (-1, 1):
                w.box(STONE, c + e * 1.55 - .4, c + e * 1.55 + .4, 27.5, 27.8, 0, .06, (1,))
                for z0, z1 in ((32.4, 35.0), (37.0, 39.2)):
                    m.pane(w, c + e * long / n / 4, .62, z0, z1, 0, False, 4, 3)


def court(m):
    """The court: giant columns of stone on the north side, and the same windows all round."""
    top = 31.2
    for k in (1, 2, 3, 4, 5, 6, 7):
        w = m.edge(COURT, k)
        long = w.length
        w.relief(STONE, s.box(0, FOOT, long, top), .04, .04, "none")
        w.relief(STONE, s.box(0, 41.4, long, 42.4), .03, .03, "none")
        north = k == 4
        if m.near:
            w.box(STONE, 0, long, 30.7, top, 0, .22)
        if long < 8:
            for z0, z1 in ((25.3, 27.4), (34.9, 38.8)) if m.near else ():
                m.pane(w, long / 2, .8, z0, z1, .05, False, 4, 3)
            continue
        mid = long / 2
        cs = [mid + e * 6.55 for e in (-1, 0, 1)] if north else [(i + .5) * long / max(1, round(long / 4.7)) for i in range(max(1, round(long / 4.7)))]
        if north:
            cs = [mid - 10.9, *cs, mid + 10.9]
        if not m.near:
            for z0, z1 in ((25.3, 27.4), (35.4, 38.4)):
                w.relief(GLASS, s.box(1.5, z0, long - 1.5, z1), .06, .06, "none")
        for c in cs if m.near else ():
            m.surround(w, c, 1.02, 34.9, 38.9, .42, .14, None, .3)
            w.box(STONE, c - 1.65, c + 1.65, 39.35, 39.75, 0, .34)
            m.pane(w, c, 1.02, 34.9, 38.9, 0, False, 6, 6)
            if north and c == mid:           # the door
                w.relief(STONE, w.opening(c, 2.1, 27.2, 29.6, True, 12).difference(w.opening(c, 1.8, 27.0, 29.3, True, 12)), .04, .12)
                w.relief(DARK, w.opening(c, 1.8, 22.4, 29.3, True, 12), .06, .06, "none")
                fanned = w.opening(c, 1.5, 27.3, 28.9, True, 10)
                w.relief(GLASS, fanned, .08, .08, "none")
                continue
            m.pane(w, c, 1.1, 25.2, 27.4, .05, False, 6, 3)
            m.pane(w, c, .75, 28.3, 29.2, .05, False, 5, 2)
        if north:
            for e in (-12.6, -8.75, -4.5, -2.77, 2.77, 4.5, 8.75, 12.6):
                column(m, w, mid + e, .3, top, 42.4, .47, STONE)
            w.box(STONE, 0, long, 42.4, LOW, 0, .75, (1,))


def gates(m):
    """The memorial gates between the forecourt and the court. They are shut on the photo."""
    v, ground = 34.4, 22.75
    a, b = -10.75 + 60, 5.35 + 60
    w = m.line(v)
    x = C + 60
    for lo, hi in ((a, x - 2.75), (x + 2.75, b)):
        w.box(STONE, lo, hi, FOOT, ground + .75, -.45, 0, (0,))
    if not m.near:
        w.box(DARK, a, b, FOOT, 26.15, -.3, -.15, (0,))
        return
    def bars(lo, hi, z0, z1):
        n = round((hi - lo) / .55)
        for i in range(1, n):
            c = lo + i * (hi - lo) / n
            w.box(DARK, c - .05, c + .05, z0, z1, -.28, -.18, (0,))
        for z in (z0 + .15, z0 + 1.2, z1 - .35):
            w.box(DARK, lo, hi, z, z + .1, -.28, -.18)
    for q in (-1, 1):
        lo, hi = sorted((x + q * 2.75, a if q < 0 else b))
        bars(lo, hi, ground + .75, 26.05)
        c = x + q * 2.45                     # an openwork pillar of iron with a flower on top
        for e in (-.27, .27):
            w.box(DARK, c + e - .06, c + e + .06, FOOT, 26.95, -.5, -.38, (0,))
            w.box(DARK, c + e - .06, c + e + .06, FOOT, 26.95, -.08, .04, (0,))
        for z in np.arange(23.05, 27.05, .65):
            w.box(DARK, c - .33, c + .33, z, z + .1, -.5, .04)
        for z in np.arange(23.4, 26.75, .65):
            w.relief(DARK, s.Point(c, z).buffer(.21, 3).difference(s.Point(c, z).buffer(.11, 3)), -.06, .04)
        w.lathe(DARK, c, -.23, [(.3, 27), (.12, 27.45), (.2, 27.7), (.07, 27.85), (.07, 28.15), (.18, 28.25), (0, 28.5)], 6)
    bars(x - 2.15, x + 2.15, 22.85, 26.2)
    w.box(DARK, x - .07, x + .07, 22.85, 26.25, -.3, -.16)
    w.box(DARK, x - 2.2, x + 2.2, 26.3, 26.4, -.28, -.18)
    w.box(DARK, x - 2.2, x + 2.2, 26.75, 26.85, -.28, -.18)
    for c, z, r in ((-1.8, 26.57, .2), (-1.3, 26.57, .2), (-.8, 26.57, .2), (.8, 26.57, .2), (1.3, 26.57, .2), (1.8, 26.57, .2), (-1.6, 27.15, .3), (1.6, 27.15, .3), (-.95, 27.3, .42), (.95, 27.3, .42), (-.6, 28.05, .3), (.6, 28.05, .3)):
        w.relief(DARK, s.Point(x + c, z).buffer(r, 3).difference(s.Point(x + c, z).buffer(r - .1, 3)), -.28, -.18)
    w.box(DARK, x - .36, x + .36, 26.35, 27.5, -.32, -.14)
    w.box(DARK, x - .06, x + .06, 27.45, 28.95, -.29, -.17)
    w.lathe(DARK, x, -.23, [(.1, 28.85), (.2, 29.05), (0, 29.35)], 6)


def burton(m):
    """The back on Burton Street: a high brick wall with seven deep arches and seven windows under a stone cornice."""
    w = m.edge(COURT, 16)
    long = w.length
    mid, pitch = long / 2, 5.62
    cs = [mid + (k - 3) * pitch for k in range(7)]
    if not m.near:
        for c in cs:
            m.pane(w, c, 1.5, 24.8, 28.8, 0, True)
            m.pane(w, c, 1.0, 34.6, 38.3)
            m.surround(w, c, 1.0, 34.6, 38.3, .5)
        w.box(STONE, 0, long, 29.6, 31.1, 0, .1, (0, 1))
        return
    arches = [w.opening(c, 1.55, 24.4, 28.8, True, 12) for c in cs]
    holes = [s.box(c - 1.0, 34.6, c + 1.0, 38.3) for c in cs]
    w.relief(BRICK, s.box(0, FOOT, long, LOW).difference(s.union_all([*arches, *holes])), 0, 0, "none")
    for k, (c, arch, hole) in enumerate(zip(cs, arches, holes)):
        w.reveal(STONE, arch, -.95)
        w.reveal(STONE, hole, -.5)
        w.relief(STONE, w.opening(c, 1.95, 27.25, 29.2, True, 12).difference(w.opening(c, 1.55, 27.0, 28.8, True, 12)), 0, .1)
        back = m.front(w.a - w.out * .95, w.b - w.out * .95, (0, 60))
        fan(m, back, c, 1.55, 27.25)
        if k == 3:
            back.relief(DARK, s.box(c - 1.55, 24.4, c + 1.55, 27.25), .02, .02, "none")
        else:
            m.pane(back, c, 1.55, 24.4, 27.25, 0, False, 6, 4)
        m.pane(m.front(w.a - w.out * .5, w.b - w.out * .5, (0, 60)), c, 1.0, 34.6, 38.3, 0, False, 5, 6)
        w.relief(STONE, s.Polygon([(c - .2, 28.7), (c + .2, 28.7), (c + .28, 29.6), (c - .28, 29.6)]), 0, .2)
        w.relief(STONE, s.Point(c, 30.75).buffer(.36, 4), 0, .14)   # a shell
        w.relief(DARK, s.Point(c, 30.6).buffer(.1, 2), .16, .16, "none")
        m.surround(w, c, 1.0, 34.6, 38.3, .38, .16, None if k == 3 else ("point", "arc", "point")[k % 4], .4)
        if k == 3:
            w.box(STONE, c - 1.75, c + 1.75, 38.68, 39.0, 0, .5)
            for z, e in ((39.0, 1.35), (39.75, 1.2), (40.2, 1.45), (40.75, 1.1)):
                w.box(STONE, c - e, c + e, z, z + .55, 0, .34 + .1 * (e > 1.3), (0,))
    for e in (1.4, long - 1.4):              # the stone vents beside the corners
        for z, r in ((39.3, .75), (39.8, .9), (40.4, .75), (40.95, .95)):
            w.box(STONE, e - r, e + r, z, z + .56, 0, .3 + .1 * (r > .8), (0,))
    edges = [0, *[c + q * 1.95 for c in cs for q in (-1, 1)], long]
    w.box(STONE, 0, long, 29.6, 30.3, 0, .1)
    w.box(STONE, 0, long, 31.0, 31.15, 0, .14)
    for a, b in zip(edges[::2], edges[1::2]):
        w.box(STONE, a, b, 26.95, 27.28, 0, .1)
    m.rows(m.edge(COURT, 18), .6, 4.5, FLOORS[:3])


HERE, POINT = Path(__file__).parent, (529912, 182440)
for near, end in ((True, ""), (False, "-far")):
    m = House(near)
    roofs(m)
    centre(m)
    front(m)
    others(m)
    court(m)
    gates(m)
    burton(m)
    m.finish(HERE / f"bma-house{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
