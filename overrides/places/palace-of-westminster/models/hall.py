"""Westminster Hall with its two towers, St Stephen's Hall and Porch beside Old Palace Yard, and the low buildings
round them. The Hall stands 3 degrees out of line with the rest of the palace, so it has axes of its own here.

The survey shows the roof of the Hall as it is. St Stephen's Hall and the porch were under a scaffold with a roof at
37 m, and take the heights of OSM, which agree with the survey wherever there was no scaffold. The windows, the turrets
and the gables follow the photos of 2024 and May 2026."""

import numpy as np
import shapely as s
from commons import FLOOR_BANDS, FLOOR_COURSES, FLOORS
from palace import Flat, blocks, front, octagon, palette, pinnacle, plain_front, plain_turret, pointed, turret

SOUTH_END, NORTH_END = np.array([-53.6, 9.35]), np.array([-49.55, 83.5])
LENGTH = np.linalg.norm(NORTH_END - SOUTH_END)
WAY = (NORTH_END - SOUTH_END) / LENGTH
SIDE = np.array([WAY[1], -WAY[0]])
HALF, EAVE, RIDGE = 11.4, 17.9, 31.5
PIERS = [1.4, 14.0, 26.2, 37.6, 48.3, 59.8]
GABLES = [7.9, 19.6, 31.6, 42.9, 54.9]
# The porch and St Stephen's Hall, as the ends of their ridges.
CROSS = [np.array([-70.5, 3.7]), np.array([-41.8, 1.65]), np.array([-6.2, -.2])]
PORCH = [np.array([-54.45, -4.65]), np.array([-53.55, 9.3])]
TURRETS = [(-69.35, 10.15), (-70.35, -3.6), (-38.25, -4.95)]
PLAIN = [([(-33.6, 49.6), (-27.4, 49.2), (-25.2, 80.6), (-32.0, 80.9)], 24.6), ([(-35.4, 53.5), (-33.4, 53.4), (-31.9, 81.0), (-33.7, 81.0)], 18.2),
         ([(-39.4, 43.0), (-37.7, 43.0), (-35.4, 80), (-37.4, 80)], 10.6), ([(-37.8, 50.0), (-35.4, 50.0), (-33.7, 80), (-35.5, 80)], 9.4),
         ([(-27.2, 52.9), (-25.2, 52.8), (-23.4, 80.6), (-25.4, 80.7)], 18.8), ([(-39.4, 40.4), (-18.8, 38.5), (-18.5, 41.2), (-33.6, 42.5), (-33.0, 49.8), (-37.8, 50.0), (-38.3, 43.0), (-39.4, 43.0)], 17.6),
         ([(-33.6, 42.5), (-18.4, 41.2), (-17.6, 46.6), (-33.0, 49.5)], 15.2), ([(-39.6, 36.0), (-15.0, 34.2), (-15.0, 37.8), (-39.5, 40.4)], 13.4),
         ([(-41.2, 12.0), (-36.8, 12.0), (-35.4, 36.0), (-39.7, 36.0)], 13.4), ([(-36.6, 21.6), (-30.8, 21.2), (-30.0, 26.8), (-36.3, 27.0)], 13.2),
         ([(-21.8, 15.0), (-15.0, 12.0), (-13.6, 27.9), (-15.6, 28.1), (-15.0, 35.0), (-20.0, 35.0)], 13.4),
         ([(-37.4, 74.6), (-34.2, 74.5), (-34.0, 81.3), (-37.1, 81.3)], 24.6)]


def at(w, t):
    """A point of the Hall: w across it to the east, t along it from its south end."""
    return SOUTH_END + SIDE * w + WAY * t


def box(m, name, w0, w1, t0, t1, h0, h1, top=None):
    m.prism(name, [at(w0, t0), at(w1, t0), at(w1, t1), at(w0, t1)], h0, h1, top)


