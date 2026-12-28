"""The National Gallery on the north side of Trafalgar Square, by William Wilkins, 1838, with its later halls behind.

s goes along the front from the middle of the portico to the east, v goes into the building, z is above sea level, all in
metres. OSM gives the outline and the columns, the survey the roofs. The heights and the windows of the front were measured
in two photos, whose cameras were fitted to the columns of OSM. They agree to about .2 m."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 13.27                               # where the map puts y = 0
DEPTH = 9                                   # the foot of all walls. The ground falls to 11.4 m in the west
STONE, WORN, SHADE, LEAD, ZINC, GLASS, SKY, IRON = "stone", "worn", "shade", "lead", "zinc", "glass", "skylight", "iron"
MATERIALS = {STONE: (0xC3BAA9, 0, .85), WORN: (0x9E9585, 0, .9), SHADE: (0xA18F76, 0, .9), LEAD: (0x727577, .1, .7), ZINC: (0x787D80, .1, .7),
             GLASS: (0x3A4248, .1, .2), SKY: (0x868C8E, 0, .6), IRON: (0x202226, .2, .6)}

TURN = np.radians(15.95)
U, V = np.array([np.cos(TURN), np.sin(TURN)]), np.array([-np.sin(TURN), np.cos(TURN)])

FLOOR, CAP = 15.9, 25.0                     # the foot and the top of all columns
CORNICE, PLINTH, RAIL = 27.2, 27.75, 28.55  # the top of the cornice, the foot and the top of the balustrade
FLAT = 27.9                                 # the roof between the glazed ones
COLUMN = .5                                 # the radius of a column

# The front from west to east as (s0, s1, v): the end, the pavilion, a wall, the porch, a wall and the bay by the portico.
WEST = {"end": (-70.8, -56.4, 12.65), "pavilion": (-56.4, -46.95, 7.6), "outer": (-46.95, -37.75, 9.35),
        "inner": (-25.85, -16.53, 9.7), "bay": (-16.53, -10.05, 7.2)}
EAST = {"bay": (10.05, 16.53, 7.42), "inner": (16.53, 25.95, 9.9), "outer": (37.95, 47.22, 10.3),
        "pavilion": (47.22, 56.35, 8.42), "end": (56.35, 71, 14)}
PORCH = {-1: (-37.75, -25.85, 6.6, 9.9), 1: (25.95, 37.95, 7.15, 10.4)}          # s0, s1, v of the columns' face and the wall
PORTICO = 10.05, -.45                       # half the width, and v of the face
# The columns, from the parts in OSM.
FRONT = -9.3, -6.56, -3.9, -1.15, 1.57, 4.28, 6.97, 9.68
SMALL = {-1: ((-37.08, 6.95), (-34.62, 7.02), (-29.23, 7.1), (-26.38, 7.13)), 1: ((26.63, 7.48), (29.08, 7.56), (34.48, 7.68), (37.33, 7.72))}

# The line of the entablature, with the outside on its right.
LINE = [(-68.4, 56.4), (-67.95, 28.95), (-70.8, 28.9), (-70.8, 12.65), (-56.4, 12.65), (-56.4, 7.6), (-46.95, 7.6), (-46.95, 9.35),
        (-37.75, 9.35), (-37.75, 6.6), (-25.85, 6.6), (-25.85, 9.7), (-16.53, 9.7), (-16.53, 7.2), (-10.05, 7.2), (-10.05, -.45),
        (10.05, -.45), (10.05, 7.42), (16.53, 7.42), (16.53, 9.9), (25.95, 9.9), (25.95, 7.15), (37.95, 7.15), (37.95, 10.3),
        (47.22, 10.3), (47.22, 8.42), (56.35, 8.42), (56.35, 14), (71, 14), (71, 30.35), (63.25, 30.3)]
# The rest of the outline of OSM, from the north-east on.
BACK = [(63.25, 30.3), (63.29, 71.95), (61.18, 73.75), (7.53, 73.49), (7.54, 83.1), (-9.04, 83.04), (-8.96, 84.68), (-17.06, 84.72),
        (-16.96, 86.39), (-23.16, 86.29), (-23.14, 87.9), (-27.73, 87.94), (-27.67, 86.15), (-34.48, 86.1), (-34.57, 89.94), (-35.7, 89.9)]
LEFT = [(-69.42, 76.32), (-69.35, 72.99), (-72.06, 73.1), (-71.97, 56.42), (-68.4, 56.4)]

# The glazed roofs from the survey: s0, s1, v0, v1, the top of the upright zinc, the ridge and the way that it runs.
ROOFS = [(15.2, 26, 11.8, 27.3, 30.6, 32.4, "v"), (26, 36.9, 11.8, 27.3, 30.6, 32.4, "v"), (36.9, 47.6, 11.8, 27.3, 30.6, 32.5, "v"),
         (57.2, 69.6, 15.6, 29, 30.5, 32.5, "s"), (5.2, 14.9, 10, 18, 30.6, 32.1, "s"), (52.3, 61, 29, 61.5, 32, 34.8, "v"),
         (27.2, 35.4, 27.3, 38, 31.7, 33.3, "v"), (27.2, 35.4, 51, 62, 31.7, 33.3, "v"), (10.5, 24, 40, 49, 31.2, 33.4, "s"),
         (38.6, 51, 40, 49, 31.2, 33.4, "s"), (10.8, 50.5, 62.6, 72.2, 32.2, 34.3, "s"), (51.6, 61, 62.6, 72, 31.6, 33.2, "s"),
         (-13.2, 10.3, 62.2, 72, 32, 33.7, "s"), (-9.5, 7.3, 73.8, 82.8, 31, 32.8, "s"), (-5.2, 3.6, 36.5, 51.5, 30.6, 32.3, "v"),
         (-15, -7.2, 39, 49, 30.2, 31.5, "v"), (8, 22.5, 29.5, 37.5, 29.6, 30.6, "s"), (38.6, 48, 29, 38, 30, 30.8, "s"),
         (-14.5, -5.2, 10, 17.5, 29.4, 30.6, "s"), (-26.4, -17.2, 11.6, 27, 29.4, 30.8, "v"), (-37, -27.6, 11.6, 27, 29.4, 31, "v"),
         (-47.6, -38.4, 11.6, 27, 29.4, 30.5, "v"), (-69.4, -57.2, 14.4, 28, 29.6, 31.2, "s"), (-66.6, -57.4, 29, 58.6, 30.2, 33.1, "v"),
         (-52, -38, 30.4, 39, 29.6, 31.2, "s"), (-52, -38, 40.2, 48.4, 29.6, 31.2, "s"), (-53, -38, 49.8, 57.4, 29.6, 31.2, "s"),
         (-36.2, -28.2, 28.6, 38.6, 29.4, 31, "v"), (-36.6, -28.4, 39.2, 48.6, 31.2, 32.8, "s"), (-36.8, -29.4, 50, 60, 29, 30.2, "v"),
         (-27.4, -11.4, 50.2, 60.6, 29.5, 30.8, "s"), (-27, -16.2, 39.4, 48.6, 29.6, 30.8, "s"), (-27, -8, 30, 37, 28.6, 29.4, "s"),
         (-52.5, -14.6, 62.6, 71.4, 29.2, 30.8, "s"), (-64, -52.8, 62.4, 71.4, 30, 31.7, "s"), (-36, -28.8, 73.8, 85.6, 29.3, 30.3, "v")]
# Flat-topped rooms for machines, and the higher part in the middle.
PLANT = [(4.6, 25.8, 48.6, 61.6, 34.8), (6, 10.6, 57, 61.4, 36), (-12.4, 4.4, 56, 61, 34), (-12.4, -7.8, 49.4, 56, 34), (45.4, 51.2, 49.8, 63, 34.8),
         (-57, -51.6, 29.4, 39.4, 33.8), (-62.4, -48, 57.6, 62, 33.7), (-28.4, -9.2, 72.6, 84.4, 31.1)]


def en(a, b):
    return a * U + b * V


def at(a, b, z):
    e, n = en(a, b)
    return np.array([e, z - LEVEL, -n])


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def way(a, b, z=0):
    return at(a, b, z) - at(0, 0, 0)


def flat(m, name, shape, z, up=True):
    """A level face of any outline in s and v."""
    for part in s.get_parts(shape):
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
            m.add(name, [at(*p, z) for p in (c if up else c[::-1])])


def box(m, name, s0, s1, v0, v1, z0, z1, skip=(0,)):
    m.hexa(name, [at(a, b, z) for z in (z0, z1) for a, b in ((s0, v0), (s1, v0), (s1, v1), (s0, v1))], skip)


def offset(line, d, closed=False):
    """The line moved out by d, with mitred corners."""
    p = np.asarray(line, float)
    ahead = np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0)
    ahead /= np.linalg.norm(ahead, axis=1)[:, None]
    n = np.stack([ahead[:, 1], -ahead[:, 0]], 1)
    before = np.vstack([n[-1:] if closed else n[:1], n]) if not closed else np.vstack([n[-1:], n[:-1]])
    after = np.vstack([n, n[-1:]]) if not closed else n
    return p + d * (before + after) / (1 + (before * after).sum(1))[:, None]


def band(m, name, line, profile, closed=False):
    """Run a moulding along a line. profile lists (out, z) from the bottom, and the outside is on the right."""
    rows = []
    for d, z in profile:
        p = offset(line, d, closed)
        rows.append(np.array([at(*q, z) for q in (np.vstack([p, p[:1]]) if closed else p)]))
    for low, high in zip(rows, rows[1:]):
        m.add(name, np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)]))


def along(line, pitch, trim=0):
    """Places at even steps along each piece of a line, as (point, direction, half the step)."""
    for a, b in zip(np.asarray(line, float), np.asarray(line, float)[1:]):
        size = np.linalg.norm(b - a) - 2 * trim
        if size < pitch:
            continue
        step, n = (b - a) / np.linalg.norm(b - a), round(size / pitch)
        for k in range(n):
            yield a + step * (trim + (k + .5) * size / n), step


class Face(Front):
    """A wall. South and north walls count in s, east and west walls in v, and the heights are above sea level."""
    def __init__(self, m, look, place):
        a, b, inside = {"south": ((0, place), (1, place), (0, place + 1)), "east": ((place, 0), (place, 1), (place - 1, 0)),
                        "west": ((place, 0), (place, 1), (place + 1, 0))}[look]
        super().__init__(m, en(*a), en(*b), en(*inside))

    def at(self, a, h, d):
        return super().at(a, h - LEVEL, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [0, LEVEL], d)


def tape(m, name, a, b, width, out):
    """A flat bar that is seen from one side only."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    side = np.cross(b - a, out)
    side *= width / 2 / np.linalg.norm(side)
    quad(m, name, a - side, a + side, b + side, b - side, out)


