"""The Dominion Theatre, by W. and T. R. Milburn, 1929: a narrow front of Portland stone that curves in between two
piers, a canopy over the pavement, and the large plain house and stage of brick behind it.

p goes into the building from the pavement, q to the north from the middle of the front, z is above sea level, all in
metres. OSM gives the outline, the survey all roofs and the canopy, and two photos with a fitted camera the front."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 25.73                               # where the map puts y = 0
DEPTH = 23.4                                # the foot of all walls
STONE, WORN, BRICK, PALE, ROOF, GLASS, BRONZE, DARK = "stone", "worn", "brick", "pale", "roof", "glass", "bronze", "dark"
MATERIALS = {STONE: (0xD6CDBC, 0, .85), WORN: (0xB5AC9C, 0, .9), BRICK: (0x9C8674, 0, .9), PALE: (0xD9D6CF, 0, .7), ROOF: (0x8B8D8C, 0, .9),
             GLASS: (0x3A4146, .1, .25), BRONZE: (0x9A7432, .4, .5), DARK: (0x2B2826, 0, .8)}

TURN = np.radians(38)
U, V = np.array([np.cos(TURN), np.sin(TURN)]), np.array([-np.sin(TURN), np.cos(TURN)])
CORNER = np.array([529831.9 - 529850, 181409.8 - 181425])    # p = 0, q = 0, seen from the origin of the entry

FLOOR, SOFFIT = 25.9, 28.4                  # the floor of the entrance and the ceiling over it
CANOPY = 28.85, 30.1                        # the canopy
NORTH, SOUTH = 6.62, -6.56                  # the sides of the front
PIER = 4.9                                  # the two piers reach from here to the sides
SILL, SPRING, RAIL, TOP = 30.9, 37.75, 43.05, 43.95       # window sills, capitals, the fluted band and the top


def at(a, b, z):
    e, n = CORNER + a * U + b * V
    return np.array([e, z - LEVEL, -n])


def way(a, b, z=0):
    return at(a, b, z) - at(0, 0, 0)


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def tri(m, name, a, b, c, look):
    f = np.array([a, b, c])
    m.add(name, f if np.dot(np.cross(b - a, c - a), look) > 0 else f[::-1])


def flat(m, name, shape, z, up=True):
    """A level face of any outline. z can be a function of the place, for a sloping face."""
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < 1e-4:
            continue
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
            m.add(name, [at(*p, z(*p) if callable(z) else z) for p in (c if up else c[::-1])])


def box(m, name, s0, s1, v0, v1, z0, z1, skip=(0,)):
    m.hexa(name, [at(a, b, z) for z in (z0, z1) for a, b in ((s0, v0), (s1, v0), (s1, v1), (s0, v1))], skip)


def offset(line, d, closed=False):
    """The line moved out by d, with mitred corners."""
    p = np.asarray(line, float)
    ahead = np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0)
    ahead /= np.linalg.norm(ahead, axis=1)[:, None]
    n = np.stack([ahead[:, 1], -ahead[:, 0]], 1)
    before = np.vstack([n[-1:], n[:-1]]) if closed else np.vstack([n[:1], n])
    after = n if closed else np.vstack([n, n[-1:]])
    return p + d * (before + after) / (1 + (before * after).sum(1))[:, None]


def band(m, name, line, profile, closed=False):
    """Run a moulding along a line. profile lists (out, z) from the bottom, and the outside is on the right."""
    rows = []
    for d, z in profile:
        p = offset(line, d, closed)
        rows.append(np.array([at(*q, z) for q in (np.vstack([p, p[:1]]) if closed else p)]))
    for low, high in zip(rows, rows[1:]):
        t = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
        m.add(name, t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6])


def along(line, pitch, trim=0):
    """Places at even steps along each piece of a line, as (point, direction)."""
    for a, b in zip(np.asarray(line, float), np.asarray(line, float)[1:]):
        size = np.linalg.norm(b - a) - 2 * trim
        if size < pitch * .6:
            continue
        step, n = (b - a) / np.linalg.norm(b - a), max(1, round(size / pitch))
        for k in range(n):
            yield a + step * (trim + (k + .5) * size / n), step


class Face(Front):
    """A wall. South and north walls count in p, east and west walls in q, and the heights are above sea level."""
    def __init__(self, m, look, place):
        a, b, inside = {"south": ((0, place), (1, place), (0, place + 1)), "north": ((0, place), (1, place), (0, place - 1)),
                        "east": ((place, 0), (place, 1), (place - 1, 0)), "west": ((place, 0), (place, 1), (place + 1, 0))}[look]
        super().__init__(m, *(CORNER + p * U + q * V for p, q in (a, b, inside)))

    def at(self, a, h, d):
        return super().at(a, h - LEVEL, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [0, LEVEL], d)


class Slant(Face):
    """A wall between any two points, with the outside away from a third. It counts from the first point."""
    def __init__(self, m, a, b, inside):
        a, b = np.asarray(a, float), np.asarray(b, float)
        Front.__init__(self, m, *(CORNER + p * U + q * V for p, q in (a, a + (b - a) / np.linalg.norm(b - a), inside)))


def turned(m, name, a, b, rings, sides, start=0):
    """Turn a profile of (radius, z) about an upright axis."""
    turn = start + np.arange(sides + 1) * 2 * np.pi / sides
    rows = [np.array([at(a + r * np.cos(t), b + r * np.sin(t), z) for t in turn]) for r, z in rings]
    for low, high in zip(rows, rows[1:]):
        t = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
        m.add(name, t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6])


def head(c, half, z0, spring, rise=None, steps=10):
    """The outline of an opening with a round or a flatter head."""
    rise = half if rise is None else rise
    t = np.linspace(0, np.pi, steps + 1)
    return s.Polygon([(c - half, z0), (c + half, z0), *((c + half * np.cos(a), spring + rise * np.sin(a)) for a in t)])


def behind(ring):
    """A ring of the house behind the front, which stands 8.8 degrees off the front, as places of the front."""
    ring = np.asarray(ring, float)
    c, d = np.cos(np.radians(-8.8)), np.sin(np.radians(-8.8))
    return np.stack([ring[:, 0] * c - ring[:, 1] * d, ring[:, 0] * d + ring[:, 1] * c], 1)


def solid(m, wall, top, ring, z0, z, rim=0):
    """A block with a flat or a sloping roof. z is a height or a function of the place. rim adds a low parapet."""
    ring = np.asarray(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)[:-1]
    high = z if callable(z) else lambda p, q: z
    for a, b in zip(ring, np.roll(ring, -1, axis=0)):
        n = np.array([(b - a)[1], -(b - a)[0]])
        quad(m, wall, at(*a, z0), at(*b, z0), at(*b, high(*b) + rim), at(*a, high(*a) + rim), way(*n))
    if rim:
        inner = s.Polygon(ring).buffer(-.35, join_style="mitre")
        flat(m, wall, s.Polygon(ring).difference(inner), lambda p, q: high(p, q) + rim)
        c = np.asarray(s.geometry.polygon.orient(inner).exterior.coords)[:-1]
        for a, b in zip(c, np.roll(c, -1, axis=0)):
            n = np.array([-(b - a)[1], (b - a)[0]])
            quad(m, wall, at(*a, high(*a)), at(*b, high(*b)), at(*b, high(*b) + rim), at(*a, high(*a) + rim), way(*n))
        flat(m, top, inner, high)
    else:
        flat(m, top, s.Polygon(ring), high)


def hollow(q):
    """The attic curves in: .35 m deep at its ends and 1.6 m in the middle."""
    return -8.6 + (104 - q * q) ** .5


def bow(q):
    """The storeys below it curve out, from .35 m behind the piers to .35 m in front of them."""
    return 17.15 - (306.25 - q * q) ** .5


BAYS = [4.9, 3.9, 1.3, -1.3, -3.9, -4.9]    # where the flat pieces of the lower wall meet
LOW = [(bow(q), q) for q in BAYS]
HIGH = [(hollow(q), q) for q in (4.9, 4, 2.95, 1.05, -1.05, -2.95, -4, -4.9)]
FINE_LOW = [(bow(q), q) for q in np.linspace(PIER, -PIER, 13)]
FINE_HIGH = [(hollow(q), q) for q in np.linspace(PIER, -PIER, 15)]
LEDGE = SPRING + .96                        # the top of the cornice, where the attic begins


def front(m):
    # The two piers with a sunk panel at the top and a carved lion's mask at the foot.
    for a, b, look in ((PIER, NORTH, 1), (SOUTH, -PIER, -1)):
        f = Face(m, "west", 0)
        c = (a + b) / 2
        panel = s.box(c - .45, 41.2, c + .45, 42.8).difference(s.union_all([s.box(c + k * .45 - .12, 42.45, c + k * .45 + .12, 42.8) for k in (-1, 1)]))
        f.relief(STONE, s.box(a, SOFFIT - .2, b, TOP).difference(panel), -.07, 0, "holes")
        f.relief(STONE, panel, -.07, -.07, "none")
        for side, n in ((a, -1), (b, 1)):
            quad(m, STONE, at(0, side, SOFFIT - .2), at(2.4, side, SOFFIT - .2), at(2.4, side, TOP), at(0, side, TOP), way(0, n))
        flat(m, WORN, s.box(0, a, 2.4, b), TOP)
        quad(m, STONE, at(2.4, a, 38), at(2.4, b, 38), at(2.4, b, TOP), at(2.4, a, TOP), way(1, 0))
        for z, d in ((RAIL - .06, .09), (RAIL + .5, .09)):
            f.box(STONE, a, b, z, z + .1, 0, d, ())
        f.row(STONE, a + .08, b - .08, .16, .09, RAIL + .06, RAIL + .48, 0, .05)
        f.relief(WORN, s.box(c - .42, 30.45, c + .42, 32.15), 0, .05)
        for x, z, r in ((0, 31.72, .3), (-.24, 31.95, .15), (.24, 31.95, .15), (0, 31.3, .22), (-.2, 31.0, .2), (.2, 30.9, .2), (0, 30.68, .22)):
            f.bump(WORN, c + x, z, r, .05, .2, 6)
    # The bowed wall with its three tall windows, and the hollow attic with three square ones.
    for line, z0, z1 in ((LOW, CANOPY[0] + .05, LEDGE), (HIGH, LEDGE - .1, TOP)):
        for a, b in zip(line, line[1:]):
            f = Slant(m, a, b, (20, 0))
            size = np.linalg.norm(np.subtract(b, a))
            c, hole = size / 2, s.Polygon()
            if line is LOW and size > 2:
                hole = s.box(c - .77, SILL, c + .77, SPRING - .1)
                glaze(f, hole)
                f.box(WORN, c - .95, c + .95, SILL - .16, SILL, -.25, .1)
            elif line is HIGH and abs(a[1] + b[1]) < 4.1 and size > 1.8:
                hole = s.box(c - .73, 41.05, c + .73, 42.9)
                lattice(f, hole)
                f.box(STONE, c - .85, c + .85, 40.9, 41.05, 0, .07)
            f.relief(STONE, s.box(0, z0, size, z1).difference(hole), -.35, 0, "holes")
    # The square columns between the windows, fluted in their lower half, with Ionic scrolls.
    for q, half in ((3.9, .36), (1.3, .5), (-1.3, .5), (-3.9, .36)):
        n = np.array([-(306.25 - q * q) ** .5, q])
        n /= np.linalg.norm(n)
        t = np.array([-n[1], n[0]])
        mid = np.array([bow(q), q])
        f = Slant(m, mid - t * 2, mid + t * 2, (20, 0))
        f.box(STONE, 2 - half, 2 + half, SILL - .5, SPRING - .55, -.1, .2)
        f.box(STONE, 2 - half - .06, 2 + half + .06, SILL - .5, SILL - .2, -.1, .27)
        for k in range(5 if half > .4 else 3):
            x = 2 + (k - (2 if half > .4 else 1)) * .17
            f.box(WORN, x - .035, x + .035, SILL + .1, SILL + 3.4, .2, .23, (4,))
        f.box(STONE, 2 - half - .02, 2 + half + .02, SPRING - .55, SPRING - .1, -.1, .24)
        f.box(STONE, 2 - half - .14, 2 + half + .14, SPRING - .1, SPRING, -.1, .34)
        for x in (-half, half):
            f.relief(STONE, s.Point(2 + x, SPRING - .3).buffer(.2, quad_segs=2), .1, .33)
    # The cornice over the columns, the ledge on it and the low block that carries the name, left plain.
    band(m, STONE, FINE_LOW, [(-.1, SPRING), (.3, SPRING), (.3, SPRING + .14), (.36, SPRING + .18), (.36, SPRING + .58), (.5, SPRING + .66), (.5, SPRING + .82), (0, LEDGE)])
    flat(m, WORN, s.Polygon([*FINE_LOW, *FINE_HIGH[-2:0:-1]]), LEDGE)
    sign = [(bow(q) + d, q) for d, k in ((.1, 1), (.5, -1)) for q in np.linspace(3.4, -3.4, 9)[::k]]
    band(m, STONE, sign, [(0, LEDGE), (0, LEDGE + .8)], True)
    flat(m, WORN, s.Polygon(sign), LEDGE + .8)
    # The carved shield in front of the middle window.
    f = Slant(m, (hollow(0), 1), (hollow(0), -1), (20, 0))
    f.relief(PALE, s.Polygon([(.42, 40.25), (1.58, 40.25), (1.75, 40.8), (1.72, 41.45), (1.9, 41.7), (.1, 41.7), (.28, 41.45), (.25, 40.8)]), 0, .32)
    f.box(PALE, .05, 1.95, 41.66, 41.82, 0, .42)
    for x, z, r in ((1, 41.15, .3), (.58, 41.2, .26), (1.42, 41.2, .26), (1, 40.62, .25), (.65, 40.65, .2), (1.35, 40.65, .2)):
        f.bump(PALE, x, z, r, .32, .16, 6)
    # The fluted band and the parapet, higher in the middle.
    for z in (RAIL - .06, RAIL + .5):
        band(m, STONE, FINE_HIGH, [(0, z), (.09, z), (.09, z + .1), (0, z + .1)])
    for p, step in along(FINE_HIGH, .17):
        n = np.array([step[1], -step[0]])
        c = [p + step * x + n * y for x, y in ((-.045, .05), (.045, .05), (.045, 0), (-.045, 0))]
        m.hexa(STONE, [at(*k, z) for z in (RAIL + .06, RAIL + .48) for k in c], (0, 1, 4))
    crown(m, FINE_HIGH)


def crown(m, line):
    """The top of the curved wall and its back."""
    back = [(p + .65, q) for p, q in line]
    flat(m, WORN, s.Polygon([*line, *back[::-1]]), TOP)
    band(m, WORN, back[::-1], [(0, 38), (0, TOP)])
    mid = [(hollow(q), q) for q in np.linspace(1.9, -1.9, 7)]
    ring = [*mid, *[(p + .65, q) for p, q in mid[::-1]]]
    band(m, STONE, ring, [(0, TOP), (0, TOP + .5)], True)
    flat(m, WORN, s.Polygon(ring), TOP + .5)


def glaze(f, hole):
    """A tall window with bronze frames, in two storeys with a bronze panel between them."""
    x0, y0, x1, y1 = hole.bounds
    d, middle = -.28, 34.35
    f.relief(GLASS, hole, d, d, "none")
    f.box(BRONZE, x0, x1, middle - .3, middle + .3, d, d + .16)
    f.box(BRONZE, x0, x1, y1 - .42, y1, d, d + .2)
    for x in (x0 + .05, x0 + .36, x1 - .36, x1 - .05):
        f.box(BRONZE, x - .05, x + .05, y0, y1 - .4, d, d + .08, (0, 1))
    for z in (y0 + .05, y0 + .5, middle - .75, middle + .8, y1 - 1.):
        f.box(BRONZE, x0, x1, z - .04, z + .04, d, d + .06, (4,))


def lattice(f, hole):
    """A square window behind an iron grille with a peacock's tail."""
    x0, y0, x1, y1 = hole.bounds
    c, d = (x0 + x1) / 2, -.25
    f.relief(GLASS, hole, d, d, "none")
    ring = hole.difference(hole.buffer(-.1, join_style="mitre"))
    fan = [s.LineString([(c, y0 + .1), (c + .75 * np.cos(t), y0 + .1 + .75 * np.sin(t))]).buffer(.03, cap_style="flat") for t in np.radians((0, 30, 60, 90, 120, 150, 180))]
    arc = s.Point(c, y0 + .1).buffer(.8, quad_segs=3).difference(s.Point(c, y0 + .1).buffer(.72, quad_segs=3))
    bars = [s.box(x0, y0 + z - .03, x1, y0 + z + .03) for z in (1.05, 1.42)] + [s.box(x0 + x - .03, y0 + .95, x0 + x + .03, y1) for x in (.37, .73, 1.09)]
    f.relief(DARK, s.union_all([ring, *fan, arc, *bars]).intersection(hole), d + .06, d + .06, "none")