def gable_wall(m, a, b, foot, eave, peak, name="stone", thick=.6, edge=.35):
    """A wall that ends in a gable, a little higher than the roof behind it."""
    f = Flat(m, a, b, foot, eave, name)
    c = f.length / 2
    f.outline = s.Polygon([(0, foot), (f.length, foot), (f.length, eave), (c + edge, peak), (c - edge, peak), (0, eave)])
    ring = np.asarray(f.outline.exterior.coords)[2:-1]
    f.quadrow("stone:pale", ring[:-1], ring[1:], -thick, 0)
    back = s.Polygon([(0, eave - .1), (f.length, eave - .1), (f.length, eave), (c + edge, peak), (c - edge, peak), (0, eave)])
    t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(back))]
    v = f.map(np.array(t), -thick)
    m.add(name, v if f.flip else v[:, ::-1])
    return f, c


def close(f):
    f.relief(f.wall, f.outline.difference(s.union_all(f.holes)), 0, 0, "none")


def lantern(m, x, y, h, tip, r=.85):
    """The tall open pinnacle on the point of a gable."""
    k = tip - h
    m.turned("stone", x, y, [(r, h), (r, h + k * .22), (r * 1.2, h + k * .24), (0, h + k * .25)], 8)
    for p, q in octagon(x, y, r * .82):
        m.post("stone", p, q, h + k * .24, h + k * .52, .2)
        m.spike("stone:pale", p, q, h + k * .53, .13, k * .14)
    m.turned("stone", x, y, [(0, h + k * .5), (r * 1.15, h + k * .52), (r * .8, h + k * .56), (r * .3, h + k * .84), (r * .5, h + k * .87), (0, tip)], 8)


def westminster_hall(m, far=False):
    a, b = SOUTH_END, NORTH_END - WAY * 1.3  # the great window stands deep in the north wall
    m.pitched("slate", a, b, HALF, EAVE, RIDGE, wall="stone:pale", foot=0)
    if far:
        for t, w in ((0, 1), (LENGTH, -1)):
            p, q = at(-HALF * w, t), at(HALF * w, t)
            f = Flat(m, p, q, 0, 1, "stone:pale")
            f.relief("stone:pale", s.Polygon([(0, 16), (f.length, 16), (f.length, 18.4), (f.length / 2, 32.8), (0, 18.4)]), 0, 0, "none")
        m.turned("slate", -52.4, 30.3, [(2.0, 28.6), (1.7, 37.0), (.7, 39.0), (0, 43.4)], 6)
        return
    # Walls with a parapet, and rows of lead vents low on the slate.
    for q in (-1, 1):
        ends = (at(HALF * q, 0), at(HALF * q, LENGTH))[::q]
        m.band("stone:pale", ends, [(0, 17.2), (.25, 17.5), (.25, 18.5), (-.3, 18.5), (-.3, 17.6)])
        for t in np.arange(4, LENGTH - 3, 5.6):
            for w, h in ((9.6, 20.1), (5.4, 25.0)):
                p = at(w * q, t)
                m.turned("roof", *p, [(.24, h - .2), (.22, h + .2), (0, h + .4)], 4, .5)
    m.pitched("stone:pale", a, b, .25, RIDGE - .05, RIDGE + .25)
    # The dark open spirelet on the ridge. The survey caught only its foot, so its tip is measured in two photos.
    p = (-52.4, 30.3)
    m.turned("slate", *p, [(2.0, 28.6), (1.75, 32.6), (1.95, 32.8), (0, 33.0)], 8)
    for r, h0, h1, tip in ((1.6, 32.8, 36.4, 1.5), (.95, 36.6, 38.9, 1.1)):
        m.turned("slate", *p, [(r * .5, h0), (r * .5, h1)], 4)
        for x, y in octagon(*p, r):
            m.post("slate", x, y, h0, h1 + .3, .26, tip=tip)
        m.turned("slate", *p, [(0, h1 - .3), (r * 1.1, h1 - .3), (r * 1.1, h1), (r * .6, h1 + .4), (0, h1 + .5)], 8)
    m.turned("slate", *p, [(.75, 38.9), (.42, 40.6), (.5, 40.8), (0, 43.4)], 8)