def turned(m, name, a, b, rings, sides, start=0, flutes=False):
    """Turn a profile of (radius, z) about an upright axis."""
    n = sides * (2 if flutes else 1)
    turn = start + np.arange(n + 1) * 2 * np.pi / n
    deep = np.where(np.arange(n + 1) % 2, .9, 1) if flutes else np.ones(n + 1)
    rows = [np.array([at(a + r * k * np.cos(t), b + r * k * np.sin(t), z) for t, k in zip(turn, deep)]) for r, z in rings]
    for low, high in zip(rows, rows[1:]):
        t = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
        m.add(name, t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6])


def column(m, a, b, z0=FLOOR, z1=CAP, r=COLUMN):
    """A fluted Corinthian column."""
    box(m, STONE, a - 1.36 * r, a + 1.36 * r, b - 1.36 * r, b + 1.36 * r, z0, z0 + .16)
    turned(m, STONE, a, b, [(1.32 * r, z0 + .16), (1.32 * r, z0 + .32), (1.12 * r, z0 + .42), (r, z0 + .56)], 12)
    neck = z1 - 1.12
    turned(m, STONE, a, b, [(r, z0 + .56), (r * .87, neck)], 12, 0, True)
    turned(m, WORN, a, b, [(r * .87, neck), (r * 1.3, neck + .36), (r, neck + .4), (r * 1.55, neck + .74), (r * 1.75, neck + .96)], 8, np.pi / 8, True)
    box(m, WORN, a - 1.5 * r, a + 1.5 * r, b - 1.5 * r, b + 1.5 * r, neck + .94, z1, ())


# The windows. Their sizes were measured in the photos.
def low_window(f, c, half=.52, top=18.5, cols=3):
    hole = s.box(c - half, 16.15, c + half, top)
    f.relief(GLASS, hole, -.28, -.28, "none")
    for k in range(1, cols):
        x = c - half + 2 * half * k / cols
        f.relief(STONE, s.box(x - .03, 16.15, x + .03, top), -.25, -.25, "none")
    for k in range(1, 5):
        z = 16.15 + (top - 16.15) * k / 5
        f.relief(STONE, s.box(c - half, z - .03, c + half, z + .03), -.25, -.25, "none")
    f.relief(STONE, s.box(c - half - .24, 16.02, c + half + .24, top + .24).difference(hole), 0, .09)
    f.box(STONE, c - half - .5, c + half + .5, 18.98, 19.2, 0, .36)
    f.box(STONE, c - half - .34, c + half + .34, 18.84, 18.98, 0, .18, (4,))
    for q in (-1, 1):
        x = c + q * (half + .36)
        f.box(STONE, x - .1, x + .1, 18.45, 18.98, 0, .24, (4,))
    return hole


def high_window(f, c, glass=False):
    hole = s.box(c - .4, 21.75, c + .4, 23.72)
    f.relief(GLASS if glass else SHADE, hole, -.28, -.28, "none")
    if glass:
        f.box(STONE, c - .025, c + .025, 21.75, 23.72, -.28, -.24, (0, 1, 4))
        for z in (22.4, 23.05):
            f.box(STONE, c - .4, c + .4, z - .025, z + .025, -.28, -.24, (3, 5, 4))
    f.relief(STONE, s.box(c - .62, 21.7, c + .62, 23.95).difference(hole), 0, .08)
    f.box(STONE, c - .72, c + .72, 24.14, 24.36, 0, .22)
    return hole


