"""South Bank Tower: an office tower of 1972 that got new floors on top and became flats in 2015.

Two rounded parts in the southwest and the northeast stand higher than the two square corners between them. Upright fins
run over all sides. OSM gives the plan and the survey the three roof heights. The photo from Waterloo Bridge gives the
floors and the fins: broad stone ones on the old floors and pairs of slim silver ones on the new floors."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

GLASS, PALE, DEEP = "glass", "glass:pale", "glass:deep"
DARK, STONE, SILVER, SCREEN, ROOF = "dark", "stone", "silver", "screen", "roof"
MATERIALS = {GLASS: (0x769C9C, .4, .1), PALE: (0xA9BDB6, .3, .15), DEEP: (0x49686D, .4, .1), DARK: (0x3C3E40, .2, .6),
             STONE: (0xA0978A, 0, .8), SILVER: (0xC2BFB8, .3, .5), SCREEN: (0xCFCBC1, .1, .6), ROOF: (0x9C9B97, 0, .9)}

FOOT = -3
LOW, MIDDLE, HIGH = 140, 147, 151       # the tops of the corners, the southwest part and the northeast part
CHANGE = 95.6                           # up to here the floors of 1972, 3.24 m high. Above it 3.7 m.
LOBBY = 8.12                            # the first floor above the tall ground floor
FLOORS = np.concatenate([np.linspace(LOBBY, CHANGE, 28)[:-1], CHANGE + 3.7 * np.arange(15)])
BACK = .45                              # the glass stands back behind the front of the fins
PITCH = 2.62                            # from one broad fin to the next

SOUTHWEST = [(-16.28, 3.37), (-16, -3.87), (-15.33, -6.72), (-13.31, -10.38), (-10.52, -13.23), (-7.89, -15.04), (-4.35, -15.92), (3.52, -15.77)]
NORTHEAST = [(15.83, -3.55), (15.77, -.5), (15.74, 5.53), (14.58, 9.04), (12.08, 12.27), (8.68, 15.37), (5.84, 16.26), (-3.62, 16.24)]
SOUTHEAST = [(3.52, -13.81), (14.12, -13.76), (14.08, -3.55)]
NORTHWEST = [(-3.6, 13.94), (-14.57, 13.82), (-14.35, 3.43)]
# The two high parts with the lines where they rise above the corners.
SW_ROOF = [*SOUTHWEST, (3.41, -3.68), (-.78, -3.71), (-3.61, -.77), (-3.58, 3.66)]
NE_ROOF = [*NORTHEAST, (-3.58, 3.66), (-3.61, -.77), (-.78, -3.71), (3.41, -3.68)]


def rounded(points, times=2):
    """Cut the corners of a line. Its ends stay."""
    p = np.array(points, float)
    for _ in range(times):
        a, b = p[:-1], p[1:]
        q = np.empty((2 * len(a), 2))
        q[::2], q[1::2] = a * .75 + b * .25, a * .25 + b * .75
        p = np.concatenate([p[:1], q[1:-1], p[-1:]])
    return p


class Side:
    """One side of the tower. s runs along it, with the outside on the right."""
    def __init__(self, points):
        self.p = np.array(points, float)
        self.far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))])
        self.length = self.far[-1]

    def xy(self, q, out=0):
        f = lambda q: np.array([np.interp(q, self.far, self.p[:, k]) for k in (0, 1)])
        d = f(min(q + .3, self.length)) - f(max(q - .3, 0))
        d /= np.linalg.norm(d)
        return f(q) + np.array([d[1], -d[0]]) * out

    def at(self, q, h, out=0):
        x, y = self.xy(q, out)
        return np.array([x, h, -y])

    def panel(self, m, name, a, b, low, high, out=0, step=3):
        """A face from a to b along the side, in pieces where the side bends."""
        qs = np.linspace(a, b, max(1, int(np.ceil((b - a) / step))) + 1)
        for q, r in zip(qs, qs[1:]):
            c = self.at(q, low, out), self.at(r, low, out), self.at(r, high, out), self.at(q, high, out)
            m.add(name, [[c[0], c[1], c[2]], [c[0], c[2], c[3]]])

    def flat(self, m, name, a, b, h, inner, outer, up=True):
        c = self.at(a, h, outer), self.at(b, h, outer), self.at(b, h, inner), self.at(a, h, inner)
        c = c if up else c[::-1]
        m.add(name, [[c[0], c[1], c[2]], [c[0], c[2], c[3]]])

    def bar(self, m, name, q, width, low, high, inner, outer, top=True):
        """An upright bar in front of the wall."""
        a, b = self.xy(q - width / 2), self.xy(q + width / 2)
        along = (b - a) / np.linalg.norm(b - a)
        n, c = np.array([along[1], -along[0]]), self.xy(q)
        ring = [c + along * w * width / 2 + n * d for w, d in ((-1, outer), (1, outer), (1, inner), (-1, inner))]
        m.hexa(name, [(x, h, -y) for h in (low, high) for x, y in ring], (0, 3) if top else (0, 1, 3))


def fins(side, pier, first):
    """Where the broad and the slim fins stand. pier is the width of the stone corner at both ends."""
    n = int((side.length - pier - first + .9) // PITCH) + 1
    slip = (side.length - pier * 2 - (n - 1) * PITCH) / 2 if pier else first
    broad = [pier + slip + k * PITCH for k in range(n) if pier + slip + k * PITCH < side.length - max(pier, .5)]
    slim = [q + PITCH * (.42 if not pier else .6) for q in ([broad[0] - PITCH] if pier else []) + broad]
    return broad, [q for q in slim if pier + .3 < q < side.length - pier - .3]


def front(m, side, top, change, stop, pier, rng, free=(0, 0)):
    """The glass, the dark bands at the floors, and the fins of a side. stop is where the pairs of fins end. free marks
    the ends at an open corner, where two set back sides meet."""
    broad, slim = fins(side, pier, 1.95)
    lines = [pier + free[0] * BACK, *sorted(broad + slim), side.length - pier - free[1] * BACK]
    levels = [*FLOORS[FLOORS < top - 2], top]
    for low, high in zip(levels, levels[1:]):
        for a, b in zip(lines, lines[1:]):
            name = rng.choice([GLASS, PALE, DEEP], p=[.6, .13, .27])
            side.panel(m, name, a, b, low + .4, high - .4 if high < top else high, -BACK)
        for a, b in zip(lines[::2], [*lines[2::2], lines[-1]] if len(lines) % 2 else lines[2::2] + [lines[-1]]):
            if b > a:
                side.panel(m, DARK, a, b, low - .4 if low > LOBBY else low - .1, low + .4, -BACK + .1)
    side.panel(m, DARK, lines[0], lines[-1], top - .35, top + .05, -BACK + .12)
    for q in slim:
        side.panel(m, DARK, q + .1, q + .5, LOBBY, top, -BACK + .05)      # the narrow panel that opens
        side.bar(m, SILVER, q, .15, LOBBY - .1, top, -BACK, -.1)
    for q in broad:
        side.bar(m, STONE, q, .46, FOOT, change, -BACK, .1)
        side.bar(m, SILVER, q, .42, change, stop, -BACK, .04)
        side.panel(m, DARK, q - .06, q + .06, change, stop, .06)          # the gap between the two slim fins
    if pier:
        for a, b in ((0, pier), (side.length - pier, side.length)):
            side.panel(m, STONE, a, b, FOOT, change, .02)
            side.panel(m, SILVER, a, b, change, top + .3, 0)
            end = b if a == 0 else a
            c = side.at(end, 0, 0), side.at(end, 0, -BACK - .05)
            c = c if a == 0 else c[::-1]
            lift = lambda p, h: p + [0, h, 0]
            for name, low, high in ((STONE, FOOT, change), (SILVER, change, top + .3)):
                m.add(name, [[lift(c[0], low), lift(c[1], low), lift(c[1], high)], [lift(c[0], low), lift(c[1], high), lift(c[0], high)]])
    lobby(m, side, free)


def lobby(m, side, free):
    """The tall ground floor behind the fins. No photo shows it, so this is a guess."""
    under = LOBBY - .1
    start, end = free[0] * 1.5, side.length - free[1] * 1.5
    side.panel(m, DEEP, start, end, FOOT, under, -1.5)
    for a in np.arange(0, side.length - .1, PITCH):              # the ceiling, up to the open corners
        side.flat(m, DARK, a, min(a + PITCH, side.length), under, -1.55, -BACK + .1, up=False)
    for a in np.arange(start, end - .1, PITCH):
        b = min(a + PITCH, end)
        side.panel(m, DARK, a, b, 4.1, 4.4, -1.44)
        side.panel(m, DARK, a, b, FOOT, .75, -1.44)
        for q in (a + .05, a + PITCH / 2):
            if q < end - .1:
                side.panel(m, DARK, q, q + .1, .5, under, -1.42)


def plain(m, name, a, b, low, high):
    """A plain wall from a to b, with the outside on the right."""
    a, b = (np.array([x, 0, -y]) for x, y in (a, b))
    lift = lambda p, h: p + [0, h, 0]
    m.add(name, [[lift(a, low), lift(b, low), lift(b, high)], [lift(a, low), lift(b, high), lift(a, high)]])


def returns(m):
    """The short stone walls where the rounded parts step out beyond the square corners."""
    for a, b, change, top in ((SOUTHWEST[-1], SOUTHEAST[0], 105, MIDDLE), (NORTHWEST[-1], SOUTHWEST[0], 105, MIDDLE),
                              (SOUTHEAST[-1], NORTHEAST[0], 104, HIGH), (NORTHEAST[-1], NORTHWEST[0], 104, HIGH)):
        plain(m, STONE, a, b, FOOT, change)
        plain(m, SILVER, a, b, change, top + .3)
        # They run on behind the glass of the square corner, so that no gap shows.
        a, b = np.array(a), np.array(b)
        on = (b - a) / np.linalg.norm(b - a) * 1.6
        p, q = (b, b + on) if top == MIDDLE and a[0] > 0 or top == HIGH and a[0] < 0 else (a - on, a)
        plain(m, STONE, p, q, FOOT, CHANGE)
        plain(m, SILVER, p, q, CHANGE, LOW - .1)


def slab(m, name, ring, h):
    t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring)))]
    m.add(name, [[(x, h, -y) for x, y in q] for q in t])


def roofs(m, southwest, northeast, full=True):
    """Three levels. The walls between them are pale metal with fine upright ribs."""
    sw, ne = [*southwest, *SW_ROOF[-4:]], [*northeast, *NE_ROOF[-4:]]
    slab(m, ROOF, sw, MIDDLE - .9)
    slab(m, ROOF, ne, HIGH - .9)
    # The parapets seen from inside.
    for ring, h, top in ((southwest, MIDDLE - .9, MIDDLE), (northeast, HIGH - .9, HIGH)):
        for a, b in zip(ring, ring[1:]):
            p = s.LineString([a, b]).parallel_offset(BACK + .02, "left").coords
            plain(m, DARK, p[1], p[0], h, top + .05)
            side = Side([a, b])
            side.flat(m, DARK, 0, side.length, top + .05, -BACK - .02, -BACK + .12)
    slab(m, ROOF, [SOUTHEAST[0], *SOUTHEAST[1:], (3.41, -3.68)], LOW - .3)
    slab(m, ROOF, [NORTHWEST[0], *NORTHWEST[1:], (-3.58, 3.66)], LOW - .3)
    walls = [((-14.35, 3.43), (-3.58, 3.66), LOW - .4, MIDDLE + .3), ((3.41, -3.68), (3.52, -13.81), LOW - .4, MIDDLE + .3),
             ((-3.6, 13.94), (-3.58, 3.66), LOW - .4, HIGH + .3), ((-3.58, 3.66), (-3.61, -.77), MIDDLE - 1, HIGH + .3),
             ((-3.61, -.77), (-.78, -3.71), MIDDLE - 1, HIGH + .3), ((-.78, -3.71), (3.41, -3.68), MIDDLE - 1, HIGH + .3),
             ((3.41, -3.68), (14.08, -3.55), LOW - .4, HIGH + .3)]
    for a, b, low, high in walls:
        # Outside is towards the lower roof.
        turn = (-14.35, 3.43) == a or a == (3.41, -3.68) and b[1] < -5
        p, q = (b, a) if turn else (a, b)
        plain(m, SCREEN, p, q, low, high)
        plain(m, SCREEN, q, p, MIDDLE - 1 if turn else HIGH - 1, high)
        if full:
            side = Side([p, q])
            for k in np.arange(.9, side.length - .4, .9):
                side.bar(m, SILVER, k, .14, low, high, 0, .08, top=False)
    if not full:
        return
    for ring in (NORTHWEST, SOUTHEAST):         # glass rails round the two terraces
        c = np.array(ring[1])
        ends = [np.array(ring[0]), np.array(ring[2])]
        middle = (ends[0] + ends[1]) / 2 - c
        corner = c + np.sign(middle) * 1.1
        for a, b in ((ends[0] + np.sign(middle) * 1.1 * (np.abs(ends[0] - c) < 1), corner), (corner, ends[1] + np.sign(middle) * 1.1 * (np.abs(ends[1] - c) < 1))):
            plain(m, PALE, a, b, LOW - .3, LOW + 1.1)
            plain(m, PALE, b, a, LOW - .3, LOW + 1.1)
    door = Side([(-3.58, 3.66), (-14.35, 3.43)])
    door.panel(m, DARK, 8.6, 9.7, LOW - .3, LOW + 2.2, .1)
    # The crane for cleaning the windows, and some plant.
    m.prism(DARK, [(-1, .5), (1.6, .5), (1.6, 2.7), (-1, 2.7)], HIGH - .9, HIGH + 1.4)
    m.beam(DARK, (.3, HIGH + 1.2, -1.6), (-6.2, HIGH + 2.7, 2.6), .5, .5, (0, 1, 0))
    m.prism(SCREEN, [(4, 1), (10, 1), (10, 8), (4, 8)], HIGH - .9, HIGH + .1, ROOF)
    m.prism(SCREEN, [(-11, -6), (-5, -6), (-5, -1.5), (-11, -1.5)], MIDDLE - .9, MIDDLE + .1, ROOF)


def doors(m, side, q):
    """Doors with a thin canopy, a guess."""
    side.panel(m, PALE, q - 1.1, q + 1.1, .2, 3, -1.4)
    for k in (-1.15, 0, 1.15):
        side.bar(m, SILVER, q + k, .12, FOOT, 3.05, -1.5, -1.3)
    side.panel(m, SILVER, q - 1.2, q + 1.2, 2.95, 3.1, -1.29)


def sides(times=2):
    return Side(rounded(SOUTHWEST, times)), Side(rounded(NORTHEAST, times)), [Side(line[k:k + 2]) for line in (SOUTHEAST, NORTHWEST) for k in (0, 1)]


def full():
    m = Model(MATERIALS)
    rng = np.random.default_rng(5)
    southwest, northeast, flats = sides()
    front(m, southwest, MIDDLE, 105, 138, .55, rng)
    front(m, northeast, HIGH, 104, 143, .55, rng)
    for k, side in enumerate(flats):
        front(m, side, LOW, CHANGE, 134, 0, rng, ((0, 1), (1, 0))[k % 2])
    returns(m)
    roofs(m, southwest.p, northeast.p)
    doors(m, flats[2], 5.9)
    doors(m, flats[3], 4.6)
    return m


def simple():
    """The same blocks with the broad fins as flat strips and a dark band at every second floor."""
    m = Model(MATERIALS)
    southwest, northeast, flats = sides(1)
    for side, top, change, stop, pier in ((southwest, MIDDLE, 105, 138, .55), (northeast, HIGH, 104, 143, .55),
                                          *((f, LOW, CHANGE, 134, 0) for f in flats)):
        side.panel(m, DEEP, 0, side.length, FOOT, top + .05, -.3)
        broad, _ = fins(side, pier, 1.95)
        for q in broad:
            side.panel(m, STONE, q - .3, q + .3, FOOT, change, .05)
            side.panel(m, SILVER, q - .3, q + .3, change, stop, .05)
        if pier:
            for a, b in ((0, pier), (side.length - pier, side.length)):
                side.panel(m, STONE, a, b, FOOT, change, .05)
                side.panel(m, SILVER, a, b, change, top + .3, .05)
        for h in FLOORS[1::2]:
            if h < top - 2:
                side.panel(m, DARK, 0, side.length, h - .55, h + .55, -.1, 3.4 if pier else 20)
    returns(m)
    roofs(m, southwest.p, northeast.p, False)
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
simple().save(here.with_name(here.stem + "-far.glb"))