ENTRY = 4.75, -4.75, 1.5                    # the sides of the open entrance and its doors


def canopy(m, far=False):
    """The canopy with a gold rim. The panels round it stay blank."""
    low, high = CANOPY
    line = offset([(0, NORTH), (-4.55, NORTH), (-4.65, SOUTH), (0, SOUTH)], -.12)
    rim = high - .34
    if far:
        band(m, PALE, line, [(.05, low), (.05, rim)])
        band(m, BRONZE, line, [(.1, rim), (.1, high)])
    else:
        band(m, PALE, line, [(0, low), (0, low + .08), (.05, low + .08), (.05, rim)])
        band(m, BRONZE, line, [(.05, rim), (.12, rim), (.12, high), (0, high)])
        for p in np.arange(-4.1, -.3, .75):     # the rows of lamps below it
            box(m, PALE, p - .06, p + .06, SOUTH + .5, NORTH - .5, low - .05, low, ())
    out = offset(line, .1 if far else 0)
    flat(m, ROOF, s.Polygon(out), high)
    flat(m, BRONZE, s.Polygon(out), low, False)


def entrance(m, far=False):
    """The open entrance below the canopy, with a row of doors at its back."""
    n, k, back = ENTRY
    flat(m, WORN, s.box(0, k, back, n), FLOOR)
    flat(m, DARK, s.box(0, k, back, n), SOFFIT, False)
    quad(m, WORN, at(0, k, DEPTH), at(0, n, DEPTH), at(0, n, FLOOR), at(0, k, FLOOR), way(-1, 0))
    for q, look in ((n, -1), (k, 1)):
        quad(m, DARK, at(0, q, DEPTH), at(back, q, DEPTH), at(back, q, SOFFIT), at(0, q, SOFFIT), way(0, look))
    f = Face(m, "west", 0)
    for a, b in ((n, NORTH), (SOUTH, k)):
        f.relief(STONE, s.box(a, DEPTH, b, SOFFIT), 0, 0, "none")
    # Above the open part is the dark board under the canopy.
    f.relief(DARK, s.box(k, SOFFIT, n, CANOPY[0] + .02), 0, 0, "none")
    g = Face(m, "west", back)
    g.relief(DARK, s.box(k, DEPTH, n, SOFFIT), 0, 0, "none")
    if far:
        return
    for a, b in ((n + .3, NORTH - .4), (SOUTH + .4, k - .3)):
        f.box(DARK, a, b, 26.4, 28.2, 0, .08)       # the frames of the posters, empty
    f.box(PALE, k, n, SOFFIT - .55, SOFFIT, -.4, -.3)
    pitch = (n - k) / 6
    for i in range(6):                      # six pairs of doors with bronze frames
        a = k + i * pitch
        g.box(BRONZE, a - .08, a + .08, FLOOR, 27.85, 0, .14)
        for x in (.08, pitch / 2):
            hole = s.box(a + x + .14, FLOOR + .35, a + x + pitch / 2 - .18, 27.6)
            g.relief(DARK, s.box(a + x, FLOOR, a + x + pitch / 2 - .04, 27.8).difference(hole), 0, .07)
            g.box(BRONZE, a + x, a + x + pitch / 2 - .04, FLOOR, FLOOR + .22, 0, .09)
            g.relief(GLASS, hole, .02, .02, "none")
    g.box(BRONZE, n - .08, n, FLOOR, 27.85, 0, .14)


