"""St George's, Bloomsbury, by Nicholas Hawksmoor, from 1716 to 1731: a Roman portico on Bloomsbury Way and a stepped steeple with a statue
of George I, two lions and two unicorns.

u goes along Bloomsbury Way from west to east, v goes into the church and z is above sea level, all in metres. OSM gives the place, the survey
the roofs and the widths. Two photos from the street, measured together with the survey, give the heights. The survey holds the steeple only
in part, so its heights are the ones of the photos, made to fit the highest point of the survey, which is the statue."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 25.4, 22.3
STONE, WALL, SHADE, LEAD, DARK, GLASS, IRON, GOLD = "stone", "stone:wall", "stone:shade", "lead", "dark", "glass", "iron", "gold"
LOOKS = {STONE: (0xCFC9BB, 0, .85), WALL: (0xC0B9AA, 0, .9), SHADE: (0x8E887B, 0, .9), LEAD: (0x62605D, 0, .75), DARK: (0x33312E, 0, .8),
         GLASS: (0x39434A, .1, .2), IRON: (0x222327, .1, .6), GOLD: (0xB08D3E, .3, .5)}
C, STEP, FRONT = 10.4, 3.28, 5.2             # the middle of the portico, the distance between its columns, and the line of the first row
FLOOR, CAPITAL, EAVE, APEX = 27.5, 36.8, 38.5, 42.2
WEST, EAST = -.3, 20.8                       # the side walls
TOWER, HALF = np.array([-.95, 24.8]), 3.8     # the middle of the tower, and half its width


class Church(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (530213.3, 181509.9), (530231.3, 181522.4), LEVEL)
        self.near = near

    def column(self, u, v, r=.56, base=FLOOR, top=CAPITAL, small=False):
        """A Corinthian column without flutes."""
        head = 2.6 * r
        if small or not self.near:
            n = 8 if self.near else 4 if small else 6
            t = np.pi / n
            self.lathe(STONE, u, v, [(1.3 * r, base), (r, base + r), (.86 * r, top - head), (1.35 * r, top - .15)] if self.near else [(r, base), (.9 * r, top - head), (1.3 * r, top)], n, t)
            if self.near:
                self.box(STONE, u - 1.25 * r, v - 1.25 * r, u + 1.25 * r, v + 1.25 * r, top - .15, top)
            return
        self.box(STONE, u - 1.4 * r, v - 1.4 * r, u + 1.4 * r, v + 1.4 * r, base - .05, base + .3 * r)
        self.lathe(STONE, u, v, [(1.38 * r, base + .3 * r), (1.38 * r, base + .55 * r), (1.12 * r, base + .7 * r), (1.22 * r, base + .95 * r), (r, base + 1.1 * r)], 14)
        self.lathe(STONE, u, v, [(r, base + 1.1 * r), (.99 * r, base + .4 * (top - base)), (.86 * r, top - head)], 14)
        self.lathe(SHADE, u, v, [(.86 * r, top - head), (.98 * r, top - head + .08), (.84 * r, top - head + .14), (.9 * r, top - .4 * r)], 10)
        for n, r0, r1, z0, z1, shift in ((8, .88, 1.2, .08, .38, 0), (8, .88, 1.34, .32, .64, .5), (4, .9, 1.72, .55, .88, .5)):
            for i in range(n):               # the leaves, each a small wedge that leans out
                a = (i + shift) * 2 * np.pi / n
                out, side = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)]) * r * (.27 if n == 8 else .2)
                p, h = np.array([u, v]), top - head
                low = [(*(p + out * r0 * r + q * side), h + z0 * head) for q in (-1, 1)]
                tip = [(*(p + out * r1 * r + q * side * .8), h + z1 * head - .07) for q in (1, -1)]
                back = [(*(p + out * r0 * r + q * side * .8), h + z1 * head) for q in (1, -1)]
                self.face(STONE, [*low, *tip], (*out, -.3))
                self.face(STONE, [tip[1], tip[0], back[0], back[1]], (*out, 1))
                for q, x, y, z in ((1, low[1], tip[0], back[0]), (-1, low[0], tip[1], back[1])):
                    self.face(SHADE, [x, y, z], (*(side * q), 0))
        self.box(STONE, u - 1.4 * r, v - 1.4 * r, u + 1.4 * r, v + 1.4 * r, top - .3 * r, top, (1,))

    def arch(self, w, c, half, z0, z1, d=0, fill=GLASS, frame=.24, keystone=False):
        """An opening with a round head in a flat frame."""
        if not self.near:
            w.relief(fill, s.box(c - half, z0, c + half, z1 - .25 * half), d + .05, d + .05, "none")
            return
        hole = w.opening(c, half, z0, z1, True, 8)
        w.relief(STONE, w.opening(c, half + frame, z0, z1 + frame, True, 8).difference(hole), d, d + .14)
        w.relief(fill, hole, d + .02, d + .02, "none")
        if fill == GLASS:                    # leaded bars
            for x in (-.33, .33):
                w.relief(IRON, s.box(c + x * half - .02, z0, c + x * half + .02, z1 - .4 * half), d + .04, d + .04, "none")
            for z in np.arange(z0 + .6, z1 - half * .5, .6):
                w.relief(IRON, s.box(c - half, z - .02, c + half, z + .02), d + .04, d + .04, "none")
            w.box(STONE, c - half - frame, c + half + frame, z0 - .2, z0, d, d + .24, (4,))
        if keystone:
            w.box(STONE, c - .14, c + .14, z1 - .05, z1 + frame + .1, d, d + .22, (4,))

    def cornice(self, path, z, depth=.75, closed=False, blocks=.62):
        """A cornice on small brackets."""
        d = depth
        if not self.near:
            self.sweep(STONE, path, [(0, z - .6), (d, z - .25), (d, z), (0, z + .01)], closed)
            return
        self.sweep(STONE, path, [(0, z - .85), (.1, z - .78), (.1, z - .3), (d - .08, z - .26), (d - .06, z - .12), (d, z - .06), (d, z), (0, z + .02)], closed)
        path = [np.asarray(q, float) for q in path]
        for a, b in zip(path, [*path[1:], path[0]] if closed else path[1:]):
            long = np.linalg.norm(b - a)
            along = (b - a) / long
            w = self.front(a, b, a - np.array([along[1], -along[0]]) * 5)
            n = max(1, int(long / blocks))
            for k in range(n):
                c = (k + .5) * long / n
                w.box(STONE, c - .11, c + .11, z - .52, z - .27, .1, d - .16, (1, 4))

    def ends(self, name, path, z0, z1):
        self.sweep(name, path, [(0, z0), (0, z1)])


def portico(m):
    half = 2.5 * STEP
    for k in range(6):
        m.column(C + (k - 2.5) * STEP, FRONT)
    for q in (-1, 1):
        m.column(C + q * half, FRONT + STEP)
        m.box(STONE, C + q * half - .5, 11.0, C + q * half + .5, 11.65, FLOOR, CAPITAL, (0, 1))
    if m.near:
        for u in (-1.5, -.5, .5, 1.5):       # flat columns on the wall behind
            m.box(STONE, C + u * STEP - .5, 11.32, C + u * STEP + .5, 11.65, FLOOR, CAPITAL, (0, 1))
            m.box(SHADE, C + u * STEP - .62, 11.2, C + u * STEP + .62, 11.65, CAPITAL - 1.35, CAPITAL - .1)
    # The podium. Its front stands under the columns.
    a, b, v = C - half - .95, C + half + .95, FRONT - .95
    m.sides(WALL, s.box(a, v, b, 11.6), FOOT, FLOOR)
    m.flat(STONE, s.box(a - .08, v - .08, b + .08, 11.6), FLOOR)
    # The beam, the ceiling and the pediment.
    x, y = half + .52, FRONT - .52
    path = [(C - x, 11.6), (C - x, y), (C + x, y), (C + x, 11.6)]
    m.flat(STONE, s.box(C - x, y, C + x, 11.6).difference(s.box(C - x + 1.04, y + 1.04, C + x - 1.04, 11.7)), CAPITAL, False)
    m.flat(WALL, s.box(C - x + 1, y + 1, C + x - 1, 11.6), CAPITAL + .45, False)
    m.sweep(STONE, [(C + x - 1.04, 11.6), (C + x - 1.04, y + 1.04), (C - x + 1.04, y + 1.04), (C - x + 1.04, 11.6)], [(0, CAPITAL), (0, CAPITAL + .46)])
    m.sweep(STONE, path, [(0, CAPITAL), (0, CAPITAL + .3), (.07, CAPITAL + .32), (.07, CAPITAL + .62), (.13, CAPITAL + .7), (0, CAPITAL + .74), (0, EAVE - .8)] if m.near else [(0, CAPITAL), (0, EAVE - .5)])
    m.cornice(path, EAVE, .8)
    wide, rise = x + .8, APEX - EAVE - .3
    front = m.front((0, y), (1, y), (0, 9))
    m.face(WALL, [(C - x, y, EAVE), (C + x, y, EAVE), (C, y, EAVE + rise * x / wide)], (0, -1, 0))
    for q in (-1, 1):                        # the raking cornices
        for d0, z0, z1 in ((.8, .02, .32), (.5, -.26, .02)) if m.near else ((.8, -.42, .32),):
            p = [(C + q * wide, y - d0, EAVE + z0), (C, y - d0, EAVE + rise + z0), (C, y - d0, EAVE + rise + z1), (C + q * wide, y - d0, EAVE + z1)]
            r = [(u, y + .4, z) for u, _, z in p]
            m.face(STONE, p, (0, -1, 0))
            m.face(STONE, [p[3], p[2], r[2], r[3]], (0, 0, 1))
            m.face(STONE, [p[0], p[1], r[1], r[0]], (0, 0, -1))
            m.face(STONE, [p[0], p[3], r[3], r[0]], (q, 0, 0))
        if m.near:
            for k in range(13):
                u = q * x * (k + .7) / 13.2
                z = EAVE + rise * (1 - abs(u) / wide) - .5
                if z > EAVE + .05:
                    front.box(STONE, C + u - .11, C + u + .11, z, z + .28, 0, .46, (1, 4))
        m.face(LEAD, [(C + q * wide, y, EAVE + .28), (C, y, APEX - .02), (C, 13.0, APEX - .02), (C + q * wide, 13.0, EAVE + .28)], (q, 0, 3))
    m.face(WALL, [(C - wide, 13.0, EAVE + .28), (C + wide, 13.0, EAVE + .28), (C, 13.0, APEX - .02)], (0, 1, 0))


def steps(m):
    """The steps from the pavement, between two piers with lamps, and the railings beside them."""
    left, right, top = 7.0, 14.4, FRONT - .95
    n = 13
    if m.near:
        for k in range(n):
            z = 25.42 + (k + 1) * (FLOOR - 25.42) / n
            m.box(STONE, left, k * top / n, right, top, FOOT, z, (0, 4))
    else:
        m.face(STONE, [(left, 0, 25.42), (right, 0, 25.42), (right, top - .1, FLOOR), (left, top - .1, FLOOR)], (0, 0, 1))
        m.flat(STONE, s.box(left, top - .1, right, top), FLOOR)
    for a, b in ((4.35, left), (right, 17.0)):
        m.box(WALL, a, -.1, b, top + .05, FOOT, FLOOR - .02, (0,))
        if m.near:
            m.box(STONE, a - .1, -.2, b + .1, 1.6, FLOOR - .22, FLOOR + .06)
            m.box(STONE, a - .1, -.2, b + .1, 1.6, FOOT, 25.95, (0,))
            u = (a + b) / 2
            m.lathe(IRON, u, .7, [(.34, FLOOR + .06), (.1, FLOOR + .5), (.07, FLOOR + 1.9), (.13, FLOOR + 2.0)], 6)
            m.lathe(GLASS, u, .7, [(.13, FLOOR + 2.0), (.27, FLOOR + 2.6)], 6)
            m.lathe(IRON, u, .7, [(.32, FLOOR + 2.6), (.1, FLOOR + 2.95), (.03, FLOOR + 3.3)], 6)
    for a, b in ((-4.7, -3.0), (.15, 1.9), (18.8, 20.55)):   # the outer piers
        m.box(WALL, a, -.1, b, 1.6, FOOT, FLOOR, (0,))
        if m.near:
            m.box(STONE, a - .12, -.22, b + .12, 1.72, FLOOR - .2, FLOOR + .05)
            m.box(STONE, a - .12, -.22, b + .12, 1.72, FOOT, 26.0, (0,))
    rail(m, (1.9, .3), (4.35, .3))
    rail(m, (17.0, .3), (18.8, .3))
    rail(m, (-3.0, .5), (.15, .5))           # the gate to the yard in the west, which is shut
    rail(m, (-5.6, .5), (-4.7, .5))
    rail(m, (.9, 4.3), (.9, 1.6))
    rail(m, (19.6, 1.6), (19.6, 4.3))
    for k in (0, 1, 3, 4) if m.near else ():  # low railings between the columns
        u = C + (k - 2) * STEP
        for z in (FLOOR + .15, FLOOR + 1.05):
            m.box(IRON, u - STEP / 2 + .55, FRONT - .04, u + STEP / 2 - .55, FRONT + .04, z, z + .08)
        for x in np.linspace(-.95, .95, 6):
            m.box(IRON, u + x - .05, FRONT - .05, u + x + .05, FRONT + .05, FLOOR, FLOOR + 1.1, (0, 1))
    for k in (0, 1, 3, 4) if not m.near else ():
        u = C + (k - 2) * STEP
        m.box(IRON, u - STEP / 2 + .4, FRONT - .05, u + STEP / 2 - .4, FRONT + .05, FLOOR, FLOOR + 1.1, (0,))


def rail(m, a, b):
    w = m.front(a, b, (C, 6))
    w.box(WALL, 0, w.length, FOOT, 25.7, -.2, .05, (0,))
    if not m.near:
        w.box(IRON, 0, w.length, 25.7, 27.2, -.12, 0, (0,))
        return
    for z in (25.85, 27.0):
        w.box(IRON, 0, w.length, z, z + .08, -.12, -.04, (4,))
    n = max(2, round(w.length / .42))
    for k in range(n):
        c = (k + .5) * w.length / n
        w.box(IRON, c - .05, c + .05, 25.7, 27.3, -.13, -.03, (0,))


def body(m):
    """The church itself: a lower part all round, the higher middle, the apse in the east and the pediment at the back."""
    front, back, low = 11.6, 39.3, 37.5
    shape = s.box(WEST, front, EAST, back)
    path = [(EAST, front), (EAST, back), (WEST, back), (WEST, front)]
    m.sides(WALL, shape, FOOT, 38.6)
    m.flat(LEAD, shape, 38.6)
    ledge = [(C - 9.2, front), (WEST, front), (WEST, TOWER[1] - HALF)]
    m.cornice(ledge[::-1], low, .7)
    m.cornice([(C + 9.2, front), (EAST, front), (EAST, 20)], low, .7)
    m.cornice([(EAST, 28.8), (EAST, back), (WEST, back), (WEST, TOWER[1] + HALF)], EAVE, .7)
    # The front behind the columns: five doors, and five windows above them.
    w = m.front((WEST, front), (EAST, front), (C, 20))
    for k in range(5):
        c = C - WEST + (k - 2) * STEP
        m.arch(w, c, .72, FLOOR, 30.6, fill=DARK, keystone=True)
        m.arch(w, c, .72, 32.4, 35.4)
    for a, b, ends in (((WEST, 20.6), (WEST, front), (3.0, 6.4)), ((EAST, front), (EAST, 20), (2.4, 5.8)), ((EAST, 29.0), (EAST, back), (2.2, 5.2, 8.2)), ((WEST, back), (WEST, 29.0), (2.2, 5.2, 8.2))):
        w = m.front(a, b, (C, 22))
        for c in ends:
            m.arch(w, c, .6, 28.2, 30.7)
            m.arch(w, c, .6, 32.2, 35.4)
        if m.near:
            w.box(STONE, 0, w.length, FOOT, 27.4, 0, .15, (0, 4))
            w.box(STONE, 0, w.length, 31.4, 31.65, 0, .1, (4,))
    # The back, with two rows of arches between flat columns, and a round-headed window in the pediment.
    w = m.front((EAST, back), (WEST, back), (C, 20))
    mid = EAST - C
    for k in range(5):
        c = mid + (k - 2) * 3.5
        m.arch(w, c, .85, 27.6, 30.9)
        m.arch(w, c, .85, 32.3, 36.0)
    for k in range(6) if m.near else ():
        c = mid + (k - 2.5) * 3.5
        w.box(STONE, c - .32, c + .32, 26.8, 31.3, 0, .22, (0, 4))
        w.box(STONE, c - .32, c + .32, 31.7, 37.6, 0, .22, (0, 4))
        w.box(STONE, c - .42, c + .42, 37.0, 37.5, 0, .32, (4,))
    if m.near:
        w.box(STONE, 0, w.length, 31.3, 31.7, 0, .3, (4,))
        w.box(STONE, 0, w.length, FOOT, 26.8, 0, .2, (0, 4))
    x = 9.9
    m.face(WALL, [(C - x, back + .02, EAVE), (C + x, back + .02, EAVE), (C, back + .02, APEX - .1)], (0, 1, 0))
    m.face(WALL, [(C - x, 36.9, EAVE), (C + x, 36.9, EAVE), (C, 36.9, APEX - .1)], (0, -1, 0))
    for q in (-1, 1):
        m.face(LEAD, [(C + q * (x + .7), 36.9, EAVE + .05), (C, 36.9, APEX), (C, back + .7, APEX), (C + q * (x + .7), back + .7, EAVE + .05)], (q, 0, 3))
        p = [(C + q * (x + .7), back + .7, EAVE - .02), (C, back + .7, APEX - .32), (C, back + .7, APEX), (C + q * (x + .7), back + .7, EAVE + .05)]
        m.face(STONE, p, (0, 1, 0))
        m.face(STONE, [p[0], p[1], (p[1][0], back, p[1][2]), (p[0][0], back, p[0][2])], (0, 0, -1))
    m.arch(w, mid, 1.15, 39.2, 40.6)
    # The higher middle.
    a, b, eave, ridge = 2.1, 18.4, 42.9, 45.3
    m.sides(WALL, s.box(a, 17.2, b, 32.9), 38, eave)
    m.cornice([(a, 17.2), (b, 17.2), (b, 32.9), (a, 32.9)], eave, .35, True, 1.2)
    for q, u in ((-1, a), (1, b)):
        m.face(LEAD, [(u + q * .35, 16.9, eave), (C, 16.9, ridge), (C, 33.2, ridge), (u + q * .35, 33.2, eave)], (q, 0, 3))
    for v, q in ((16.9, -1), (33.2, 1)):
        m.face(WALL, [(a - .35, v, eave), (b + .35, v, eave), (C, v, ridge)], (0, q, 0))
    for v0, v1, inside in ((17.2, 17.2, 25), (32.9, 32.9, 20)):
        w = m.front((a, v0), (b, v1), (C, inside))
        for c in (3.0, 8.15, 13.3):
            m.arch(w, c, .9, 39.4, 41.6)
    w = m.front((b, 17.2), (b, 32.9), (C, 22))
    for c in (2.6, 7.65, 12.7):
        m.arch(w, c, .9, 39.4, 41.6)
    # The apse in the east.
    v, r, n = 24.4, 4.2, 12 if m.near else 5
    t = np.linspace(-np.pi / 2, np.pi / 2, n + 1)
    ring = [(EAST + 3.5 * np.cos(q), v + r * np.sin(q)) for q in t]
    m.sweep(WALL, ring, [(0, FOOT), (0, 38.6)])
    m.cornice(ring, low, .5, False, .9)
    m.flat(LEAD, s.Polygon(ring), 38.6)


def tower(m):
    """The tower and the steeple."""
    c = TOWER
    square = lambda h: s.geometry.polygon.orient(s.box(c[0] - h, c[1] - h, c[0] + h, c[1] + h))
    ring = lambda h: np.asarray(square(h).exterior.coords)[:-1]
    sides = lambda h: [m.front(p, q, c) for p, q in zip(ring(h), np.roll(ring(h), -1, 0))]
    m.sides(WALL, square(HALF - .25), FOOT, 46.6)
    m.flat(LEAD, square(HALF), 47.0)
    if m.near:                               # a cornice without brackets
        m.sweep(STONE, ring(HALF - .25), [(0, 45.2), (.12, 45.3), (.12, 45.6), (.2, 45.7), (.2, 46.2), (.5, 46.55), (.5, 46.75), (.62, 46.98), (0, 47.02)], True)
    else:
        m.sweep(STONE, ring(HALF - .25), [(0, 45.9), (.6, 46.6), (.6, 47.0), (0, 47.02)], True)
    for w in sides(HALF - .25):
        long, mid = w.length, w.length / 2
        for x in (.95, long - .95):          # broad flat buttresses at the corners, in three steps
            for z0, z1, d in ((FOOT, 39.6, .5), (39.6, 43.4, .3)) if m.near else ((FOOT, 43.4, .4),):
                w.box(WALL, x - .95, x + .95, z0, z1, 0, d, (0, 4))
                if m.near:
                    w.box(STONE, x - 1.05, x + 1.05, z1 - .3, z1, 0, d + .15, (4,))
        m.arch(w, mid, 1.0, 40.8, 44.6, fill=SHADE, frame=.3)
        if m.near:
            w.relief(DARK, w.opening(mid, .72, 43.3, 44.1, True, 8), .05, .05, "none")
            w.box(STONE, 1.9, long - 1.9, 39.8, 40.1, 0, .15, (4,))
            w.box(STONE, 1.9, long - 1.9, 33.9, 34.15, 0, .12, (4,))
        m.arch(w, mid, .8, 34.6, 37.5, fill=SHADE)
        if m.near:
            w.relief(DARK, w.opening(mid, .8, 36.6, 37.5, True, 8), .05, .05, "none")
        m.arch(w, mid, .85, 27.6, 31.4, fill=DARK)
    # The storey with the clocks, and small shrines at its corners.
    m.sides(WALL, square(2.7), 46.9, 50.3)
    m.flat(LEAD, square(2.7), 50.3)
    for w in sides(2.7):
        mid = w.length / 2
        w.box(WALL, mid - 1.75, mid + 1.75, 47.0, 50.0, 0, .5, (0, 4))
        w.box(STONE, mid - 1.95, mid + 1.95, 50.0, 50.4, -.2, .7)
        if m.near:
            disc = s.Point(mid, 48.75).buffer(.78, quad_segs=5)
            w.relief(GOLD, disc, .53, .53, "none")
            w.relief(DARK, disc.buffer(-.08), .55, .55, "none")
            for k in range(12):
                a = k * np.pi / 6
                p = np.array([np.cos(a), np.sin(a)])
                q = np.array([-p[1], p[0]]) * .035
                at = np.array([mid, 48.75])
                w.relief(GOLD, s.Polygon([at + .5 * p - q, at + .5 * p + q, at + .67 * p + q, at + .67 * p - q]), .57, .57, "none")
            for a, r in ((.5, .58), (2.0, .4)):
                p = np.array([np.sin(a), np.cos(a)])
                q = np.array([-p[1], p[0]]) * .045
                at = np.array([mid, 48.75])
                w.relief(GOLD, s.Polygon([at - q, at + q, at + r * p + q, at + r * p - q]), .59, .59, "none")
        else:
            w.relief(DARK, s.box(mid - .8, 48, mid + .8, 49.5), .55, .55, "none")
    for i in (-1, 1):
        for k in (-1, 1):
            p = c + np.array([i, k]) * 2.75
            m.box(WALL, *(p - .55), *(p + .55), 46.9, 49.6, (0,))
            m.box(STONE, *(p - .75), *(p + .75), 49.6, 49.9)
            m.box(WALL, *(p - .5), *(p + .5), 49.9, 50.9, (0,))
    # The open storey: a block with louvres behind four small porticoes.
    m.block(STONE, square(3.0), 50.4, 50.95)
    m.sides(WALL, square(2.05), 50.9, 54.5)
    for w in sides(2.05):
        mid = w.length / 2
        w.relief(DARK, s.box(mid - .5, 51.0, mid + .5, 54.0), .04, .04, "none")
        for z in np.arange(51.2, 53.9, .42) if m.near else ():
            w.box(SHADE, mid - .5, mid + .5, z, z + .12, 0, .12, (4,))
    for q in range(4):
        out = np.array([(0, -1), (1, 0), (0, 1), (-1, 0)][q])
        side = np.array([-out[1], out[0]])
        for x in (-1.75, -.68, .68, 1.75):
            m.column(*(c + 2.72 * out + x * side), .23, 50.95, 54.4, True)
        w = m.front(c + 2.98 * out - side, c + 2.98 * out + side, c)
        w.box(STONE, -1.05, 3.05, 54.4, 55.05, -.9, 0)
        w.box(STONE, -1.25, 3.25, 55.05, 55.25, -1, .22)
        w.gable(STONE, -1.25, 3.25, 55.25, .95, -1.0, .2)
    for i in (-1, 1):
        for k in (-1, 1):
            p = c + np.array([i, k]) * 2.45
            m.column(*p, .23, 50.95, 54.4, True)
            m.box(STONE, *(p - .35), *(p + .35), 54.4, 55.2)
    m.sides(WALL, square(2.3), 54.4, 56.5)
    m.block(STONE, square(2.5), 56.3, 56.6)
    m.flat(STONE, square(2.5), 56.3, False)
    # The stepped pyramid.
    n, z0, z1, a, b = 19 if m.near else 1, 56.6, 64.2, 2.3, .72
    if m.near:
        for k in range(n):
            h, low, high = a + (b - a) * k / n, z0 + k * (z1 - z0) / n, z0 + (k + 1) * (z1 - z0) / n
            m.sweep(STONE, ring(h), [(-.02, low), (-.02, high - .08), (.05, high - .06), (.05, high), (-.12, high)], True)
    else:
        p, q = ring(a), ring(b)
        for k in range(4):
            j = (k + 1) % 4
            m.face(STONE, [(*p[k], z0), (*p[j], z0), (*q[j], z1), (*q[k], z1)], (*((p[k] + p[j]) / 2 - c), 1))
    m.flat(STONE, square(b), z1)
    m.lathe(STONE, *c, [(.62, z1), (.6, z1 + .8), (.82, z1 + .95), (.82, z1 + 1.15), (0, z1 + 1.16)] if m.near else [(.65, z1), (.7, z1 + 1.15), (0, z1 + 1.16)], 12 if m.near else 6)
    # George I as a Roman, facing the street.
    z = z1 + 1.15
    if m.near:
        for x in (-.17, .17):
            m.lathe(STONE, c[0] + x, c[1], [(.15, z), (.1, z + .25), (.17, z + 1.1)], 6)
        m.lathe(STONE, *c, [(.36, z + .95), (.42, z + 1.15), (.3, z + 1.6), (.4, z + 2.25), (.13, z + 2.45), (.12, z + 2.6), (.19, z + 2.75), (.18, z + 2.95), (0, z + 3.15)], 8)
        m.box(STONE, c[0] - .42, c[1] + .1, c[0] + .42, c[1] + .4, z, z + 2.2)
    else:
        m.lathe(STONE, *c, [(.45, z), (.4, z + 2.2), (0, z + 3.1)], 5)
    # Two lions climb down and two unicorns sit up, one at each corner.
    for i, k, unicorn in ((-1, -1, False), (1, -1, True), (1, 1, False), (-1, 1, True)):
        beast(m, c, i, k, unicorn)


def beast(m, c, i, k, unicorn):
    """A lion or a unicorn as a few round shapes, along the front or the back of the pyramid's foot."""
    z = 56.6
    lump = lambda x, y, h, r, tall, n=8: m.lathe(STONE, c[0] + i * x, c[1] + k * y, [(r * .6, z + h - tall), (r, z + h - .45 * tall), (r, z + h + .35 * tall), (r * .55, z + h + .85 * tall), (0, z + h + tall)], n, squash=.8)
    if not m.near:
        lump(2.1, 2.05, .9, .75, .9, 5)
        return
    if unicorn:                              # it sits with its back to the corner, chest up and horn high
        for x, y, h, r, tall in ((2.5, 2.05, .4, .5, .5), (2.15, 2.1, .75, .5, .55), (1.85, 2.15, 1.2, .42, .5), (1.62, 2.2, 1.65, .3, .42), (1.45, 2.22, 2.0, .24, .3),
                                 (1.22, 2.25, 2.05, .17, .2), (1.55, 2.4, .85, .15, .5), (1.75, 2.45, .6, .16, .5), (2.75, 2.3, .55, .17, .4), (2.98, 2.0, .75, .12, .5), (2.95, 1.9, 1.15, .11, .35)):
            lump(x, y, h, r, tall, 10 if r > .25 else 6)
        m.beam(GOLD, (c[0] + i * 1.45, z + 2.2, -(c[1] + k * 2.2)), (c[0] + i * 1.18, z + 3.3, -(c[1] + k * 2.25)), .1, .1, (0, 0, 1))
    else:                                    # it climbs down, its head at the corner and its tail up on the steps
        for x, y, h, r, tall in ((2.55, 2.25, .55, .42, .5), (2.4, 2.15, .95, .5, .55), (2.15, 2.05, 1.35, .44, .5), (1.85, 1.95, 1.65, .4, .45), (1.6, 1.9, 1.5, .3, .5),
                                 (2.62, 2.5, .25, .2, .3), (1.75, 2.35, .7, .17, .6), (1.5, 2.25, .95, .15, .5), (1.4, 1.85, 2.2, .12, .5), (1.25, 1.8, 2.65, .13, .25)):
            lump(x, y, h, r, tall, 10 if r > .25 else 6)
    for x in (.45, 1.0) if k < 0 or m.near else ():   # garlands between the animals, and the crown
        lump(x, 2.35, .35 + .2 * (x > .9), .3, .3, 6)
    if i > 0:
        m.lathe(STONE, c[0], c[1] + k * 2.3, [(.3, z + .7), (.42, z + 1.05), (.3, z + 1.3), (.1, z + 1.45), (0, z + 1.65)], 8)


HERE, POINT = Path(__file__).parent, (530211, 181532)
for near, end in ((True, ""), (False, "-far")):
    m = Church(near)
    portico(m)
    steps(m)
    body(m)
    before = {name: len(parts) for name, parts in m.tris.items()}
    tower(m)
    for name, parts in m.tris.items():       # the heights of the steeple on the photos, measured with the portico
        for t in parts[before[name]:]:
            t[..., 1] = np.interp(t[..., 1], (0, 43.4, 47, 50.4, 56.6, 64.2, 65.35, 68.5), (0, 43.4, 46.3, 49.9, 56.1, 64.4, 65.7, 69.2))
    m.finish(HERE / f"st-georges-bloomsbury{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