def tower(m, w0, w1, t0, t1, far, corner):
    """One of the two square towers of the north front, plain, with battlements and a small stair turret."""
    top = 24.2
    ring = [at(w0, t0), at(w1, t0), at(w1, t1), at(w0, t1)]
    if far:
        m.prism("stone:pale", ring, 0, top + .8, "roof")
        for i in (1, 2, 3):
            f = Flat(m, ring[i], ring[(i + 1) % 4], 0, 1)
            for h0, h1 in ((11.9, 14.9), (19.0, 22.0)):
                f.flat("glass", pointed(f.length / 2, .7, h0, h1), .06)
        m.turned("stone:pale", *at(*corner), [(1.5, 16), (1.5, 27.6), (0, 27.7)], 8)
        return
    m.prism("stone:pale", ring, top - 2, top, "roof")
    for i in range(4):
        f = Flat(m, ring[i], ring[(i + 1) % 4], 0, top, "stone:pale")
        c = f.length / 2
        if i:
            for q in ((-1.7, 1.7) if f.length > 6 else (0,)):
                f.window(c + q, 1.3, 11.9, 14.9, 2, 1, .4, head=.8)
                f.window(c + q, 1.3, 5.2, 7.6, 2, 1, .4, head=.8)
                f.relief("stone", pointed(c + q, .95, 11.7, 15.4, .8).difference(pointed(c + q, .7, 11, 15.0, .8)), 0, .16)
            f.window(c, 1.3, 19.0, 22.0, 2, 1, .4, head=.8)
            f.relief("stone", pointed(c, .95, 18.8, 22.5, .8).difference(pointed(c, .7, 18, 22.1, .8)), 0, .16)
        f.parapet(top, top + 1.5, 3, 0, .5, "stone:pale")
        f.close()
        for h in (4.6, 10.6, 17.6, top - .25):
            m.course("stone:pale", [ring[i], ring[(i + 1) % 4]], h, .22, .4)
    for x, y in ring:
        m.band("stone:pale", octagon(x, y, .55, 4), [(.5, 0), (.4, 4.6), (.15, 10.6), (0, 17.6), (-.3, 23.4)], True)
    x, y = at(*corner)
    m.turned("stone:pale", x, y, [(1.5, 12), (1.5, 25.9), (1.7, 26.2), (1.7, 27.2), (0, 27.2)])
    for k, (p, q) in enumerate(octagon(x, y, 1.6)):
        m.post("stone:pale", p, q, 27.1, 28.0, .75, .35, (k + .5) * np.pi / 4 + np.pi / 2)


def north_front(m, far=False):
    """Between the towers: the porch, the great window over it, and the gable with its tall pinnacle."""
    tower(m, -14.4, -6.9, 73.0, 81.9, far, (-13.2, 74.2))
    tower(m, 7.2, 14.7, 72.4, 80.6, far, (13.6, 73.2))
    lantern(m, *at(0, LENGTH - .3), 32.0, 41.0) if not far else m.turned("stone", *at(0, LENGTH - .3), [(.9, 31.5), (.85, 36.5), (0, 41.0)], 5)
    if far:
        box(m, "stone:pale", -6.9, 7.2, LENGTH, 78.6, 0, 12.4)
        f = Flat(m, at(7.2, LENGTH), at(-6.9, LENGTH), 0, 1)
        f.flat("glass", pointed(f.length / 2, 4.3, 13.4, 25.0), .12)
        f = Flat(m, at(7.2, 78.6), at(-6.9, 78.6), 0, 1)
        f.flat("glass", pointed(f.length / 2, 2.6, 2, 10.4), .12)
        return
    f, c = gable_wall(m, at(HALF, LENGTH + .1), at(-HALF, LENGTH + .1), 0, 18.4, 32.8, "stone:pale", .8)
    f.window(c, 8.6, 13.4, 25.4, 9, 3, .8, .2, "stone", head=1.05)
    f.relief("stone", pointed(c, 4.8, 13, 26.1, 1.05).difference(pointed(c, 4.4, 12, 25.5, 1.05)), 0, .3)
    close(f)
    g = Flat(m, at(7.2, 78.6), at(-6.9, 78.6), 0, 12.0, "stone:pale")
    c = g.length / 2
    door = pointed(c, 2.9, 1, 10.8)
    g.holes.append(door)
    ring = np.asarray(s.geometry.polygon.orient(door).exterior.coords)
    g.quadrow("stone", ring[1:], ring[:-1], -2.6, 0)
    g.relief("slate", pointed(c, 1.8, 1, 8.0), -2.55, -2.55, "none")
    g.relief("stone", door, -2.6, -2.6, "none")
    g.box("stone:pale", c - 2.9, c + 2.9, 2, 3.55, -2.6, 0, (0, 3, 4, 5))
    g.relief("stone", pointed(c, 3.4, 3.4, 11.5).difference(pointed(c, 2.95, 1, 10.9)), 0, .25)
    for q in (-5.2, -4.0, 4.0, 5.2):
        g.panel(c + q, .8, 5.2, 9.8)
    g.parapet(12.0, 13.0, 6, 0, .4, "stone:pale")
    g.close()
    box(m, "roof", -6.9, 7.2, LENGTH, 78.5, 11.4, 12.1)


