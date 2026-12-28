"""St Martin-in-the-Fields, by James Gibbs, 1726: a temple with a portico of six columns, and a steeple that rises from
its roof.

p goes along the church from the front of the portico to the east, q to the north from the middle, z is above sea level,
all in metres. OSM gives the outline, the survey the roof, and two photos the rest. Their cameras were fitted to the corners
of the outline, and heights from the two differ by up to .7 m."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 14.49                                # where the map puts y = 0
DEPTH = 10                                  # the foot of all walls
STONE, WORN, LEAD, GLASS, DARK, IRON, GOLD, BLUE = "stone", "worn", "lead", "glass", "dark", "iron", "gold", "blue"
MATERIALS = {STONE: (0xCBC4B6, 0, .85), WORN: (0xA39B8D, 0, .9), LEAD: (0x7C8185, .1, .7), GLASS: (0x3A4146, .1, .25),
             DARK: (0x34312D, 0, .9), IRON: (0x1E2023, .2, .6), GOLD: (0xB58E35, .6, .4), BLUE: (0x7898A8, 0, .7)}

TURN = np.radians(1.92)
U, V = np.array([np.cos(TURN), np.sin(TURN)]), np.array([-np.sin(TURN), np.cos(TURN)])
CORNER = np.array([530077.985 - 530090, 180540.175 - 180540])       # p = 0, q = 0, seen from the origin of the entry

FLOOR, CAP, CORNICE, PLINTH, RAIL = 15.5, 25.4, 27.6, 28.05, 29.1
SOUTH, NORTH, WEST, EAST = -12.39, 12.72, 7.3, 49.3                 # the walls, from OSM
FRONT, SIDE = .26, 9.47                                             # the faces of the portico
RIDGE, EAVES = 31.9, 27                                             # the roof, from the survey
COLUMNS = [9.04 * k for k in (-1, -.6, -.2, .2, .6, 1)]
PIERS = [14.95 + 5.34 * k for k in range(6)]                        # the pilasters of the long sides
WINDOWS = [17.62 + 5.34 * k for k in range(5)]
OPEN = (8.6, 14.3), (42.3, 48)                                      # the open bays near the ends, with two columns each
LINE = [(WEST, SOUTH), (EAST, SOUTH), (EAST, NORTH), (WEST, NORTH), (WEST, SIDE), (FRONT, SIDE), (FRONT, -SIDE), (WEST, -SIDE)]
OUT = .84                                   # how far the cornice stands out. In the photos it is nearer to 1 m
CHIMNEYS = (48.2, .1, 33.5), (43.5, -4.8, 32.1), (2.9, .9, 33.2)
TOWER = 11.1                                # the middle of the steeple
RISE, TREAD, STEPS = .16, .33, 14           # the steps go down on three sides, as deep as the ground there


def en(a, b):
    return CORNER + a * U + b * V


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
    """A level face of any outline in p and q."""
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
    """A wall. South and north walls count in p, east and west walls in q, and the heights are above sea level."""
    def __init__(self, m, look, place):
        a, b, inside = {"south": ((0, place), (1, place), (0, place + 1)), "north": ((0, place), (1, place), (0, place - 1)), "east": ((place, 0), (place, 1), (place - 1, 0)),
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


def railing(m, line, z, height, pitch=.5):
    for a, b in zip(np.asarray(line, float), np.asarray(line, float)[1:]):
        for h in (.12, height - .04):
            m.beam(IRON, at(*a, z + h), at(*b, z + h), .08, .06, way(0, 0, 1))
    for p, _ in along(line, pitch):
        box(m, IRON, p[0] - .03, p[0] + .03, p[1] - .03, p[1] + .03, z, z + height, (0, 1))


def column(m, a, b, z0=FLOOR, z1=CAP, r=.5):
    """A plain Corinthian column."""
    box(m, STONE, a - 1.36 * r, a + 1.36 * r, b - 1.36 * r, b + 1.36 * r, z0, z0 + .2)
    turned(m, STONE, a, b, [(1.32 * r, z0 + .2), (1.32 * r, z0 + .36), (1.1 * r, z0 + .46), (1.14 * r, z0 + .56), (r, z0 + .62)], 14)
    neck = z1 - 1.2
    turned(m, STONE, a, b, [(r, z0 + .62), (r * .99, z0 + 3.4), (r * .87, neck)], 14)
    turned(m, WORN, a, b, [(r * .87, neck), (r * 1.14, neck + .06), (r * 1.22, neck + .38), (r * .98, neck + .42), (r * 1.4, neck + .76), (r * 1.1, neck + .8), (r * 1.66, neck + 1.02)], 8, np.pi / 8, True)
    box(m, WORN, a - 1.5 * r, a + 1.5 * r, b - 1.5 * r, b + 1.5 * r, neck + 1, z1, ())


def pier(f, a, b, z0=FLOOR, z1=CAP, d=.2):
    """A flat pilaster with a dark capital."""
    w, c, top = b - a, (a + b) / 2, z1 - 1.2
    f.box(STONE, a - .1, b + .1, z0, z0 + .3, 0, d + .08)
    f.box(STONE, a, b, z0 + .3, top, 0, d)
    for x, y, low_, high, out in ((.48, .55, 0, .38, .07), (.46, .57, .36, .74, .12), (.44, .62, .72, 1.03, .17)):
        f.relief(WORN, s.Polygon([(c - x * w, top + low_), (c + x * w, top + low_), (c + y * w, top + high), (c - y * w, top + high)]), 0, d + out)
    f.box(WORN, a - .14 * w, b + .14 * w, top + 1.02, z1, 0, d + .16)


def blocks(f, c, half, z0, spring, wide=.4):
    """The blocked surround that Gibbs is known for: each second stone stands out."""
    n = round((spring - z0) / .52)
    h = (spring - z0) / n
    for q in (-1, 1):
        f.box(STONE, *sorted((c + q * half, c + q * (half + .2))), z0, spring, 0, .08, (0, 1, 4))
        for k in range(n):
            f.box(STONE, *sorted((c + q * half, c + q * (half + wide))), z0 + (k + .5) * h, z0 + (k + 1) * h, 0, .18, (4,))


def arch_stones(f, c, half, spring, top, wide=.42):
    """Five stones round the head of a window, the middle one the largest."""
    rise = top - spring
    for k in range(5):
        a, b = np.pi * (k + .12) / 5, np.pi * (k + .88) / 5
        out = wide + (.18 if k == 2 else 0)
        ring = [(c + half * np.cos(a), spring + rise * np.sin(a)), (c + (half + out) * np.cos(a), spring + (rise + out) * np.sin(a)),
                (c + (half + out) * np.cos(b), spring + (rise + out) * np.sin(b)), (c + half * np.cos(b), spring + rise * np.sin(b))]
        f.relief(STONE, s.Polygon(ring), 0, .26 if k == 2 else .2)


def head(c, half, z0, spring, top, steps=8):
    """The outline of an opening with a round or a flatter head."""
    t = np.linspace(0, np.pi, steps + 1)
    return s.Polygon([(c - half, z0), (c + half, z0), *((c + half * np.cos(a), spring + (top - spring) * np.sin(a)) for a in t)])


def glaze(f, hole, cols, rows, d=-.3):
    x0, y0, x1, y1 = hole.bounds
    f.relief(GLASS, hole, d, d, "none")
    for k in range(1, cols):
        x = x0 + (x1 - x0) * k / cols
        f.relief(DARK, s.box(x - .03, y0, x + .03, y1).intersection(hole), d + .03, d + .03, "none")
    for k in range(1, rows):
        y = y0 + (y1 - y0) * k / rows
        f.relief(DARK, s.box(x0, y - .03, x1, y + .03).intersection(hole), d + .03, d + .03, "none")


def tall(f, c, half=.75):
    """An arched window of the upper row."""
    hole = head(c, half, 21.1, 23.8, 23.8 + half)
    glaze(f, hole, 4, 9)
    blocks(f, c, half, 21.1, 23.8)
    arch_stones(f, c, half, 23.8, 23.8 + half)
    f.box(STONE, c - half - .5, c + half + .5, 20.88, 21.1, 0, .32)
    for q in (-1, 1):
        f.box(STONE, c + q * (half + .2) - .12, c + q * (half + .2) + .12, 20.5, 20.88, 0, .24, (4,))
    return hole


def low(f, c, half=.75):
    """A window of the lower row, with a flat arch."""
    hole = head(c, half, 17.15, 18.6, 18.95, 6)
    glaze(f, hole, 4, 5)
    blocks(f, c, half, 17.15, 18.6)
    arch_stones(f, c, half, 18.6, 18.95)
    f.box(STONE, c - half - .5, c + half + .5, 16.93, 17.15, 0, .32)
    return hole


def door(f, c, half=.8, top=18.4):
    """A door with a blocked surround under a small pediment."""
    hole = s.box(c - half, FLOOR, c + half, top)
    f.relief(DARK, hole, -.4, -.4, "none")
    blocks(f, c, half, FLOOR, top, .36)
    f.box(STONE, c - half - .4, c + half + .4, top, top + .5, 0, .16, (4,))
    f.pediment(STONE, c - half - .6, c + half + .6, top + .62, .62, 0, .42)
    return hole


def string(f, a, b):
    f.box(STONE, a, b, 19.7, 20, 0, .13, (4,))


def long_side(m, look, place, sign):
    """The south or the north side, which are alike."""
    f = Face(m, look, place)
    holes = [tall(f, c) for c in WINDOWS] + [low(f, c) for c in WINDOWS] + [s.box(a, FLOOR, b, CAP + .3) for a, b in OPEN]
    f.relief(STONE, s.box(WEST, DEPTH, EAST, CAP + .3).difference(s.union_all(holes)), -.3, 0, "holes")
    for c in PIERS:
        pier(f, c - .62, c + .62)
        string(f, c + .62, c + 4.72) if c != PIERS[-1] else None
    pier(f, WEST, OPEN[0][0]), pier(f, OPEN[1][1], EAST)
    # The two open bays: a wall set back, with a door and a window, behind two columns.
    back = place + sign * 1.9
    g = Face(m, look, back)
    for a, b in OPEN:
        c = (a + b) / 2
        g.relief(WORN, s.box(a, FLOOR - .1, b, CAP + .3).difference(s.union_all([door(g, c), tall(g, c)])), -.4, 0, "holes")
        string(g, a, b)
        for x, look_ in ((a, 1), (b, -1)):
            quad(m, WORN, at(x, place, FLOOR), at(x, back, FLOOR), at(x, back, CAP + .3), at(x, place, CAP + .3), way(look_, 0))
        inside = s.box(a, min(place, back), b, max(place, back))
        flat(m, STONE, inside, FLOOR)
        flat(m, WORN, inside, CAP, False)
        for x in (a + .75, b - .85):
            column(m, x, place + sign * .5)


def east_end(m):
    f = Face(m, "east", EAST)
    middle = (SOUTH + NORTH) / 2
    holes = [w(f, middle + q * 7) for q in (-1, 1) for w in (tall, low)]
    # The Venetian window: a tall arch between two narrow lights, with small columns.
    centre = head(middle, 1.12, 18.35, 23.05, 24.17, 12)
    sides = [s.box(middle + q * 2.2 - .48, 18.35, middle + q * 2.2 + .48, 21.75) for q in (-1, 1)]
    glaze(f, centre, 5, 11)
    f.relief(STONE, s.Point(middle, 21.6).buffer(.36, quad_segs=3), -.26, -.26, "none")
    for hole in sides:
        glaze(f, hole, 2, 7)
    arch_stones(f, middle, 1.12, 23.05, 24.17, .5)
    f.box(STONE, middle - 3.1, middle + 3.1, 18.05, 18.35, 0, .35)
    f.box(STONE, middle - 3, middle + 3, 16.5, 18.05, 0, .15, (4,))
    for q in (-1, 1):
        for x in (1.42, 2.95):
            f.box(STONE, middle + q * x - .16, middle + q * x + .16, 18.35, 21.75, 0, .22, (4,))
        a, b = sorted((middle + q * 1.2, middle + q * 3.2))
        f.box(STONE, a, b, 21.75, 22.3, 0, .24, (4,))
        f.box(STONE, a - .08, b + .08, 22.3, 22.5, 0, .42)
    f.relief(STONE, s.box(SOUTH, DEPTH, NORTH, CAP + .3).difference(s.union_all([*holes, centre, *sides])), -.3, 0, "holes")
    for q in (-9.35, -4.5, 4.5, 9.35):
        pier(f, middle + q - .62, middle + q + .62)
    pier(f, SOUTH, SOUTH + 1.3), pier(f, NORTH - 1.3, NORTH)
    for q in (-1, 1):
        a, b = sorted((middle + q * 5.12, middle + q * 8.73))
        string(f, a, b)
        a, b = sorted((middle + q * 9.97, middle + q * 11.25))
        string(f, a, b)


def portico(m):
    for q in COLUMNS:
        column(m, .69, q)
    for q in (-9.04, 9.04):
        column(m, 4.4, q)
    f = Face(m, "west", WEST)
    doors = [door(f, c, .85, 18.4) for c in (-7.3, 7.3)] + [door(f, 0, 1.05, 18.7)]
    niches = [head(c, .75, FLOOR, 18, 18.75) for c in (-3.65, 3.65)]
    for hole in niches:
        f.relief(DARK, hole, -.4, -.4, "none")
    holes = [*doors, *niches, *(tall(f, c) for c in (-7.3, 0, 7.3))]
    f.relief(WORN, s.box(-SIDE, FLOOR - .1, SIDE, CAP + .7).difference(s.union_all(holes)), -.4, 0, "holes")
    for q in (-9, -5.4, -1.9, 1.9, 5.4, 9):
        pier(f, q - .5, q + .5, d=.22)
    for a, b in ((-8.5, -5.9), (-4.9, -2.4), (2.4, 4.9), (5.9, 8.5), (-1.4, 1.4)):
        string(f, a, b)
    # The corner piers beside the portico, with sunk panels.
    for a, b in ((SOUTH, -SIDE), (SIDE, NORTH)):
        panels = s.union_all([s.box(a + .75, 16.4, b - .65, 19.3), s.box(a + .75, 20.6, b - .65, 23.6)])
        f.relief(STONE, s.box(a, DEPTH, b, CAP + .3).difference(panels), -.08, 0, "holes")
        f.relief(STONE, panels, -.08, -.08, "none")
        pier(f, *((a, a + 1.3) if a < 0 else (b - 1.3, b)))
        string(f, a, b)
    # The ceiling between the beams.
    outer, inner = s.box(FRONT - .1, -SIDE - .1, WEST, SIDE + .1), s.box(FRONT + .95, -SIDE + .95, WEST, SIDE - .95)
    flat(m, STONE, outer.difference(inner), CAP, False)
    band(m, WORN, [(WEST, SIDE - .95), (WEST, -SIDE + .95), (FRONT + .95, -SIDE + .95), (FRONT + .95, SIDE - .95), (WEST, SIDE - .95)][::-1], [(0, CAP), (0, CAP + .6)])
    holes = [s.box(FRONT + 1.5 + 2.7 * i, q - 1.2, FRONT + 3.7 + 2.7 * i, q + 1.2) for i in range(2) for q in (-6.6, -3.3, 0, 3.3, 6.6)]
    flat(m, WORN, inner.difference(s.union_all(holes)), CAP + .6, False)
    for hole in holes:
        a, b, c, d = hole.bounds
        flat(m, WORN, hole, CAP + .95, False)
        band(m, STONE, [(a, b), (a, d), (c, d), (c, b), (a, b)], [(0, CAP + .6), (0, CAP + .95)])
    # Railings between the columns. The middle and the sides stay open, as the gates do by day.
    for k in (0, 1, 3, 4):
        railing(m, [(.69, COLUMNS[k] + .6), (.69, COLUMNS[k + 1] - .6)], FLOOR, 1.5, .3)


def steps(m, soft=False):
    """The steps on three sides of the portico. The ground of the map covers the lowest where it lies higher."""
    def ring(d):
        return [(WEST, 9.9 + d), (-.3 - d, 9.9 + d), (-.3 - d, -9.9 - d), (WEST, -9.9 - d)]
    flat(m, STONE, s.Polygon(ring(0)), FLOOR)
    if soft:
        rows = [(0, FLOOR), (STEPS * TREAD, FLOOR - STEPS * RISE), (STEPS * TREAD, DEPTH)]
    else:
        rows = [(0, FLOOR)]
        for k in range(STEPS):
            rows += [(k * TREAD, FLOOR - (k + 1) * RISE), ((k + 1) * TREAD, FLOOR - (k + 1) * RISE)]
        rows.append((STEPS * TREAD, DEPTH))
    for (d, z), (e, y) in zip(rows, rows[1:]):
        a, b = ring(d), ring(e)
        for i, look in enumerate(((0, 1), (-1, 0), (0, -1))):
            quad(m, STONE, at(*a[i], z), at(*a[i + 1], z), at(*b[i + 1], y), at(*b[i], y), way(*look, 1))
    # The end of the steps on the south side, in front of the corner pier, and on the north side.
    for q, look in ((-1, 1), (1, 1)):
        points = [at(WEST, q * (9.9 + d), z) for d, z in rows] + [at(WEST, q * 9.9, DEPTH)]
        for i in range(1, len(points) - 1):
            t = [points[0], points[i], points[i + 1]]
            n = np.cross(t[1] - t[0], t[2] - t[0])
            if np.linalg.norm(n) > 1e-6:
                m.add(STONE, t if np.dot(n, way(look, 0)) > 0 else t[::-1])


def crown(m):
    """The entablature with its brackets, the two pediments, the balustrade and the roof."""
    band(m, STONE, LINE, [(0, CAP), (.1, CAP), (.1, 25.65), (.16, 25.66), (.16, 25.95), (.26, 26.02), (.26, 26.12), (.1, 26.14), (.1, 26.62),
                          (.24, 26.7), (.24, 26.98), (OUT - .14, 27.06), (OUT - .14, 27.3), (OUT, CORNICE - .05), (OUT, CORNICE), (0, CORNICE + .05)], True)
    for p, step in along(offset(LINE, .3, True).tolist() + offset(LINE, .3, True)[:1].tolist(), .72, .25):
        n = np.array([step[1], -step[0]])
        c = [p + step * a + n * b for a, b in ((-.14, OUT - .5), (.14, OUT - .5), (.14, -.1), (-.14, -.1))]
        m.hexa(STONE, [at(*q, z) for z in (26.76, 27.04) for q in c], (1, 4))
    for look, place, half, d in (("west", FRONT, 10.35, 1), ("east", EAST, 10.35, 1)):
        middle = 0 if look == "west" else (SOUTH + NORTH) / 2
        f = Face(m, look, place)
        top = 32.35
        f.relief(STONE, s.Polygon([(middle - half, CORNICE - .05), (middle + half, CORNICE - .05), (middle, top - .3)]), 0, 0, "none")
        for q in (-1, 1):
            a, b, c, e = (middle + q * half, CORNICE), (middle, top - .5), (middle, top), (middle + q * (half + .1), CORNICE + .45)
            f.relief(STONE, s.Polygon([a, b, c, e]), 0, OUT)
            n = 14
            for k in range(1, n):           # the brackets below the slopes
                x = middle + q * half * k / n
                z = top - .5 - (top - .5 - CORNICE) * k / n
                f.box(STONE, x - .14, x + .14, z - .3, z + .06, 0, OUT - .25, (4, 1))
        if look == "west":                  # the royal arms, as a few lumps
            f.medallion(STONE, 0, 29.35, .85, 0, .4)
            for x, z, r in ((-1.55, 28.95, .72), (1.55, 28.95, .72), (-1.7, 29.95, .42), (1.7, 29.95, .42), (0, 30.75, .55), (-2.5, 28.5, .42), (2.5, 28.5, .42),
                            (0, 28.2, .45), (-.95, 28.25, .4), (.95, 28.25, .4), (-2.5, 29.3, .3), (2.5, 29.3, .3)):
                f.bump(WORN, x, z, r, 0, .5, 7)
        else:
            hole = s.Point(middle, 29.45).buffer(.62, quad_segs=4)
            f.relief(DARK, hole, .02, .02, "none")
            f.relief(STONE, hole.buffer(.3).difference(hole), 0, .25)
            for x, z, r in ((-1.2, 29.6, .4), (1.2, 29.6, .4), (-1.5, 28.9, .35), (1.5, 28.9, .35), (0, 30.65, .4), (0, 28.3, .4), (-2.1, 29.7, .3), (2.1, 29.7, .3)):
                f.bump(STONE, middle + x, z, r, 0, .25, 6)
    for line in ([(FRONT + .1, -SIDE), (WEST, -SIDE), (WEST, SOUTH), (EAST, SOUTH), (EAST, -9.9)], [(EAST, 10.25), (EAST, NORTH), (WEST, NORTH), (WEST, SIDE), (FRONT + .1, SIDE)]):
        band(m, STONE, line, [(.05, CORNICE), (.05, PLINTH), (-.4, PLINTH), (-.4, EAVES)])
        band(m, STONE, line, [(-.36, RAIL - .22), (.05, RAIL - .22), (.1, RAIL - .06), (.1, RAIL), (-.42, RAIL), (-.42, RAIL - .22), (-.36, RAIL - .22)])
        inside = offset(line, -.17)
        for i, (a, b) in enumerate(zip(inside, inside[1:])):
            size, step = np.linalg.norm(b - a), (b - a) / np.linalg.norm(b - a)
            spans = max(1, round(size / 5.1))
            for k in range(spans + 1):
                p = a + step * np.clip(k * size / spans, .45, max(.45, size - .45))
                n = np.array([step[1], -step[0]])
                c = [p + step * x + n * y for x, y in ((-.5, .25), (.5, .25), (.5, -.25), (-.5, -.25))]
                m.hexa(STONE, [at(*q, z) for z in (PLINTH - .02, RAIL + .02) for q in c], (0,))
            for k in range(spans):
                x0, x1 = k * size / spans + .95, (k + 1) * size / spans - .95
                n = round((x1 - x0) / .5)
                for j in range(max(0, n)):
                    p = a + step * (x0 + (j + .5) * (x1 - x0) / n)
                    turned(m, STONE, *p, [(.1, PLINTH), (.17, PLINTH + .26), (.08, RAIL - .22)], 4)
    roof(m)
    for p, q, top in CHIMNEYS:
        box(m, STONE, p - .5, p + .5, q - .5, q + .5, 29, top - .25)
        box(m, STONE, p - .65, p + .65, q - .65, q + .65, top - .25, top, ())


def roof(m):
    ends = (FRONT - .3, WEST, -SIDE + .3, SIDE - .3), (WEST, EAST + .3, SOUTH + .3, NORTH - .3)
    for a, b, q0, q1 in ends:
        for q in (q0, q1):
            low_ = RIDGE - (RIDGE - EAVES) * abs(q) / 12
            quad(m, LEAD, at(a, 0, RIDGE), at(b, 0, RIDGE), at(b, q, low_), at(a, q, low_), way(0, 0, 1))
    for q in (-1, 1):                       # the end wall of the wide roof above the portico's
        z = [RIDGE - (RIDGE - EAVES) * abs(k) / 12 for k in (9.1, 12.2)]
        quad(m, STONE, at(WEST, q * 9.1, EAVES - .4), at(WEST, q * 12.2, EAVES - .4), at(WEST, q * 12.2, z[1]), at(WEST, q * 9.1, z[0]), way(-1, 0))


def square(half, cut=0):
    """The corners of a square round the steeple, going round with the outside on the right."""
    if not cut:
        return [(TOWER - half, -half), (TOWER + half, -half), (TOWER + half, half), (TOWER - half, half)]
    a, b = half, half - cut
    return [(TOWER - b, -a), (TOWER + b, -a), (TOWER + a, -b), (TOWER + a, b), (TOWER + b, a), (TOWER - b, a), (TOWER - a, b), (TOWER - a, -b)]


def tower_faces(m, half):
    return [Face(m, "south", -half), Face(m, "north", half), Face(m, "west", TOWER - half), Face(m, "east", TOWER + half)]


def urn(m, a, b, z, k=1):
    turned(m, STONE, a, b, [(.34 * k, z), (.34 * k, z + .2 * k), (.13 * k, z + .32 * k), (.2 * k, z + .5 * k), (.4 * k, z + .85 * k), (.43 * k, z + 1.2 * k),
                            (.32 * k, z + 1.3 * k), (.12 * k, z + 1.6 * k), (0, z + 1.8 * k)], 8)


def steeple(m):
    # The base with a round window on each side.
    half = 3.95
    for f in tower_faces(m, half):
        c = TOWER if f.along[0] > .9 else 0
        hole = s.Point(c, 34.5).buffer(.95, quad_segs=5)
        glaze(f, hole, 5, 5, -.25)
        f.relief(STONE, hole.buffer(.38).difference(hole), 0, .14)
        f.relief(STONE, s.box(c - half, 28, c + half, 37.1).difference(hole), -.25, 0, "holes")
    band(m, STONE, square(half), [(0, 36.7), (.1, 36.75), (.1, 36.95), (.5, 37.2), (.5, 37.45), (0, 37.7), (-.5, 37.75)], True)
    band(m, STONE, square(half), [(0, 31.7), (.1, 31.75), (.1, 32), (0, 32.05)], True)
    # The belfry with its louvres between pairs of pilasters.
    half = 3.5
    for f in tower_faces(m, half):
        c = TOWER if f.along[0] > .9 else 0
        hole = head(c, .68, 38.9, 42.35, 43.03)
        f.relief(DARK, hole, -.45, -.45, "none")
        for k in range(11):
            z = 39.1 + k * .36
            f.relief(WORN, s.box(c - .68, z, c + .68, z + .17).intersection(hole), -.2, -.2, "none")
        blocks(f, c, .68, 38.9, 42.35, .34)
        arch_stones(f, c, .68, 42.35, 43.03, .34)
        f.relief(STONE, s.box(c - half, 37.7, c + half, 44).difference(hole), -.45, 0, "holes")
        for x in (-3.05, -1.85, 1.85, 3.05):
            f.pilaster(STONE, c + x - .36, c + x + .36, 37.95, 43.75, .16)
    band(m, STONE, square(half), [(0, 43.7), (.18, 43.75), (.18, 44.35), (.3, 44.4), (.3, 44.55), (.72, 44.75), (.72, 45), (.8, 45.15), (-1.5, 45.25)], True)
    for a in (-1, 1):
        for b in (-1, 1):
            urn(m, TOWER + a * 3.55, b * 3.55, 45.15)
    # The clock stage, with a curved cornice over each face.
    half = 2.6
    band(m, STONE, square(half, .8), [(.15, 45.2), (.15, 45.6), (0, 45.7), (0, 48.3), (.12, 48.35), (.45, 48.6), (.45, 48.8), (0, 48.95), (-.6, 49)], True)
    t = np.linspace(0, np.pi, 11)
    for f in tower_faces(m, half):
        c = TOWER if f.along[0] > .9 else 0
        f.relief(STONE, s.box(c - 1.5, 45.6, c + 1.5, 47.4).union(s.Point(c, 47.35).buffer(1.5, quad_segs=6)), -.5, .2)
        arc = s.Polygon([(c + 1.95 * np.cos(a), 47.45 + 1.95 * np.sin(a)) for a in t] + [(c + 1.55 * np.cos(a), 47.45 + 1.55 * np.sin(a)) for a in t[::-1]])
        f.relief(STONE, arc, -.7, .55)
        f.relief(GOLD, s.Point(c, 47.35).buffer(1.3, quad_segs=6), .2, .24)
        f.relief(BLUE, s.Point(c, 47.35).buffer(1.2, quad_segs=6), .24, .27, "none")
        for k in range(12):
            a = k * np.pi / 6
            x, z, u, w = c + .98 * np.sin(a), 47.35 + .98 * np.cos(a), .13 * np.sin(a), .13 * np.cos(a)
            f.relief(GOLD, s.LineString([(x - u, z - w), (x + u, z + w)]).buffer(.045, cap_style="flat"), .29, .29, "none")
        for a, r, w in ((np.radians(300), .6, .07), (np.radians(0), .95, .05)):
            f.relief(GOLD, s.LineString([(c, 47.35), (c + r * np.sin(a), 47.35 + r * np.cos(a))]).buffer(w, cap_style="flat"), .31, .31, "none")
    # The eight-sided lantern with open arches and a column at each corner.
    start, c = np.pi / 8, (TOWER, 0)
    r = 2.3
    turned(m, STONE, *c, [(2.55, 48.9), (2.55, 49.7), (r, 49.8)], 8, start)
    for k in range(8):
        t0, t1 = start + k * np.pi / 4, start + (k + 1) * np.pi / 4
        a, b = (np.array(c) + r * np.array([np.cos(t), np.sin(t)]) for t in (t0, t1))
        f = Slant(m, a, b)
        size = np.linalg.norm(b - a)
        hole = head(size / 2, .42, 50.8, 52.65, 53.07)
        f.relief(DARK, hole, -.45, -.45, "none")
        f.relief(STONE, s.box(0, 49.7, size, 54.2).difference(hole), -.45, 0, "holes")
        f.box(STONE, size / 2 - .6, size / 2 + .6, 50.6, 50.8, 0, .1)
        ring = head(size / 2, .56, 50.8, 52.65, 53.21).difference(hole)
        f.relief(STONE, ring, 0, .07)
        o = np.array([np.cos(t0), np.sin(t0)])
        turned(m, STONE, *(c + o * 2.4), [(.26, 49.75), (.26, 50), (.2, 50.1), (.17, 53.5), (.3, 54.1)], 8)
        urn(m, *(c + o * 2.55), 55.05, .55)
    turned(m, STONE, *c, [(2.3, 54.1), (2.62, 54.1), (2.62, 54.5), (2.95, 54.75), (2.95, 55), (1.8, 55.1), (1.8, 57), (2.05, 57.3), (2.1, 57.5), (1.75, 57.75), (1.55, 58.3)], 8, start)
    # The spire with three rows of round holes.
    foot, top = (1.52, 58.3), (.62, 67.2)
    turned(m, STONE, *c, [foot, top, (.66, 67.25), (.5, 67.45), (.2, 67.6)], 8, start)
    for k in range(8):
        t = k * np.pi / 4
        o, x = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
        for z, size in ((56.1, .3), (59.9, .27), (62.2, .24), (64.5, .19)):
            r = 1.8 if z < 58 else np.interp(z, (foot[1], top[1]), (foot[0], top[0]))
            lean = 0 if z < 58 else (foot[0] - top[0]) / (top[1] - foot[1])
            middle = np.array(c) + o * (r * np.cos(np.pi / 8) + .025)
            disc = [at(*(middle + x * size * np.cos(a) - o * lean * np.cos(np.pi / 8) * size * np.sin(a)), z + size * np.sin(a)) for a in np.arange(8) * np.pi / 4]
            for i in range(1, 7):
                m.add(DARK, [disc[0], disc[i], disc[i + 1]] if np.dot(np.cross(disc[i] - disc[0], disc[i + 1] - disc[0]), way(*o)) > 0 else [disc[0], disc[i + 1], disc[i]])
    turned(m, GOLD, *c, [(.2, 67.6), (.24, 67.9), (.1, 68.05), (.3, 68.25), (.42, 68.55), (.3, 68.85), (.1, 69.05), (.07, 71.6), (.13, 71.7), (0, 71.95)], 8)
    m.hexa(GOLD, [at(TOWER + a, b, z) for z in (70, 70.45) for a, b in ((-1, -.05), (.7, -.05), (.7, .05), (-1, .05))])


class Slant(Front):
    """A wall between any two points, with the outside away from the steeple. It counts from the first point."""
    def __init__(self, m, a, b):
        super().__init__(m, en(*a), en(*((b - a) / np.linalg.norm(b - a) + a)), en(TOWER, 0))

    def at(self, a, h, d):
        return super().at(a, h - LEVEL, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [0, LEVEL], d)


def fence(m, far=False):
    """The railing of the churchyard on its low wall along Duncannon Street, on the line in OSM."""
    line = [(7.2, -12.4), (7.2, -16.6), (18.9, -16.79), (72.4, -16.73)]
    for a, b in zip(np.array(line), np.array(line)[1:]):
        step = (b - a) / np.linalg.norm(b - a)
        n = np.array([step[1], -step[0]]) * .2
        m.hexa(STONE, [at(*q, z) for z in (DEPTH, 14.55 if not far else 15.4) for q in (a + n, b + n, b - n, a - n)], (0,))
    if not far:
        railing(m, line, 14.55, 1.55, .5)


def full():
    m = Model(MATERIALS)
    long_side(m, "south", SOUTH, 1)
    long_side(m, "north", NORTH, -1)
    east_end(m)
    portico(m)
    steps(m)
    crown(m)
    steeple(m)
    fence(m)
    for part in ([(WEST, SOUTH), (OPEN[0][0], SOUTH)], [(OPEN[0][1], SOUTH), (OPEN[1][0], SOUTH)], [(OPEN[1][1], SOUTH), (EAST, SOUTH), (EAST, NORTH), (OPEN[1][1], NORTH)],
                 [(OPEN[1][0], NORTH), (OPEN[0][1], NORTH)], [(OPEN[0][0], NORTH), (WEST, NORTH)]):
        band(m, STONE, part, [(.22, DEPTH), (.22, FLOOR - .15), (0, FLOOR)])
    m.beam(STONE, at(2.6, -1.2, 30), at(2.6, -1.2, 41.5), .16, .16, way(1, 0))      # the flagpole
    return m


def far():
    """The simple file, which is the solid shape as well: the portico is open and the steps are a slope."""
    m = Model(MATERIALS)
    body = [(WEST, SOUTH), (EAST, SOUTH), (EAST, NORTH), (WEST, NORTH)]
    band(m, STONE, body, [(0, DEPTH), (0, CAP)], True)
    quad(m, WORN, at(WEST - .03, SIDE, FLOOR), at(WEST - .03, -SIDE, FLOOR), at(WEST - .03, -SIDE, CAP), at(WEST - .03, SIDE, CAP), way(-1, 0))
    flat(m, WORN, s.box(FRONT - .1, -SIDE - .1, WEST, SIDE + .1), CAP, False)
    band(m, STONE, LINE, [(0, CAP), (.1, CAP), (.15, 26.6), (OUT, CORNICE), (0, CORNICE), (0, RAIL), (-.5, EAVES)], True)
    roof(m)
    for look, place in (("west", FRONT), ("east", EAST)):
        middle = 0 if look == "west" else (SOUTH + NORTH) / 2
        out = -1 if look == "west" else 1
        a, b, c = ((place + out * OUT, middle + q * 10.4, z) for q, z in ((-1, CORNICE), (1, CORNICE), (0, 32.35)))
        tri = np.array([at(*a), at(*b), at(*c)])
        m.add(STONE, tri if np.dot(np.cross(tri[1] - tri[0], tri[2] - tri[0]), way(out, 0)) > 0 else tri[::-1])
        for q in (a, b):
            quad(m, LEAD, at(*q), at(*c), at(c[0] - out * 3, c[1], c[2]), at(q[0] - out * 3, q[1], q[2]), way(0, 0, 1))
    for q in COLUMNS:
        box(m, STONE, .69 - .43, .69 + .43, q - .43, q + .43, FLOOR, CAP, (0, 1))
    for q in (-9.04, 9.04):
        box(m, STONE, 4.4 - .43, 4.4 + .43, q - .43, q + .43, FLOOR, CAP, (0, 1))
    for k in (0, 1, 3, 4):
        box(m, LEAD, .65, .73, COLUMNS[k] + .43, COLUMNS[k + 1] - .43, FLOOR, FLOOR + 1.4)
    steps(m, True)
    for v, look in ((SOUTH - .04, -1), (NORTH + .04, 1)):
        for c in WINDOWS:
            for z0, z1 in ((17.15, 18.9), (21.1, 24.4)):
                quad(m, GLASS, at(c - .75, v, z0), at(c + .75, v, z0), at(c + .75, v, z1), at(c - .75, v, z1), way(0, look))
        for a, b in OPEN:
            quad(m, WORN, at(a, v, FLOOR), at(b, v, FLOOR), at(b, v, CAP), at(a, v, CAP), way(0, look))
            for x in (a + .75, b - .85):
                box(m, STONE, x - .43, x + .43, *sorted((v, v + look * .06)), FLOOR, CAP, (0, 1))
    middle = (SOUTH + NORTH) / 2
    for c, half, z0, z1 in ((-7, .75, 17.15, 18.9), (7, .75, 17.15, 18.9), (-7, .75, 21.1, 24.4), (7, .75, 21.1, 24.4), (0, 1.1, 18.35, 24), (-2.2, .48, 18.35, 21.75), (2.2, .48, 18.35, 21.75)):
        quad(m, GLASS, at(EAST + .04, middle + c - half, z0), at(EAST + .04, middle + c + half, z0), at(EAST + .04, middle + c + half, z1), at(EAST + .04, middle + c - half, z1), way(1, 0))
    for c, half, z1 in ((-7.3, .85, 18.4), (0, 1.05, 18.7), (7.3, .85, 18.4)):
        quad(m, DARK, at(WEST - .06, c - half, FLOOR), at(WEST - .06, c + half, FLOOR), at(WEST - .06, c + half, z1), at(WEST - .06, c - half, z1), way(-1, 0))
    # The steeple.
    for rows, half, cut in (([(0, 28), (0, 36.9), (.5, 37.45), (0, 37.7)], 3.95, 0), ([(0, 37.7), (0, 43.8), (.8, 45.1), (-.9, 45.2)], 3.5, 0), ([(.05, 45.2), (.05, 48.3), (.45, 48.8), (-.2, 49.2)], 2.6, .8)):
        band(m, STONE, square(half, cut), rows, True)
    for f, g, k in zip(tower_faces(m, 3.5), tower_faces(m, 2.6), tower_faces(m, 3.95)):
        c = TOWER if f.along[0] > .9 else 0
        f.relief(DARK, s.box(c - .68, 38.9, c + .68, 42.9), .04, .04, "none")
        g.relief(BLUE, s.Point(c, 47.35).buffer(1.3, quad_segs=2), .1, .1, "none")
        k.relief(GLASS, s.Point(c, 34.5).buffer(.95, quad_segs=2), .04, .04, "none")
    start = np.pi / 8
    turned(m, STONE, TOWER, 0, [(2.45, 49), (2.4, 54.1), (2.95, 54.9), (1.8, 55.1), (1.8, 57), (2.08, 57.4), (1.52, 58.3), (.62, 67.2), (0, 67.7)], 8, start)
    turned(m, GOLD, TOWER, 0, [(.25, 67.5), (.4, 68.5), (.12, 69), (0, 71.95)], 5)
    for k in range(8):
        t = k * np.pi / 4
        o, x = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
        a, b = (np.array((TOWER, 0)) + o * 2.3 + x * q for q in (-.42, .42))
        quad(m, DARK, at(*a, 50.8), at(*b, 50.8), at(*b, 53), at(*a, 53), way(*o))
    for a in (-1, 1):
        for b in (-1, 1):
            turned(m, STONE, TOWER + a * 3.55, b * 3.55, [(.35, 45.1), (.4, 46.3), (0, 46.9)], 4)
    for p, q, top in CHIMNEYS:
        box(m, STONE, p - .55, p + .55, q - .55, q + .55, 29, top)
    fence(m, True)
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
far().save(here.with_name(here.stem + "-far.glb"))
