"""St Giles-in-the-Fields, by Henry Flitcroft, 1733: a church of Portland stone with two rows of windows, a front with a
pediment, and a steeple of five stages: a rough base, the belfry, the clocks, an open lantern and a spire.

p goes along the church from the steeple to the east, q to the north from the middle, z is above sea level, all in metres.
OSM gives the outline, the survey the roof, and a photo from the north with a fitted camera all heights of the walls and
the steeple. No photo shows the east end above its lobbies, so its window is a guess."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 25.55                               # where the map puts y = 0
DEPTH = 22.8                                # the foot of all walls
STONE, BLOCK, WORN, COPPER, GLASS, DARK, GOLD, PALE = "stone", "stone:blocks", "worn", "copper", "glass", "dark", "gold", "pale"
MATERIALS = {STONE: (0xC6BDAC, 0, .85), BLOCK: (0xB3A793, 0, .9), WORN: (0x80776A, 0, .9), COPPER: (0xA6BA98, .1, .75), GLASS: (0x3A4146, .1, .25), DARK: (0x2C2A27, 0, .9),
             GOLD: (0xB58E35, .6, .4), PALE: (0xE4E1D8, 0, .7)}

TURN = np.radians(6.9)
U, V = np.array([np.cos(TURN), np.sin(TURN)]), np.array([-np.sin(TURN), np.cos(TURN)])
CORNER = np.array([529949.2 - 529960, 181257.8 - 181259])    # p = 0, q = 0, seen from the origin of the entry

# The walls, from OSM, but the photos put the step and the windows of the long sides .9 m further east than OSM. The west end is .25 m narrower than the nave, and its middle bay stands .5 m forward.
WEST, BAY, STEP, EAST, END = -3.38, -3.9, 3.45, 27.67, 30.24
NAVE, NARROW, HALF, CHANCEL = 10.05, 9.82, 5.08, 5.25
FLOOR, STRING, SILL, SPRING, FRIEZE, CORNICE, TOP = 26.15, 30.13, 31.7, 34.35, 36.3, 37.05, 37.45
RIDGE, EAVES = 40.55, 37.15                 # the roof, from the survey
WINDOWS = [7.05 + 4.55 * k for k in range(5)]
OUT = .6                                    # how far the cornice stands out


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


BODY = [(BAY, HALF), (BAY, -HALF), (WEST, -HALF), (WEST, -NARROW), (STEP, -NARROW), (STEP, -NAVE), (EAST, -NAVE), (EAST, -CHANCEL), (END, -CHANCEL), (END, CHANCEL),
        (EAST, CHANCEL), (EAST, NAVE), (STEP, NAVE), (STEP, NARROW), (WEST, NARROW), (WEST, HALF)]


def tall(f, c, half=.8, z0=SILL, spring=SPRING):
    """An arched window with a moulded surround, a keystone and a sill on two brackets."""
    hole = head(c, half, z0, spring)
    glaze(f, hole, 3, 6)
    ring = head(c, half + .27, z0, spring).difference(hole)
    f.relief(STONE, ring, 0, .1)
    for k in (-1, 1):
        a, b = sorted((c + k * (half - .04), c + k * (half + .38)))
        f.box(STONE, a, b, spring - .16, spring + .06, 0, .17)
        f.box(STONE, c + k * (half + .14) - .13, c + k * (half + .14) + .13, z0 - .5, z0 - .16, 0, .16, (4,))
    f.box(STONE, c - half - .42, c + half + .42, z0 - .18, z0, 0, .24)
    f.relief(STONE, s.Polygon([(c - .13, spring + half - .02), (c + .13, spring + half - .02), (c + .2, spring + half + .42), (c - .2, spring + half + .42)]), 0, .2)
    return hole


def low(f, c, half=.8):
    """A square window of the ground floor below three large wedges of stone."""
    hole = s.box(c - half, 27.45, c + half, 29.1)
    glaze(f, hole, 3, 4)
    f.box(STONE, c - half - .12, c + half + .12, 27.25, 27.45, 0, .1)
    for k in range(5):
        x0, x1 = (c + (half + .05) * (2 * j / 5 - 1) for j in (k, k + 1))
        y0, y1 = (c + (half + .4) * (2 * j / 5 - 1) for j in (k, k + 1))
        f.relief(BLOCK, s.Polygon([(x0 + .02, 29.1), (x1 - .02, 29.1), (y1 - .03, 29.98), (y0 + .03, 29.98)]), -.02, .1 if k == 2 else .06)
    return hole.union(s.Polygon([(c - half, 29.1), (c + half, 29.1), (c + half + .42, 29.98), (c - half - .42, 29.98)]))


def glaze(f, hole, cols, rows, d=-.3):
    x0, y0, x1, y1 = hole.bounds
    f.relief(GLASS, hole, d, d, "none")
    for k in range(1, cols):
        x = x0 + (x1 - x0) * k / cols
        f.relief(DARK, s.box(x - .035, y0, x + .035, y1).intersection(hole), d + .03, d + .03, "none")
    for k in range(1, rows):
        y = y0 + (y1 - y0) * k / rows
        f.relief(DARK, s.box(x0, y - .035, x1, y + .035).intersection(hole), d + .03, d + .03, "none")


def door(f, c, half=.85, hood=True):
    """A door below a hood on two brackets."""
    hole = s.box(c - half, FLOOR, c + half, 29.55)
    f.relief(DARK, hole, -.4, -.4, "none")
    f.box(STONE, c - .04, c + .04, FLOOR, 29.5, -.4, -.36, (4,))
    f.relief(STONE, s.box(c - half - .3, FLOOR, c + half + .3, 29.85).difference(hole), 0, .12)
    for k in (-1, 1):
        f.box(STONE, c + k * (half + .42) - .13, c + k * (half + .42) + .13, 29.1, 29.9, 0, .42)
    f.box(STONE, c - half - .75, c + half + .75, 29.9, 30.13, 0, .6, ())
    f.box(STONE, c - half - .85, c + half + .85, 30.13, 30.35, 0, .72, ())
    return s.box(c - half - .3, FLOOR - .3, c + half + .3, 29.95)


def rough(f, a, b, holes, z0=26.2, z1=29.98, course=.42, long=1.05):
    """Courses of blocks with sunk joints between them. The holes stay free."""
    n = round((z1 - z0) / course)
    h = (z1 - z0) / n
    free = s.union_all(holes) if holes else s.Polygon()
    for k in range(n):
        y0, y1 = z0 + k * h, z0 + (k + 1) * h - .05
        m = max(1, round((b - a) / long))
        w = (b - a) / m
        cuts = [a, *[a + (j + (.5 if k % 2 else 0)) * w for j in range(0 if k % 2 else 1, m)], b]
        for x0, x1 in zip(cuts, cuts[1:]):
            block = s.box(x0 + (.025 if x0 > a else 0), y0, x1 - (.025 if x1 < b else 0), y1).difference(free)
            for part in s.get_parts(block):
                if part.geom_type == "Polygon" and part.area > .03:
                    c0, d0, c1, d1 = part.bounds
                    if part.area > .97 * (c1 - c0) * (d1 - d0):
                        f.box(BLOCK, c0, c1, d0, d1, 0, .05, (4,))
                    else:
                        f.relief(BLOCK, part, 0, .05)


def quoins(f, x, way_, z0=STRING + .35, z1=FRIEZE):
    """Long and short blocks up a corner. way_ says to which side of x they lie."""
    n = round((z1 - z0) / .42)
    h = (z1 - z0) / n
    for k in range(n):
        size = .95 if k % 2 else .6
        a, b = sorted((x, x + way_ * size))
        f.box(STONE, a, b, z0 + k * h, z0 + (k + 1) * h - .06, 0, .07, (4,))


def wall(f, a, b, holes, blocks=()):
    f.relief(WORN, s.box(a, DEPTH, b, STRING - .1).difference(s.union_all([*holes, s.Polygon()])), -.4, 0, "holes")
    f.relief(STONE, s.box(a, STRING - .1, b, FRIEZE + .1).difference(s.union_all([*holes, s.Polygon()])), -.4, 0, "holes")


def side(m, look, k):
    """The north or the south side, which are alike but for the door in the north."""
    f, g = Face(m, look, k * NAVE), Face(m, look, k * NARROW)
    lows = [low(f, c) for c in WINDOWS]
    wall(f, STEP, EAST, [*(tall(f, c) for c in WINDOWS), *(s.box(c - .8, 27.45, c + .8, 29.1) for c in WINDOWS)])
    rough(f, STEP, EAST, lows)
    quoins(f, STEP, 1), quoins(f, EAST, -1)
    if k > 0:
        gap = door(g, .5)
        inner = s.box(.5 - .85, FLOOR, .5 + .85, 29.55)
    else:
        gap = low(g, .5)
        inner = s.box(.5 - .8, 27.45, .5 + .8, 29.1)
    wall(g, WEST, STEP, [tall(g, .5), inner])
    rough(g, WEST, STEP, [gap])
    quoins(g, WEST, 1)
    f.box(BLOCK, STEP, EAST, DEPTH, 26.15, 0, .1), g.box(BLOCK, WEST, STEP, DEPTH, 26.15, 0, .1)      # the plinth


def west(m):
    f, g = Face(m, "west", BAY), Face(m, "west", WEST)
    gap = door(f, 0, 1.0)
    niches = [head(k * 2.75, .4, 32.05, 33.65) for k in (-1, 1)]
    panels = [s.box(k * 2.65 - .5, 35.15, k * 2.65 + .5, 35.85) for k in (-1, 1)]
    for hole in niches:
        f.relief(WORN, hole, -.35, -.35, "none")
        f.box(STONE, hole.centroid.x - .62, hole.centroid.x + .62, 31.82, 32, 0, .15)
        f.box(STONE, hole.centroid.x - .4, hole.centroid.x + .4, 31.3, 31.82, 0, .07, (4,))
    for hole in panels:
        f.relief(WORN, hole, -.12, -.12, "none")
    wall(f, -HALF, HALF, [tall(f, 0, .85, 31.8, 34.3), s.box(-1, FLOOR, 1, 29.55), *niches, *panels])
    rough(f, -HALF, HALF, [gap])
    quoins(f, -HALF, 1), quoins(f, HALF, -1)
    f.box(BLOCK, -HALF, HALF, DEPTH, 26.15, 0, .1)
    for k in (-1, 1):
        a, b = sorted((k * HALF, k * NARROW))
        c = k * 7.25
        gap = low(g, c)
        wall(g, a, b, [tall(g, c), s.box(c - .8, 27.45, c + .8, 29.1)])
        rough(g, a, b, [gap])
        quoins(g, k * NARROW, -k)
        g.box(BLOCK, a, b, DEPTH, 26.15, 0, .1)
        for name, z0, z1 in ((BLOCK, DEPTH, STRING), (STONE, STRING, CORNICE)):     # the sides of the middle bay and of the nave
            quad(m, name, at(BAY, k * HALF, z0), at(WEST, k * HALF, z0), at(WEST, k * HALF, z1), at(BAY, k * HALF, z1), way(0, k))
            quad(m, name, at(STEP, k * NARROW, z0), at(STEP, k * NAVE, z0), at(STEP, k * NAVE, z1), at(STEP, k * NARROW, z1), way(-1, 0))
    # The sloping cornices of the pediment. The level one runs round the whole church.
    low_, high = TOP - .02, 39.75
    half = HALF + OUT
    f.relief(STONE, s.Polygon([(-half + .7, CORNICE), (half - .7, CORNICE), (0, high - .3)]), -.3, 0, "none")
    for k in (-1, 1):
        f.relief(STONE, s.Polygon([(k * half, low_ - .1), (k * half, low_ + .1), (0, high + .1), (0, high - .35), (k * (half - 1.1), low_ - .1)]), -.2, OUT)
        for j in range(1, 11):
            x = k * (half - .9) * j / 11
            z = high - .35 - (high - .35 - low_) * j / 11 - .08
            f.box(STONE, x - .13, x + .13, z - .2, z + .1, 0, OUT - .2, (1, 4))
        a, b = at(BAY - OUT, k * half, low_ + .1), at(BAY - OUT, 0, high + .1)
        quad(m, COPPER, a, b, at(-1, 0, high + .1), at(-1, k * half, low_ + .1), way(0, 0, 1))


def east(m):
    """The chancel with a Venetian window, the ends of the nave beside it and the two low lobbies."""
    f, g = Face(m, "east", END), Face(m, "east", EAST)
    centre, wings = head(0, .95, 31.7, 34.2), [s.box(k * 2 - .45, 31.7, k * 2 + .45, 34.05) for k in (-1, 1)]
    glaze(f, centre, 3, 6)
    for hole in wings:
        glaze(f, hole, 2, 5)
    wall(f, -CHANCEL, CHANCEL, [centre, *wings])
    f.relief(STONE, head(0, 1.2, 34.2, 34.2).difference(centre), 0, .12)
    for k in (-1, 1):
        for x in (1.24, 2.7):
            f.box(STONE, k * x - .2, k * x + .2, 31.7, 34.05, 0, .16)
        a, b = sorted((k * 1, k * 2.95))
        f.box(STONE, a, b, 34.05, 34.4, 0, .26)
    f.box(STONE, -3, 3, 31.45, 31.7, 0, .28)
    rough(f, -CHANCEL, CHANCEL, [])
    quoins(f, -CHANCEL, 1), quoins(f, CHANCEL, -1)
    f.box(BLOCK, -CHANCEL, CHANCEL, DEPTH, 26.15, 0, .1)
    for k, look in ((-1, "south"), (1, "north")):
        a, b = sorted((k * CHANCEL, k * NAVE))
        wall(g, a, b, [])
        quoins(g, k * NAVE, -k)
        h = Face(m, look, k * CHANCEL)
        wall(h, EAST, END, [])
        quoins(h, END, -1)
    # The lobbies in the corners. The southern one is wider and has a window, the northern one a door.
    for ring, top in (([(EAST - .2, CHANCEL - .2), (END, CHANCEL - .2), (END, NAVE), (EAST - .2, NAVE)], 29.9), ([(EAST - .2, -NAVE), (31.36, -NAVE), (31.36, -1), (END - .2, -1), (END - .2, -CHANCEL + .2), (EAST - .2, -CHANCEL + .2)], 29.9)):
        band(m, BLOCK, ring, [(-.03, DEPTH), (-.03, top - .3), (.1, top - .25), (.1, top), (0, top)], True)
        flat(m, WORN, s.Polygon(ring), top)
    n, t = Face(m, "north", NAVE), Face(m, "south", -NAVE)
    rough(n, EAST + .05, END, [s.box(28.4, 25, 29.6, 28.7)], z1=29.5)
    n.relief(DARK, s.box(28.5, FLOOR, 29.5, 28.6), 0, .02, "none")
    hole = s.box(28.95, 27.3, 30.05, 28.8)
    rough(t, EAST + .05, 31.36, [hole], z1=29.5)
    t.relief(GLASS, hole, 0, .02, "none")


def mouldings(m):
    """The string course, the cornice with its brackets and the low wall on it, all round the church."""
    band(m, STONE, BODY, [(0, STRING - .1), (.1, STRING), (.1, STRING + .3), (0, STRING + .36)], True)
    band(m, STONE, BODY, [(0, FRIEZE - .1), (.08, FRIEZE - .06), (.08, FRIEZE + .02), (0, FRIEZE + .04), (0, FRIEZE + .3)], True)
    band(m, WORN, BODY, [(0, FRIEZE + .3), (.14, FRIEZE + .42), (.14, 36.78), (OUT - .1, 36.8), (OUT - .1, 36.98)], True)
    band(m, STONE, BODY, [(OUT - .1, 36.98), (OUT, CORNICE + .1), (OUT, CORNICE + .18), (.12, CORNICE + .22), (.12, TOP), (-.35, TOP), (-.35, EAVES - .2)], True)
    ring = [tuple(q) for q in offset(BODY, 0, True)]
    for q, step in along([*ring, ring[0]], .62, .2):
        n = np.array([step[1], -step[0]])
        c = [q + step * a + n * b for a, b in ((-.14, OUT - .18), (.14, OUT - .18), (.14, .1), (-.14, .1))]
        m.hexa(STONE, [at(*x, z) for z in (36.5, 36.79) for x in c], (1, 4))


def roof(m, ribs=True):
    """The copper roof: a gable in the east, two hips in the west."""
    rise = (RIDGE - EAVES) / (NAVE - .35)
    edge = NAVE - .35
    hip = (RIDGE - EAVES) / rise
    w = WEST + .35
    for k in (-1, 1):
        quad(m, COPPER, at(w, k * edge, EAVES), at(EAST, k * edge, EAVES), at(EAST, 0, RIDGE), at(w + hip, 0, RIDGE), way(0, k, 1))
        if ribs:
            for p in np.arange(w + 1.2, EAST, 1.25):
                top = max(0, edge - (p - w))    # the hips cut the seams short
                a, b = at(p, k * edge, EAVES), at(p, k * top, RIDGE - rise * top)
                m.beam(COPPER, a + [0, .02, 0], b + [0, .02, 0], .1, .1, way(0, k * rise, 1))
    tri(m, COPPER, at(w, -edge, EAVES), at(w, edge, EAVES), at(w + hip, 0, RIDGE), way(-1, 0, 1))
    # The gable over the nave and the lower roof of the chancel.
    tri(m, STONE, at(EAST, -edge, EAVES), at(EAST, edge, EAVES), at(EAST, 0, RIDGE), way(1, 0))
    m.beam(STONE, at(EAST - .15, -edge, EAVES + .12), at(EAST - .15, 0, RIDGE + .12), .5, .35, way(0, -rise, 1))
    m.beam(STONE, at(EAST - .15, edge, EAVES + .12), at(EAST - .15, 0, RIDGE + .12), .5, .35, way(0, rise, 1))
    half, top = CHANCEL + OUT, 39.25
    for k in (-1, 1):
        quad(m, COPPER, at(EAST, k * half, TOP), at(END + OUT, k * half, TOP), at(END + OUT, 0, top), at(EAST, 0, top), way(0, k, 1))
    f = Face(m, "east", END)
    f.relief(STONE, s.Polygon([(-half + .7, CORNICE), (half - .7, CORNICE), (0, top - .3)]), 0, 0, "none")
    for k in (-1, 1):
        f.relief(STONE, s.Polygon([(k * half, TOP - .12), (k * half, TOP), (0, top), (0, top - .4), (k * (half - 1.1), TOP - .12)]), -.2, OUT)


def square(half):
    """The corners of a square round the steeple, with the outside on the right."""
    return [(-half, -half), (half, -half), (half, half), (-half, half)]


def faces(m, half):
    return [Face(m, "south", -half), Face(m, "north", half), Face(m, "west", -half), Face(m, "east", half)]


def urn(m, a, b, z, k=1):
    turned(m, STONE, a, b, [(.34 * k, z), (.34 * k, z + .2 * k), (.13 * k, z + .32 * k), (.2 * k, z + .5 * k), (.4 * k, z + .85 * k), (.43 * k, z + 1.2 * k),
                            (.32 * k, z + 1.3 * k), (.12 * k, z + 1.6 * k), (0, z + 1.8 * k)], 8)


def steeple(m):
    # The rough base with a square window on each side.
    half = 3.47
    band(m, STONE, square(half), [(.1, 36.5), (.1, 38.75), (0, 38.85)], True)
    for f in faces(m, half):
        hole = s.box(-.72, 39.4, .72, 40.6)
        glaze(f, hole, 3, 3, -.25)
        f.relief(WORN, s.box(-half, 38.85, half, 41.4).difference(hole), -.25, 0, "holes")
        rough(f, -half, half, [s.box(-.72, 39.4, .72, 41.4), s.Polygon([(-.72, 40.6), (.72, 40.6), (1.1, 41.36), (-1.1, 41.36)])], 38.9, 41.36, .41, .95)
        for k in range(3):
            x0, x1 = (.72 * (2 * j / 3 - 1) for j in (k, k + 1))
            f.relief(BLOCK, s.Polygon([(x0 + .02, 40.6), (x1 - .02, 40.6), (x1 * 1.5 - .03, 41.36), (x0 * 1.5 + .03, 41.36)]), 0, .08)
        f.box(STONE, -.85, .85, 39.2, 39.4, 0, .1)
    band(m, WORN, square(half), [(0, 41.36), (.12, 41.4), (.12, 41.55), (.42, 41.68)], True)
    band(m, STONE, square(half), [(.42, 41.68), (.42, 41.82), (-.2, 41.95), (-.35, 42.05)], True)
    # The belfry: louvres in an arch between two pairs of pilasters, with small balusters below.
    half = 3.02
    band(m, STONE, square(half + .1), [(0, 41.9), (0, 42.2), (-.1, 42.22)], True)
    for f in faces(m, half):
        hole = head(0, .8, 43.2, 45.12)
        f.relief(DARK, hole, -.4, -.4, "none")
        for k in range(8):
            z = 43.5 + k * .31
            f.relief(WORN, s.box(-.8, z, .8, z + .15).intersection(hole), -.18, -.18, "none")
        f.relief(STONE, s.box(-.8, 42.95, .8, 43.2), -.3, -.3, "none")
        under = s.box(-.95, 42.25, .95, 42.95)
        f.relief(WORN, under, -.25, -.25, "none")
        for k in range(7):
            f.lathe(STONE, (k - 3) * .26, -.06, [(.07, 42.32), (.1, 42.5), (.045, 42.75), (.08, 42.9)], 5)
        f.box(STONE, -1, 1, 42.88, 43.02, -.2, .12)
        f.box(STONE, -.95, .95, 42.22, 42.32, -.2, .08)
        sunk = [s.box(*sorted((k * 1.88, k * 2.5))[:1], 42.4, sorted((k * 1.88, k * 2.5))[1], 42.85) for k in (-1, 1)]
        for x in sunk:
            f.relief(WORN, x, -.12, -.12, "none")
        f.relief(STONE, s.box(-half, 42.2, half, 46.5).difference(s.union_all([hole, under, *sunk])), -.4, 0, "holes")
        f.relief(STONE, head(0, 1.02, 45.12, 45.12).difference(hole), 0, .1)
        f.relief(STONE, s.Polygon([(-.12, 45.86), (.12, 45.86), (.2, 46.36), (-.2, 46.36)]), 0, .24)
        for k in (-1, 1):
            a, b = sorted((k * .8, k * 1.25))
            f.box(STONE, a, b, 44.95, 45.15, 0, .16)
            a, b = sorted((k * 1.8, k * 2.56))
            f.box(STONE, a, b, 44.75, 44.95, 0, .1, (4,))
            for x in (1.53, 2.77):
                f.box(STONE, k * x - .28, k * x + .28, 42.2, 42.45, 0, .22)
                f.box(STONE, k * x - .25, k * x + .25, 42.45, 46.05, 0, .16, (0, 1, 4))
                f.box(WORN, k * x - .28, k * x + .28, 46.05, 46.2, 0, .2)
                f.box(WORN, k * x - .34, k * x + .34, 46.2, 46.42, 0, .27)
    ring = []                                   # the entablature stands forward over the middle of each side
    for (x, y), (dx, dy) in zip(((0, -1), (1, 0), (0, 1), (-1, 0)), ((1, 0), (0, 1), (-1, 0), (0, -1))):
        o, d, h = np.array([x, y]), np.array([dx, dy]), half + .16
        ring += [o * h - d * h, o * h - d * 1.85, o * (h + .12) - d * 1.85, o * (h + .12) + d * 1.85, o * h + d * 1.85]
    band(m, STONE, ring, [(-.4, 46.4), (0, 46.4), (.03, 46.42), (.03, 46.66), (0, 46.68), (0, 47.02)], True)
    band(m, WORN, ring, [(0, 47.02), (.14, 47.1), (.14, 47.18), (.42, 47.32), (.42, 47.44)], True)
    band(m, STONE, ring, [(.42, 47.44), (.52, 47.58), (.52, 47.64), (-.6, 47.78)], True)
    for a in (-1, 1):
        for b in (-1, 1):
            urn(m, a * 3.12, b * 3.12, 47.6, .82)
    clocks(m)
    lantern(m)


def clocks(m):
    """The stage of the clocks: an eight-sided block with a curved cornice over each clock."""
    a, b = 2.72, 1.72
    ring = [(-b, -a), (b, -a), (a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b)]
    band(m, STONE, ring, [(.12, 47.7), (.12, 48), (0, 48.08), (0, 49.8), (-.35, 50.35), (-.35, 51.2)], True)
    for c, d in ((1, 0), (0, 1), (-1, 0), (0, -1)):         # its cornice stops at the clocks
        line = [(x * c - y * d, x * d + y * c) for x, y in ((1.6, -a), (b, -a), (a, -b), (a, -1.6))]
        band(m, STONE, line, [(0, 49.55), (.1, 49.6), (.32, 49.75), (.32, 49.9), (-.2, 50.15)])
    t = np.linspace(0, np.pi, 13)
    for f in faces(m, a):
        middle = s.box(-1.35, 48.05, 1.35, 49.3).union(s.Point(0, 49.25).buffer(1.35, quad_segs=6))
        f.relief(STONE, middle, -1, .14)
        arc = [(1.42 * np.cos(q), 49.32 + 1.42 * np.sin(q)) for q in t]
        hood = s.LineString([(1.95, 49.8), (1.6, 49.84), *arc[2:-2], (-1.6, 49.84), (-1.95, 49.8)]).buffer(.11, cap_style="flat", join_style="mitre")
        f.relief(STONE, hood, -.9, .4)
        f.relief(DARK, s.Point(0, 49.3).buffer(1.2, quad_segs=6), .14, .24)
        f.relief(PALE, s.Point(0, 49.3).buffer(1.02, quad_segs=6), .24, .27)
        for k in range(12):
            q = k * np.pi / 6
            line = s.LineString([(r * np.sin(q), 49.3 + r * np.cos(q)) for r in (.62, .93)])
            f.relief(DARK, line.buffer(.05, cap_style="flat"), .285, .285, "none")
        ring_ = s.Point(0, 49.3)
        f.relief(GOLD, ring_.buffer(.58, quad_segs=5).difference(ring_.buffer(.53, quad_segs=5)), .285, .285, "none")
        for q, r, w in ((np.radians(305), .5, .05), (np.radians(5), .85, .035)):
            f.relief(DARK, s.LineString([(0, 49.3), (r * np.sin(q), 49.3 + r * np.cos(q))]).buffer(w, cap_style="flat"), .3, .3, "none")
        for k in (-1, 1):                       # the scrolls beside the clock
            f.relief(STONE, s.Polygon([(k * 1.3, 48.08), (k * 1.72, 48.08), (k * 1.72, 48.5), (k * 1.5, 48.75), (k * 1.5, 49.5), (k * 1.3, 49.5)]), 0, .2)
            f.relief(STONE, s.Point(k * 1.52, 48.42).buffer(.24, quad_segs=2), .2, .3)
    for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1)):       # the round hollows in the slanting sides
        p0, p1 = (x * b, y * a), (x * a, y * b)
        f = Slant(m, p0, p1, (0, 0))
        size = np.hypot(a - b, a - b)
        f.relief(WORN, s.Point(size / 2, 48.85).buffer(.45, quad_segs=3), .02, .02, "none")


def lantern(m):
    """The lantern with eight open arches and a column at each corner, a balustrade, a small attic and the spire."""
    start, r = np.pi / 8, 2.2
    turned(m, STONE, 0, 0, [(2.72, 50.3), (2.72, 51.1), (r, 51.2)], 8, start)
    corners = [np.array([np.cos(start + k * np.pi / 4), np.sin(start + k * np.pi / 4)]) for k in range(9)]
    for o, o1 in zip(corners, corners[1:]):
        f = Slant(m, o * r, o1 * r, (0, 0))
        size = np.linalg.norm(o1 - o) * r
        c = size / 2
        hole, panel = head(c, .37, 51.3, 52.74), s.box(c - .36, 54.02, c + .36, 54.62)
        f.relief(DARK, hole, -.4, -.4, "none")
        f.relief(WORN, panel, -.12, -.12, "none")
        f.relief(STONE, s.box(0, 51.1, size, 55.1).difference(s.union_all([hole, panel])), -.4, 0, "holes")
        f.box(STONE, .1, size - .1, 53.55, 53.72, 0, .07, (4,))
        out = o * 2.42
        turned(m, STONE, *out, [(.29, 51.15), (.29, 51.35), (.22, 51.45), (.22, 52.8), (.19, 54.45)], 8)
        turned(m, WORN, *out, [(.19, 54.45), (.34, 54.6), (.34, 54.8)], 8)
        # Over each column the entablature and the balustrade stand forward.
        t = np.array([-o[1], o[0]])
        for w, d0, d1, z0, z1, skip in ((.27, 2, 2.68, 54.8, 55.2, (1,)), (.4, 2, 2.82, 55.2, 55.42, ()), (.45, 2, 2.9, 55.42, 55.62, ()), (.24, 2.2, 2.7, 55.62, 56.85, (0,)), (.3, 2.15, 2.77, 56.85, 57.0, ())):
            m.hexa(STONE, [at(*(o * d + t * q), z) for z in (z0, z1) for d, q in ((d0, -w), (d1, -w), (d1, w), (d0, w))], skip)
        urn(m, *(o * 2.46), 56.98, .52)
        a_, b_ = o * 2.42 + t * .25, o1 * 2.42 - np.array([-o1[1], o1[0]]) * .25
        g = Slant(m, a_, b_, (0, 0))
        span = np.linalg.norm(b_ - a_)
        for z0, z1 in ((55.62, 55.8), (56.68, 56.88)):
            g.box(STONE, 0, span, z0, z1, -.12, .12, (0,) if z0 < 56 else ())
        for k in range(4):
            g.lathe(STONE, (k + .5) * span / 4, 0, [(.075, 55.8), (.11, 56.05), (.05, 56.42), (.085, 56.68)], 5)
    turned(m, STONE, 0, 0, [(r, 54.95), (r + .12, 55), (r + .12, 55.2), (2.55, 55.35), (2.55, 55.5), (2.64, 55.58), (2.64, 55.64), (1.62, 55.7), (1.62, 58.05), (1.7, 58.1), (1.9, 58.35), (1.9, 58.55), (1.5, 58.75),
                            (1.36, 58.85)], 8, start)
    for o, o1 in zip(corners, corners[1:]):     # sunk panels and small scrolls on the attic
        f = Slant(m, o * 1.62, o1 * 1.62, (0, 0))
        size = np.linalg.norm(o1 - o) * 1.62
        f.relief(WORN, s.box(.32, 57.2, size - .32, 57.85), .02, .02, "none")
        t = np.array([-o[1], o[0]])
        m.hexa(STONE, [at(*(o * d + t * q), z) for z, d1 in ((56.9, 1.98), (57.9, 1.74)) for d, q in ((1.5, -.1), (d1, -.1), (d1, .1), (1.5, .1))], (0,))
    foot, top = (1.34, 58.8), (.4, 67.1)
    at_ = lambda z: np.interp(z, (foot[1], top[1]), (foot[0], top[0]))
    rings = [foot]
    for z in (60.0, 61.3, 62.6, 63.9, 65.2, 66.3):          # the raised bands of the spire
        rings += [(at_(z), z), (at_(z) + .07, z + .03), (at_(z + .55) + .07, z + .55), (at_(z + .6), z + .6)]
    turned(m, STONE, 0, 0, [*rings, top, (.2, 67.25)], 8, start)
    turned(m, GOLD, 0, 0, [(.2, 67.2), (.24, 67.5), (.12, 67.6), (.28, 67.76), (.38, 68.02), (.28, 68.28), (.12, 68.42), (.07, 69.2), (.12, 69.3), (.06, 69.4), (.06, 70.4), (.14, 70.5), (0, 70.75)], 8)
    m.hexa(GOLD, [at(a, b, z) for z in (69.75, 70.15) for a, b in ((-1.05, -.05), (.75, -.05), (.75, .05), (-1.05, .05))])


def full():
    m = Model(MATERIALS)
    side(m, "north", 1)
    side(m, "south", -1)
    west(m)
    east(m)
    mouldings(m)
    roof(m)
    steeple(m)
    return m


def far():
    """The simple file, which is the solid shape as well. The church is closed on all sides."""
    m = Model(MATERIALS)
    band(m, BLOCK, BODY, [(.06, DEPTH), (.06, STRING)], True)
    band(m, STONE, BODY, [(.06, STRING), (0, STRING + .1), (0, 36.7), (OUT, 36.85), (OUT, CORNICE + .2), (.1, CORNICE + .2), (.1, TOP), (-.35, TOP), (-.35, EAVES - .2)], True)
    roof(m, False)
    high, half = 39.8, HALF + OUT
    for k in (-1, 1):
        quad(m, COPPER, at(BAY - OUT, k * half, TOP), at(BAY - OUT, 0, high), at(-1, 0, high), at(-1, k * half, TOP), way(0, 0, 1))
    tri(m, STONE, at(BAY - OUT, -half, TOP), at(BAY - OUT, half, TOP), at(BAY - OUT, 0, high), way(-1, 0))
    for ring in ([(EAST - .2, CHANCEL - .2), (END, CHANCEL - .2), (END, NAVE), (EAST - .2, NAVE)], [(EAST - .2, -NAVE), (31.36, -NAVE), (31.36, -1), (END - .2, -1), (END - .2, -CHANCEL + .2), (EAST - .2, -CHANCEL + .2)]):
        band(m, BLOCK, ring, [(.05, DEPTH), (.05, 29.9)], True)
        flat(m, WORN, s.Polygon(offset(ring, .05, True)), 29.9)
    lights = [(Face(m, look, k * NAVE + (.08 * k)), WINDOWS) for look, k in (("north", 1), ("south", -1))]
    lights += [(Face(m, look, k * NARROW + (.08 * k)), [.5]) for look, k in (("north", 1), ("south", -1))] + [(Face(m, "west", WEST - .08), [-7.25, 7.25]), (Face(m, "west", BAY - .08), [0])]
    for f, places in lights:
        for c in places:
            f.relief(GLASS, head(c, .8, SILL, SPRING, steps=4), 0, 0, "none")
            f.relief(GLASS if len(places) > 1 else DARK, s.box(c - .8, 27.45 if len(places) > 1 else FLOOR, c + .8, 29.1), 0, 0, "none")
    f = Face(m, "east", END + .08)
    f.relief(GLASS, head(0, .95, SILL, 34.2, steps=4), 0, 0, "none")
    # The steeple.
    band(m, BLOCK, square(3.5), [(0, 36.5), (0, 41.4)], True)
    band(m, STONE, square(3.5), [(0, 41.4), (.4, 41.65), (.4, 41.82), (-.3, 42)], True)
    band(m, STONE, square(3.12), [(0, 41.9), (0, 46.9), (.6, 47.4), (.6, 47.62), (-.9, 47.78)], True)
    a, b = 2.72, 1.72
    ring = [(-b, -a), (b, -a), (a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b)]
    band(m, STONE, ring, [(.05, 47.7), (0, 49.55), (.3, 49.75), (.3, 49.9), (-.35, 50.35), (-.35, 51.2)], True)
    for f in faces(m, 3.16):
        f.relief(DARK, head(0, .8, 43.2, 45.12, steps=4), 0, 0, "none")
    for f in faces(m, 3.55):
        f.relief(GLASS, s.box(-.72, 39.4, .72, 40.6), 0, 0, "none")
    for f in faces(m, a):
        f.relief(STONE, s.Point(0, 49.3).buffer(1.45, quad_segs=2), -.9, .3)
        f.relief(DARK, s.Point(0, 49.3).buffer(1.2, quad_segs=2), .33, .33, "none")
        f.relief(PALE, s.Point(0, 49.3).buffer(.95, quad_segs=2), .36, .36, "none")
    start = np.pi / 8
    turned(m, STONE, 0, 0, [(2.72, 50.3), (2.72, 51.1), (2.36, 51.2), (2.36, 54.9), (2.8, 55.45), (2.8, 55.62), (2.6, 55.62), (2.6, 56.95), (1.7, 57), (1.62, 58.05), (1.9, 58.4), (1.4, 58.8), (.44, 67.1), (0, 67.3)], 8, start)
    turned(m, GOLD, 0, 0, [(.2, 67.2), (.4, 68.02), (.1, 68.5), (0, 70.75)], 5)
    for k in range(8):
        t = k * np.pi / 4
        o, x = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
        c, d = (o * 2.21 + x * q for q in (-.38, .38))
        quad(m, DARK, at(*c, 51.3), at(*d, 51.3), at(*d, 53.05), at(*c, 53.05), way(*o))
    for a in (-1, 1):
        for b in (-1, 1):
            turned(m, STONE, a * 3.12, b * 3.12, [(.35, 47.5), (.4, 48.7), (0, 49.3)], 4)
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
far().save(here.with_name(here.stem + "-far.glb"))