def west_aisle(m, far=False):
    """The low building against the west side of the Hall, between its great buttresses."""
    out, inn = -17.55, -HALF
    a, b = at(out, 62.8), at(out, 2.5)
    for p, q in ((at(out, 2.5), at(out, 62.8)),):
        m.add("roof", [[[*_(p, 11.4)], [*_(q, 11.4)], [*_(at(inn, 62.8), 13.6)]][::-1], [[*_(p, 11.4)], [*_(at(inn, 62.8), 13.6)], [*_(at(inn, 2.5), 13.6)]][::-1]])
    m.band("stone:pale", [at(inn, 62.8), at(out, 62.8)], [(0, 0), (0, 11.5)])
    f = Flat(m, a, b, 0, 11.4, "stone:pale")
    for t in GABLES:
        x = 62.8 - t
        for q in (-2.9, 2.9):
            if far:
                f.flat("glass", s.box(x + q - 1.1, 5.4, x + q + 1.1, 9.3), .06)
            elif 1.3 < x + q < f.length - 1.3:
                f.window(x + q, 2.5, 5.2, 9.4, 3, 1, .4, head=.75)
                f.relief("stone", pointed(x + q, 1.6, 7.6, 10.0, .75).difference(pointed(x + q, 1.32, 7, 9.55, .75)), 0, .2)
        # A small buttress with a gabled head.
        p = f.a + f.along * x + f.out * .45
        m.pitched("stone:pale", p + f.out * .5, p - f.out * .6, .55, 11.6, 12.7, ends="stone:pale", wall="stone:pale", foot=0)
    f.close()
    if not far:
        f.parapet(11.4, 12.3, 24, 0, .3, "stone:pale")
        for h in (4.7, 10.7):
            m.course("stone:pale", [a, b], h, .18, .35)
    for t in PIERS:
        x, y = at(-18.6, t)
        if far:
            m.turned("stone:pale", x, y, [(1.5, 0), (1.35, 13.6), (0, 18.4)], 4, .53)
        else:
            turn = np.arctan2(*WAY[::-1])
            m.post("stone:pale", x, y, 0, 9.6, 2.4, 2.1, turn)
            m.post("stone:pale", x, y, 9.4, 13.6, 2.1, 1.8, turn, .4)
            m.turned("stone:pale", x, y, [(1.65, 13.3), (1.75, 13.7), (0, 18.4)], 4, .53)
            for k in range(4):
                g = Flat(m, octagon(x, y, 1.45, 4)[k], octagon(x, y, 1.45, 4)[(k + 1) % 4], 9, 13)
                g.panel(g.length / 2, .8, 10.0, 12.6)
        # The bar that leans over the roof against the wall of the Hall.
        p, q = _(at(-17.8, t), 11.6), _(at(inn, t), 16.6)
        v = (q - p) / np.linalg.norm(q - p)
        up = np.array([0, 1., 0]) - v * v[1]
        m.beam("stone:pale", p, q, 1.0, 1.0, up / np.linalg.norm(up))


def _(p, h):
    return np.array([p[0], h, -p[1]])