def wall(f, s0, s1, low, high, z0=DEPTH, posts=(), glass=(), extra=()):
    """A stone wall with its windows, and the string course between the pilasters."""
    holes = [low_window(f, c) for c in low] + [high_window(f, c, c in glass) for c in high] + list(extra)
    f.relief(STONE, s.box(s0, z0, s1, CAP + .1).difference(s.union_all(holes)) if holes else s.box(s0, z0, s1, CAP + .1), -.28, 0, "holes")
    edges = sorted({s0, s1, *(q for p in posts for q in p)})
    for a, b in zip(edges, edges[1:]):
        if b - a > .3 and not any(p[0] <= (a + b) / 2 <= p[1] for p in posts):
            f.box(STONE, a, b, 21.45, 21.7, 0, .14, (4,))
    for a, b in posts:
        f.pilaster(STONE, a, b, FLOOR + .05, CAP, .2, None, "corinthian", 1.12)


def mirror(values, side):
    """Places given for the east side, for either side."""
    return tuple(sorted(side * c for c in values))


def front(m):
    for side, bays in ((-1, WEST), (1, EAST)):
        face = lambda name: (Face(m, "south", bays[name][2]), *bays[name][:2])
        pair = lambda *p: tuple(tuple(sorted((side * a, side * b))) for a, b in p)
        # Beside the portico, with a pilaster and a corner pier.
        wall(*face("bay"), mirror((11.72, 14.7), side), mirror((11.72, 14.7), side), posts=pair((12.55, 13.6), (15.55, 16.53)))
        wall(*face("inner"), mirror((17.85, 21.35, 24.95), side), mirror((17.85, 21.35, 24.95), side))
        wall(*face("outer"), mirror((39.25, 42.85, 46.35), side), mirror((39.25, 42.85, 46.35), side))
        c = side * 51.75
        wall(*face("pavilion"), (c,), (c,), glass=(c,), posts=[(c + q - .43, c + q + .43) for q in (-4.05, -2.05, 2.05, 4.05)])
        # In the west the street lies lower and shows a basement.
        windows = [s.box(q - .5, 12.35, q + .5, 14.1) for q in (-57.7, -60.9, -68.4)] if side < 0 else []
        door = [s.box(-65.4, 11, -64.1, 14.3)] if side < 0 else []
        f, a, b = face("end")
        wall(f, a, b, mirror((57.5, 61, 64.8, 68.45), side), mirror((57.5, 61, 64.8), side), posts=pair((66.2, 67.2), (69.8, 70.9)), extra=windows + door)
        for hole in windows + door:
            f.relief(GLASS, hole, -.28, -.28, "none")
        if side < 0:
            f.box(STONE, a, b, 14.35, 14.55, 0, .1, (4,))
        # The short walls between them.
        inward, outward = ("west", "east") if side < 0 else ("east", "west")
        bay, inner, outer, pavilion, end = (bays[k][2] for k in ("bay", "inner", "outer", "pavilion", "end"))
        wall(Face(m, inward, side * 16.53), bay, inner, (), (), posts=((bay, bay + .98),))
        edge = bays["pavilion"]
        near, far = (edge[1], edge[0]) if side < 0 else (edge[0], edge[1])
        wall(Face(m, outward, near), pavilion, outer, (), (), posts=((pavilion, pavilion + .86),))
        middle = pavilion + 3.9
        wall(Face(m, inward, far), pavilion, end, (middle,), (middle,), glass=(middle,), posts=((pavilion, pavilion + .86), (pavilion + 1.55, pavilion + 2.41)))
        # The end wall. No photo shows it, so it repeats the front.
        last = side * abs(bays["end"][0] if side < 0 else bays["end"][1])
        stop = 28.9 if side < 0 else 30.35
        wall(Face(m, inward, last), end, stop, (end + 2.6, end + 6.4, end + 10, end + 13.4), (end + 6.4, end + 10, end + 13.4), posts=((end, end + 1.1), (end + 3.9, end + 4.9)))
        porch(m, side)


def porch(m, side):
    """A smaller porch with four columns on two blocks, a niche and a gate between them."""
    s0, s1, face, back = PORCH[side]
    middle = (s0 + s1) / 2
    for a, b in SMALL[side]:
        column(m, a, b, 16.05, CAP, .48)
    for a, b in ((s0 - .1, middle - 1.8), (middle + 1.8, s1 + .1)):
        box(m, STONE, a, b, face - .3, back, DEPTH, 15.8)
        box(m, STONE, a - .12, b + .12, face - .42, back, 15.8, 16.05, ())
        box(m, STONE, a - .1, b + .1, face - .4, back, DEPTH, 14.2)
    f = Face(m, "south", back)
    gate = s.box(middle - 1.35, DEPTH, middle + 1.35, 18.3)
    niche = s.box(middle - .75, 21.9, middle + .75, 24.3)
    sides = [middle - 4.35, middle + 4.35]
    holes = [low_window(f, c, .42) for c in sides] + [high_window(f, c) for c in sides]
    f.relief(SHADE, niche, -.6, -.6, "none")
    f.relief(GLASS, gate, -.6, -.6, "none")
    f.relief(WORN, s.box(s0, DEPTH - .1, s1, CAP + .6).difference(s.union_all([*holes, niche, gate])), -.6, 0, "holes")
    f.box(STONE, middle - 1.75, middle - 1.35, DEPTH, 18.3, 0, .22, (4,))
    f.box(STONE, middle + 1.35, middle + 1.75, DEPTH, 18.3, 0, .22, (4,))
    f.box(STONE, middle - 1.95, middle + 1.95, 18.3, 18.9, 0, .4)
    f.box(STONE, middle - 1.6, middle + 1.6, 21.45, 21.75, 0, .2)
    turned(m, STONE, middle, back + .3, [(.3, 21.9), (.24, 22.9), (.3, 23.35), (.1, 23.55), (.15, 23.7), (.02, 23.9)], 6)
    bays = WEST if side < 0 else EAST
    for a, v, look in ((s0, bays["outer" if side < 0 else "inner"][2], 1), (s1, bays["inner" if side < 0 else "outer"][2], -1)):
        quad(m, STONE, at(a, v, DEPTH), at(a, back, DEPTH), at(a, back, CAP + .6), at(a, v, CAP + .6), way(look, 0))
    for a, b in SMALL[side]:
        f.pilaster(STONE, a - .45, a + .45, 16.05, CAP, .2, None, "corinthian", 1.12)
    ceiling(m, s0, s1, face, back, 6, 2)


def ceiling(m, s0, s1, v0, v1, cols, rows):
    """The beams over the columns and the coffers between them."""
    outer, inner = s.box(s0 - .2, v0 - .2, s1 + .2, v1), s.box(s0 + .75, v0 + .75, s1 - .75, v1)
    flat(m, STONE, outer.difference(inner), CAP, False)
    band(m, STONE, [(s1 - .75, v1), (s1 - .75, v0 + .75), (s0 + .75, v0 + .75), (s0 + .75, v1)], [(0, CAP), (0, CAP + .5)])
    x0, y0, x1, y1 = inner.bounds
    dx, dy = (x1 - x0) / cols, (y1 - y0) / rows
    holes = [s.box(x0 + (i + .2) * dx, y0 + (j + .2) * dy, x0 + (i + .8) * dx, y0 + (j + .8) * dy) for i in range(cols) for j in range(rows)]
    flat(m, STONE, inner.difference(s.union_all(holes)), CAP + .5, False)
    for hole in holes:
        a, b, c, d = hole.bounds
        flat(m, WORN, hole, CAP + .8, False)
        band(m, STONE, [(a, b), (a, d), (c, d), (c, b), (a, b)], [(0, CAP + .5), (0, CAP + .8)])


