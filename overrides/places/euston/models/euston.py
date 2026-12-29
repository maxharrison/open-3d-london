"""Euston station: the long black front of 1968 with its colonnade, the high hall with its coffers, the low roofs over the
platforms, the parcels deck with the large block on it, and the ramp that leads up to the deck from the north.

c goes across the station from west to east and l along the tracks from the front to the open end, both in metres from a
corner of the outline in OSM. z is the height above sea level. The survey gives every roof, deck and the ramp, OSM the
outline, the photos the front, the hall and the rooflights. The survey also shows the ground of the 16 tracks beyond the
open end. The real platforms lie about 3 m below the hall. The map's ground is higher there, so the floor is too."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

LEVEL = 22.06                               # where the map puts y = 0: its ground at the point of the entry
BLACK, GLASS, CONCRETE, ROOF, DECK, FLOOR, BALLAST, PALE = "black", "glass", "concrete", "roof", "deck", "floor", "ballast", "pale"
MATERIALS = {BLACK: (0x262B31, .1, .55), GLASS: (0x7C909B, .2, .12), CONCRETE: (0x88847B, 0, .85), ROOF: (0x6A6F72, .1, .7),
             DECK: (0x55585A, 0, .85), FLOOR: (0x9C968A, 0, .5), BALLAST: (0x57504A, 0, 1), PALE: (0xD8D7D0, 0, .7)}

CORNER = np.array([51.36, -144.66])         # c = 0, l = 0
ALONG = np.array([-134.4, 189.17]) / np.hypot(134.4, 189.17)
ACROSS = np.array([ALONG[1], -ALONG[0]])

DEPTH = 17
BAY = 34 / 6                                # the piers of the front, from photo 07
WEST, EAST = -57.2, 137.8
H0, H1, S0, S1 = 20.3, 88.3, -2.3, 39.7     # the high hall
FRONT, BACK = -7.3, 38.5                    # the wings beside it
CANOPY = 20.6, 86.5, -11.4                  # the terrace that stands out over the shops
FLOOR_Z = 24.78                             # the hall
WING, LOW, UPPER = 32.65, 29.35, 29.95      # the roofs of the wings and over the concourse, and the parcels deck
CEILING, SOFFIT = 28.4, 28.7
GATES, STOP, RIDGES, YARD, END = 62, 98, 96.5, 170.5, 292.6
SIDE, INNER = -35.5, 95                     # the outer walls of the platforms
# The roofs between the concourse and the deck: from c, to c, top and thickness. They are flat strips that step up and down.
STRIPS = [(SIDE, -10, 29.45, .55), (-10, -2.5, 27.5, .4), (-2.5, 6.4, 25.6, .25), (6.4, 15.5, 27.3, .35), (15.5, 24.2, 25.6, .25),
          (24.2, 33.3, 27.3, .35), (33.3, 40.5, 25.6, .25), (40.5, 49.2, 27.3, .35), (49.2, 56.2, 25.6, .25), (56.2, 64.8, 27.3, .35),
          (64.8, 73.8, 25.6, .25), (73.8, 83.3, 27.3, .35), (83.3, 91.5, 25.6, .25), (91.5, 99.7, 27.3, .35), (99.7, EAST, 29.45, .55)]
# The beds of two tracks each, with their height over the map's ground at each l.
AT = [STOP, 160, 215, 240, 270, END]
BEDS = [(-32, -24.5, [22.82, 23.85, 22.95, 21.39, 20.19, 20.06]), (-17.5, -9.9, [23.72, 23.71, 23.49, 21.47, 20.1, 20.08]),
        (-2.3, 6.3, [23.42, 23.14, 23.49, 22.19, 20.52, 20.08]), (15.6, 24.2, [23.22, 22.57, 23.61, 22.61, 21.12, 20.09]),
        (33.2, 40.8, [23.0, 22.59, 23.39, 22.69, 21.2, 20.19]), (48.8, 56.2, [22.69, 22.62, 22.84, 22.84, 21.23, 20.21]),
        (64.7, 73, [22.63, 22.48, 22.62, 22.69, 21.18, 20.28]), (81.3, 89, [22.55, 22.38, 22.45, 22.53, 20.9, 20.74])]
HIGH = .9                                   # a platform above its bed
# People walk on the simple file. The viewer cuts its walls into level strips, so the top of a long wall that slopes can be
# missing, and a rise of .5 to .6 m neither stops people nor lets them step up. There the sides and the ends of the platforms
# and the beds rise this much above them.
LIP = .35
# The cleared ground where platforms 17 and 18 were: heights at four lines from the outline to the wall. North of OPEN the map
# has a service road under the deck, up to 3 m lower, so there its own ground stays in view.
OPEN = 150
CLEARED = [(57, 24.05, 23.85, 23.9, 24.05), (75, 24.1, 23.6, 23, 23), (105, 24.25, 23.6, 22.9, 22.85), (140, 24.3, 23.6, 22.9, 22.8),
           (165, 24.2, 23.4, 22.55, 22.35), (190, 22.9, 22.3, 22.2, 22.35), (240, 22.4, 22.0, 21.9, 21.75), (262, 21.6, 21.4, 21.2, 21.05),
           (END, 20.1, 20.05, 20.1, 20.1)]
# The large block on the deck. Its west side steps out at l = 248.
BLOCK = [(-35.7, 171.5), (96.3, 171.5), (96.3, 293.2), (-41, 293.2), (-41, 248), (-35.7, 248)]
TOP = 38.15
# The ramp: its west and its east edge, and the height. The survey has 29.9 on top and 25.2 at the foot.
RAMP = [((79.8, 293.2), (109.4, 294.1), 29.95), ((86.5, 305), (103.1, 305), 29.95), ((89.8, 312), (99.5, 311.2), 29.95),
        ((84.3, 320), (92.2, 325.4), 29.9), ((81.9, 323.6), (89.7, 328.9), 29.9), ((67.4, 344.9), (74.6, 349.8), 27.94),
        ((49.3, 371.5), (55.6, 376.2), 25.6), ((42.9, 380.9), (49.2, 385.2), 25.3)]


def at(c, l, z):
    e, n = CORNER + c * ACROSS + l * ALONG
    return np.array([e, z - LEVEL, -n])


def way(c, l, z=0):
    e, n = c * ACROSS + l * ALONG
    return np.array([e, z, -n])


UP, DOWN, RIGHT, LEFT, IN, OUT = way(0, 0, 1), way(0, 0, -1), way(1, 0), way(-1, 0), way(0, 1), way(0, -1)


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def strip(m, name, left, right, look):
    """A ribbon between two rows of points."""
    for a, b, c, d in zip(left, right, right[1:], left[1:]):
        quad(m, name, a, b, c, d, look)


def flat(m, name, c0, c1, l0, l1, z, look=UP):
    quad(m, name, at(c0, l0, z), at(c1, l0, z), at(c1, l1, z), at(c0, l1, z), look)


def plate(m, name, shape, z, look=UP):
    """A flat face of any shape."""
    for t in s.get_parts(s.constrained_delaunay_triangles(shape)):
        f = np.array([at(*p, z) for p in list(t.exterior.coords)[:3]])
        m.add(name, [f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), look) > 0 else f[::-1]])


def side(m, name, l, c0, c1, z0, z1, look=OUT):
    """An upright face across the station."""
    quad(m, name, at(c0, l, z0), at(c1, l, z0), at(c1, l, z1), at(c0, l, z1), look)


def long(m, name, c, l0, l1, z0, z1, look):
    """An upright face along the station."""
    quad(m, name, at(c, l0, z0), at(c, l1, z0), at(c, l1, z1), at(c, l0, z1), look)


BOTTOM, LID, SOUTH, E_SIDE, NORTH, W_SIDE = range(6)


def box(m, name, c0, c1, l0, l1, z0, z1, skip=(), top=None):
    """top is the material of the upper face."""
    m.hexa(name, [at(c, l, z) for z in (z0, z1) for c, l in ((c0, l0), (c1, l0), (c1, l1), (c0, l1))], (*skip, LID) if top else skip)
    if top:
        flat(m, top, c0, c1, l0, l1, z1)


class Wall:
    """One side of the building: q along it, z up and d out of it."""
    def __init__(self, m, place, look):
        self.m, self.place, self.look = m, place, look

    def face(self, name, q0, q1, z0, z1, d=0):
        quad(self.m, name, *(at(*self.place(q, d), z) for q, z in ((q0, z0), (q1, z0), (q1, z1), (q0, z1))), self.look)

    def box(self, name, q0, q1, z0, z1, d0, d1, skip=(4,)):
        """Faces: 0 below, 1 above, 2 front, 3 and 5 the ends, 4 back."""
        self.m.hexa(name, [at(*self.place(q, d), z) for z in (z0, z1) for q, d in ((q0, d1), (q1, d1), (q1, d0), (q0, d0))], skip)


# The front and the wings.
SPLINTERS = np.random.default_rng(4)


def grid(q0, q1, first):
    """The lines of the piers between two ends."""
    k = np.arange(np.ceil((q0 - first) / BAY + .15), (q1 - first) / BAY - .15)
    return [q0, *(first + k * BAY), q1]


def upper_floor(w, q0, q1, first, detail, art=False, d=.5):
    """The band of dark glass between two black bands, with a stone pier at each line."""
    w.face(BLACK if art else GLASS, q0, q1, 28.8, 31.25)
    w.box(BLACK, q0, q1, 31.25, WING + .12, 0, d)
    lines = grid(q0, q1, first)
    if not detail:
        for q in lines[1:-1] if art else ():
            w.face(DECK, q - .42, q + .42, 28.75, 32.35, .85)
        return
    for q in lines[1:-1]:
        w.box(DECK, q - .42, q + .42, 28.75, 32.35, 0, .85)
    for n, (a, b) in enumerate(zip(lines, lines[1:])):
        count = max(1, round((b - a) / (BAY / 3)))
        for k in range(1, count):
            x = a + (b - a) * k / count
            w.box(ROOF, x - .05, x + .05, 28.8, 31.25, 0, .1, (0, 1, 4))
        w.box(BLACK, a, b, 28.8, 28.95, 0, .3, (0, 3, 4, 5))
        if art and b - a > 4:
            # The film on the glass shows large grey splinters. Each starts at a low or a high corner.
            for k in range(3):
                p0, p1, p2, tip = SPLINTERS.random(4)
                left, wide = a + .55 + k * (b - a - 1) / 3, (b - a - 1) / 3 - .1
                y0, y1 = (28.97, 31.23) if (n + k) % 3 else (31.23, 28.97)
                f = np.array([at(*w.place(q, .06), y) for q, y in ((left + wide * p0 * .4, y0), (left + wide * (.5 + p1 * .5), y0),
                                                                   (left + wide * p2, y0 + (y1 - y0) * (.45 + .55 * tip)))])
                w.m.add(DECK if k != 1 else ROOF, [f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), w.look) > 0 else f[::-1]])
    # The rail on the roof.
    w.box(ROOF, q0, q1, 33.55, 33.65, .1, .2, (3, 5))
    for q in lines[1:-1]:
        w.box(ROOF, q - .05, q + .05, WING, 33.55, .1, .2, (0, 1))


def ground_floor(w, q0, q1, first, detail, low):
    """Shops between black piers, below a black band."""
    w.face(BLACK, q0, q1, DEPTH, low)
    w.face(GLASS, q0, q1, low, 27.45)
    w.box(BLACK, q0, q1, 27.45, 28.8, 0, .5)
    if not detail:
        return
    lines = grid(q0, q1, first)
    for q in lines[1:-1]:
        w.box(BLACK, q - .55, q + .55, DEPTH, 27.45, 0, .5, (0, 1, 4))
    for n, (a, b) in enumerate(zip(lines, lines[1:])):
        w.box(BALLAST if n % 3 == 1 else BLACK, a + .5, b - .5, 26.8, 27.45, 0, .3, (1, 4))
        for k in (1, 2):
            x = a + (b - a) * k / 3
            w.box(BLACK, x - .06, x + .06, low, 26.8, 0, .12, (0, 1, 4))
        w.box(BLACK, a + .5, b - .5, low, low + .35, 0, .2, (0, 3, 4, 5))


def front(m, detail):
    south = Wall(m, lambda q, d: (q, FRONT - d), OUT)
    # The wings to the left and to the right, and their short sides.
    for q0, q1, low in ((WEST, H0, 24.75), (H1, EAST, 24.6)):
        ground_floor(south, q0, q1, H0, detail, low)
    upper_floor(south, WEST, EAST, H0, detail, True)
    for c, look, sign, low in ((WEST, LEFT, -1, 24.75), (EAST, RIGHT, 1, 24.0)):
        w = Wall(m, lambda q, d: (c + sign * d, q), look)
        ground_floor(w, FRONT, BACK, FRONT, detail, low)
        upper_floor(w, FRONT, BACK, FRONT, detail)
    # The terrace over the shops, with its ceiling.
    c0, c1, l0 = CANOPY
    # E529611.361 N182649.183 projected onto ACROSS. The Tube supplies the two bays and their centre pier.
    left, right = 64.224 - 5.8, 64.224 + 5.8
    for a, b, base in ((c0, left, 27.5), (left, right, 27.6), (right, c1, 27.5)):
        box(m, BLACK, a, b, l0, FRONT, base, 28.75, (NORTH, E_SIDE, W_SIDE), DECK)
    for c, look in ((c0, LEFT), (c1, RIGHT)):
        long(m, BLACK, c, l0, FRONT, 27.5, 28.75, look)
    for a, b in ((H0, left), (right, H1)):
        side(m, BLACK, FRONT, a, b, 27.45, 28.8)
    side(m, BLACK, FRONT, left, right, 27.6, 28.8)
    lines = [H0 + BAY * k for k in range(13)]
    shops = lines[3], lines[9]
    if detail:
        for c in lines:
            c = np.clip(c, c0 + .45, c1 - .45)
            if left < c < right:
                continue
            box(m, BLACK, c - .45, c + .45, l0 + .1, l0 + 1.4, DEPTH, 27.5, (BOTTOM, LID))
        for a, b in zip(lines, lines[1:]):
            # Lamps in the ceiling.
            for x in (.25, .75):
                for l in (-10.1, -8):
                    c = a + (b - a) * x
                    if c < c1 - .3 and not shops[0] < c < shops[1]:
                        flat(m, PALE, c - .2, c + .2, l - .2, l + .2, 27.46, DOWN)
        for k in range(1, 23):
            c = c0 + (c1 - c0) * k / 23
            box(m, DECK, c - .03, c + .03, l0 - .04, l0, 27.65 if left < c < right else 27.55, 28.7, (NORTH,))
    # The shops stand forward, almost to the edge.
    front_l = l0 + 1.1
    for a, b in ((shops[0], left), (right, shops[1])):
        side(m, BLACK, front_l, a, b, DEPTH, 24.75)
        side(m, GLASS, front_l, a, b, 24.75, 27.5)
    for c, look in ((left, RIGHT), (right, LEFT)):
        long(m, BLACK, c, l0, FRONT, 27.5, 27.6, look)
        long(m, BLACK, c, front_l, FRONT, DEPTH, 27.5, look)
    for a, b in ((left - .24, left), (right, right + .24)):
        box(m, BLACK, a, b, l0, front_l, DEPTH, 27.5, (BOTTOM, LID, NORTH))
    side(m, PALE, l0 - .01, left, right, 27.6, 27.71)
    for c, look in zip(shops, (LEFT, RIGHT)):
        long(m, BLACK, c, front_l, -5.8, DEPTH, 27.5, look)
    if detail:
        w = Wall(m, lambda q, d: (q, front_l - d), OUT)
        for n, (a, b) in enumerate(zip(lines[3:9], lines[4:10])):
            if a >= left:
                continue
            b = min(b, left)
            w.box((BALLAST, PALE, PALE, BALLAST, BLACK, BALLAST)[n], a + .55, b - .55, 26.75, 27.5, 0, .2, (1, 4))
            for x in (.33, .5, .67):
                q = a + (b - a) * x
                w.box(BLACK, q - .06, q + .06, 24.7, 26.75, 0, .12, (0, 1, 4))
            w.box(BLACK, a + .5, b - .5, 24.5, 25, 0, .15, (0, 3, 4, 5))
    # The two groups of doors stand back. The way between them and the hall has a low ceiling.
    for a, b in ((H0, shops[0]), (shops[1], H1)):
        flat(m, BLACK, a, b, FRONT, S0, 27.6, DOWN)
        flat(m, FLOOR, a, b, FRONT, S0, FLOOR_Z)
        quad(m, FLOOR, at(a, FRONT - 1.4, 24.6), at(b, FRONT - 1.4, 24.6), at(b, FRONT, FLOOR_Z), at(a, FRONT, FLOOR_Z), UP)
        side(m, FLOOR, FRONT - 1.4, a, b, DEPTH, 24.6)
        for look, l in ((OUT, -5.9), (IN, -5.6)):
            side(m, PALE, l, a, b, 27.05, 27.6, look)
        flat(m, BLACK, a, b, -5.9, -5.6, 27.05, DOWN)
        for k, c in enumerate(np.linspace(a, b, 4)):
            c = np.clip(c, a + .6, b - .6)
            box(m, BLACK, c - .6, c + .6, -6.2, -5.4, FLOOR_Z, 27.6, (BOTTOM, LID))
            if detail:
                long(m, BLACK, np.clip(c, a + .1, b - .1), -5.4, S0, FLOOR_Z, 27.6, RIGHT if k < 2 else LEFT)
        for c, look in ((a, RIGHT), (b, LEFT)):
            long(m, BLACK, c, FRONT, S0, FLOOR_Z, 27.6, look)


def hall(m, detail):
    """The high hall: black boards over a band of glass outside, and beams with deep coffers inside."""
    top = 37.45
    sides = [(Wall(m, lambda q, d: (q, S0 - d), OUT), Wall(m, lambda q, d: (q, S0 + d), IN), H0, H1),
             (Wall(m, lambda q, d: (q, S1 + d), IN), Wall(m, lambda q, d: (q, S1 - d), OUT), H0, H1),
             (Wall(m, lambda q, d: (H0 - d, q), LEFT), Wall(m, lambda q, d: (H0 + d, q), RIGHT), S0, S1),
             (Wall(m, lambda q, d: (H1 + d, q), RIGHT), Wall(m, lambda q, d: (H1 - d, q), LEFT), S0, S1)]
    for n, (outer, inner, q0, q1) in enumerate(sides):
        outer.face(GLASS, q0, q1, WING if n != 1 else 32.4, 35)
        inner.face(GLASS, q0, q1, 32.7, 35, .15)
        inner.face(CONCRETE, q0, q1, 35, 36.7, .15)
        grow = .35 if n < 2 else 0
        outer.box(BLACK, q0 - grow, q1 + grow, 35, top, 0, .35)
        if n == 1:
            outer.face(BLACK, q0, q1, 28.9, 32.4)
        if detail:
            count = round((q1 - q0) / (BAY / 2))
            for k in range(1, count):
                q = q0 + (q1 - q0) * k / count
                outer.box(BLACK, q - .05, q + .05, 32.4, 35, 0, .12, (0, 1, 4))
                if k % 2 == 0:
                    inner.box(BLACK, q - .12, q + .12, 32.7, 35, .15, .35, (0, 1, 4))
            if n == 0:
                # Vents in the glass, and the joints of the boards.
                for q in (43.5, 77.5):
                    outer.box(BLACK, q, q + 2.7, WING, 34.9, 0, .1, (0, 4))
                for q in (H0 + 34, H0 + 17, H0 + 51):
                    outer.box(ROOF, q - .04, q + .04, 35.05, top, .35, .39, (0, 1, 4))
    flat(m, DECK, H0 - .35, H1 + .35, S0 - .35, S1 + .35, top)
    # The walls inside: white below, a gallery with windows above.
    for c, look, sign in ((H0, RIGHT, 1), (H1, LEFT, -1)):
        long(m, PALE, c, S0, S1, DEPTH, 29.4, look)
        long(m, GLASS, c, S0, S1, 29.4, 32, look)
        long(m, CONCRETE, c, S0, S1, 32, 32.7, look)
        if detail:
            for l0 in np.arange(1, 36, 7.4):
                long(m, BLACK, c + .06 * sign, l0, l0 + 6, FLOOR_Z, 27.6, look)
            for l in np.linspace(S0, S1, 16)[1:-1]:
                box(m, PALE, *sorted((c, c + .15 * sign)), l - .06, l + .06, 29.4, 32, (BOTTOM, LID))
            box(m, PALE, *sorted((c, c + .8 * sign)), S0, S1, 28, 29.1, (NORTH, SOUTH))
    side(m, CONCRETE, S0 + .02, H0, H1, 27.6, 32.7, IN)
    a, b = H0 + 3 * BAY, H0 + 9 * BAY
    side(m, PALE, S0 + .02, a, b, FLOOR_Z, 27.6, IN)
    # The board with the departures and the signs below it. The way to the platforms is under them.
    side(m, CONCRETE, S1 - .1, H0, H1, 28.0, 32.7, OUT)
    if detail:
        box(m, BLACK, 24, H1 - 4, S1 - .9, S1 - .1, 28.75, 32.3, (NORTH,))
        box(m, PALE, H0, H1, S1 - .7, S1 - .1, 28.0, 28.6, (NORTH, E_SIDE, W_SIDE))
        for k in range(6):
            c = a + (b - a) * (k + .5) / 6
            side(m, BLACK, S0 + .08, c - 2.3, c + 2.3, FLOOR_Z, 27.2, IN)
    # The ceiling. Each beam is wide at the top and narrow below.
    flat(m, CONCRETE, H0, H1, S0, S1, 36.7, DOWN)
    if detail:
        shape = [(-1.6, 36.7), (-.75, 36.25), (-.4, 35.3), (.4, 35.3), (.75, 36.25), (1.6, 36.7)]
        for k in range(1, 12):
            c = H0 + BAY * k
            for (x0, z0), (x1, z1) in zip(shape, shape[1:]):
                n = way(z1 - z0, 0, -(x1 - x0))
                quad(m, CONCRETE, at(c + x0, S0, z0), at(c + x1, S0, z1), at(c + x1, S1, z1), at(c + x0, S1, z0), n)
        for l, d, look in ((S0, 1, IN), (S1, -1, OUT)):
            for (x0, z0), (x1, z1) in zip([(.15, 35.3), (.9, 36), (2.2, 36.7)], [(.9, 36), (2.2, 36.7)]):
                quad(m, CONCRETE, at(H0, l + d * x0, z0), at(H1, l + d * x0, z0), at(H1, l + d * x1, z1), at(H0, l + d * x1, z1), look + DOWN)
        for k in range(12):
            for l in (4, 13.5, 23, 32.5):
                c = H0 + BAY * (k + .5)
                flat(m, PALE, c - .3, c + .3, l - .3, l + .3, 36.65, DOWN)
        # The rooflights, as the survey and photo 06 show them.
        for k in range(12):
            for l in (2.7, 8.5, 14.3, 23, 28.8, 34.4):
                c = H0 + BAY * (k + .5)
                box(m, CONCRETE, c - .5, c + .5, l - .5, l + .5, top, top + .4, (BOTTOM,))
        box(m, BLACK, 54.1, 54.5, S0, S1, top, top + .15, (BOTTOM,))
        for c in (H0 + .1, H1 - .2):
            box(m, BLACK, c, c + .1, S0, S1, top, top + .25, (BOTTOM,))


def barrel(m, c, l0, l1, z, half=.75, rise=.45):
    """A long rooflight with a round top."""
    line = [(-half, 0), (-half * .55, rise), (half * .55, rise), (half, 0)]
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        quad(m, GLASS, at(c + x0, l0, z + z0), at(c + x1, l0, z + z1), at(c + x1, l1, z + z1), at(c + x0, l1, z + z0), way(z0 - z1, 0, x1 - x0))
    for l, look in ((l0, OUT), (l1, IN)):
        quad(m, GLASS, *(at(c + x, l, z + y) for x, y in line), look)


def roofs(m, detail):
    """The roofs of the wings, the ribbed roof over the concourse and the strips over the platforms."""
    west = s.box(WEST, FRONT, H0, BACK)
    if detail:
        # A well in the roof of the west wing.
        well = s.box(-50, 18.5, -38, 24.3)
        west = west.difference(well)
        plate(m, BLACK, well, 29.2)
        for l, look in ((18.5, IN), (24.3, OUT)):
            side(m, BLACK, l, -50, -38, 29.2, WING, look)
        for c, look in ((-50, RIGHT), (-38, LEFT)):
            long(m, BLACK, c, 18.5, 24.3, 29.2, WING, look)
    plate(m, DECK, west, WING)
    flat(m, DECK, H0, H1, FRONT, S0, WING)
    flat(m, DECK, H1, EAST, FRONT, BACK, WING)
    for c0, c1 in ((WEST, H0), (H1, EAST)):
        side(m, BLACK, BACK, c0, c1, 28.8, WING, IN)
    side(m, BLACK, BACK, WEST, -40, DEPTH, 28.8, IN)
    # Rooms for machines on the roof.
    for c0, c1, l0, l1 in ((-34.3, -6.5, 10.5, 25.7), (98, 125.4, 11.5, 27)):
        box(m, BLACK, c0, c1, l0, l1, WING, 37.9, (BOTTOM,), DECK)
    box(m, ROOF, 43.3, 48, 43, 52.6, 28.9, 35.8, (BOTTOM,))
    if detail:
        box(m, ROOF, -12.8, -7, 27.8, 33.6, WING, 35.6, (BOTTOM,))
        box(m, ROOF, -16.5, -13.2, 18, 21, 37.9, 38.9, (BOTTOM,))
        for z in (30, 31.4, 32.8, 34.2):
            box(m, BLACK, 43.25, 48.05, 42.95, 52.65, z, z + .3, (BOTTOM, LID))
        for z0, z1, l0, l1 in ((33.2, 34.4, 28, 60), (29.3, 35.2, 58.5, 65)):
            box(m, ROOF, 112.3, 117.5 if l0 > 50 else 114, l0, l1, z0, z1)
        for l in (42, 48, 54):
            box(m, ROOF, 112.6, 112.9, l, l + .3, 29, 33.2, (BOTTOM, LID))
        for c0, c1, l0, l1 in ((-5, 18, 5.5, 6.7), (-5, 2, 16.3, 17.3), (-5, 18, 25.8, 26.6), (99, 106, 4.5, 6), (113, 122, 7, 8.2), (92, 94.5, 22, 25)):
            box(m, ROOF, c0, c1, l0, l1, WING, WING + .8, (BOTTOM,))
    # The low roof. It rises a little to the north.
    for c0, c1, l0, l1, z0, z1 in ((-40, EAST, BACK, 47, 28.9, 29.15), (SIDE, EAST, 47, 53, 29.15, LOW), (SIDE, EAST, 53, RIDGES, LOW, LOW)):
        quad(m, ROOF, at(c0, l0, z0), at(c1, l0, z0), at(c1, l1, z1), at(c0, l1, z1), UP)
    long(m, CONCRETE, -40, BACK, 47, DEPTH, 29.1, LEFT)
    side(m, CONCRETE, 47, -40, SIDE, DEPTH, 29.15, IN)
    long(m, CONCRETE, SIDE, 47, YARD, DEPTH, 29.45, LEFT)
    for c in (-31, -25, -18.5, -2, 5.5, 11.7, 17.5, 24, 34, 39.5, 50.8, 56, 66, 72.4, 78.5, 85, 91.5, 102, 106, 124, 131):
        if not detail:
            flat(m, GLASS, c - .7, c + .7, 53.5, 93.5, LOW + .35)
            continue
        for l0, l1 in ((53.5, 71.5), (74.5, 93.5)):
            barrel(m, c, l0, l1, LOW)
    if detail:
        box(m, DECK, SIDE, EAST, 72.8, 73.1, LOW, LOW + .12, (BOTTOM,))
        box(m, CONCRETE, SIDE, EAST, RIDGES - .8, RIDGES, LOW, LOW + .4, (BOTTOM,))
        box(m, CONCRETE, SIDE, SIDE + .4, 47, RIDGES, LOW - .2, LOW + .45, (BOTTOM,))
    # The strips. One of them starts later than the others.
    pieces = [(c0, c1, RIDGES, YARD, z, t) for c0, c1, z, t in STRIPS if c0 != 40.5]
    pieces += [(40.5, 49.2, RIDGES, 113, 25.6, .25), (40.5, 49.2, 113, YARD, 27.3, .35)]
    side(m, CONCRETE, 113, 40.5, 49.2, 25.35, 27.3)
    side(m, CONCRETE, 113, 40.5, 49.2, 25.35, 26.95, IN)
    for c0, c1, l0, l1, z, t in pieces:
        flat(m, ROOF if z > 26 else DECK, c0, c1, l0, l1, z)
        if c0 < INNER:
            flat(m, CONCRETE, c0, c1, l0, l1, z - t, DOWN)
        if z < 29:
            side(m, CONCRETE, RIDGES, c0, c1, z, LOW, IN)
        if c0 < INNER:
            side(m, CONCRETE, RIDGES, c0, c1, z - t, CEILING)
            side(m, CONCRETE, YARD, c0, c1, z - t, SOFFIT if z < 29 else 29.4, IN)
        side(m, CONCRETE, YARD, c0, c1, z, UPPER)
        # Dark vents and domes along the higher strips.
        if detail and 27 < z < 28:
            for l in np.arange(l0 + 5, l1 - 3, 8.2):
                for x in (.27, .73):
                    c = c0 + (c1 - c0) * x
                    box(m, GLASS, c - .5, c + .5, l - .6, l + .6, z, z + .3, (BOTTOM,))
            c = (c0 + c1) / 2
            box(m, DECK, c - .3, c + .3, l0 + 1, l1 - 1, z, z + .25, (BOTTOM,))
    for (_, c, z0, t0), (_, _, z1, t1) in zip(STRIPS, STRIPS[1:]):
        for a, b, x, y in ((z0, z1, RIDGES, YARD), (z0 - t0, z1 - t1, RIDGES, YARD)):
            look = (RIGHT if a > b else LEFT) if a == z0 else (LEFT if a > b else RIGHT)
            long(m, CONCRETE, c, x, y, min(a, b), max(a, b), look)
    if detail:
        for c in (-31.7, -25, -19):
            for l0 in (100, 124, 148):
                barrel(m, c, l0, l0 + 20, 29.45)
        for c in (104, 111, 118, 125, 131):
            for l0 in (100, 124, 148):
                barrel(m, c, l0, l0 + 20, 29.45)


def street_side(m, detail):
    """The long wall in Eversholt Street."""
    w = Wall(m, lambda q, d: (EAST + d, q), RIGHT)
    w.face(DECK, BACK, 294, DEPTH, 28.2)
    w.box(CONCRETE, BACK, 294, 28.2, 30.4, 0, .3)
    long(m, CONCRETE, EAST, BACK, YARD, LOW, 30.4, LEFT)
    if detail:
        lines = grid(BACK, 294, BACK)
        for n, (a, b) in enumerate(zip(lines, lines[1:])):
            w.box(CONCRETE, a, a + .6, DEPTH, 28.2, 0, .3, (0, 1, 4))
            w.box(CONCRETE, a + .6, b, 25, 25.4, 0, .15, (3, 4, 5))
            if n % 4 == 1:
                w.box(BLACK, a + 1.4, b - .8, 21, 24.6, 0, .1, (0, 4))
            else:
                w.box(BLACK, a + 1.4, b - .8, 26, 27.6, 0, .1, (4,))
    # A tower for stairs stands in it.
    box(m, BLACK, 130, EAST + .3, 230, 238.6, DEPTH, 36.9, (BOTTOM,), DECK)


def edge(l):
    """The outline on the west side."""
    return np.interp(l, [57, 170.4, 293], [-57, -60.9, -59.9])


def deck(m, detail):
    """The parcels deck over the platforms, with the large block and the lower buildings beside it."""
    ls = [YARD, 230, END]
    strip(m, DECK, [at(edge(l), l, UPPER) for l in ls], [at(-35, l, UPPER) for l in ls], UP)
    flat(m, DECK, 96, EAST, YARD, 293.3, UPPER)
    strip(m, CONCRETE, [at(edge(l), l, SOFFIT) for l in ls], [at(INNER, l, SOFFIT) for l in ls], DOWN)
    if detail:
        for l in np.arange(YARD + 3, END, 11.3):
            box(m, CONCRETE, edge(l) + .3, INNER, l - .35, l + .35, 28.1, SOFFIT, (LID, E_SIDE))
    # Its edges have a parapet.
    for z0, z1, d, look in ((SOFFIT, 31, 0, LEFT), (UPPER, 31, .3, RIGHT)):
        strip(m, CONCRETE, [at(edge(l) + d, l, z0) for l in ls], [at(edge(l) + d, l, z1) for l in ls], look)
    strip(m, CONCRETE, [at(edge(l), l, 31) for l in ls], [at(edge(l) + .3, l, 31) for l in ls], UP)
    box(m, CONCRETE, edge(YARD), SIDE, YARD, YARD + .3, SOFFIT, 31)
    box(m, CONCRETE, edge(END), -41, END - .3, END, SOFFIT, 31)
    side(m, CONCRETE, END, -41, 79.8, SOFFIT, UPPER, IN)
    side(m, CONCRETE, 294, 109.4, EAST, DEPTH, UPPER + .45, IN)
    side(m, CONCRETE, 293.9, 109.4, EAST, UPPER, UPPER + .45)
    flat(m, CONCRETE, 109.4, EAST, 293.3, 294, UPPER + .45)
    # The block.
    ring = s.Polygon(BLOCK)
    plate(m, ROOF, ring, TOP)
    for (c0, l0), (c1, l1) in zip(BLOCK, BLOCK[1:] + BLOCK[:1]):
        look = way(l1 - l0, c0 - c1)
        look = look / np.linalg.norm(look)
        for name, z0, z1, d in ((BLACK, UPPER, 31.4, 0), (ROOF, 31.4, 37.5, .1), (CONCRETE, 37.5, TOP + .3, .2)):
            quad(m, name, *(at(c, l, z) + d * look for c, l, z in ((c0, l0, z0), (c1, l1, z0), (c1, l1, z1), (c0, l0, z1))), look)
        if detail:
            n = round(np.hypot(c1 - c0, l1 - l0) / 5.5)
            for k in range(1, n):
                c, l = c0 + (c1 - c0) * k / n, l0 + (l1 - l0) * k / n
                a = way(c1 - c0, l1 - l0) / np.hypot(c1 - c0, l1 - l0) * .12
                p, q = at(c, l, UPPER) + .17 * look, at(c, l, 37.5) + .17 * look
                quad(m, DECK, p - a, p + a, q + a, q - a, look)
    if detail:
        inner = ring.buffer(-.5, join_style="mitre")
        plate(m, CONCRETE, ring.difference(inner), TOP + .3)
    else:
        for k in range(20):
            for l0, l1 in ((185, 224), (230, 279)):
                flat(m, GLASS, -27.8 + 5.5 * k, -26.8 + 5.5 * k, l0, l1, TOP + .35)
    if detail:
        for k in range(20):
            for l0, l1 in ((185, 191.5), (196, 212.5), (218, 224), (230, 245.5), (251.5, 268), (273.5, 279)):
                barrel(m, -27.3 + 5.5 * k, l0, l1, TOP, .7, .4)
    # The offices along the street, and smaller buildings.
    box(m, BLACK, 116.3, 133.3, 174, 293, UPPER, 33.9, (BOTTOM,), DECK)
    box(m, ROOF, 97, 103.6, 206, 234, UPPER, 32.6, (BOTTOM,))
    box(m, CONCRETE, 96.3, 116.3, 171.5, 175.6, UPPER, 33.7, (BOTTOM,))
    box(m, CONCRETE, 111, 116.3, 175.6, 187, UPPER, 33, (BOTTOM,))
    for c, look, sign in ((116.3, LEFT, -1), (133.3, RIGHT, 1)):
        long(m, GLASS, c + .06 * sign, 187.5 if sign < 0 else 175, 292, 31.1, 33, look)
        if detail:
            for l in np.arange(190.2 if sign < 0 else 177.7, 291, 2.8):
                box(m, DECK, *sorted((c, c + .16 * sign)), l - .15, l + .15, 31.1, 33, (BOTTOM, LID, E_SIDE if sign < 0 else W_SIDE))


def bed(k, l):
    return np.interp(l, AT, BEDS[k][2])


def platforms():
    """Each platform: its edges, and the beds beside it."""
    edges = [SIDE, *(x for a, b, _ in BEDS for x in (a, b)), INNER]
    return [(edges[2 * k], edges[2 * k + 1], max(k - 1, 0), min(k, len(BEDS) - 1)) for k in range(len(BEDS) + 1)]


def tracks(m, detail):
    """The floor of the concourse, the ramps to the platforms, the platforms and the beds."""
    lip = 0 if detail else LIP * UP
    flat(m, FLOOR, H0, H1, S0, S1, FLOOR_Z)
    flat(m, FLOOR, SIDE, INNER, S1, GATES, FLOOR_Z)
    flat(m, CONCRETE, SIDE, INNER, S1 - .1, RIDGES, CEILING, DOWN)
    for c0, c1 in ((SIDE, H0), (H1, INNER)):
        side(m, PALE, S1, c0, c1, DEPTH, CEILING, IN)
    side(m, CONCRETE, S1, H0, H1, 28, CEILING, IN)
    for c, look in ((SIDE, RIGHT), (INNER, LEFT)):
        long(m, PALE, c, S1, GATES, DEPTH, CEILING, look)
        long(m, CONCRETE, c, GATES, END if c > 0 else YARD, 19.5, SOFFIT, look)
    if detail:
        for c in np.arange(H0 + 3 * BAY, H1 - 1, 3 * BAY):
            box(m, BLACK, c - .45, c + .45, S1 - .5, S1 + .4, FLOOR_Z, 28, (BOTTOM, LID))
        for c in np.arange(SIDE + 6, INNER, 11.3):
            for l in (48, 55):
                flat(m, PALE, c - .9, c + .9, l - .25, l + .25, CEILING - .04, DOWN)
    # A white wall with a gate to each platform.
    last = SIDE
    for a, b, i, j in platforms():
        gate = a + .7, b - .7
        side(m, PALE, GATES, last, gate[0], FLOOR_Z, CEILING)
        side(m, PALE, GATES, *gate, 27.4, CEILING)
        last = gate[1]
        head = [at(a, GATES, FLOOR_Z), at(b, GATES, FLOOR_Z), at(b, STOP, bed(j, STOP) + HIGH), at(a, STOP, bed(i, STOP) + HIGH)]
        quad(m, FLOOR, *head, UP)
        for c, look in ((a, RIGHT), (b, LEFT)):
            if c not in (SIDE, INNER):
                long(m, PALE, c, GATES, STOP, 22, CEILING, look)
        if detail:
            box(m, BLACK, gate[0], gate[1], GATES - .12, GATES, 27.4, 27.9, (NORTH,))
            for x in np.arange(gate[0] + 1.2, gate[1] - .6, 1.2):
                box(m, ROOF, x - .12, x + .12, GATES + .8, GATES + 2.4, 24.6, 25.8, (BOTTOM,))
    side(m, PALE, GATES, last, INNER, FLOOR_Z, CEILING)
    for a, b, i, j in platforms():
        left, right = ([at(c, l, bed(k, l) + HIGH) for l in AT] for c, k in ((a, i), (b, j)))
        strip(m, FLOOR, left, right, UP)
        quad(m, BLACK, at(a, END, DEPTH), at(b, END, DEPTH), right[-1] + lip, left[-1] + lip, IN)
        if detail:
            for row, c, look in ((left, a, RIGHT), (right, b, LEFT)):
                if c not in (SIDE, INNER):
                    lift = .02 * UP
                    strip(m, PALE, [p + lift for p in row], [p + .35 * look + lift for p in row], UP)
            c = (a + b) / 2
            for l in np.arange(STOP + 6, END, 11.3 if b - a > 5 else 22.6):
                z = (bed(i, l) + bed(j, l)) / 2 + HIGH
                roof = SOFFIT if l > YARD else next(z1 - t for c0, c1, z1, t in STRIPS if c0 <= c < c1)
                roof = 25.35 if 40.5 < c < 49.2 and l < 113 else roof
                box(m, CONCRETE, c - .35, c + .35, l - .35, l + .35, z - .1, roof, (BOTTOM, LID))
        else:
            c = (a + b) / 2
            box(m, CONCRETE, c - .5, c + .5, END - 6, END - 5, 20.5, SOFFIT, (BOTTOM, LID))
    for k, (a, b, _) in enumerate(BEDS):
        left, right = ([at(c, l, bed(k, l)) for l in AT] for c in (a, b))
        strip(m, BALLAST, left, right, UP)
        for row, look in ((left, RIGHT), (right, LEFT)):
            strip(m, BLACK, row, [p + HIGH * UP + lip for p in row], look)
        side(m, BLACK, STOP, a, b, 22, 26, IN)
        quad(m, BALLAST, at(a, END, DEPTH), at(b, END, DEPTH), right[-1] + lip, left[-1] + lip, IN)
        if detail:
            for q in (a + 1.75, b - 1.75):
                for d in (-.72, .72):
                    for look, x0, x1, z0, z1 in ((UP, -.06, .06, .16, .16), (LEFT, -.06, -.06, 0, .16), (RIGHT, .06, .06, 0, .16)):
                        strip(m, ROOF, [at(q + d + x0, l, bed(k, l) + z0) for l in AT], [at(q + d + x1, l, bed(k, l) + z1) for l in AT], look)
                z = bed(k, STOP)
                box(m, BLACK, q - 1.1, q + 1.1, STOP + .5, STOP + 1.3, z + .7, z + 1.1)
                for d in (-.72, .72):
                    box(m, BLACK, q + d - .15, q + d + .15, STOP, STOP + 1.2, z, z + .75, (BOTTOM,))


def cleared(m, detail):
    """The strip beside the station where two platforms were. It is open ground now, and runs on below the deck."""
    rows = [[at(edge(l) + (SIDE - edge(l)) * f, l, z) for f, z in zip((0, .33, .66, 1), zs)] for l, *zs in CLEARED]
    foot = lambda p: p * [1, 0, 1] + [0, DEPTH - LEVEL, 0]
    lip = 0 if detail else LIP * UP
    share = (OPEN - 140) / (165 - 140)
    paved = [r for r, (l, *_) in zip(rows, CLEARED) if l < OPEN]
    paved.append([(1 - share) * p + share * q for p, q in zip(paved[-1], rows[len(paved)])])
    for p, q in zip(paved, paved[1:]):
        strip(m, BALLAST, p, q, UP)
    strip(m, CONCRETE, [foot(p) for p in paved[-1]], [p + lip for p in paved[-1]], IN)
    strip(m, CONCRETE, [foot(p) for p in paved[0]], [p + lip for p in paved[0]], OUT)
    # A low wall along the street, and the wall that carries the deck.
    line = [r[0] for r in rows]
    for d, look in ((0, LEFT), (.4, RIGHT)):
        strip(m, CONCRETE, [foot(p) + d * RIGHT for p in line], [p + UP + d * RIGHT for p in line], look)
    strip(m, CONCRETE, [p + UP for p in line], [p + UP + .4 * RIGHT for p in line], UP)
    long(m, CONCRETE, SIDE, YARD, END, DEPTH, SOFFIT, LEFT)
    long(m, CONCRETE, SIDE + .02, YARD, END, 20, SOFFIT, RIGHT)
    for l in np.arange(YARD + .6, END, 12.15 if detail else 60.7):
        for c in (edge(l) + 1, -47.5):
            box(m, CONCRETE, c - .45, c + .45, l - .45, l + .45, 19.8, SOFFIT, (BOTTOM, LID))


def ramp(m, detail):
    """The road from the north up to the deck. Trains leave below its upper end."""
    left, right = ([at(*p[k], p[2]) for p in RAMP] for k in (0, 1))
    strip(m, DECK, left, right, UP)
    foot = lambda p: p * [1, 0, 1] + [0, DEPTH - LEVEL, 0]
    out = way(-.827, -.563)
    # The upper end stands on a wall further in, so that the tracks stay open.
    strip(m, CONCRETE, [p - 1.25 * UP for p in left[:3]], left[:3], LEFT)
    for t in ([(79.8, 293.2), (89.8, 293.2), (86.5, 305)], [(89.8, 293.2), (89.8, 312), (86.5, 305)]):
        f = np.array([at(*p, SOFFIT) for p in t])
        m.add(CONCRETE, [f if np.cross(f[1] - f[0], f[2] - f[0])[1] < 0 else f[::-1]])
    flat(m, CONCRETE, 79.8, 109.4, END, 293.3, SOFFIT, DOWN)
    long(m, CONCRETE, 89.8, END, 312, DEPTH, SOFFIT, LEFT)
    side(m, CONCRETE, END, INNER - 6, INNER, 21, SOFFIT, IN)
    # Nothing is modelled between the platforms and Eversholt Street, so a wall closes it.
    side(m, CONCRETE, END, INNER, EAST, DEPTH, SOFFIT, IN)
    strip(m, CONCRETE, [foot(p) for p in left[2:]], left[2:], out)
    strip(m, CONCRETE, [foot(p) for p in right], right, -out)
    quad(m, CONCRETE, foot(left[-1]), foot(right[-1]), right[-1], left[-1], IN)
    # The edges get broad at the foot. They hide the parapets of the road that the map has here.
    for row, d in ((left, 1), (right, -1)):
        inner = [p - wide * d * out for p, wide in zip(row, (.4, .4, .4, .5, .7, 2.4, 2.1, 2.1))]
        lift = 1.3 * UP
        strip(m, CONCRETE, row, [p + lift for p in row], d * out)
        strip(m, CONCRETE, inner, [p + lift for p in inner], -d * out)
        strip(m, CONCRETE, [p + lift for p in row], [p + lift for p in inner], UP)


def fences(m):
    """Walls below the floors, in the simple file only, where the map draws a road under them: the service road across the
    tracks, the road on the deck, a road beside the concourse and the ramp. The page starts people and cars on roads, and would put them under the floor.
    The walls stand closer than a car is wide, so nothing fits there."""
    def fence(points, tops):
        strip(m, CONCRETE, [p * [1, 0, 1] + [0, DEPTH - LEVEL, 0] for p in points], [p + t * UP for p, t in zip(points, tops)], RIGHT)
    edges = [97.5, INNER, BEDS[7][1], BEDS[7][0], BEDS[6][1]]
    for shift in (-1.9, 0, 1.9, 3.8, 5.7):
        ls = [250 + (97.5 + shift - c) * 1.87 for c in edges]
        for c0, c1, l0, l1, k, high in zip(edges[1:], edges[2:], ls[1:], ls[2:], (7, 7, 6), (HIGH, 0, HIGH)):
            l0, l1 = min(l0, END), min(l1, END)
            if l1 > l0:
                fence([at(c0, l0, bed(k, l0) + high), at(c1, l1, bed(k, l1) + high)], [LIP, LIP])
    for c in (105.3, 107, 108.7):
        fence([at(c, l, UPPER) for l in (174, 228)], [0, 0])
    # The end of the road that goes down beside the concourse.
    for c in (-34.9, -33.4):
        fence([at(c, l, FLOOR_Z) for l in (49, GATES)], [0, 0])
    left, right = ([at(*p[k], p[2]) for p in RAMP] for k in (0, 1))
    for share in (.25, .5, .75):
        line = [p + share * (q - p) for p, q in zip(left[3:], right[3:])]
        fence(line, [LIP] * len(line))


def build(detail):
    m = Model(MATERIALS)
    for part in (front, hall, roofs, street_side, deck, tracks, cleared, ramp):
        part(m, detail)
        print(part.__name__, sum(len(t) for parts in m.tris.values() for t in parts))
    if not detail:
        fences(m)
    return m


here = Path(__file__)
build(True).save(here.with_suffix(".glb"))
build(False).save(here.with_name(here.stem + "-far.glb"))