def back_of(p0, p1, q0, q1):
    return s.Polygon(behind([(p0, q0), (p1, q0), (p1, q1), (p0, q1)]))


HOUSE = s.Polygon([(0, NORTH), (5.55, 6.76), (16.78, 6.94), (18.77, 6.96), (30.08, 6.22), (29.62, 16.3), (29.92, 24.12), (30.01, 27.71), (40.69, 25.01), (40.84, 24.41),
                   (47.62, 22.92), (47.65, 22.2), (56.46, 21.02), (56.07, 19.79), (77.65, 13.18), (78.05, 12.97), (77.66, 10.47), (83.05, 9.62), (78.26, -21.38), (72.87, -20.53),
                   (71.5, -29.36), (36.5, -23.82), (34.72, -23.55), (25.62, -21.63), (26.81, -17.82), (22.5, -16.22), (24.12, -10.79), (16.91, -9.88), (16.85, -6.84), (0, SOUTH)])
FOYER = s.Polygon([(2.2, NORTH), (16.8, 6.94), (16.8, -6.84), (2.2, SOUTH)])


def house(m, far=False):
    """All behind the front, as blocks with the heights of the survey. Each takes what the ones before it leave."""
    def across(p, q):                       # the place of a point of the front in the house
        c, d = np.cos(np.radians(8.8)), np.sin(np.radians(8.8))
        return p * c - q * d, p * d + q * c
    slope = lambda p0, z0, p1, z1, axis=0: lambda p, q: z0 + (z1 - z0) * np.clip((across(p, q)[axis] - p0) / (p1 - p0), 0, 1)
    rest = HOUSE.difference(s.box(-9, -9, 16.8, 9))
    solid(m, BRICK, ROOF, FOYER.exterior.coords[:-1], DEPTH, 38.8)
    blocks = [((66.8, 70, 4.5, 10.5), 51.1), ((62, 72, 3, 12.5), 50.3), ((61.5, 75.15, -9.1, 14), 48.1), ((61.5, 75.15, 14, 17.6), 46),
              ((61.5, 75.15, 17.6, 27), slope(17.6, 44.6, 26, 35, 1)), ((75.15, 81, -5.5, 23), 35), ((75.15, 81, -10, -5.5), 31), ((61.5, 75.15, -19, -9.1), 43.9),
              ((10, 30.8, -7.3, 11), 50.6), ((30.8, 38, -7.3, 11), slope(30.8, 49.4, 38, 45.6)), ((10, 38, 11, 33), 44.7),
              ((47, 52, -1, 13), 47.6), ((52, 61.5, -.5, 4), 47.6), ((45.5, 58, 13, 18), 45.8), ((38, 61.5, -4.5, 18), 44.1),
              ((38, 61.5, 18, 22.8), slope(18, 44, 22.8, 39, 1)), ((38, 61.5, 22.8, 32), 35), ((38, 61.5, -10, -4.5), slope(-10, 39.8, -4.5, 43.9, 1)), ((10, 61.5, -30, -4), 44.9)]
    for place, z in blocks:
        for part in s.get_parts(rest.intersection(back_of(*place))):
            if part.geom_type == "Polygon" and part.area > .3:
                wall = PALE if place[1] == 30.8 or place[1] == 38 and place[2] == -7.3 else BRICK
                solid(m, wall, ROOF, s.simplify(part, .05).exterior.coords[:-1], DEPTH, z, 0 if far or callable(z) or z < 36 or part.area < 40 else .45)
        rest = rest.difference(back_of(*place))
    if far:
        return
    # The doors on Bainbridge Street and the stage door, where OSM has them.
    for (a, b), spots in ((((36.5, -23.82), (71.5, -29.36)), (1.6, 18.6, 31.6)),):
        f = Slant(m, a, b, (50, 0))
        for x in spots:
            f.box(STONE, x - 1.35, x + 1.35, 28.35, 28.85, 0, .12)
            f.box(DARK, x - 1.35, x + 1.35, 28.85, 29.7, 0, .06)
            for k in (-1, 1):
                f.box(PALE, x + min(0, k * 1.15) + .04, x + max(0, k * 1.15) - .04, LEVEL - .1, 28.3, 0, .05)
                f.box(STONE, x + k * 1.25 - .1, x + k * 1.25 + .1, LEVEL - .2, 28.4, 0, .12)
        size = np.hypot(35, 5.54)
        for z in (30.6, 43.4):              # two bands of stone along the brick wall
            f.box(STONE, 0, size, z, z + .3, 0, .08)