def portico(m):
    half, face = PORTICO
    for a in FRONT:
        column(m, a, -.17)
    column(m, -9.45, 2.92), column(m, 9.75, 3.14)
    ceiling(m, -half, half, face, 7.3, 14, 4)
    # The floor and its two ledges on the wall towards the square.
    box(m, STONE, -half - .4, half + .4, -.95, 7.3, FLOOR - .3, FLOOR)
    box(m, STONE, -half - .4, half + .4, -1.2, 7.3, FLOOR - .6, FLOOR - .3, ())
    box(m, STONE, -half - .4, half + .4, -1.1, 7.3, DEPTH, FLOOR - .6)
    # The back wall, with two doors, two niches and a deep recess behind two more columns.
    f = Face(m, "south", 7.3)
    doors = [s.box(q * 7.3 - 1.25, FLOOR, q * 7.3 + 1.25, 20.95) for q in (-1, 1)]
    niches = [s.box(q * 7.3 - .55, 22.25, q * 7.3 + .55, 24.6) for q in (-1, 1)]
    recess = s.box(-3.6, FLOOR, 3.6, CAP + .5)
    f.relief(WORN, s.box(-half, FLOOR - .1, half, CAP + .5).difference(s.union_all([*doors, *niches, recess])), -.7, 0, "holes")
    for hole in doors:
        f.relief(GLASS, hole, -.7, -.7, "none")
        a, _, b, _ = hole.bounds
        f.relief(STONE, s.box(a - .3, FLOOR, b + .3, 21.25).difference(hole), 0, .1)
        f.box(STONE, a - .55, b + .55, 21.55, 21.85, 0, .45)
    for hole in niches:
        f.relief(SHADE, hole, -.7, -.7, "none")
        a, _, b, _ = hole.bounds
        f.relief(STONE, s.box(a - .22, 22.03, b + .22, 24.82).difference(hole), 0, .08)
        turned(m, STONE, (a + b) / 2, 7.65, [(.28, 22.25), (.22, 23.2), (.28, 23.6), (.1, 23.8), (.15, 23.95), (.02, 24.2)], 6)
    for q in (-1, 1):
        f.pilaster(STONE, q * 4.2 - .55, q * 4.2 + .55, FLOOR, CAP, .25, None, "corinthian", 1.12)
        f.pilaster(STONE, q * 9.45 - .55, q * 9.45 + .55, FLOOR, CAP, .25, None, "corinthian", 1.12)
        column(m, q * 1.35, 7.75)
    back = Face(m, "south", 10.8)
    door = s.box(-1.15, FLOOR, 1.15, 20.8)
    back.relief(WORN, s.box(-3.6, FLOOR - .1, 3.6, CAP + .5).difference(door), -.4, 0, "holes")
    back.relief(GLASS, door, -.4, -.4, "none")
    back.box(STONE, -1.6, 1.6, 21.1, 21.5, 0, .35)
    back.relief(SHADE, s.box(-2.4, 22.2, 2.4, 24.2), 0, .06)
    back.medallion(STONE, 0, 23.2, .85, .06, .2)
    band(m, WORN, [(3.6, 10.8), (3.6, 7.3)], [(0, FLOOR), (0, CAP + .5)])
    band(m, WORN, [(-3.6, 7.3), (-3.6, 10.8)], [(0, FLOOR), (0, CAP + .5)])
    flat(m, STONE, s.box(-3.6, 7.3, 3.6, 10.8), FLOOR)
    flat(m, STONE, s.box(-3.6, 7.3, 3.6, 10.8), CAP + .5, False)
    # The pediment. The level cornice below it is a little lower than the others.
    edge, low, top = half + .95, 27.2, 28.95
    v0, v1 = -1.35, 7.4
    f = Face(m, "south", face)
    f.relief(WORN, s.Polygon([(-edge, low - .1), (edge, low - .1), (0, top - .3)]), .1, .1, "none")
    for q in (-1, 1):
        a, b, c, d = (q * edge, low - .22), (0, top - .42), (0, top), (q * edge, low + .1)
        f.relief(STONE, s.Polygon([a, b, c, d]), .1, .9)
        quad(m, ZINC, at(*(q * edge, v0), low + .1), at(0, v0, top), at(0, v1, top), at(q * edge, v1, low + .1), way(0, 0, 1))
        quad(m, STONE, at(q * edge, v0, low - .22), at(q * edge, v0, low + .1), at(q * edge, v1, low + .1), at(q * edge, v1, low - .22), way(q, 0))
        for k in range(1, 16):          # the ribs of the roof
            x, z = q * edge * k / 16, top + (low + .1 - top) * k / 16
            box(m, ZINC, x - .06, x + .06, v0 + .3, v1, z - .1, z + .07)
    # Iron railings between the columns.
    for a, b in zip(FRONT, FRONT[1:]):
        railing(m, [(a + .6, -.2), (b - .6, -.2)], FLOOR, 1, .33)


def railing(m, line, z, height, pitch=.5):
    for a, b in zip(np.asarray(line, float), np.asarray(line, float)[1:]):
        for h in (.12, height - .04):
            m.beam(IRON, at(*a, z + h), at(*b, z + h), .08, .06, way(0, 0, 1))
    for p, _ in along(line, pitch):
        box(m, IRON, p[0] - .03, p[0] + .03, p[1] - .03, p[1] + .03, z, z + height, (0, 1))


def bottom(side):
    """The height of the paving where the steps end. The east side lies higher."""
    return 12.98 if side < 0 else 13.5


def flight(side, soft=False):
    """The line of the steps beside the portico from the top to the bottom, as (s, z)."""
    low, count = bottom(side), round((FLOOR - bottom(side)) / .15)
    rise, landing = (FLOOR - low) / count, .9
    tread = (5.9 - landing) / count
    line, x, z = [(10.35, FLOOR)], 10.35, FLOOR
    for k in range(count):
        if k == count // 2:
            x += landing
            line.append((x, z))
        if soft:
            x, z = x + tread, z - rise
            line.append((x, z))
        else:
            line += [(x, z - rise), (x + tread, z - rise)]
            x, z = x + tread, z - rise
    return [(side * a, b) for a, b in line]