def gallery(m, far=False):
    """The low hall in the north-west corner, with a gable to the street and a turret with a stone spire."""
    a, b = np.array([-82.4, 79.75]), np.array([-62.0, 78.65])
    way = (b - a) / np.linalg.norm(b - a)
    side = np.array([way[1], -way[0]])
    m.pitched("roof", a + way * .3, b, 5.45, 11.6, 16.3, wall="stone:pale", foot=0)
    south, north = side * 5.5, -side * 5.5
    if far:
        f = Flat(m, a + north, a + south, 0, 1, "stone:pale")
        f.relief("stone:pale", s.Polygon([(0, 0), (11, 0), (11, 12.2), (5.5, 17.2), (0, 12.2)]), 0, 0, "none")
        for q in (3.0, 8.0):
            f.flat("glass", s.box(q - 1.2, 5.6, q + 1.2, 9.3), .06)
        m.turned("stone:pale", -82.5, 86.0, [(1.7, 0), (1.7, 13.8), (0, 20.8)], 8)
        return
    f, c = gable_wall(m, a + north, a + south, 0, 12.2, 17.4, "stone:pale", .5)
    for q in (-2.5, 2.5):
        f.window(c + q, 2.5, 5.6, 9.4, 3, 1, .45, head=.8)
        f.relief("stone", pointed(c + q, 1.6, 7.6, 10.1, .8).difference(pointed(c + q, 1.32, 7, 9.6, .8)), 0, .2)
    f.window(c, 2.0, 12.4, 14.8, 3, 1, .4, head=.8)
    close(f)
    for h in (4.7, 10.9, 12.0):
        m.course("stone:pale", [a + north, a + south], h, .2, .4)
    for p, q in ((b + north, a + north), (a + south, b + south)):
        g = Flat(m, p, q, 0, 1)
        for x in np.arange(3, g.length - 2, 4.6):
            g.flat("glass", pointed(x, 1.15, 5.6, 9.4, .8), .05)
            g.box("stone:pale", x + 1.9, x + 2.7, 0, 10.8, 0, .6, (0, 4))
        g.parapet(11.6, 12.4, 9, 0, .3, "stone:pale")
        m.course("stone:pale", [p, q], 11.4, .2, .4)
    x, y = -82.5, 86.0
    m.turned("stone:pale", x, y, [(1.75, 0), (1.75, 4.4), (1.55, 4.8), (1.55, 12.6), (1.85, 13.0), (1.85, 13.7), (0, 13.8)])
    for k, (p, q) in enumerate(octagon(x, y, 1.75)):
        m.post("stone:pale", p, q, 13.6, 14.4, .75, .3, (k + .5) * np.pi / 4 + np.pi / 2)
        h = Flat(m, octagon(x, y, 1.56)[k], octagon(x, y, 1.56)[(k + 1) % 8], 9, 12)
        h.panel(h.length / 2, .75, 9.6, 12.0, "glass")
    m.turned("stone:pale", x, y, [(1.4, 13.7), (.95, 16.6), (1.05, 16.8), (.3, 20.0), (.42, 20.2), (0, 21)])


