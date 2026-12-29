"""St Patrick's Church, Soho Square, by John Kelly, 1893: red brick, with an Italian bell tower over the front, a porch
with columns, and a long nave behind it on Sutton Row.

p goes east along Sutton Row from the front, q to the north, z is above sea level, all in metres. OSM gives the front and
the south side. The survey gives the roofs, and the north side and the east end, which stand up to 1.3 m further out than in
OSM. Two photos with fitted cameras give the heights and the bays. The walls that touch a neighbour are plain."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 24.77                               # where the map puts y = 0
DEPTH = 22.5                                # the foot of all walls
BRICK, BROWN, STONE, LEAD, SLATE, GLASS, DARK, PALE = "brick", "brick:brown", "stone", "roof:lead", "roof:slate", "glass", "dark", "pale"
MATERIALS = {BRICK: (0xA26F5C, 0, .9), BROWN: (0x8F7B5F, 0, .9), STONE: (0xD3CBBB, 0, .85), LEAD: (0xA2A6A6, .1, .7), SLATE: (0x75787B, 0, .85), GLASS: (0x3A4146, .1, .25),
             DARK: (0x24221F, 0, .8), PALE: (0xE2DDD0, 0, .7)}

TURN = np.radians(24.3)
U, V = np.array([np.cos(TURN), np.sin(TURN)]), np.array([-np.sin(TURN), np.cos(TURN)])
CORNER = np.array([529744.66 - 529770, 181266.5 - 181270])   # p = 0, q = 0, seen from the origin of the entry

NORTH, SOUTH = -1.0, -7.3                   # the block below the tower
STEP, AISLE, EAST, WALL = 9.5, .85, 53.2, -9.5      # the aisle stands forward from here, and its east wall ends there
NAVE, NAVE_S, GABLE, END = -.3, -13.05, 17.3, 45.9      # the nave with its two gables
FIRST, SECOND, FLAT, EAVES, RIDGE = 33.8, 37.55, 38, 40.75, 44.4        # the two cornices, the roof behind the tower, the nave
TOWER = 0, 5.8, -7.25, -1.35
APSE, ROUND = (47.1, -7.4), 5.65            # the middle and the radius of the apse
BAYS = [11.95 + 4.85 * k for k in range(9)]
MIDDLE = -4                                 # the middle of the porch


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


def prism(m, wall, top, ring, z0, z1):
    """A plain block. The outline can go round either way."""
    ring = np.asarray(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)[:-1]
    band(m, wall, ring, [(0, z0), (0, z1)], True)
    flat(m, top, s.Polygon(ring), z1)


def glaze(f, hole, cols, rows, d=-.28):
    x0, y0, x1, y1 = hole.bounds
    f.relief(GLASS, hole, d, d, "none")
    for k in range(1, cols):
        x = x0 + (x1 - x0) * k / cols
        f.relief(PALE, s.box(x - .03, y0, x + .03, y1).intersection(hole), d + .03, d + .03, "none")
    for k in range(1, rows):
        y = y0 + (y1 - y0) * k / rows
        f.relief(PALE, s.box(x0, y - .03, x1, y + .03).intersection(hole), d + .03, d + .03, "none")


def arched(f, c, half, z0, spring, cols=2, rows=5):
    """A window with a round head and a raised ring of brick."""
    hole = head(c, half, z0, spring)
    glaze(f, hole, cols, rows)
    f.relief(BRICK, head(c, half + .16, spring, spring).difference(hole), 0, .07)
    f.box(LEAD, c - half - .1, c + half + .1, z0 - .1, z0, 0, .12)
    return hole


def lower(f, c, look="window", half=1.35):
    """A bay of the ground storey: a flat arch of raised brick with a window, a round light or a door below it."""
    f.relief(BRICK, head(c, half + .2, 30.85, 30.85).difference(head(c, half, 30.85, 30.85)), 0, .09)
    for k in (-1, 1):
        a, b = sorted((c + k * half, c + k * (half + .32)))
        f.box(BRICK, a, b, 30.7, 30.85, 0, .1)
    if look == "window":
        hole = s.box(c - .62, 28, c + .62, 30.55)
        glaze(f, hole, 3, 7)
        f.relief(BRICK, s.box(c - .85, 27.85, c + .85, 30.8).difference(hole), 0, .1)
        f.box(STONE, c - .95, c + .95, 27.7, 27.88, 0, .16)
        return [hole]
    if look == "round":
        eye, hole = s.Point(c, 31.4).buffer(.42, quad_segs=4), s.box(c - .95, 27.1, c + .95, 28.95)
        glaze(f, eye, 2, 2), glaze(f, hole, 3, 3)
        f.relief(BRICK, s.Point(c, 31.4).buffer(.62, quad_segs=4).difference(eye), 0, .08)
        for x in (-.32, .32):
            f.box(BRICK, c + x - .07, c + x + .07, 27.1, 28.95, -.28, 0, (0, 1))
        f.box(STONE, c - 1.1, c + 1.1, 26.95, 27.1, 0, .14)
        return [eye, hole]
    if look == "door":                      # the side door with a small statue over it
        hole = s.box(c - .6, 25.4, c + .6, 28.1)
        f.relief(DARK, hole, -.3, -.3, "none")
        f.relief(STONE, s.box(c - .85, 25.2, c + .85, 28.35).difference(hole), 0, .12)
        f.box(STONE, c - .95, c + .95, 28.35, 28.55, 0, .25)
        f.relief(STONE, s.Polygon([(c - .5, 28.55), (c + .5, 28.55), (c + .5, 29.5), (c, 29.85), (c - .5, 29.5)]), 0, .18)
        return [hole]
    if look == "small":                     # the last bay in the east
        top, hole = head(c, .45, 30.1, 31.3), s.box(c - .8, 26.7, c + .8, 28.9)
        glaze(f, top, 2, 4), glaze(f, hole, 3, 4)
        f.box(STONE, c - .9, c + .9, 27.55, 27.7, -.2, .1)
        return [top, hole]
    return []


def strip(f, x, z0, z1, half=.28, d=.1):
    """A flat pier of brick with a simple base and head."""
    f.box(BRICK, x - half, x + half, z0, z1, 0, d, (0, 1, 4))
    f.box(BRICK, x - half - .06, x + half + .06, z1 - .3, z1 - .12, 0, d + .07)


def ground_storey(m):
    f, g = Face(m, "north", NORTH), Face(m, "north", AISLE)
    holes = [h for c in (2.45, 6.95) for h in lower(f, c)]
    f.relief(BRICK, s.box(0, DEPTH, STEP, FIRST).difference(s.union_all(holes)), -.3, 0, "holes")
    for x in (.3, 4.45, 4.95, 9.1):
        strip(f, x, 26.6, 32.75, .2)
    looks = ["window", "round", "", "", "door", "", "", "", "small"]
    holes = [h for c, look in zip(BAYS, looks) for h in lower(g, c, look)]
    g.relief(BRICK, s.box(STEP, DEPTH, EAST, FIRST).difference(s.union_all(holes)), -.3, 0, "holes")
    for k in range(10):
        x = STEP + .3 if k == 0 else EAST - .3 if k == 9 else BAYS[k] - 2.425
        strip(g, x, 26.4, 32.75)
    for k in (2, 4, 6, 8):                  # the rain pipes
        g.box(DARK, BAYS[k] - 2.02, BAYS[k] - 1.9, 25, 33.3, .02, .14, (0, 1, 4))
    quad(m, BRICK, at(STEP, NORTH, DEPTH), at(STEP, AISLE, DEPTH), at(STEP, AISLE, FIRST), at(STEP, NORTH, FIRST), way(-1, 0))
    h = Face(m, "east", EAST)
    h.relief(BRICK, s.box(WALL, DEPTH, AISLE, FIRST + .35), 0, 0, "none")
    h.box(LEAD, WALL, AISLE, FIRST + .35, FIRST + .45, -.4, .06, ())
    h.box(STONE, WALL, AISLE, DEPTH, 25.35, 0, .08)
    quad(m, BRICK, at(EAST, WALL, DEPTH), at(EAST - 2, WALL, DEPTH), at(EAST - 2, WALL, FIRST + .35), at(EAST, WALL, FIRST + .35), way(0, -1))
    # The plinth and the cornice along the street.
    street = [(EAST, AISLE), (STEP, AISLE), (STEP, NORTH), (0, NORTH), (0, SOUTH)]
    for line in (street[:-1] + [(0, MIDDLE + 1.8)], [(0, MIDDLE - 1.8), (0, SOUTH)]):      # the porch interrupts the plinth
        band(m, BRICK, line, [(.16, DEPTH), (.16, 26.2), (.1, 26.35), (0, 26.4)])
    band(m, BRICK, street, [(0, 32.75), (.08, 32.78), (.08, 32.95), (.02, 32.98), (.02, 33.2), (.14, 33.3), (.14, 33.4), (.3, 33.55), (.3, 33.66)])
    band(m, LEAD, street, [(.3, 33.66), (.4, 33.72), (.4, FIRST), (0, FIRST + .08)])
    flat(m, LEAD, s.box(STEP, NORTH - .2, EAST, AISLE).union(s.box(END, WALL, EAST, AISLE)), FIRST + .08)


def upper_storey(m):
    """The storey with the pairs of round windows, below the clerestory and the flat roof behind the tower."""
    f, g = Face(m, "north", NORTH), Face(m, "north", NAVE + .1)
    holes = [arched(f, 2.45, .62, 34.5, 36.1, 3, 6)] + [arched(f, c + k * .85, .5, 34.55, 36.15, 2, 6) for c in (6.95, BAYS[0]) for k in (-1, 1)]
    open_ = [head(15.6 + k * .75, .5, 34.4, 36.15) for k in (-1, 1)]
    for hole in open_:
        f.relief(DARK, hole, -.3, -.3, "none")
        f.relief(BRICK, head(hole.centroid.x, .66, 36.15, 36.15).difference(hole), 0, .07)
    f.relief(BRICK, s.box(0, FIRST, GABLE, SECOND).difference(s.union_all([*holes, *open_])), -.3, 0, "holes")
    for x in (.3, 4.7, 9.4, 13.95, 17.05):
        strip(f, x, FIRST + .1, 36.9, .22)
    quad(m, BRICK, at(GABLE, NORTH, FIRST), at(GABLE, NAVE + .1, FIRST), at(GABLE, NAVE + .1, SECOND), at(GABLE, NORTH, SECOND), way(-1, 0))
    holes = [arched(g, c + k * .75, .45, 34.5, 36, 2, 5) for c in BAYS[2:8] for k in (-1, 1)]
    g.relief(BRICK, s.box(GABLE, FIRST, END, SECOND - .1).difference(s.union_all(holes)), -.3, 0, "holes")
    for c in BAYS[2:8]:                     # the curved lead covers of the buttresses
        x = c - 2.42
        t = np.linspace(0, np.pi / 2, 7)
        curve = [(AISLE - .05 - (AISLE - NAVE - .2) * np.sin(a), FIRST + .1 + 2.9 * (1 - np.cos(a))) for a in t]
        for (q0, z0), (q1, z1) in zip(curve, curve[1:]):
            quad(m, LEAD, at(x - .2, q0, z0), at(x + .2, q0, z0), at(x + .2, q1, z1), at(x - .2, q1, z1), way(0, 1, .5))
            for k in (-1, 1):
                quad(m, BRICK, at(x + k * .17, q0, FIRST), at(x + k * .17, q1, FIRST), at(x + k * .17, q1, z1), at(x + k * .17, q0, z0), way(k, 0))
    band(m, BRICK, [(GABLE, NORTH), (0, NORTH), (0, SOUTH)], [(0, 36.9), (.07, 36.93), (.07, 37.05), (.02, 37.08), (.02, 37.18), (.22, 37.35), (.22, 37.42)])
    band(m, LEAD, [(GABLE, NORTH), (0, NORTH), (0, SOUTH)], [(.22, 37.42), (.3, 37.46), (.3, SECOND), (0, SECOND + .08)])
    band(m, BRICK, [(END, NAVE + .1), (GABLE, NAVE + .1)], [(0, 36.9), (.08, 36.95), (.08, 37.1), (.18, 37.25), (.18, 37.35)])
    band(m, LEAD, [(END, NAVE + .1), (GABLE, NAVE + .1)], [(.18, 37.35), (.25, 37.4), (.25, 37.48), (-.1, 37.6)])


def nave(m, far=False):
    f = Face(m, "north", NAVE)
    f.relief(BRICK, s.box(GABLE, SECOND - .1, END, EAVES), 0, 0, "none")
    if not far:
        for c in BAYS[2:8]:                 # three narrow blind arches in each bay
            f.relief(BRICK, s.box(c - 2.42, 37.65, c + 2.42, 40.2).difference(s.union_all([head(c + k * 1.3, .42, 37.95, 39.35, steps=6) for k in (-1, 0, 1)])), 0, .1)
            f.box(BRICK, c - 2.42 - .2, c - 2.42 + .2, 37.6, 40.2, 0, .18, (0, 1, 4))
        band(m, BRICK, [(END, NAVE), (GABLE, NAVE)], [(.1, 40.2), (.2, 40.35), (.2, 40.45), (.34, 40.6), (.34, 40.68)])
    middle = (NAVE + NAVE_S) / 2
    rise = (RIDGE - EAVES) / (middle - NAVE_S)
    out = .4
    for k in (-1, 1):
        q = middle + k * ((NAVE - NAVE_S) / 2 + out)
        quad(m, SLATE, at(GABLE - .1, q, EAVES - out * rise + .1), at(END + .1, q, EAVES - out * rise + .1), at(END + .1, middle, RIDGE + .1), at(GABLE - .1, middle, RIDGE + .1), way(0, k, 1))
        quad(m, LEAD, at(GABLE - .1, q, EAVES - out * rise - .08), at(END + .1, q, EAVES - out * rise - .08), at(END + .1, q, EAVES - out * rise + .1), at(GABLE - .1, q, EAVES - out * rise + .1), way(0, k))
    for look, p in (("west", GABLE), ("east", END)):
        g = Face(m, look, p)
        g.relief(BRICK, s.Polygon([(NAVE_S, SECOND - 8), (NAVE, SECOND - 8), (NAVE, EAVES), (middle, RIDGE), (NAVE_S, EAVES)]), 0, 0, "none")
        if not far:
            for k in (-1, 1):               # the moulded slopes of the gable
                q = middle + k * ((NAVE - NAVE_S) / 2 + out)
                g.relief(BRICK, s.Polygon([(q, EAVES - out * rise - .45), (q, EAVES - out * rise + .05), (middle, RIDGE + .06), (middle, RIDGE - .5)]), 0, .22)
            g.box(BRICK, NAVE_S - .3, NAVE + .3, EAVES - .35, EAVES - .1, 0, .16)
            if look == "east":              # the window beside the apse
                g.relief(GLASS, head(-1.05, .5, 35.4, 38.6), 0, .03, "none")
                g.relief(BRICK, head(-1.05, .68, 35.4, 38.6).difference(head(-1.05, .5, 35.4, 38.6)), 0, .1)
    if not far:
        box(m, STONE, GABLE - .1, GABLE + .1, middle - .09, middle + .09, RIDGE + .05, RIDGE + 1.5)
        box(m, STONE, GABLE - .1, GABLE + .1, middle - .5, middle + .5, RIDGE + .95, RIDGE + 1.13, ())
    # The plain south side, down to the ground.
    quad(m, BRICK, at(GABLE + 1.9, NAVE_S, DEPTH), at(END, NAVE_S, DEPTH), at(END, NAVE_S, EAVES), at(GABLE + 1.9, NAVE_S, EAVES), way(0, -1))
    quad(m, BRICK, at(GABLE, NAVE_S, 30), at(GABLE + 1.9, NAVE_S, 30), at(GABLE + 1.9, NAVE_S, EAVES), at(GABLE, NAVE_S, EAVES), way(0, -1))


def apse(m, sides=24, far=False):
    """The round east end in two stages under a low half cone."""
    t = np.linspace(-np.pi / 2, np.pi / 2, sides // 2 + 1)
    line = [(APSE[0], APSE[1] - ROUND), *[(APSE[0] + ROUND * np.cos(a), APSE[1] + ROUND * np.sin(a)) for a in t[1:-1]], (APSE[0], APSE[1] + ROUND)]
    line = [(END - .1, APSE[1] - ROUND), *line, (END - .1, APSE[1] + ROUND)]
    if far:
        rows = [(BRICK, [(0, DEPTH), (0, 40.2)]), (LEAD, [(.35, 40.2), (.35, 40.45)])]
    else:
        rows = [(BRICK, [(0, DEPTH), (0, 36.7), (.1, 36.75), (.1, 36.95), (.03, 37), (.03, 37.2), (.26, 37.4)]), (LEAD, [(.26, 37.4), (.33, 37.45), (.33, 37.55), (0, 37.7)]),
                (BRICK, [(0, 37.7), (0, 39.4), (.08, 39.43), (.08, 39.6), (.03, 39.65), (.03, 39.95), (.28, 40.2)]), (LEAD, [(.28, 40.2), (.36, 40.25), (.36, 40.4)])]
    for name, profile in rows:
        band(m, name, line, profile)
    edge = offset(line, .36)
    top = at(APSE[0] - .4, APSE[1], 43)
    for a, b in zip(edge, edge[1:]):
        tri(m, LEAD, at(*a, 40.42), at(*b, 40.42), top, way(0, 0, 1))


def tower(m):
    p0, p1, q0, q1 = TOWER
    ring = [(p0, q0), (p1, q0), (p1, q1), (p0, q1)]
    walls = [(Face(m, "west", p0), q0, q1, 1), (Face(m, "east", p1), q0, q1, 1), (Face(m, "north", q1), p0, p1, 0), (Face(m, "south", q0), p0, p1, 0)]
    band(m, BRICK, ring, [(0, SECOND), (0, 38.35), (.06, 38.4), (.06, 38.95), (.16, 39.05)], True)
    band(m, LEAD, ring, [(.16, 39.05), (.24, 39.1), (.24, 39.2), (0, 39.3)], True)
    for f, a, b, wide in walls:
        c, half = (a + b) / 2, (b - a) / 2
        # The tall shaft with a sunk panel between piers.
        panel = s.box(c - 1.35, 39.7, c + 1.35, 45.1)
        slots = s.union_all([s.box(c + k * .9 - .3, 40, c + k * .9 + .3, 43.2) for k in (-1, 0, 1)])
        f.relief(BRICK, s.box(a, 39.2, b, 46.4).difference(panel), -.12, 0, "holes")
        f.relief(BRICK, panel.difference(slots), -.22, -.12, "holes")
        f.relief(BRICK, slots, -.22, -.22, "none")
        f.box(BRICK, c - 1.35, c + 1.35, 43.5, 43.75, -.12, 0)
        for k in (-1, 1):
            f.box(BRICK, c + k * (half - .42) - .42, c + k * (half - .42) + .42, 39.3, 45.7, 0, .08, (0, 1))
        # The belfry: two open arches between piers, then a round light below the eaves.
        lights = [head(c + k * .74, .46, 48.9, 51.8) for k in (-1, 1)]
        lunette = head(c, 1.0, 53.7, 53.7)
        for hole in lights:
            f.relief(DARK, hole, -.55, -.55, "none")
            f.relief(BRICK, head(hole.centroid.x, .66, 51.8, 51.8).difference(hole), 0, .08)
            f.box(BRICK, hole.centroid.x - .46, hole.centroid.x + .46, 48.9, 49.6, -.5, -.42, (0, 4))
        f.relief(DARK, lunette, -.5, -.5, "none")
        f.relief(BRICK, head(c, 1.35, 53.7, 53.7, steps=12).difference(lunette), 0, .1)
        f.relief(BRICK, s.box(a, 48.4, b, 56.2).difference(s.union_all([*lights, lunette])), -.55, 0, "holes")
        for k in (-1, 1):
            f.box(BRICK, c + k * (half - .42) - .42, c + k * (half - .42) + .42, 48.6, 53.1, 0, .1, (0, 1))
        f.row(BRICK, a, b, .75, .22, 55.75, 56.2, 0, .5)
    band(m, BRICK, ring, [(0, 46.4), (.06, 46.42), (.06, 46.6), (.12, 46.65), (.3, 46.85), (.34, 46.9), (.34, 47.05), (.1, 47.2), (.1, 48.3)], True)
    band(m, LEAD, ring, [(.1, 48.3), (.2, 48.36), (.2, 48.46), (0, 48.56)], True)
    band(m, LEAD, ring, [(0, 53.2), (.14, 53.25), (.14, 53.36), (0, 53.45)], True)
    band(m, BRICK, ring, [(0, 55.3), (.1, 55.35), (.1, 55.55), (0, 55.6)], True)
    band(m, DARK, ring, [(0, 56.15), (.95, 56.35), (.95, 56.6)], True)
    band(m, LEAD, ring, [(.95, 56.6), (1, 56.6), (1, 56.72), (-2.05, 58.35)], True)
    c = (p0 + p1) / 2, (q0 + q1) / 2
    turned(m, LEAD, *c, [(1.35, 57.9), (1.35, 58.2), (1.05, 58.45), (.95, 58.6), (.55, 58.9), (.5, 59.2), (.25, 59.4), (.3, 59.6), (0, 59.8)], 8, np.pi / 8)


def front(m):
    """The front below the tower: the porch, the niche with the saint and the piers beside them."""
    f = Face(m, "west", 0)
    c = MIDDLE
    door = s.box(c - .85, 25.85, c + .85, 29.8)
    niche = head(c, .55, 34.35, 36.1)
    f.relief(DARK, door, -.5, -.5, "none")
    f.box(DARK, c - .05, c + .05, 25.9, 29, -.5, -.42, (4,))
    f.relief(STONE, s.box(c - 1.12, 25.7, c + 1.12, 30.1).difference(door), 0, .12)
    f.reveal(STONE, door, -.5, 0)
    f.relief(BRICK, niche, -.45, -.45, "none")
    f.relief(BRICK, s.box(SOUTH, DEPTH, NORTH, SECOND).difference(s.union_all([door, niche])), 0, 0, "none")
    f.reveal(BRICK, niche, -.45, 0)
    f.relief(BRICK, head(c, .8, 34.35, 36.1).difference(niche), 0, .1)
    f.box(STONE, c - .7, c + .7, 34.15, 34.35, 0, .25)
    f.lathe(PALE, c, -.12, [(.32, 34.35), (.3, 34.6), (.24, 35.1), (.28, 35.55), (.1, 35.75), (.14, 35.85), (.13, 36.02), (0, 36.12)], 8)      # the statue
    for x in (NORTH - .3, NORTH - 1.05, SOUTH + 1.05, SOUTH + .3):
        strip(f, x, FIRST + .1, 36.9, .24)
    for x in (NORTH - .28, SOUTH + .28):
        strip(f, x, 26.6, 32.75, .22)
    porch(m, f, c)


def porch(m, f, c):
    """Two Corinthian columns before two square ones, below a pediment with a cross."""
    flat(m, STONE, s.box(-1.75, c - 1.85, 0, c + 1.85), 25.85)
    band(m, STONE, [(0, c + 1.85), (-1.75, c + 1.85), (-1.75, c - 1.85), (0, c - 1.85)], [(0, DEPTH), (0, 25.85)])
    for k in (-1, 1):
        q = c + k * 1.42
        box(m, STONE, -1.4, -.8, q - .3, q + .3, 25.85, 26.05)
        turned(m, STONE, -1.1, q, [(.3, 26.05), (.3, 26.15), (.25, 26.25), (.25, 27.6), (.215, 29.75)], 14)
        turned(m, STONE, -1.1, q, [(.215, 29.75), (.27, 29.8), (.29, 29.98), (.24, 30), (.34, 30.15), (.27, 30.17), (.4, 30.36)], 8)
        box(m, STONE, -1.45, -.75, q - .35, q + .35, 30.34, 30.42, ())
        f.box(STONE, q - .25, q + .25, 25.85, 29.75, 0, .28)
        f.box(STONE, q - .32, q + .32, 29.8, 30.42, 0, .36)
    ring = [(0, c + 1.7), (-1.4, c + 1.7), (-1.4, c - 1.7), (0, c - 1.7)]
    band(m, STONE, ring, [(0, 30.42), (0, 30.62), (.03, 30.63), (.03, 30.95), (.1, 31), (.1, 31.1), (.34, 31.2), (.34, 31.34), (0, 31.36)])
    flat(m, STONE, s.box(-1.4, c - 1.7, 0, c + 1.7), 30.42, False)
    flat(m, STONE, s.box(-1.4, c - 1.7, 0, c + 1.7), 31.36)
    w, half, top = Face(m, "west", -1.4), 2.04, 32.45
    w.relief(STONE, s.Polygon([(c - half, 31.34), (c + half, 31.34), (c, top)]), 0, 0, "none")
    for x, z, r in ((0, 31.75, .24), (-.45, 31.62, .2), (.45, 31.62, .2), (-.95, 31.5, .14), (.95, 31.5, .14)):
        w.bump(STONE, c + x, z, r, 0, .1, 6)
    for k in (-1, 1):
        w.relief(STONE, s.Polygon([(c + k * half, 31.34), (c + k * half, 31.46), (c, top + .12), (c, top - .14), (c + k * (half - .5), 31.34)]), -.1, .34)
        quad(m, LEAD, at(-1.74, c + k * half, 31.46), at(-1.74, c, top + .12), at(0, c, top + .12), at(0, c + k * half, 31.46), way(0, k, 2))
    box(m, STONE, -1.6, -1.2, c - .3, c + .3, 32.35, 32.85)
    box(m, STONE, -1.48, -1.32, c - .09, c + .09, 32.85, 33.85)
    box(m, STONE, -1.48, -1.32, c - .34, c + .34, 33.35, 33.53, ())


FENCE = [(STEP, .55), (-1.75, .55), (-1.75, MIDDLE + 2), (0, MIDDLE + 2)], [(0, MIDDLE - 2), (-1.75, MIDDLE - 2), (-1.75, SOUTH), (0, SOUTH)]


def fence(m, far=False):
    """The iron railing on a low stone wall round the sunk area."""
    for line in FENCE:
        for a, b in zip(np.array(line, float), np.array(line, float)[1:]):
            step = (b - a) / np.linalg.norm(b - a)
            n = np.array([step[1], -step[0]]) * .15
            m.hexa(STONE, [at(*q, z) for z in (DEPTH, 27.15 if far else 26.2) for q in (a + n, b + n, b - n, a - n)], (0,))
            if not far:
                for z in (26.3, 27.0):
                    m.beam(DARK, at(*a, z), at(*b, z), .08, .06, way(0, 0, 1))
        if not far:
            for q, _ in along(line, .5):
                box(m, DARK, q[0] - .03, q[0] + .03, q[1] - .03, q[1] + .03, 26.2, 27.15, (0,))


def house(m, far=False):
    """The slice of the brown house beside the church that OSM counts to it."""
    f = Face(m, "west", 0)
    a, b, c = -11.03, SOUTH, -9.1
    prism(m, BROWN, SLATE, [(0, a), (13.1, a), (13.1, b), (0, b)], DEPTH, 39.75)
    f.relief(PALE, s.box(a, DEPTH, b, 30.1), .02, .02, "none")
    f.box(PALE, a, b, 30.1, 30.3, 0, .15, ())
    f.box(BROWN, a, b, 39.75, 40.25, -.35, .02, ())
    f.box(PALE, a, b, 40.25, 40.35, -.4, .08, ())
    for z0, z1 in ((30.9, 33.3), (34.6, 36.55), (37.65, 38.75)):
        hole = s.box(c - .5, z0, c + .5, z1)
        f.relief(GLASS, hole, .03, .03, "none")
        if far:
            continue
        f.relief(PALE, s.box(c - .68, z0 - .12, c + .68, z1 + .16).difference(hole), 0, .07)
        f.box(PALE, c - .03, c + .03, z0, z1, .02, .06, (0, 1, 4))
        for k in (1, 2, 3):
            z = z0 + (z1 - z0) * k / 4
            f.box(PALE, c - .5, c + .5, z - .03, z + .03, .02, .06, (4,))
    if far:
        f.relief(DARK, head(c, .6, 25.6, 28.2, steps=4), .06, .06, "none")
    else:
        door = head(c, .6, 25.6, 28.2)
        f.relief(DARK, door, .04, .05)
        f.relief(PALE, head(c, .85, 25.6, 28.2).difference(door), .02, .12)
        f.box(PALE, c - .6, c + .6, 28.1, 28.25, .02, .14)


def behind(m):
    """The low roofs in the light well, the hall in the south and the flat roof behind the tower."""
    flat(m, LEAD, s.box(0, SOUTH, GABLE, NORTH), SECOND + .08)
    quad(m, BRICK, at(13, SOUTH, 30), at(GABLE, SOUTH, 30), at(GABLE, SOUTH, SECOND + .08), at(13, SOUTH, SECOND + .08), way(0, -1))
    prism(m, BRICK, LEAD, [(.6, SOUTH + .4), (GABLE, SOUTH + .4), (GABLE, NORTH - .4), (.6, NORTH - .4)], SECOND, FLAT)
    prism(m, BRICK, LEAD, [(13, -11.2), (GABLE + 2, -11.2), (GABLE + 2, SOUTH + .1), (13, SOUTH + .1)], DEPTH, 30.2)
    prism(m, BRICK, LEAD, [(GABLE, NAVE_S), (GABLE + 2, NAVE_S), (GABLE + 2, -11), (GABLE, -11)], DEPTH, 30.2)      # the foot of the nave's corner
    prism(m, BRICK, LEAD, [(38.55, -20.35), (40.62, -20.41), (40.64, -22.66), (45.1, -22.78), (45.39, -12.5), (38.6, -12.5)], DEPTH, 33.6)


def full():
    m = Model(MATERIALS)
    ground_storey(m)
    upper_storey(m)
    nave(m)
    apse(m)
    tower(m)
    front(m)
    fence(m)
    house(m)
    behind(m)
    return m


def far():
    """The simple file, which is the solid shape as well. Only the porch is open, up to the door."""
    m = Model(MATERIALS)
    street = [(EAST, AISLE), (STEP, AISLE), (STEP, NORTH), (0, NORTH), (0, SOUTH)]
    band(m, BRICK, street, [(0, DEPTH), (0, 33.4)])
    band(m, LEAD, street, [(.3, 33.4), (.35, FIRST), (0, FIRST + .08)])
    flat(m, LEAD, s.box(STEP, NORTH - .2, EAST, AISLE).union(s.box(END, WALL, EAST, AISLE)), FIRST + .08)
    h = Face(m, "east", EAST)
    h.relief(BRICK, s.box(WALL, DEPTH, AISLE, FIRST + .1), 0, 0, "none")
    quad(m, BRICK, at(EAST, WALL, DEPTH), at(EAST - 2, WALL, DEPTH), at(EAST - 2, WALL, FIRST + .1), at(EAST, WALL, FIRST + .1), way(0, -1))
    band(m, BRICK, [(GABLE, NORTH), (0, NORTH), (0, SOUTH)], [(0, FIRST), (0, 37.35)])
    band(m, LEAD, [(GABLE, NORTH), (0, NORTH), (0, SOUTH)], [(.25, 37.35), (.25, SECOND), (0, SECOND + .08)])
    quad(m, BRICK, at(GABLE, NAVE, FIRST), at(END, NAVE, FIRST), at(END, NAVE, SECOND), at(GABLE, NAVE, SECOND), way(0, 1))
    quad(m, LEAD, at(GABLE, NAVE + .3, SECOND - .2), at(END, NAVE + .3, SECOND - .2), at(END, NAVE, SECOND), at(GABLE, NAVE, SECOND), way(0, 1, 1))
    nave(m, True)
    apse(m, 12, True)
    house(m, True)
    behind(m)
    fence(m, True)
    f, g, w = Face(m, "north", NORTH + .04), Face(m, "north", AISLE + .04), Face(m, "north", NAVE + .04)
    for c in (2.45, 6.95):
        f.relief(GLASS, s.box(c - .62, 28, c + .62, 30.55), 0, 0, "none")
    for c, half in ((2.45, .62), (6.1, .5), (7.8, .5), (BAYS[0] - .85, .5), (BAYS[0] + .85, .5)):
        f.relief(GLASS, head(c, half, 34.5, 36.1, steps=4), 0, 0, "none")
    g.relief(GLASS, s.box(BAYS[0] - .62, 28, BAYS[0] + .62, 30.55), 0, 0, "none"), g.relief(GLASS, s.box(BAYS[1] - .95, 27.1, BAYS[1] + .95, 28.95), 0, 0, "none")
    g.relief(DARK, s.box(BAYS[4] - .6, 25, BAYS[4] + .6, 28.1), 0, 0, "none")
    for c in BAYS[2:8]:
        for k in (-1, 1):
            w.relief(GLASS, head(c + k * .75, .45, 34.5, 36, steps=4), 0, 0, "none")
        quad(m, LEAD, at(c - 2.62, AISLE - .1, FIRST + .1), at(c - 2.22, AISLE - .1, FIRST + .1), at(c - 2.22, NAVE + .1, 36.8), at(c - 2.62, NAVE + .1, 36.8), way(0, 1))
    # The tower.
    p0, p1, q0, q1 = TOWER
    ring = [(p0, q0), (p1, q0), (p1, q1), (p0, q1)]
    band(m, BRICK, ring, [(0, SECOND), (0, 46.6), (.33, 46.9), (.33, 47.05), (.05, 47.2), (.05, 48.4), (0, 48.5), (0, 56.1)], True)
    band(m, DARK, ring, [(0, 56.1), (.97, 56.35), (.97, 56.65)], True)
    band(m, LEAD, ring, [(.97, 56.65), (-2.05, 58.35)], True)
    turned(m, LEAD, (p0 + p1) / 2, (q0 + q1) / 2, [(1.3, 57.9), (1.1, 58.4), (.5, 59), (0, 59.8)], 6)
    for x, a, b in ((Face(m, "west", p0 - .04), q0, q1), (Face(m, "east", p1 + .04), q0, q1), (Face(m, "north", q1 + .04), p0, p1), (Face(m, "south", q0 - .04), p0, p1)):
        for k in (-1, 1):
            x.relief(DARK, head((a + b) / 2 + k * .74, .46, 48.9, 51.8, steps=4), 0, 0, "none")
        x.relief(DARK, head((a + b) / 2, 1.0, 53.7, 53.7, steps=4), 0, 0, "none")
    # The porch.
    x, c = Face(m, "west", -.04), MIDDLE
    x.relief(DARK, s.box(c - .85, 25.7, c + .85, 29.8), 0, 0, "none")
    flat(m, STONE, s.box(-1.75, c - 1.85, 0, c + 1.85), 25.85)
    band(m, STONE, [(0, c + 1.85), (-1.75, c + 1.85), (-1.75, c - 1.85), (0, c - 1.85)], [(0, DEPTH), (0, 25.85)])
    for k in (-1, 1):
        q = c + k * 1.42
        box(m, STONE, -1.35, -.85, q - .25, q + .25, 25.85, 30.42)
        quad(m, LEAD, at(-1.74, c + k * 2.04, 31.4), at(-1.74, c, 32.6), at(0, c, 32.6), at(0, c + k * 2.04, 31.4), way(0, k, 2))
    ring = [(0, c + 1.7), (-1.4, c + 1.7), (-1.4, c - 1.7), (0, c - 1.7)]
    band(m, STONE, ring, [(0, 30.42), (0, 31.1), (.34, 31.2), (.34, 31.4)])
    flat(m, STONE, s.box(-1.4, c - 1.7, 0, c + 1.7), 30.42, False)
    tri(m, STONE, at(-1.74, c - 2.04, 31.4), at(-1.74, c + 2.04, 31.4), at(-1.74, c, 32.6), way(-1, 0))
    box(m, STONE, -1.5, -1.3, c - .25, c + .25, 32.4, 33.8)
    y = Face(m, "west", -.04)
    y.relief(PALE, head(c, .4, 34.4, 35.8, steps=4), 0, 0, "none")
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
far().save(here.with_name(here.stem + "-far.glb"))