def steps(m, side, soft=False):
    line = flight(side, soft)
    if soft:            # only the corners of the slope
        k = [i for i, (a, b) in enumerate(line) if i in (0, len(line) - 1) or abs((line[i + 1][1] - b) - (b - line[i - 1][1])) > 1e-6]
        line = [line[i] for i in k]
    for (a, z), (b, y) in zip(line, line[1:]):
        quad(m, STONE, at(a, .8, z), at(b, .8, y), at(b, 6.3, y), at(a, 6.3, z), way(side * .5, 0, 1))
    end = line[-1][0]
    quad(m, STONE, at(end, .8, DEPTH), at(end, 6.3, DEPTH), at(end, 6.3, line[-1][1]), at(end, .8, line[-1][1]), way(side, 0))
    a, b = sorted((side * 10.35, side * 14.4))
    box(m, STONE, a, b, -1.1, .8, DEPTH, 15.3)
    a, b = sorted((side * 14.4, side * 16.35))
    box(m, STONE, a, b, -1.1, .8, DEPTH, 15.7)
    if not soft:
        box(m, STONE, a - .1, b + .1, -1.2, .9, 15.7, 15.9, ())
    a, b = sorted((side * 10.35, side * 16.45))
    box(m, STONE, a, b, 6.3, 7.42, DEPTH, FLOOR)


def crown(m):
    """The entablature, the dentils and the balustrade along the whole front."""
    band(m, STONE, LINE, [(0, CAP), (.2, CAP), (.2, 25.35), (.26, 25.36), (.26, 25.75), (.36, 25.82), (.36, 25.92), (.2, 25.94), (.2, 26.36),
                          (.3, 26.4), (.3, 26.72), (.78, 26.78), (.78, 26.98), (.95, CORNICE), (0, CORNICE + .06)])
    for p, step in along(offset(LINE, .3), .5, .3):
        n = np.array([step[1], -step[0]])
        c = [p + step * a + n * b for a, b in ((-.13, .2), (.13, .2), (.13, 0), (-.13, 0))]
        m.hexa(STONE, [at(*q, z) for z in (26.44, 26.72) for q in c], (1, 4))
    # The balustrade stops at the portico.
    for line in (LINE[:14] + [(-10.9, 7.2)], [(10.9, 7.42), *LINE[18:]]):
        band(m, STONE, line, [(-.05, CORNICE), (-.05, PLINTH), (-.4, PLINTH), (-.4, FLAT)])
        band(m, STONE, line, [(-.36, RAIL - .2), (-.02, RAIL - .2), (.02, RAIL - .05), (.02, RAIL), (-.42, RAIL), (-.42, RAIL - .2), (-.36, RAIL - .2)])
        inside = offset(line, -.2)
        for a, b in zip(inside, inside[1:]):
            size = np.linalg.norm(b - a)
            step = (b - a) / size
            spans = max(1, round(size / 3.6))
            for k in range(spans + 1):
                post(m, a + step * (np.clip(k * size / spans, .4, max(.4, size - .4))), step, .45)
            for k in range(spans):
                x0, x1 = k * size / spans + .85, (k + 1) * size / spans - .85
                n = round((x1 - x0) / .5)
                for j in range(max(0, n)):
                    p = a + step * (x0 + (j + .5) * (x1 - x0) / n)
                    turned(m, STONE, *p, [(.09, PLINTH), (.15, PLINTH + .22), (.07, RAIL - .2)], 4)
    # The solid pieces over the porches, with a wreath at each end.
    for side in (-1, 1):
        s0, s1, face, _ = PORCH[side]
        middle = (s0 + s1) / 2
        attic(m, middle - 3.1, middle + 3.1, face - .02, face + .9, 29.4)
        attic(m, *sorted((side * 5, side * 11)), 7.2 if side < 0 else 7.42, 10.5, 30.25, (side,))
    box(m, STONE, -31.9, -31.72, 7.5, 7.68, 29, 36)          # the flagpole


def post(m, p, step, half):
    n = np.array([step[1], -step[0]])
    c = [p + step * a + n * b for a, b in ((-half, .2), (half, .2), (half, -.22), (-half, -.22))]
    m.hexa(STONE, [at(*q, z) for z in (PLINTH - .02, RAIL - .1) for q in c], (0, 1))


def attic(m, s0, s1, v0, v1, top, ends=(-1, 1)):
    box(m, STONE, s0, s1, v0, v1, CORNICE, top - .15)
    box(m, STONE, s0 - .1, s1 + .1, v0 - .1, v1 + .1, top - .15, top, ())
    f = Face(m, "south", v0)
    for q in ends:
        a, b = (s0, s0 + .95) if q < 0 else (s1 - .95, s1)
        f.box(STONE, a, b, CORNICE, top - .15, 0, .1, (4,))
        ring = s.Point((a + b) / 2, top - .75).buffer(.3, quad_segs=2)
        f.relief(STONE, ring.difference(ring.buffer(-.09)), .1, .16)


def dome(m):
    """The dome behind the portico: a drum with eight latticed windows, scales of lead, sixteen ribs and a lantern."""
    c = 0, 9.8
    n = 28
    turned(m, STONE, *c, [(5.05, 27.5), (5.05, 30.3), (4.8, 30.4), (4.8, 33.6), (4.95, 33.7), (5.02, 34), (5.2, 34.1), (5.2, 34.3), (4.72, 34.45)], n)
    for k in range(8):
        t = k * np.pi / 4 - np.pi / 2
        o, x = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
        def panel(half, z0, z1, d, name, sides=8):
            w = [(-half, z0), (half, z0), *((half * np.cos(q), z1 - half + half * np.sin(q)) for q in np.linspace(0, np.pi, sides))]
            p = [at(*(np.array(c) + o * d + x * a), z) for a, z in w]
            for i in range(1, len(p) - 1):
                f = [p[0], p[i], p[i + 1]]
                m.add(name, f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), way(*o)) > 0 else f[::-1])
            for a, b in zip(p, p[1:] + p[:1]):
                back = way(*(-o * .2))
                quad(m, name, a, b, b + back, a + back, np.cross(b - a, way(*o)) * (1 if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), way(*o)) > 0 else -1))
        panel(.72, 30.45, 33.15, 4.88, STONE)
        panel(.5, 30.65, 32.9, 4.9, GLASS)
        for a in (-.25, 0, .25):        # the stone lattice
            p, q = (at(*(np.array(c) + o * 4.93 + x * a), z) for z in (30.65, 32.75))
            tape(m, STONE, p, q, .1, way(*o))
        for z in np.linspace(30.95, 32.55, 6):
            p, q = (at(*(np.array(c) + o * 4.93 + x * a), z) for a in (-.48, .48))
            tape(m, STONE, p, q, .1, way(*o))
    foot, height, r = 34.45, 6.2, 4.62
    level = np.linspace(0, np.radians(77), 10)
    rings = [(r + .05, foot - .1)]
    for a, b in zip(level, level[1:]):          # each row of scales hangs over the one below
        rings += [(r * np.cos(a) + .07, foot + height * np.sin(a)), (r * np.cos(b), foot + height * np.sin(b))]
    turned(m, LEAD, *c, rings, n)
    fine = np.linspace(0, np.radians(77), 7)
    for k in range(16):
        t = (k + .5) * np.pi / 8
        o, x = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
        row = []
        for a in fine:
            q, z = r * np.cos(a) + .14, foot + height * np.sin(a) + .08 * np.sin(a)
            w = .17 * (.45 + .55 * np.cos(a))
            row.append([at(*(np.array(c) + o * (q - e) + x * j), z) for j, e in ((-w, .12), (-w, 0), (w, 0), (w, .12))])
        for low, high in zip(row, row[1:]):
            for i in range(3):
                quad(m, ZINC, low[i], low[i + 1], high[i + 1], high[i], [way(*-x), way(*o, 1), way(*x)][i])
    turned(m, LEAD, *c, [(1.25, 40.35), (1.15, 40.6), (.95, 40.7), (.9, 40.95), (.6, 41)], 12)
    turned(m, STONE, *c, [(.72, 40.95), (.68, 41.2), (.54, 41.3), (.54, 42.6), (.7, 42.7), (.74, 42.9), (.6, 42.95)], 8, np.pi / 8)
    for k in range(8):
        t = k * np.pi / 4
        o, x = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
        a, b = np.array(c) + o * .505 - x * .11, np.array(c) + o * .505 + x * .11
        quad(m, GLASS, at(*a, 41.45), at(*b, 41.45), at(*b, 42.5), at(*a, 42.5), way(*o))
    turned(m, LEAD, *c, [(.66, 42.93), (.5, 43.3), (.22, 43.5), (.12, 43.65), (.14, 43.8), (0, 44.05)], 8)