def st_stephens(m, far=False):
    """St Stephen's Hall, the porch with its great window to the south, and the front between two turrets."""
    a, mid, b = CROSS
    for p, q in ((a, mid), (mid, b)):
        # The walls stand a little inside, so that the windows in front of them can be deep.
        way, inner = (q - p) / np.linalg.norm(q - p), 5.5 if far else 4.8
        side = np.array([way[1], -way[0]]) * inner
        m.pitched("roof", p, q, 5.5, 24.2, 32.3)
        start = p + way * (0 if far or p is mid else 1.2)
        m.band("stone", [start + side, q + side, q - side, start - side], [(0, 0), (0, 24.6)], True)
    pa, pb = PORCH
    way = (pb - pa) / np.linalg.norm(pb - pa)
    m.pitched("roof", pa, pb, 7.2, 23.4, 32.4)
    m.pitched("roof", pa + way * (0 if far else 1.4), pb, 7.2, 23.4, 23.5, wall="stone", foot=0)
    side = np.array([way[1], -way[0]])
    left, right = pa - side * 7.3 - way * .3, pa + side * 7.3 - way * .3
    west = (np.array([-70.3, 8.6]), np.array([-71.1, -1.9]))
    if far:
        for (p, q), peak, r, h0, h1 in (((left, right), 33.6, 4.9, 10.4, 25.0), (west, 33.0, 2.6, 10.4, 22.5), ((pb + side * 7.3, pb - side * 7.3), 33.4, 0, 0, 0)):
            f = Flat(m, p, q, 0, 1)
            c = f.length / 2
            f.relief("stone", s.Polygon([(0, 0), (f.length, 0), (f.length, 24), (c, peak), (0, 24)]), 0, 0, "none")
            if r:
                f.flat("glass", pointed(c, r, h0, h1), .08)
            if peak != 33.0:
                m.turned("stone", *(f.a + f.along * c - f.out * .4), [(.9, 31.5), (.85, 36.6), (0, 41)], 5)
        for x, y in TURRETS:
            m.turned("stone", x, y, [(2.6, 0), (2.5, 29.4), (2.2, 30), (2.1, 32.6), (.9, 35.2), (0, 39.8)], 8)
        for p in (left, right):
            m.turned("stone", *p, [(1.3, 0), (1.1, 29), (0, 35)], 4)
        return
    # The great window over the porch.
    f, c = gable_wall(m, left, right, 0, 24.0, 33.8)
    f.window(c, 9.6, 10.4, 25.2, 9, 3, 1.0, .2, "ashlar", head=1.0)
    for r, d in ((5.35, .35), (5.05, .2)):
        f.relief("ashlar" if d > .3 else "stone", pointed(c, r, 9.6, 25.2 + (r - 4.8) * 1.4, 1.0).difference(pointed(c, r - .28, 9, 25.2 + (r - 5.08) * 1.4, 1.0)), 0, d)
    for q in (-2.6, 2.6):
        f.window(c + q, 1.6, 5.4, 8.0, 2, 1, .3)
    f.panel(c, 1.7, 3, 8.3, "slate")
    for q in np.arange(-4.4, 4.5, 1.1):
        f.panel(c + q, .7, 26.4, 31.6 - abs(q) * 1.2)
    close(f)
    for h in (4.9, 9.0):
        m.course("ashlar", [left, right], h, .2, .4)
    lantern(m, *(pa + way * .2), 33.0, 41.4)
    lantern(m, *(pb - way * .4), 32.2, 40.6)
    g, c = gable_wall(m, pb + side * 7.2, pb - side * 7.2, 15, 24.0, 33.4)
    close(g)
    for p in (left, right):
        x, y = p
        m.post("stone", x, y, 0, 24.6, 1.7, 1.9, .07)
        for h in (4.9, 9.0, 13.5, 18.0, 22.6):
            m.course("ashlar", octagon(x, y, 1.27, 4), h, .16, .36, True)
        pinnacle(m, x, y, 24.4, 35.2, .8, 8, True, .5)
        for a_, b_ in octagon(x, y, 1.15, 4):
            pinnacle(m, a_, b_, 24.4, 29.4, .24, 4, False)
    # The front to the street, between two turrets.
    f, c = gable_wall(m, *west, 0, 23.6, 33.2)
    f.window(c, 5.2, 10.6, 22.8, 5, 3, .7, .18, head=.95)
    f.relief("ashlar", pointed(c, 3.0, 10, 23.6, .95).difference(pointed(c, 2.65, 9, 22.95, .95)), 0, .25)
    for q in np.arange(-2.2, 2.3, 1.1):
        f.panel(c + q, .7, 24.4, 31.0 - abs(q) * 1.6)
    f.holes.append(pointed(c, 1.6, 1, 8.4))
    f.relief("slate", pointed(c, 1.6, 1, 8.4), -.5, -.5, "none")
    f.relief("ashlar", pointed(c, 2.05, 2, 9.0).difference(pointed(c, 1.6, 1, 8.4)), 0, .25)
    close(f)
    m.course("ashlar", west, 9.3, .2, .4)
    pinnacle(m, *(west[0] + (west[1] - west[0]) * .5 + [.3, 0]), 33.0, 37.4, .35, 6)
    for x, y in TURRETS:
        turret(m, x, y, 2.45, 0, 24.4, 38.8, ((.33, 1.), (.56, .86)), courses=(4.9, 9.0, 13.4, 14.4, 18.0, 19.0, 22.6, 24.0), bars=.62)
        ring = octagon(x, y, 2.45)
        for k in range(8):
            g = Flat(m, ring[k], ring[(k + 1) % 8], 0, 1)
            for h0, h1 in ((10.0, 12.8), (15.0, 17.5), (19.6, 22.1)):
                g.panel(g.length / 2, .75, h0, h1, "glass" if k % 2 else "recess")
            g.panel(g.length / 2, 1.1, 25.0, 25.9, "recess")
        for p, q in octagon(x, y, 2.55):
            m.post("stone", p, q, 22.8, 30.0, .3, turn=np.arctan2(q - y, p - x), tip=2.0)
    # The side walls: three storeys of windows beside the porch, and tall ones along the Hall.
    rows = [((0,), .9, 10.0, 12.9, 2, 2), ((0,), .9, 14.6, 17.4, 2, 2), ((0,), .9, 19.0, 22.0, 2, 2)]
    d = (mid - a) / np.linalg.norm(mid - a)
    n = np.array([d[1], -d[0]]) * 5.6
    for t0, t1 in ((2.6, 7.8), (24.6, 30.0)):
        p, q = a + d * t0 + n, a + d * t1 + n
        g = Flat(m, p, q, 0, 24.2)
        for k in range(3):
            x = g.length * (k + .5) / 3
            for _c, w, h0, h1, lights, tiers in rows:
                g.window(x, w, h0, h1, lights, tiers, .3)
            g.window(x, .8, 5.6, 7.9, 1, 1, .3)
            if k:
                g.rib("stone", g.length * k / 3, .35, 0, 24.0, .3)
        g.parapet(24.4, 25.8, 6, .3)
        g.close()
        for h in (9.0, 13.4, 14.2, 17.9, 18.6, 22.6, 24.2):
            m.course("ashlar", [p, q], h)
        for k in range(4):
            pinnacle(m, *(p + (q - p) * k / 3 + n * .02), 24.4, 28.6, .26, 5, False)
    d = (b - mid) / np.linalg.norm(b - mid)
    n = np.array([d[1], -d[0]])
    for way, p, q in ((1, mid + n * 5.55 + d * 5.5, b + n * 5.55 - d * 8), (-1, b - n * 5.55 - d * 8, mid - n * 5.55 + d * 1.0)):
        g = Flat(m, p, q, 0, 24.2)
        k = 4
        for i in range(k):
            x = g.length * (i + .5) / k
            g.window(x, 2.9, 14.4, 22.6, 4, 3, .4, head=.9)
        g.parapet(24.4, 25.8, 15, .0)
        g.close()
        m.course("ashlar", [p, q], 24.2, .3, .5)
        for i in range(k + 1):
            x, y = g.a + g.along * g.length * i / k + g.out * .5
            m.post("stone", x, y, 0, 24.0, 1.0, 1.2)
            pinnacle(m, x, y, 24.0, 33.0, .5, 6)
    m.crest("roof", a, b, 32.3)


