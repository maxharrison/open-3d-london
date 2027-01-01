"""Freemasons' Hall on Great Queen Street, by H. V. Ashley and Winton Newman, 1927 to 1933: a pale stone block on a wedge of land, with a deep
porch on two columns at its point, an attic that climbs in steps, and an open tower on top.

u = 0 is the axis of the porch and the tower, with u to the south, v goes into the building towards the east and z is above sea level, all
in metres. The outline of OSM is a rough wedge, so the survey gives the lines of the walls as well as the roofs. Two photos of the west
front, measured with the survey, give the porch, the steps and the tower. The far parts of both long sides and the courts are guessed."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 21.94, 19.1
STONE, GLASS, DARK, BRONZE, ROOF, SLOPE, LAMP = "stone", "glass", "dark", "bronze", "roof", "roof:slope", "lamp"
LOOKS = {STONE: (0xCEC7B8, 0, .9), GLASS: (0x3E4A50, .1, .2), DARK: (0x2A2826, 0, .7), BRONZE: (0x3C3128, .3, .5), ROOF: (0x77787A, 0, .9),
         SLOPE: (0x5F666B, 0, .85), LAMP: (0xD8C296, 0, .6)}
FLOOR, HEAD, CORNICE = 23.95, 35.2, 37.45    # the floor of the porch, the head of its opening, and the top of the main cornice
FRONT, INNER, HALF, OPEN = -2.7, 1.4, 6.75, 4.22
WEST = [(HALF, FRONT), (HALF, -.2), (8.05, -.2), (8.05, 2.95), (10.6, 2.95), (12.4, 4.9)]
LEFT = [(-48.51, 66.16), (-29.05, 34.69), (-29.51, 34.41), (-22.15, 22.51), (-21.15, 23.13), (-12.4, 8.91)]
RIGHT = [(12.4, 6.0), (12.91, 6.0), (40.33, 49.95), (40.7, 56.7), (41.04, 59.19), (26.65, 80.84)]
LOW = [(26.65, 80.84), (26.32, 80.62), (13.36, 100.11)]
PARTY = [(12.53, 99.56), (-46.51, 67.38)]
mirror = lambda path: [(-u, v) for u, v in path[::-1]]
STREETS = [*LEFT, *mirror(WEST), *WEST, *RIGHT]
OUTLINE = [*STREETS, *LOW[1:], *PARTY]
COURTS = [[(-13.4, 45.0), (-21.15, 45.6), (-29.3, 61.7), (-21.0, 66.0), (-16.0, 68.5), (-12.6, 66.2), (-12.6, 47.0)],
          [(17.2, 43.8), (20.84, 44.71), (27.25, 54.96), (20.57, 63.23), (16.0, 67.0), (12.6, 63.5), (13.4, 49.4)],
          [(-.93, 76.1), (2.0, 73.4), (9.4, 73.2), (11.6, 68.6), (15.4, 67.5), (16.4, 70.0), (15.2, 73.46), (7.26, 80.78), (1.2, 79.51)]]


def inside(path, d):
    """The place d metres inside each point of a line whose outside is on the right."""
    path = np.asarray(path, float)
    way = np.diff(path, axis=0)
    way /= np.linalg.norm(way, axis=1)[:, None]
    left = np.stack([-way[:, 1], way[:, 0]], -1)
    a, b = np.vstack([left[:1], left]), np.vstack([left, left[-1:]])
    return path + d * (a + b) / (1 + (a * b).sum(1))[:, None]


class Hall(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (530438.48, 181231.59), (530453.73, 181183.97), LEVEL)
        self.near = near

    def edges(self, path):
        path = np.asarray(path, float)
        for a, b in zip(path, path[1:]):
            way = b - a
            yield self.front(a, b, (a + b) / 2 + np.array([-way[1], way[0]]))

    def wall(self, w, z0, z1, windows=(), deep=.3, look=STONE):
        """A wall with windows. A window is its middle, half its width, its foot, its head and its panes across and up."""
        shape = s.box(0, z0, w.length, z1)
        if not self.near:
            w.relief(look, shape, 0, 0, "none")
            for c, half, a, b, *_ in windows:
                w.relief(GLASS, s.box(c - half, a, c + half, b), .05, .05, "none")
            return
        holes = [s.box(c - half, a, c + half, b) for c, half, a, b, *_ in windows]
        w.relief(look, shape.difference(s.union_all(holes)), 0, 0, "none")
        for hole, (c, half, a, b, cols, rows) in zip(holes, windows):
            w.reveal(look, hole, -deep)
            w.relief(GLASS, hole, -deep, -deep, "none")
            for k in range(1, cols):
                x = c - half + 2 * half * k / cols
                w.relief(DARK, s.box(x - .05, a, x + .05, b), -deep + .03, -deep + .03, "none")
            for k in range(1, rows):
                z = a + (b - a) * k / rows
                w.relief(DARK, s.box(c - half, z - .05, c + half, z + .05), -deep + .04, -deep + .04, "none")

    def fret(self, path, z, high=.55, closed=False):
        """A raised band that stands for a carved one."""
        if self.near:
            self.sweep(STONE, path, [(0, z), (.09, z), (.09, z + .1), (.04, z + .12), (.04, z + high - .12), (.09, z + high - .1), (.09, z + high), (0, z + high)], closed)
        else:
            self.sweep(STONE, path, [(.04, z), (.04, z + high)], closed)


def spread(length, n, first, last):
    return [first + (k + .5) * (length - first - last) / n for k in range(n)]


def porch(m):
    """The deep porch at the point of the wedge, with its two columns, the bronze door and the window over it."""
    w = m.front((-HALF, FRONT), (HALF, FRONT), (0, 9))
    at = lambda u: u + HALF
    w.relief(STONE, s.box(0, FOOT, w.length, CORNICE - 1.2).difference(s.box(at(-OPEN), FOOT - 1, at(OPEN), HEAD)), 0, 0, "none")
    for q in (-1, 1):
        m.face(STONE, [(q * OPEN, FRONT, FOOT), (q * OPEN, INNER, FOOT), (q * OPEN, INNER, HEAD), (q * OPEN, FRONT, HEAD)], (-q, 0, 0))
    m.flat(STONE, s.box(-OPEN, FRONT, OPEN, INNER), HEAD, False)
    m.flat(STONE, s.box(-OPEN, FRONT, OPEN, INNER), FLOOR)
    steps = [(-HALF + .6, FRONT + .1), (-HALF + .6, FRONT - .5), (-HALF + 2.6, FRONT - 1.9), (HALF - 2.6, FRONT - 1.9), (HALF - .6, FRONT - .5), (HALF - .6, FRONT + .1)]
    if m.near:
        for k in range(4):
            m.block(STONE, s.Polygon(steps).buffer(-.33 * k, join_style="mitre").union(s.box(-OPEN, FRONT - .3, OPEN, FRONT + .2)), FOOT if k == 0 else FLOOR - .5, FLOOR - .11 * (3 - k))
    else:
        inner = np.asarray(s.Polygon(steps).buffer(-1.0, join_style="mitre").exterior.coords)
        m.block(STONE, s.Polygon(steps).buffer(-.6, join_style="mitre"), FOOT, FLOOR - .15)
        m.flat(STONE, s.Polygon(inner), FLOOR - .02)
    back = m.front((-OPEN, INNER), (OPEN, INNER), (0, 9))
    c = OPEN
    if not m.near:
        back.relief(STONE, s.box(0, FOOT, 2 * OPEN, HEAD), 0, 0, "none")
        back.relief(BRONZE, s.box(c - 1.48, FLOOR, c + 1.48, 28.7), .04, .04, "none")
        back.relief(GLASS, s.box(c - 1.71, 31.05, c + 1.71, 34.6), .04, .04, "none")
        for q in (-1, 1):
            m.lathe(STONE, q * 3.4, FRONT + .65, [(.55, FLOOR - .1), (.5, HEAD)], 6)
        return
    door, pane = s.box(c - 1.48, FLOOR, c + 1.48, 28.7), s.box(c - 1.71, 31.05, c + 1.71, 34.6)
    back.relief(STONE, s.box(0, FOOT, 2 * OPEN, HEAD).difference(door).difference(pane), 0, 0, "none")
    for hole, deep in ((door, .5), (pane, .35)):
        back.reveal(STONE, hole, -deep)
    back.relief(BRONZE, door, -.5, -.5, "none")
    for q in (-1, 1):                        # the panels of the door
        for k in range(5):
            z = FLOOR + .3 + k * .88
            back.box(DARK, c + q * .73 - .5, c + q * .73 + .5, z, z + .68, -.5, -.45, (4,))
    back.box(STONE, c - 2.05, c + 2.05, 28.7, 29.35, 0, .16, (4,))
    for q in (-1, 1):
        back.box(STONE, c + q * 1.77 - .28, c + q * 1.77 + .28, FLOOR, 28.7, 0, .16, (0, 4))
        back.box(STONE, c + q * 3.0 - .5, c + q * 3.0 + .5, FLOOR, 34.2, 0, .12, (0, 4))
    back.cornice(STONE, c - 2.4, c + 2.4, 29.35, 29.8, .4)
    back.relief(STONE, s.Polygon([(c - 1.5, 29.8), (c + 1.5, 29.8), (c + .7, 30.35), (c + .45, 31.2), (c - .45, 31.2), (c - .7, 30.35)]), 0, .25)
    back.relief(GLASS, pane, -.35, -.35, "none")
    back.relief(BRONZE, pane.difference(pane.buffer(-.28, join_style="mitre")), -.35, -.15)
    for x in (-1.0, -.55, .55, 1.0):
        back.relief(BRONZE, s.box(c + x - .05, 31.3, c + x + .05, 34.35), -.3, -.3, "none")
    for z in (32.0, 33.0, 33.6):
        back.relief(BRONZE, s.box(c - 1.45, z - .05, c + 1.45, z + .05), -.29, -.29, "none")
    back.cornice(STONE, .6, 2 * OPEN - .6, 34.3, 34.8, .35)
    for q in (-1, 1):                        # the two fluted columns, on square blocks
        x, d = at(q * 3.4), -.75
        w.box(STONE, x - .72, x + .72, FLOOR - .1, 24.55, d - .72, d + .72, (0,))
        w.lathe(STONE, x, d, [(.68, 24.55), (.68, 24.7), (.58, 24.8), (.58, 24.95)], 16)
        w.lathe(STONE, x, d, [(.53, 24.95), (.46, 33.55)], 12, True)
        w.lathe(STONE, x, d, [(.47, 33.55), (.53, 33.62), (.47, 33.7), (.5, 34.3), (.66, 34.85)], 12)
        w.box(STONE, x - .66, x + .66, 34.85, HEAD, d - .66, d + .66, (1,))
        c = at(q * 5.5)                      # a lamp with three lights on each pier
        w.box(BRONZE, c - .12, c + .12, 25.9, 28.0, .02, .3)
        w.box(BRONZE, c - .75, c + .75, 27.25, 27.4, .25, .45)
        for e, z in ((-.68, 27.45), (0, 28.0), (.68, 27.45)):
            w.lathe(LAMP, c + e, .35, [(.13, z), (.19, z + .65)], 6)
            w.lathe(BRONZE, c + e, .35, [(.22, z + .65), (.05, z + .95)], 6)
        w.box(STONE, c - 1.31, c + 1.31, 34.15, 34.95, 0, .06)
        for x in np.arange(c - 1.2, c + 1.21, .3):
            w.relief(DARK, s.box(x - .05, 34.3, x + .05, 34.8), .07, .07, "none")


def walls(m):
    """The walls below the main cornice."""
    for path in (WEST, mirror(WEST)):
        for w in m.edges(path):
            corner = 2.5 < w.length < 3.2 and abs(w.along[0] * w.along[1]) > .3
            m.wall(w, FOOT, CORNICE - 1.2, [(w.length / 2, .62, 28.8, 33.6, 2, 5), (w.length / 2, .42, 25.95, 26.85, 2, 1)] if corner else ())
            if corner and m.near:
                for x in (.42, w.length - .42):
                    w.box(STONE, x - .3, x + .3, 24.9, 34.1, 0, .1, (0, 4))
                w.box(STONE, .7, w.length - .7, 28.2, 28.5, 0, .22)
    m.wall(next(m.edges([mirror(WEST)[0], LEFT[-1]][::-1])), FOOT, CORNICE - 1.2)
    # Great Queen Street: tall narrow windows in two rows, and a part that stands out.
    for k, w in enumerate(m.edges(LEFT)):
        if k == 0:
            at = spread(w.length, 12, 1.2, .8)
        elif k == 2:
            at = spread(w.length, 3, 2.6, 2.6)
        else:
            at = [1.9 + j * 2.8 for j in range(4)] if k == 4 else []
        m.wall(w, FOOT, CORNICE - 1.2, [(c, .55, z0, z1, 2, n) for c in at for z0, z1, n in ((25.2, 29.0, 4), (30.4, 33.7, 4))])
        if k == 2:
            for x in (1.1, w.length - 1.1):
                w.box(STONE, x - .95, x + .95, 24.9, 34.95, 0, .16, (0, 4))
            for x in (spread(w.length, 4, .9, .9)[1:3]):
                w.box(STONE, x - .45, x + .45, 24.9, 34.95, 0, .16, (0, 4))
    # Wild Street: a wide pier at each end, and flat columns between the bays.
    for w in m.edges(RIGHT):
        if w.length > 40:
            at = spread(w.length, 11, 3.4, 3.4)
            m.wall(w, FOOT, CORNICE - 1.2, [(c, .95, z0, z1, 3, n) for c in at for z0, z1, n in ((24.9, 28.0, 4), (29.6, 33.7, 5))])
            pitch = at[1] - at[0]
            for x in [at[0] - pitch / 2 + j * pitch for j in range(12)]:
                w.box(STONE, x - .48, x + .48, 29.2, 34.95, 0, .28, (4,))
                if m.near:
                    w.box(STONE, x - .56, x + .56, 34.1, 34.95, 0, .36, (4,))
                    for e in (-.24, 0, .24):
                        w.relief(DARK, s.box(x + e - .03, 29.7, x + e + .03, 33.9), .29, .29, "none")
            w.box(STONE, 3.0, w.length - 3.0, 28.7, 29.2, 0, .4, (4,))
        elif w.length > 20:
            at = spread(w.length, 8, 1.5, 1.5)
            m.wall(w, FOOT, CORNICE - 1.2, [(c, .6, z0, z1, 2, n) for c in at for z0, z1, n in ((24.9, 28.9, 5), (30.4, 33.7, 4))])
        else:
            m.wall(w, FOOT, CORNICE - 1.2, [(w.length / 2, .95, z0, z1, 3, n) for z0, z1, n in ((24.9, 28.0, 4), (29.6, 33.7, 5))] if w.length > 5 else ())
    m.wall(next(m.edges([WEST[-1], RIGHT[0]])), FOOT, CORNICE - 1.2)
    # The base, the mouldings under the cornice and the cornice.
    base = [(.36, FOOT), (.36, 24.35), (.2, 24.55), (.2, 24.75), (0, 24.95)] if m.near else [(.36, FOOT), (.36, 24.5), (0, 24.9)]
    m.sweep(STONE, [*LEFT, *mirror(WEST), (-OPEN, FRONT)], base)
    m.sweep(STONE, [(OPEN, FRONT), *WEST, *RIGHT, *LOW[1:2]], base)
    for q in (-1, 1):                        # the base ends at the opening of the porch
        shape = [(FRONT - d, z) for d, z in base]
        m.face(STONE, [(q * OPEN, FRONT, FOOT), (q * OPEN, FRONT - .36, FOOT), (q * OPEN, FRONT - .36, shape[1][1]), (q * OPEN, FRONT, 24.9)], (-q, 0, 0))
    if m.near:
        m.sweep(STONE, STREETS, [(0, 33.95), (.08, 33.95), (.08, 34.1), (0, 34.1)])
        m.sweep(STONE, STREETS, [(0, 35.0), (.07, 35.0), (.07, 35.25), (.14, 35.3), (.14, 35.5), (0, 35.5)])
        m.sweep(STONE, STREETS, [(0, 36.2), (.14, 36.2), (.14, 36.5), (.38, 36.62), (.38, 36.8), (.54, 36.9), (.54, 37.2), (.6, 37.3), (.6, CORNICE), (-.8, CORNICE)])
        for w in m.edges(STREETS):           # the small blocks under the cornice
            if w.length > 1.2:
                n = round(w.length / .6)
                for k in range(n):
                    c = (k + .5) * w.length / n
                    w.box(STONE, c - .1, c + .1, 36.4, 36.56, .14, .24, (1, 4))
    else:
        m.sweep(STONE, STREETS, [(0, 36.2), (.6, 36.9), (.6, CORNICE), (-.8, CORNICE)])
    end = np.array(RIGHT[-1])                # the cornice ends at the lower part of Wild Court
    m.sweep(STONE, [end, inside(RIGHT, 8)[-1]], [(0, 35.9), (0, CORNICE)])


def attic(m):
    """The steps over the porch up to the foot of the tower, and the wings beside them."""
    def stage(half, front, back, z0, z1, fret=None, top=STONE):
        ring = [(half, front), (half, back), (-half, back), (-half, front)]
        m.sweep(STONE, ring, [(0, z0), (0, z1)], True)
        m.flat(top, s.Polygon(ring), z1)
        if fret:
            m.fret([(-half, min(back, 2.8)), (-half, front), (half, front), (half, min(back, 2.8))], fret)
    stage(6.62, -2.27, 1.4, 37.4, 41.0, 40.42)
    stage(6.35, -2.0, 1.4, 40.95, 41.45)
    stage(6.0, -1.6, 1.4, 41.4, 41.95)
    stage(7.75, .2, 3.2, 37.4, 41.0, 40.42)
    stage(7.6, 1.3, 15.2, 41, 45.9)
    stage(6.95, 2.0, 16.6, 45.9, 47.9, 47.2)
    stage(5.95, 2.7, 15.4, 47.9, 50.3)
    stage(5.1, 3.4, 15.0, 50.3, 51.5)
    stage(4.75, 3.9, 14.75, 51.5, 52.2)
    wing = [(-11.95, 14), (-11.95, 5.2), (-10.25, 3.35), (10.25, 3.35), (11.95, 5.2), (11.95, 14)]
    for d, z0, z1 in ((0, 37.4, 44.3), (.75, 44.3, 45.3), (1.6, 45.3, 46.2), (2.3, 46.2, 47.0)):
        path = inside(wing, d) + (0, .8 * d)
        m.sweep(STONE, path, [(0, z0), (0, z1)], True)
        m.flat(STONE if d < 2 else ROOF, s.Polygon(path), z1)
    m.fret(wing, 41.2, .65)
    m.fret(inside(wing, 1.6) + (0, 1.28), 45.5, .6)
    if not m.near:
        return
    w = m.front((-6.62, -2.27), (6.62, -2.27), (0, 9))
    c = 6.62
    w.relief(STONE, s.box(c - 2.65, 38.55, c + 2.65, 40.2).difference(s.box(c - 2.4, 38.8, c + 2.4, 39.95)), 0, .14)
    w.box(STONE, c - .57, c + .57, 38.85, 39.95, 0, .1, (4,))         # the plain face of the clock
    for t, long in ((.6, .42), (-1.9, .3)):
        w.beam(DARK, (c, 39.4), (c + long * np.sin(t), 39.4 + long * np.cos(t)), .1, .1, .14)
    for q in (-1, 1):
        w.relief(STONE, s.box(c + q * 3.3 - .32, 38.75, c + q * 3.3 + .32, 39.95), 0, .1)
        w.relief(STONE, s.Point(c + q * 6.0, 41.5).buffer(.3, 3), -.2, .05)
    low = m.front((-6.4, -2.0), (6.4, -2.0), (0, 9))                  # a low gable with an ornament in its middle
    low.gable(STONE, .2, 12.6, 41.45, .75, -.35, -.05)
    low.relief(STONE, s.Polygon([(5.3, 41.5), (7.5, 41.5), (6.9, 42.2), (6.4, 43.1), (5.9, 42.2)]), -.3, .15)
    arms = m.front((-6, 2.7), (6, 2.7), (0, 9))                       # the coat of arms as a plain block
    arms.relief(STONE, s.Polygon([(4.9, 47.9), (7.1, 47.9), (7.2, 49.6), (6.5, 50.6), (5.5, 50.6), (4.8, 49.6)]), 0, .35)


def tower(m):
    """The tower: four corner piers with two columns in each opening, a small window house in front of each, and a stepped cap."""
    x, y0, y1, low, high = 4.32, 4.65, 14.0, 54.5, 61.3
    mid = (y0 + y1) / 2
    ring = [(-x, y0), (x, y0), (x, y1), (-x, y1)]
    m.sweep(STONE, ring, [(.3, 52.2), (.3, 52.7), (.1, 53.0), (0, 53.0), (0, low)], True)
    m.flat(STONE, s.Polygon(ring), low)
    sides = [((-x, y0), (x, y0)), ((x, y0), (x, y1)), ((x, y1), (-x, y1)), ((-x, y1), (-x, y0))]
    if m.near:
        for a in (-1, 1):
            for b in (-1, 1):
                u, v = sorted((a * 2.46, a * x)), sorted((mid + b * 2.8, mid + b * (y1 - mid)))
                m.box(STONE, u[0], v[0], u[1], v[1], low, high, (0, 1))
        m.flat(DARK, s.Polygon(ring), high, False)
    else:
        m.sweep(STONE, ring, [(0, low), (0, high)], True)
    m.sweep(STONE, ring, [(0, high), (.08, high), (.08, high + .5), (0, high + .55), (0, 62.6), (.4, 62.95), (.5, 63.0), (.5, 63.35), (-.3, 63.4)] if m.near
            else [(0, high), (0, 62.6), (.5, 63.0), (.5, 63.35), (-.3, 63.4)], True)
    m.flat(STONE, s.Polygon(ring).buffer(-.3, join_style="mitre"), 63.4)
    for a, b in sides:
        w = m.front(a, b, (0, mid))
        c = w.length / 2
        if not m.near:
            w.relief(DARK, s.box(c - 2.46, low, c + 2.46, high), .05, .05, "none")
            w.box(STONE, c - 1.0, c + 1.0, 53, 57.1, 0, .35, (4,))
            w.relief(GLASS, s.box(c - .48, 54.1, c + .48, 55.9), .4, .4, "none")
            continue
        for q in (-1, 1):
            w.lathe(STONE, c + q * 1.68, -.65, [(.52, low), (.52, low + .25), (.42, low + .35), (.38, 60.5), (.5, 61.0)], 10)
            w.box(STONE, c + q * 1.68 - .5, c + q * 1.68 + .5, 61.0, high, -1.15, -.15, (1,))
        house = s.box(c - .48, 54.1, c + .48, 55.9)
        w.box(STONE, c - 1.0, c + 1.0, 52.7, 56.5, -.6, .3, (0, 2))
        w.relief(STONE, s.box(c - 1.0, 52.7, c + 1.0, 56.5).difference(house), .3, .3, "none")
        w.reveal(STONE, house, .05, .3)
        w.relief(GLASS, house, .06, .06, "none")
        w.box(STONE, c - 1.2, c + 1.2, 56.5, 56.85, -.7, .5)
        w.gable(STONE, c - 1.15, c + 1.15, 56.85, .5, -.6, .4, True)
        # The arched window over the cornice.
        arch = w.opening(c, 1.15, 63.4, 64.55, True, 8)
        w.relief(STONE, w.opening(c, 1.65, 63.4, 65.05, True, 8).difference(arch), -.6, 0)
        w.relief(GLASS, arch, -.4, -.4, "none")
        w.box(STONE, c - .25, c + .25, 64.4, 65.5, -.6, .1)
    near_top = ((2.95, 1.75, 63.4, 65.6), (2.95, 1.0, 65.6, 66.3)) if m.near else ()
    for a in (-1, 1):                        # the blocks on the corners
        for b in (-1, 1):
            u, v = a * 3.45, mid + b * 3.8
            m.box(STONE, u - .7, v - .7, u + .7, v + .7, 63.35, 64.7)
            if m.near:
                m.box(STONE, u - .35, v - .35, u + .35, v + .35, 64.7, 65.3)
    for hu, hv, z0, z1 in ((3.7, 4.1, 63.35, 64.6), (3.2, 3.6, 64.6, 65.7), (2.75, 3.1, 65.7, 67.2), (2.35, 2.55, 67.2, 68.7), (1.9, 2.0, 68.7, 70.9)):
        m.box(STONE, -hu, mid - hv, hu, mid + hv, z0, z1)
    if m.near:
        for hu, hv, z in ((2.35, 2.55, 68.7),):
            for a, b in (((-hu, mid - hv), (hu, mid - hv)), ((hu, mid - hv), (hu, mid + hv)), ((hu, mid + hv), (-hu, mid + hv)), ((-hu, mid + hv), (-hu, mid - hv))):
                w = m.front(a, b, (0, mid))
                w.gable(STONE, .1, w.length - .1, z, .6, -.5, .02)


def roofs(m):
    """The attic storeys along the streets, the roofs and the courts."""
    left = LEFT
    small = [(.4, 38.4, 40.0), (.4, 43.0, 44.8)]
    for d, z0, z1, (half, a, b) in ((.6, 37.4, 41.5, small[0]), (1.9, 41.4, 46.0, small[1])):
        path = [LEFT[0], *inside(left, d)]
        for k, w in enumerate(m.edges(path)):
            n = round(w.length / 2.8)
            m.wall(w, z0, z1, [(c, half, a, b, 1, 2) for c in spread(w.length, n, .8, .8)] if n > 2 else (), .2)
        m.fret(path[1:], z1 - .6)
    m.flat(ROOF, s.Polygon([*inside(left, .5), *inside(left, 2.0)[::-1]]), 41.45)
    # Wild Street and the south part of Wild Court: one attic storey, then a slope up to a ridge.
    path = RIGHT[1:]
    ledge = inside(path, .5)
    for w in m.edges(ledge):
        n = round(w.length / 3.6)
        m.wall(w, 37.4, 42.0, [(c, .45, 38.7, 40.5, 1, 2) for c in spread(w.length, n, 1, 1)] if n > 1 else (), .2)
    m.fret(ledge, 41.35)
    m.sweep(SLOPE, path, [(-.5, 42.0), (-.9, 42.0), (-7.0, 48.0), (-7.0, 46.0)])
    a, b = np.array(RIGHT[-1]), inside(path, 7.0)[-1]
    out = LOW[2] - np.array(LOW[1])
    m.face(STONE, [(*inside(path, .5)[-1], 36), (*b, 36), (*b, 48), (*inside(path, .9)[-1], 42)], (*out, 0))
    m.face(STONE, [(*inside(path, .5)[-1], 36), (*inside(path, .9)[-1], 42), (*inside(path, .5)[-1], 42)], (*out, 0))
    # The lower part of Wild Court, with a terrace over its wall.
    low = LOW[1:]
    w = next(m.edges(low))
    high = spread(w.length, 9, 1.0, 5.2)
    m.wall(w, FOOT, 36.0, [*[(c, .55, 30.6, 34.1, 1, 2) for c in high], *[(c, .5, 24.6, 28.8, 1, 3) for c in high], *[(w.length - 3.0 + e, .32, 26.9, 28.5, 1, 1) for e in (-1.1, 0, 1.1)]])
    w.box(STONE, w.length - 4.3, w.length - 1.7, FOOT, 25.95, 0, .12, (0, 4))
    w.relief(DARK, s.box(w.length - 3.9, 22.4, w.length - 2.1, 25.5), .16, .16, "none")
    if m.near:
        m.sweep(STONE, low, [(0, 23.9), (.12, 23.9), (.12, 24.15), (0, 24.3)])
        m.sweep(STONE, low, [(0, 34.9), (.1, 34.9), (.1, 35.1), (0, 35.15)])
        m.sweep(STONE, low, [(0, 35.75), (.14, 35.8), (.14, 36.0), (0, 36.0)])
        for k, c in enumerate(high):
            w.box(STONE, c - .65, c + .65, 30.4, 30.6, 0, .16, (4,))
            w.box(DARK, c - .45, c + .45, 22.75, 23.45, 0, .03, (4,))
            if k % 2:
                w.box(STONE, c - .75, c + .75, 29.0, 29.3, 0, .35, (4,))
    m.sweep(STONE, [LOW[0], LOW[1]], [(0, FOOT), (0, CORNICE)])
    m.sweep(SLOPE, low, [(0, 36.0), (-.3, 36.0), (-.3, 35.8), (-3.0, 35.8), (-3.0, 40.0), (-6.5, 44.0), (-9.5, 44.0)])
    w = m.front(LOW[2], PARTY[1], (0, 60))   # the wall to the houses next door
    w.relief(STONE, s.Polygon([(0, FOOT), (w.length, FOOT), (w.length, 45.95), (9.5, 45.95), (9.5, 44), (6.5, 44), (3, 40), (3, 35.8), (0, 36)]), 0, 0, "none")
    m.sweep(STONE, [PARTY[1], LEFT[0]], [(0, FOOT), (0, 45.95)])
    # The flat roof between them, with the courts cut out of it.
    flat = s.Polygon([*inside(LEFT, 1.9), (-9, 6), (9, 6), *inside(path, 7.0), *inside(low, 9.5), *PARTY])
    courts = s.union_all([s.Polygon(c) for c in COURTS])
    back = s.box(-12.6, 65.9, 11.4, 73.3).difference(courts.buffer(.05))
    flat = flat.difference(courts).difference(back)
    m.flat(ROOF, flat, 45.95)
    m.sides(STONE, flat, 41.0, 45.95)
    m.flat(ROOF, back, 43.5)
    for c in COURTS:
        ring = np.asarray(s.geometry.polygon.orient(s.Polygon(c), -1).exterior.coords)[:-1]
        m.sweep(STONE, ring, [(0, 24.0), (0, 43.5)], True)
        m.flat(ROOF, s.Polygon(c), 25.05)
        if m.near:
            for w in m.edges([*ring, ring[0]]):
                n = round(w.length / 3.2)
                for x in spread(w.length, n, .5, .5):
                    for z in (26.0, 29.5, 33.0, 36.5, 40.0):
                        w.relief(GLASS, s.box(x - .6, z, x + .6, z + 2.2), .04, .04, "none")
    # The Grand Temple in the middle, and the link from it to the tower.
    m.block(STONE, s.box(-4.2, 14.5, 5.0, 30), 45.9, 49.7, ROOF)
    m.block(STONE, s.box(-7.0, 29.3, 7.6, 42), 45.9, 49.1, ROOF)
    m.block(STONE, s.box(-9.5, 15, 9.5, 26), 45.9, 47.0, ROOF)
    m.block(STONE, s.box(-11.9, 42, 11.0, 66), 43, 48.1, ROOF)
    for d, z0, z1 in ((0, 48.1, 49.3), (1.5, 49.3, 50.3), (3.0, 50.3, 51.2)):
        m.block(STONE, s.box(-4.6 + d, 46.8 + d, 6.8 - d, 59.0 - d), z0, z1, ROOF)
    strip = [LEFT[0] + (np.array(LEFT[1]) - LEFT[0]) * k for k in (.25, .98)]
    ridge = s.Polygon([*inside(strip, 8.6), *inside(strip, 11.0)[::-1]])
    m.block(STONE, ridge.difference(courts.buffer(.3)), 45.9, 47.9, ROOF)


HERE, POINT = Path(__file__).parent, (530489, 181247)
for near, end in ((True, ""), (False, "-far")):
    m = Hall(near)
    porch(m)
    walls(m)
    attic(m)
    tower(m)
    roofs(m)
    m.finish(HERE / f"freemasons-hall{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