def turret(m, side):
    """One of the two small turrets with a dome of stone scales, on a base with a balustrade."""
    a, b = side * 51.75, 12.9 if side > 0 else 12.4
    v0 = EAST["pavilion"][2] if side > 0 else WEST["pavilion"][2]
    box(m, STONE, a - 2.15, a + 2.15, v0 + .12, b + 2.4, CORNICE, 28.1)
    f = Face(m, "south", v0 + .1)
    f.box(STONE, a - 2.2, a + 2.2, 28.9, 29.1, -.3, .08)
    for q in (-1, 1):
        f.box(STONE, a + q * 1.75 - .4, a + q * 1.75 + .4, CORNICE, 28.95, -.3, .04)
    for k in range(9):
        turned(m, STONE, a - 1.2 + .3 * k, v0 + .25, [(.09, 28.1), (.15, 28.34), (.07, 28.9)], 4)
    r, start = 1.87, np.pi / 8
    turned(m, STONE, a, b, [(2.05, 28), (2.05, 30.1), (r + .02, 30.3), (r - .12, 30.3)], 8, start)
    corners = [np.array([a + (r - .08) * np.cos(start + k * np.pi / 4), b + (r - .08) * np.sin(start + k * np.pi / 4)]) for k in range(8)]
    middle = np.array([a, b])
    for k in range(8):
        p, q = corners[k], corners[(k + 1) % 8]
        step = (q - p) / np.linalg.norm(q - p)
        n = (p + q) / 2 - middle
        n /= np.linalg.norm(n)
        # A pier at the corner, turned to both faces, and the lattice between two piers.
        o = (p - middle) / np.linalg.norm(p - middle)
        before = (p - corners[k - 1]) / np.linalg.norm(p - corners[k - 1])
        ring = [p - before * .36, p, p + step * .36, p + step * .36 - n * .3, p - o * .4, p - before * .36 - (2 * o @ n * o - n) * .3]
        m.prism(STONE, [en(*w) for w in ring], 30.25 - LEVEL, 33.2 - LEVEL)
        size = np.linalg.norm(q - p)
        half = size / 2 - .36
        mid = (p + q) / 2 - n * .14
        for j in range(4):
            z0, z1 = 30.4 + j * .7, 31.05 + j * .7
            for q0, q1 in ((-half, half), (half, -half)):
                tape(m, STONE, at(*(mid + step * q0), z0), at(*(mid + step * q1), z1), .12, way(*n))
    turned(m, STONE, a, b, [(1.4, 33.15), (r, 33.15), (r, 33.6), (r + .22, 33.72), (r + .22, 33.9), (1.72, 34)], 8, start)
    level = np.linspace(0, np.radians(78), 7)
    rings = [(1.7, 33.95)]
    for x, y in zip(level, level[1:]):
        rings += [(1.66 * np.cos(x) + .05, 34 + 1.62 * np.sin(x)), (1.66 * np.cos(y), 34 + 1.62 * np.sin(y))]
    turned(m, STONE, a, b, rings, 16)
    turned(m, STONE, a, b, [(.4, 35.55), (.36, 35.68), (.16, 35.76), (.3, 36), (.26, 36.25), (0, 36.6)], 8)


def glazed(m, s0, s1, v0, v1, cheek, ridge, axis, low=FLAT):
    """A hall roof: upright zinc, a glazed slope and a narrow top."""
    r0 = [(s0, v0), (s1, v0), (s1, v1), (s0, v1)]
    k = .35
    r1 = [(s0 + k, v0 + k), (s1 - k, v0 + k), (s1 - k, v1 - k), (s0 + k, v1 - k)]
    a, b = (s0 + s1) / 2, (v0 + v1) / 2
    w = .45
    hip = 2.4 if min(s1 - s0, v1 - v0) > 6 else 1.2
    r2 = ([(a - w, v0 + hip), (a + w, v0 + hip), (a + w, v1 - hip), (a - w, v1 - hip)] if axis == "v" else
          [(s0 + hip, b - w), (s1 - hip, b - w), (s1 - hip, b + w), (s0 + hip, b + w)])
    looks = (0, -1), (1, 0), (0, 1), (-1, 0)
    for i in range(4):
        j = (i + 1) % 4
        quad(m, ZINC, at(*r0[i], low), at(*r0[j], low), at(*r1[j], cheek), at(*r1[i], cheek), way(*looks[i], .1))
        quad(m, SKY, at(*r1[i], cheek), at(*r1[j], cheek), at(*r2[j], ridge), at(*r2[i], ridge), way(*looks[i], 1))
        size = np.linalg.norm(np.subtract(r1[j], r1[i]))
        n = max(1, round(size / 2.4))
        for q in range(n + 1):              # the ribs between the panes
            e = q / n
            p0, p1 = np.array(r1[i]) * (1 - e) + np.array(r1[j]) * e, np.array(r2[i]) * (1 - e) + np.array(r2[j]) * e
            lift = way(0, 0, .05)
            p, t = at(*p0, cheek) + lift, at(*p1, ridge) + lift
            out = np.cross(t - p, way(*np.subtract(r1[j], r1[i])))
            out *= np.sign(out[1]) / np.linalg.norm(out)
            tape(m, ZINC, p, t, .13, out)
    flat(m, ZINC, s.Polygon(r2), ridge)