def yard_range(m, far=False):
    """The range of 1390 and 1880 between the Hall and the arcade, with the same front as the rest of the yard."""
    a, b = np.array([-15.2, 86.2]), np.array([-34.6, 87.1])
    m.pitched("roof", (-35.2, 84.05), (-12.5, 83.1), 2.95, 24.0, 27.6)
    m.band("stone", [(-35.2, 81.1), (-12.5, 80.15)], [(0, 0), (0, 24.0)])
    stand = [4.8, 9.85, 15.0]
    if far:
        plain_front(m, a, b, 22.7, 24.3, 0, [((2.4, 7.3, 12.4, 17.2), 1.9, h0, h1) for _c, _w, h0, h1, _l, _t in FLOORS], stand, 29.9)
        return
    front(m, a, b, stand, 0, 22.7, 24.3, 29.9, FLOORS, FLOOR_BANDS, [4.9, *FLOOR_COURSES], [((0,), 1.9, 5.5, 8.4, 3, 1)], half=.55, out=.62, pier=.42, ribs=(-1.6, -1.2, 1.2, 1.6))
    m.crest("roof", (-35.0, 84.05), (-14, 83.15), 27.6)


def full():
    m = palette("stone", "ashlar", "recess", "glass", "roof", "slate", "stone:pale", "gold")
    westminster_hall(m)
    north_front(m)
    west_aisle(m)
    gallery(m)
    st_stephens(m)
    yard_range(m)
    blocks(m, PLAIN)
    return m


def far():
    m = palette("stone", "stone:pale", "glass", "roof", "slate")
    westminster_hall(m, True)
    north_front(m, True)
    west_aisle(m, True)
    gallery(m, True)
    st_stephens(m, True)
    yard_range(m, True)
    blocks(m, PLAIN, True)
    return m