def full():
    m = Model(MATERIALS)
    front(m)
    canopy(m)
    entrance(m)
    house(m)
    return m


def far():
    """The simple file, which is the solid shape as well: people can stand below the canopy, up to the doors."""
    m = Model(MATERIALS)
    canopy(m, True)
    entrance(m, True)
    house(m, True)
    f = Face(m, "west", 0)
    for a, b in ((PIER, NORTH), (SOUTH, -PIER)):
        f.relief(STONE, s.box(a, SOFFIT, b, TOP), 0, 0, "none")
        for side, n in ((a, -1), (b, 1)):
            quad(m, STONE, at(0, side, SOFFIT), at(2.4, side, SOFFIT), at(2.4, side, TOP), at(0, side, TOP), way(0, n))
        flat(m, WORN, s.box(0, a, 2.4, b), TOP)
        quad(m, STONE, at(2.4, a, 38), at(2.4, b, 38), at(2.4, b, TOP), at(2.4, a, TOP), way(1, 0))
    band(m, STONE, LOW, [(0, CANOPY[0] + .05), (0, SPRING), (.45, SPRING + .1), (.45, SPRING + .85), (0, LEDGE)])
    band(m, STONE, HIGH, [(0, LEDGE), (0, TOP)])
    flat(m, WORN, s.Polygon([*LOW, *HIGH[-2:0:-1]]), LEDGE)
    crown(m, HIGH)
    for a, b in zip(HIGH[2:5], HIGH[3:6]):
        f = Slant(m, a, b, (20, 0))
        c = np.linalg.norm(np.subtract(b, a)) / 2
        f.relief(GLASS, s.box(c - .73, 41.05, c + .73, 42.9), .03, .03, "none")
    for a, b in list(zip(LOW, LOW[1:]))[1:4]:
        f = Slant(m, a, b, (20, 0))
        c = np.linalg.norm(np.subtract(b, a)) / 2
        f.relief(GLASS, s.box(c - .77, SILL, c + .77, 34.05).union(s.box(c - .77, 34.65, c + .77, SPRING - .5)), .03, .03, "none")
        f.relief(BRONZE, s.box(c - .77, 34.05, c + .77, 34.65), .03, .03, "none")
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
far().save(here.with_name(here.stem + "-far.glb"))