def heights(m, far=False):
    """The roofs behind the front."""
    ring = s.Polygon([*LINE, *BACK[1:], (-35.7, 76.2), *LEFT]).buffer(0)
    flat(m, ZINC, ring, FLAT)
    band(m, STONE, BACK, [(0, DEPTH), (0, 28.6), (-.35, 28.6), (-.35, FLAT)])
    band(m, STONE, LEFT, [(0, DEPTH), (0, 28.6), (-.35, 28.6), (-.35, FLAT)])
    band(m, STONE, LINE[:3], [(0, DEPTH), (0, CAP)])
    band(m, STONE, LINE[-2:], [(0, DEPTH), (0, CAP)])
    # The extension of 1975 along Orange Street, with its machines on the roof.
    block = [(-35.65, 76.2), (-35.59, 116.04), (-79.96, 115.77), (-79.89, 76.26)]
    band(m, STONE, block, [(0, DEPTH), (0, 15.8), (-.12, 15.85), (-.12, 28.9), (0, 28.95), (0, 29.6), (-.4, 29.6), (-.4, 29.1)] if not far else [(0, DEPTH), (0, 29.6)], True)
    flat(m, ZINC, s.Polygon(block).buffer(-.35, join_style="mitre"), 29.1 if not far else 29.6)
    low = 29.1 if not far else 29.6
    for v0, v1 in ((78.2, 85.6), (87, 93.6), (95, 101.6)):
        for s0, s1 in ((-79, -63.6), (-53, -37)):
            (hipped(m, s0, s1, v0, v1, low, 30.4, "s") if far else hood(m, s0, s1, v0, v1, low, 30.2))
    (hipped(m, -61.8, -54.2, 78.2, 101.6, low, 30.4, "v") if far else hood(m, -61.8, -54.2, 78.2, 101.6, low, 30.2))
    box(m, ZINC, -70, -37, 102.6, 109.6, low, 32.1)
    box(m, ZINC, -53, -48.6, 102.6, 110.4, low, 33.2)


def hipped(m, s0, s1, v0, v1, low, ridge, axis):
    """A hipped roof of six triangles, for the simple file."""
    a, b, hip = (s0 + s1) / 2, (v0 + v1) / 2, 2.4
    e, f = ((a, v0 + hip), (a, v1 - hip)) if axis == "v" else ((s1 - hip, b), (s0 + hip, b))
    c = [at(*p, low) for p in ((s0, v0), (s1, v0), (s1, v1), (s0, v1))]
    if axis != "v":
        c = c[1:] + c[:1]
    e, f = at(*e, ridge), at(*f, ridge)
    m.add(SKY, [[c[0], c[1], e], [c[1], c[2], f], [c[1], f, e], [c[2], c[3], f], [c[3], c[0], e], [c[3], e, f]])


def hood(m, s0, s1, v0, v1, low, top):
    """A low glazed roof with one flat top."""
    a, b = min(3, (s1 - s0) / 2 - .6), min(3, (v1 - v0) / 2 - .6)
    r0, r1 = [(s0, v0), (s1, v0), (s1, v1), (s0, v1)], [(s0 + a, v0 + b), (s1 - a, v0 + b), (s1 - a, v1 - b), (s0 + a, v1 - b)]
    for i, look in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        j = (i + 1) % 4
        quad(m, SKY, at(*r0[i], low), at(*r0[j], low), at(*r1[j], top), at(*r1[i], top), way(*look, 1))
    flat(m, ZINC, s.Polygon(r1), top)


def landmarks(m, far=False):
    """What rises from the roofs: the octagon of the Barry Rooms, the tower with four chimneys, the skylight of the hall."""
    c, start, n = (31.2, 44.7), np.pi / 8, 8
    turned(m, STONE, *c, [(8, FLAT), (8.1, 36)] if far else [(8, FLAT), (8, 35.5), (8.25, 35.6), (8.25, 35.9), (7.6, 36)], n, start)
    turned(m, SKY, *c, [(8.1 if far else 7.6, 36), (1.9, 39.1)], n, start)
    turned(m, ZINC, *c, [(1.9, 39.1), (1.35, 41), (0, 42.2)] if far else [(1.9, 39.1), (1.35, 39.3), (1.35, 40.9), (1.55, 41), (0, 42.2)], n, start)
    if not far:
        for k in range(16):
            t = start + k * np.pi / 8
            e = np.cos(np.pi / 8) if k % 2 else 1
            o = np.array([np.cos(t), np.sin(t)])
            p, q = at(*(np.array(c) + o * 7.6 * e), 36.03), at(*(np.array(c) + o * 1.9 * e), 39.13)
            m.beam(ZINC, p, q, .16, .12, np.cross(q - p, way(-o[1], o[0])) / np.linalg.norm(q - p) * -1)
            p, q = at(*(np.array(c) + o * 1.4 * e), 39.4), at(*(np.array(c) + o * 1.4 * e), 40.8)
            m.beam(GLASS, p, q, .32, .04, way(*o))
    box(m, STONE, 44.9, 49.7, 52.1, 58.5, FLAT, 42.5 if far else 41.4)
    if not far:
        box(m, STONE, 44.6, 50, 51.8, 58.8, 41.4, 41.8, ())
        box(m, STONE, 45, 49.6, 52.2, 58.4, 41.8, 42.5)
    for a in (45.4, 49.2):
        for b in (52.6, 58):
            box(m, STONE, a - .5, a + .5, b - .5, b + .5, 42.5 if far else 41.8, 44.2 if far else 43.6)
            if not far:
                box(m, STONE, a - .6, a + .6, b - .6, b + .6, 43.6, 43.85, ())
                turned(m, LEAD, a, b, [(.35, 43.85), (.42, 44.5), (.3, 44.7), (0, 44.7)], 8)
    if not far:
        f = Face(m, "south", 52.1)
        for x in (46, 47.3, 48.6):
            f.relief(GLASS, s.box(x - .3, 38.6, x + .3, 40.6), 0, .02, "none")
    turned(m, STONE, -1, 22, [(5.2, FLAT), (5.2, 29.8)], n, start)
    turned(m, SKY, -1, 22, [(5.2, 29.8), (0, 31.1)], n, start)


def fences(m, far=False):
    """The iron railing on a low wall in front of the light wells, on the lines in OSM."""
    for line, z in (([(16.6, 7.46), (25.7, 7.62)], 13.75), ([(-25.7, 7.08), (-16.6, 7.17)], 12.9), ([(38.2, 7.66), (68.9, 7.62), (71.1, 13.7)], 13.6),
                    ([(-56.3, 7.4), (-56.3, 6.79), (-38, 7.03)], 12.8)):
        for a, b in zip(np.asarray(line), np.asarray(line)[1:]):
            step = (b - a) / np.linalg.norm(b - a)
            n = np.array([step[1], -step[0]]) * (.15 if not far else .06)
            top = z + .45 if not far else z + 1
            m.hexa(STONE, [at(*q, h) for h in (z - 2.5, top) for q in (a + n, b + n, b - n, a - n)], (0,))
        if not far:
            railing(m, line, z + .45, 1.15, .5)


def full():
    m = Model(MATERIALS)
    front(m)
    portico(m)
    for side in (-1, 1):
        steps(m, side)
        turret(m, side)
        a, b = sorted((side * 10.5, side * 16.4))
        railing(m, [(a, 6.4), (b, 6.4)], FLOOR, 1.1)
        for v in (2.4, 4.7):                # the handrails on the steps
            line = flight(side, True)
            p = [at(a, v, z + .95) for a, z in (line[0], line[len(line) // 2 - 1], line[len(line) // 2], line[-1])]
            for a, b in zip(p, p[1:]):
                m.beam(IRON, a, b, .08, .08, way(0, 0, 1))
            for q in p:
                m.beam(IRON, q - [0, 1, 0], q, .08, .08, way(0, 1))
    crown(m)
    for part in (LINE[2:9], LINE[11:15], LINE[17:21], LINE[23:30]):         # all but the porches
        band(m, STONE, part, [(0, 15.72), (.16, 15.76), (.16, 15.94), (0, 16)])
    dome(m)
    heights(m)
    for roof in ROOFS:
        glazed(m, *roof)
    for s0, s1, v0, v1, z in PLANT:
        box(m, ZINC, s0, s1, v0, v1, FLAT, z)
    landmarks(m)
    fences(m)
    return m


def far():
    """The simple file. It is the solid shape as well, so the porticoes stay open and the steps are slopes."""
    m = Model(MATERIALS)
    half, face = PORTICO
    # The walls: the line of the front without the porches.
    line = [p for p in LINE if p not in ((-10.05, -.45), (10.05, -.45), (-37.75, 6.6), (-25.85, 6.6), (25.95, 7.15), (37.95, 7.15))]
    for p, q in (((-37.75, 9.35), (-37.75, 9.9)), ((-25.85, 9.7), (-25.85, 9.9)), ((25.95, 9.9), (25.95, 10.4)), ((37.95, 10.3), (37.95, 10.4))):
        line[line.index(p)] = q
    line[line.index((-10.05, 7.2))], line[line.index((10.05, 7.42))] = (-10.05, 7.3), (10.05, 7.3)
    k = line.index((10.05, 7.3))
    for name, part in ((STONE, line[:k]), (WORN, [(-10.05, 7.3), (-3.6, 7.3), (-3.6, 10.8), (3.6, 10.8), (3.6, 7.3), (10.05, 7.3)]), (STONE, line[k:])):
        band(m, name, part, [(0, DEPTH), (0, CAP)])
    # The entablature with the roof edge, as one block.
    for part in (LINE[:15], LINE[17:]):
        band(m, STONE, part, [(.2, CAP), (.9, CORNICE), (0, CORNICE), (0, RAIL), (-.6, FLAT)])
    band(m, STONE, LINE[14:18], [(.2, CAP), (.95, CORNICE)])
    flat(m, STONE, s.Polygon([(-half - .2, -.65), (half + .2, -.65), (half + .2, 7.3), (3.6, 7.3), (3.6, 10.8), (-3.6, 10.8), (-3.6, 7.3), (-half - .2, 7.3)]), CAP, False)
    for side in (-1, 1):
        s0, s1, v, back = PORCH[side]
        middle = (s0 + s1) / 2
        flat(m, STONE, s.box(s0 - .2, v - .2, s1 + .2, back), CAP, False)
        for a, b in ((s0 - .2, middle - 1.8), (middle + 1.8, s1 + .2)):
            box(m, STONE, a, b, v - .35, back, DEPTH, 16.05)
        quad(m, GLASS, *(at(a, back - .03, z) for a, z in ((middle - 1.35, 12.5), (middle + 1.35, 12.5), (middle + 1.35, 18.3), (middle - 1.35, 18.3))), way(0, -1))
        for a, b in SMALL[side]:
            box(m, STONE, a - .42, a + .42, b - .42, b + .42, 16.05, CAP, (0, 1))
        box(m, STONE, middle - 3.1, middle + 3.1, v - .1, v + .8, CORNICE, 29.4)
        box(m, STONE, *sorted((side * 4, side * 11)), 7.2, 10.5, CORNICE, 30.25)
        steps(m, side, True)
        a, b = side * 51.75, 12.9 if side > 0 else 12.4
        box(m, STONE, a - 2.15, a + 2.15, 8.5 if side > 0 else 7.7, b + 2.4, CORNICE, 29.1)
        turned(m, STONE, a, b, [(1.9, 29), (1.95, 33.9), (1.45, 34.9), (.5, 35.6), (0, 36.5)], 8, np.pi / 8)
        bays = WEST if side < 0 else EAST
        look = {"bay": ((11.72, 14.7), (11.72, 14.7)), "inner": ((17.85, 21.35, 24.95),) * 2, "outer": ((39.25, 42.85, 46.35),) * 2,
                "pavilion": ((51.75,), (51.75,)), "end": ((57.5, 61, 64.8, 68.45), (57.5, 61, 64.8))}
        for name, (low, high) in look.items():
            v = bays[name][2] - .03
            for c in low:
                quad(m, GLASS, at(side * c - .52, v, 16.15), at(side * c + .52, v, 16.15), at(side * c + .52, v, 18.5), at(side * c - .52, v, 18.5), way(0, -1))
            for c in high:
                quad(m, GLASS if name == "pavilion" else SHADE, at(side * c - .4, v, 21.75), at(side * c + .4, v, 21.75), at(side * c + .4, v, 23.72), at(side * c - .4, v, 23.72), way(0, -1))
    # The portico.
    box(m, STONE, -half - .4, half + .4, -1.1, 7.3, DEPTH, FLOOR)
    flat(m, STONE, s.box(-3.6, 7.3, 3.6, 10.8), FLOOR)
    for a, b in (*((a, -.17) for a in FRONT), (-9.45, 2.92), (9.75, 3.14), (-1.35, 7.75), (1.35, 7.75)):
        box(m, STONE, a - .43, a + .43, b - .43, b + .43, FLOOR, CAP, (0, 1))
    for a, b in zip(FRONT, FRONT[1:]):
        box(m, ZINC, a + .43, b - .43, -.24, -.16, FLOOR, FLOOR + 1)
    for q in (-1, 1):
        a, b = sorted((q * 7.3 - 1.25, q * 7.3 + 1.25))
        quad(m, GLASS, at(a, 7.27, FLOOR), at(b, 7.27, FLOOR), at(b, 7.27, 20.95), at(a, 7.27, 20.95), way(0, -1))
        quad(m, ZINC, at(q * 11, -1.35, 27.3), at(0, -1.35, 28.95), at(0, 7.4, 28.95), at(q * 11, 7.4, 27.3), way(0, 0, 1))
    m.add(STONE, [at(-11, -1.35, 27.2), at(11, -1.35, 27.2), at(0, -1.35, 28.95)])
    quad(m, STONE, at(-11, -1.35, 27.2), at(11, -1.35, 27.2), at(11, -.4, 27.2), at(-11, -.4, 27.2), way(0, 0, -1))
    c = 0, 9.8
    turned(m, STONE, *c, [(4.9, 27.5), (4.95, 34.3), (4.65, 34.45)], 12)
    level = np.radians([0, 27, 52, 77])
    turned(m, LEAD, *c, [(4.65 * np.cos(a), 34.45 + 6.2 * np.sin(a)) for a in level] + [(.65, 40.9)], 12)
    turned(m, STONE, *c, [(.65, 40.9), (.65, 42.9)], 5)
    turned(m, LEAD, *c, [(.65, 42.9), (0, 44.05)], 5)
    heights(m, True)
    for k, (s0, s1, v0, v1, cheek, ridge, axis) in enumerate(ROOFS):
        upright = v0 < 16 or k in (5, 10, 12, 23)       # the others stand behind them
        if upright:
            box(m, ZINC, s0, s1, v0, v1, FLAT, cheek, (0, 1))
        hipped(m, s0, s1, v0, v1, cheek if upright else FLAT, ridge, axis)
    for s0, s1, v0, v1, z in PLANT:
        box(m, ZINC, s0, s1, v0, v1, FLAT, z)
    landmarks(m, True)
    fences(m, True)
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
far().save(here.with_name(here.stem + "-far.glb"))
