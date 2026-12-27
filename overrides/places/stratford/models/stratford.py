"""Stratford station: the glass hall under one curved roof, its louvres and leaning glass wall, the entrance canopy, the
curved hall beside it, the canopies along the platforms and the long platform on a bridge to the south west.

a goes along the hall from its south west end, c across it from the high glass wall to the low side at the tracks, z is
metres above sea level. The survey gives every roof, OSM the outline, the photos the rest."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

LEVEL = 4.46                                # the level of the entry
DEEP = 1.4                                  # the foot of every wall, 2 m below the lowest ground
ROOF, STEEL, PALE, SOFFIT, GLASS, CLEAR, PAVING, WALL = "roof", "steel", "pale", "soffit", "glass", "clear", "paving", "wall"
MATERIALS = {ROOF: (0x7F7C77, .1, .6), STEEL: (0x50565B, .2, .6), PALE: (0xC2C6C4, 0, .6), SOFFIT: (0x777B7C, 0, .8),
             GLASS: (0xA3B6B3, .2, .15), CLEAR: (0x93B0AA, 0, .1), PAVING: (0x7D7A76, 0, .9), WALL: (0x8E8D89, 0, .9)}

CORNER = np.array([-9.84, -43.64])          # a = 0, c = 0
A = np.array([.6638727, .7478456])
C = np.array([-A[1], A[0]])

# The outline of OSM as eastings and northings from the origin.
OUTLINE = [(-126.27, -132.92), (-112.82, -123.36), (-96.33, -109.19), (-66.47, -80.66), (-41.72, -56.28), (-35.2, -47.3), (-31.47, -43.61),
           (-28.39, -38.67), (-25.31, -35.55), (-21.99, -33.86), (-16.02, -38.66), (-18.01, -41.17), (-11.86, -46.14), (-9.84, -43.64),
           (-6.7, -46.16), (-2.5, -41.03), (14.68, -20), (25.04, -7.32), (55.62, 30.1), (47.65, 37.16), (50.23, 40.16), (41.96, 47.12),
           (56.93, 46.22), (62.68, 53.77), (57.81, 61.48), (52.68, 69.35), (45.82, 76.7), (49.33, 80.9), (41.84, 86.48), (20.51, 62.14),
           (3.19, 41.09), (-10.19, 25.67), (-21.1, 12.77), (-30.09, 1.17), (-26.75, -1.99), (-18.57, 8.24), (-15.03, 5.15), (-6.7, 15),
           (-2.23, 20.3), (-5.96, 23.25), (4.3, 35.86), (8.3, 32.66), (14.94, 40.67), (21.03, 48), (17.38, 50.44), (31.75, 67.51),
           (36.4, 64.09), (29.88, 55.8), (16.27, 39.44), (-5.59, 13.19), (-35.61, -22.88), (-29.51, -27.8), (-32.14, -29.83), (-33.85, -32.74),
           (-38.75, -35.88), (-40.6, -38.89), (-44.28, -42.32), (-45.84, -46.14), (-51.17, -49.36), (-62.49, -62.07), (-80.58, -81.96),
           (-100.31, -103.65), (-115.94, -119.91), (-125.45, -129)]
LOCAL = [tuple((np.array(p) - CORNER) @ np.array([A, C]).T) for p in OUTLINE]
STATION = s.Polygon(LOCAL).buffer(0)

# The curve of the roof across the hall, at three places along it: c and the height. The low edge moves out along the hall.
CURVES = {4: [(0, 18.65), (4, 18.6), (8, 18.2), (12, 17.85), (16, 17.4), (20, 16.8), (24, 16), (28, 14.8), (30.5, 13.8), (32.2, 12.8), (33.2, 12)],
          50: [(0, 18.65), (4.2, 18.6), (8.3, 18.4), (12.5, 18.05), (16.7, 17.55), (20.8, 16.95), (25, 16.2), (29.1, 15.05), (31.9, 14), (33.7, 13.1), (34.7, 12.4)],
          96: [(0, 18.6), (4.3, 18.65), (8.7, 18.4), (13, 18.1), (17.3, 17.65), (21.7, 17.15), (26, 16.3), (30.3, 15.2), (33.2, 14.15), (35, 13), (36.1, 12.3)]}
ENDS = -1.2, 99.4                           # the ends of the roof
WALLS = 4, 94                               # the glass walls below them
FLOOR, UPPER, BRIDGE, PLATFORM = 4.75, 8.1, 8.4, 7.8    # the hall, its upper floor, the platform on the bridge, the platform beside the hall
FOOT, LEAN = 4.6, .275                      # the leaning wall: c at the floor, and the way out for each metre up
ENTRANCE = 8.2                              # the top of the entrance canopy
NORTH = [(11, 15.4), (14, 15.3), (18, 15.1), (20, 14.9), (24, 14.4), (28, 13.7), (32, 12.8), (34, 12.6), (60, 12.6)]
LONG = [(-145, 14.3), (-125, 14.3), (-105, 13.9), (-90, 13.9), (-75, 14.3), (-60, 14.3), (-45, 14.8), (-30, 14.7), (-22, 14.3), (-15, 13.5),
        (-10, 13.2), (-6, 12.8), (-3, 12.5), (6, 12.5)]


def at(a, c, z):
    e, n = CORNER + a * A + c * C
    return np.array([e, z - LEVEL, -n])


def way(a, c, z=0):
    e, n = a * A + c * C
    return np.array([e, z, -n])


UP, DOWN, NE, SW, NW, SE = way(0, 0, 1), way(0, 0, -1), way(1, 0), way(-1, 0), way(0, 1), way(0, -1)


def quad(m, name, a, b, c, d, look, two=False):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    f = f[np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1) > 1e-4]
    f = f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1]
    m.add(name, f)
    if two:
        m.add(name, f[:, ::-1])


def strip(m, name, left, right, look, two=False):
    for a, b, c, d in zip(left, right, right[1:], left[1:]):
        quad(m, name, a, b, c, d, look, two)


def box(m, name, a0, a1, c0, c1, z0, z1, skip=()):
    m.hexa(name, [at(a, c, z) for z in (z0, z1) for a, c in ((a0, c0), (a1, c0), (a1, c1), (a0, c1))], skip)


def bar(m, name, a, b, wide, high, skip=(0, 1)):
    """A straight bar with upright sides. The ends stay open."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    side = np.cross(d, UP) if abs(d[1]) < .95 * np.linalg.norm(d) else SE
    side = side * wide / 2 / np.linalg.norm(side)
    up = np.cross(side, d)
    up *= high / 2 / np.linalg.norm(up)
    m.hexa(name, [a - side - up, a + side - up, a + side + up, a - side + up, b - side - up, b + side - up, b + side + up, b - side + up], skip)


def polygons(shape):
    return [p for p in s.get_parts(shape) if p.geom_type == "Polygon" and p.area > .05]


def height(z, a, c):
    return z(a, c) if callable(z) else z


def slab(m, name, shape, z, look=UP):
    """A flat face, or one that follows a height."""
    faces = []
    for p in polygons(shape):
        for t in s.get_parts(s.constrained_delaunay_triangles(p)):
            if t.area > 1e-4:
                f = [at(a, c, height(z, a, c)) for a, c in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                faces.append(f if look[1] > 0 else f[::-1])
    if faces:
        m.add(name, faces)


def sides(m, name, shape, low, high, inward=False, but=None, two=False):
    """Upright faces round a shape. but is where they are left out."""
    for p in polygons(shape):
        p = s.geometry.polygon.orient(p)
        for ring in (p.exterior, *p.interiors):
            line = s.LineString(ring.coords)
            for part in s.get_parts(line if but is None else line.difference(but)):
                for a, b in zip(part.coords, part.coords[1:]):
                    out = way(b[1] - a[1], a[0] - b[0])
                    if np.linalg.norm(out) > .02:
                        quad(m, name, *(at(*q, height(z, *q)) for q, z in ((a, low), (b, low), (b, high), (a, high))), -out if inward else out, two)


def upright(m, name, a, shape, look, two=True):
    """A flat shape on a wall across the hall. Its points are c and z."""
    faces = []
    for p in polygons(shape):
        for t in s.get_parts(s.constrained_delaunay_triangles(p)):
            if t.area > 1e-4:
                f = np.array([at(a, c, z) for c, z in list(t.exterior.coords)[:3]])
                f = f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), look) > 0 else f[::-1]
                faces += [f, f[::-1]] if two else [f]
    m.add(name, faces)


# The roof of the hall.
def curve(a):
    """The points across the roof at a, as rows of c and z."""
    rows = np.array([CURVES[q] for q in CURVES])
    return np.stack([[np.interp(a, list(CURVES), rows[:, i, j]) for j in (0, 1)] for i in range(rows.shape[1])])


def roof(a, c):
    p = curve(a)
    return float(np.interp(c, p[:, 0], p[:, 1]))


def edge(a):
    """The low edge of the roof."""
    return curve(a)[-1, 0]


def thick(c):
    """The roof is a wing: thin at its edges."""
    return float(np.interp(c, [0, 6, 18, 33, 36], [.5, 1, 1.1, .6, .5]))


def soffit(a, c):
    return roof(a, c) - thick(c)


def leaning(z):
    return FOOT - (z - FLOOR) * LEAN


def hall_roof(m, detail):
    stations = [ENDS[0], 4, 27, 50, 73, 96, ENDS[1]] if detail else [ENDS[0], 50, ENDS[1]]
    keep = slice(None) if detail else [0, 3, 5, 7, 10]
    rows = [curve(a)[keep] for a in stations]
    top = [[at(a, *p) for p in row] for a, row in zip(stations, rows)]
    low = [[at(a, c, z - thick(c)) for c, z in row] for a, row in zip(stations, rows)]
    for p, q in zip(top, top[1:]):
        strip(m, ROOF, p, q, UP)
    for p, q in zip(low, low[1:]):
        strip(m, SOFFIT, p, q, DOWN)
    # The edge beams.
    for k, look in ((0, SW), (-1, NE)):
        strip(m, STEEL, low[k], top[k], look)
    strip(m, STEEL, [r[0] for r in low], [r[0] for r in top], SE)
    strip(m, STEEL, [r[-1] for r in low], [r[-1] for r in top], NW)
    if not detail:
        # The louvres as one sheet.
        for look in (UP, DOWN):
            quad(m, SOFFIT, *(at(a, c, 18.45) for a, c in ((ENDS[0], -5.4), (ENDS[1], -5.4), (ENDS[1], 0), (ENDS[0], 0))), look)
        quad(m, STEEL, *(at(a, -5.4, z) for a, z in ((ENDS[0], 18.2), (ENDS[1], 18.2), (ENDS[1], 18.5), (ENDS[0], 18.5))), SE)
        return
    # The seams of the metal sheets run down the roof.
    for a in np.arange(ENDS[0] + .75, ENDS[1], 1.5):
        line = curve(a)
        strip(m, STEEL, [at(a - .05, c, z + .05) for c, z in line], [at(a + .05, c, z + .05) for c, z in line], UP)
    # Pale edges at both ends, with a gutter behind.
    for a, d in ((ENDS[0], 1), (ENDS[1], -1)):
        line = curve(a)
        strip(m, SOFFIT, [at(a, c, z + .02) for c, z in line], [at(a + d * .45, c, z + .06) for c, z in line], UP)
    # Seven slats run along the high edge, between tapered arms.
    for k in range(7):
        c = -.75 - .72 * k
        z = 18.5 - .02 * k
        m.hexa(PALE, [at(a, c + d, z + e) for a in ENDS for d, e in ((-.2, -.12), (.2, .02), (.2, .1), (-.2, -.04))])
    for a in np.linspace(ENDS[0] + .15, ENDS[1] - .15, 15):
        tip, root = at(a, -5.7, 18.42), at(a, .1, 18.3)
        x = .14 * NE
        m.hexa(STEEL, [tip - x - .08 * UP, tip + x - .08 * UP, tip + x + .1 * UP, tip - x + .1 * UP,
                       root - x - .35 * UP, root + x - .35 * UP, root + x + .28 * UP, root - x + .28 * UP], (1,))


def ribs(m):
    """Curved ribs carry the roof. They stand on the upper floor and lean out with the glass."""
    for a in np.linspace(WALLS[0] + .5, WALLS[1] - .5, 11):
        p = curve(a)
        c = np.array([1.6, 4, 8, 12, 16, 20, 24, 27, 30, 32, edge(a) - .9])
        top = np.array([np.interp(q, p[:, 0], p[:, 1]) - thick(q) for q in c])
        deep = np.interp(c, [1.6, 10, 22, 32], [.35, .7, 1, 1.3])
        for d, look in ((-.16, SW), (.16, NE)):
            strip(m, PALE, [at(a + d, q, z) for q, z in zip(c, top)], [at(a + d, q, z - h) for q, z, h in zip(c, top, deep)], look)
        strip(m, PALE, [at(a - .16, q, z - h) for q, z, h in zip(c, top, deep)], [at(a + .16, q, z - h) for q, z, h in zip(c, top, deep)], DOWN)
        c0, z0 = c[-1], top[-1]
        bar(m, PALE, at(a, c0 - .5, UPPER), at(a, c0 - .3, z0 - .3), .32, .8)
    # Slim posts behind the leaning glass, and rails between them.
    for a in np.linspace(WALLS[0] + .5, WALLS[1] - .5, 31):
        z = 17.6
        bar(m, PALE, at(a, leaning(FLOOR) + .45, FLOOR), at(a, leaning(z) + .45, z), .16, .3)
    for z in (11.3, 14.4):
        bar(m, PALE, at(WALLS[0], leaning(z) + .3, z), at(WALLS[1], leaning(z) + .3, z), .12, .12)


# The glass walls of the hall.
GAPS = [(8, 13), (30, 35), (57, 62), (84.5, 90)]     # the open doors in the long wall, at the ends of the platforms and in the entrance


def long_wall(m, detail):
    clear = CLEAR if detail else GLASS
    point = lambda a, z: at(a, leaning(z), z)
    a0, a1 = WALLS
    band0, band1 = 7.9, 8.5
    top = next(z for z in np.arange(16, 19, .02) if z > soffit(50, leaning(z)))
    quad(m, clear, point(a0, band1), point(a1, band1), point(a1, top), point(a0, top), SE, detail)
    edges = [a0, *[q for g in GAPS for q in g], a1]
    for p, q in zip(edges[::2], edges[1::2]):
        quad(m, clear, point(p, DEEP), point(q, DEEP), point(q, band0), point(p, band0), SE, detail)
    # A beam runs along the wall above the doors.
    m.hexa(STEEL, [at(a, leaning(z) + d, z) for z in (band0, band1) for a, d in ((a0, -.2), (a1, -.2), (a1, .25), (a0, .25))])
    if not detail:
        return
    for a in np.linspace(a0, a1, 46):
        if any(p + .1 < a < q - .1 for p, q in GAPS):
            continue
        bar(m, STEEL, point(a, DEEP) + .06 * SE, point(a, band0) + .06 * SE, .1, .14)
    # Thin joints of the glass above. It hangs on cables, so there are no frames.
    for a in np.linspace(a0, a1, 23)[1:-1]:
        bar(m, STEEL, point(a, band1) + .03 * SE, point(a, top) + .03 * SE, .1, .1, (0, 1))
    # The way up to the doors.
    for (p, q), z in zip(GAPS, (4.35, 3.85, 4.3, 4.45)):
        quad(m, PAVING, at(p, leaning(FLOOR) - .3, FLOOR), at(q, leaning(FLOOR) - .3, FLOOR), at(q, .9, z), at(p, .9, z), UP)
        for c in (p, q):
            f = np.array([at(c, leaning(FLOOR) - .3, FLOOR), at(c, .9, z), at(c, leaning(FLOOR) - .3, z - 1)])
            m.add(WALL, [f, f[::-1]])


def end_wall(m, a, look, doors, detail):
    """A glass wall across the hall below the roof. doors are pairs of c, a low and a high edge."""
    clear = CLEAR if detail else GLASS
    c1 = edge(a) - .6
    line = [(c, soffit(a, c)) for c in ([1.1, 4, 8, 12, 16, 20, 24, 27, 30, 32, c1] if detail else [1.1, 12, 20, 27, c1])]
    whole = s.Polygon([(leaning(DEEP), DEEP), *line, (c1, DEEP)])
    holes = s.unary_union([s.box(c, z0, d, z1) for c, d, z0, z1 in doors])
    band = s.box(-5, 7.9, 60, 8.5)
    upright(m, clear, a, whole.difference(holes).difference(band), look, detail)
    upright(m, STEEL, a, whole.intersection(band).difference(holes), look)
    # The leaning post at the corner, and the strut to the tip of the roof.
    out = 1 if look[0] * NE[0] + look[2] * NE[2] > 0 else -1
    tip = ENDS[1] if out > 0 else ENDS[0]
    bar(m, STEEL, at(a, leaning(FLOOR), DEEP), at(a, 1, soffit(a, 1)), .4, .5)
    bar(m, STEEL, at(a + out * .3, 4.1, 8), at(tip - out * .6, .5, soffit(a, .5) + .1), .28 if detail else .4, .28 if detail else .4)
    if not detail:
        return
    # Its foot is a block of concrete.
    m.hexa(WALL, [at(a + d, leaning(z) + e * f, z) for z, e in ((DEEP, .9), (7.9, .35)) for d, f in ((-.3, -1), (.3, -1), (.3, 1), (-.3, 1))])
    for c in np.arange(6, c1, 1.95):
        low = max([z1 for p, q, z0, z1 in doors if p < c < q and z0 < FLOOR + 1], default=DEEP)
        for z0, z1 in ((low, 7.9), (8.5, soffit(a, c))):
            skip = [(p, q) for p, q, y0, y1 in doors if p < c < q and y0 > 6]
            z0 = 11.6 if skip and z0 > 8 else z0
            if z1 - z0 > .5:
                m.hexa(PALE, [at(a + d, c + e, z) for z in (z0, z1) for d, e in ((out * .02, -.05), (out * .4, -.05), (out * .4, .05), (out * .02, .05))], (0, 1))
    for z in (11.6, 14.6):
        c0 = leaning(z)
        reach = [c for c in np.arange(c0, c1, .2) if soffit(a, c) > z]
        bar(m, STEEL, at(a + out * .06, c0, z), at(a + out * .06, reach[-1], z), .1, .1, (0, 1))


def low_side(m, detail):
    """The leaning glass below the low edge of the roof, and the wall under it."""
    q = np.linspace(ENDS[0] + .4, ENDS[1], 3)
    clear = GLASS
    top = [at(a, edge(a) - .1, curve(a)[-1, 1] - .45) for a in q]
    foot = [at(a, edge(a) + .8, 9) for a in q]
    strip(m, clear, foot, top, NW, True)
    strip(m, STEEL, [at(a, edge(a) + .85, 8.7) for a in q], [at(a, edge(a) + .85, 9.05) for a in q], NW)
    strip(m, STEEL, [at(a, edge(a) + .85, 9.05) for a in q], [at(a, edge(a) - .1, 9.05) for a in q], UP)
    strip(m, STEEL, [at(a, edge(a) + .85, 8.7) for a in q], [at(a, edge(a) - .1, 8.7) for a in q], DOWN)
    strip(m, WALL, [at(a, edge(a) - .1, DEEP) for a in q], [at(a, edge(a) - .1, 8.7) for a in q], NW)
    strip(m, WALL, [at(a, edge(a) - .9, DEEP) for a in q], [at(a, edge(a) - .9, UPPER) for a in q], SE)
    strip(m, PALE, [at(a, edge(a) - .9, UPPER) for a in q], [at(a, edge(a) + .75, UPPER + .9) for a in q], SE + UP)
    if detail:
        for a in np.arange(ENDS[0] + 1, ENDS[1], 2.4):
            bar(m, STEEL, at(a, edge(a) + .85, 9), at(a, edge(a) - .05, curve(a)[-1, 1] - .45), .1, .12, (0, 1, 2))


UPPER_EDGE = 17.
STAIRS = [(19, 26), (44, 51), (69, 76)]


def inside(m, detail):
    """The floor, the upper floor at the level of the bridge, and three stairs."""
    a0, a1 = WALLS
    room = s.Polygon([(a0 - .3, FOOT - .4), (a1 + .3, FOOT - .4), (a1 + .3, edge(a1) - .9), (a0 - .3, edge(a0) - .9)])
    slab(m, PAVING, room, FLOOR)
    sides(m, WALL, room, DEEP, FLOOR)
    deck = s.Polygon([(a0, UPPER_EDGE), (a1, UPPER_EDGE), (a1, edge(a1) - .8), (a0, edge(a0) - .8)])
    slab(m, PAVING, deck, UPPER)
    slab(m, SOFFIT, deck, UPPER - .6, DOWN)
    quad(m, PALE, *(at(a, UPPER_EDGE, z) for a, z in ((a0, UPPER - .6), (a1, UPPER - .6), (a1, UPPER + .05), (a0, UPPER + .05))), SE)
    edges = [a0, *[q for _, b in STAIRS for q in (b - .1, b + 2.6)], a1]
    for p, q in zip(edges[::2], edges[1::2]):
        quad(m, CLEAR if detail else GLASS, *(at(a, UPPER_EDGE + .1, z) for a, z in ((p, UPPER), (q, UPPER), (q, UPPER + 1.1), (p, UPPER + 1.1))), SE, True)
        if detail:
            box(m, PALE, p, q, UPPER_EDGE + .02, UPPER_EDGE + .18, UPPER + 1.1, UPPER + 1.18)
    for a, b in STAIRS:
        c0, c1 = UPPER_EDGE - 3, UPPER_EDGE - .2
        # A landing at the top leads to the upper floor.
        box(m, PAVING, b, b + 2.5, c0, UPPER_EDGE, UPPER - .4, UPPER)
        n = 20 if detail else 1
        if detail:
            for k in range(n):
                p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
                z0, z1 = (FLOOR + (UPPER - FLOOR) * (k + f) / n for f in (0, 1))
                quad(m, PAVING, at(p, c0, z1), at(q, c0, z1), at(q, c1, z1), at(p, c1, z1), UP)
                quad(m, STEEL, at(p, c0, z0), at(p, c1, z0), at(p, c1, z1), at(p, c0, z1), SW)
        else:
            quad(m, PAVING, at(a, c0, FLOOR), at(b, c0, UPPER), at(b, c1, UPPER), at(a, c1, FLOOR), UP)
        quad(m, STEEL, at(a, c0, FLOOR - .35), at(b, c0, UPPER - .4), at(b, c1, UPPER - .4), at(a, c1, FLOOR - .35), DOWN)
        for c in (c0, c1):
            quad(m, PALE, at(a, c, FLOOR - .3), at(b, c, UPPER - .4), at(b, c, UPPER + 1), at(a, c, FLOOR + 1), SE, True)
        for p, q in (((b, c0), (b + 2.5, c0)), ((b + 2.5, c0), (b + 2.5, UPPER_EDGE))):
            quad(m, PALE, at(*p, UPPER - .4), at(*q, UPPER - .4), at(*q, UPPER + 1), at(*p, UPPER + 1), SE, True)
    if not detail:
        return
    for a in np.linspace(a0 + .5, a1 - .5, 11):
        bar(m, PALE, at(a, UPPER_EDGE + 1.2, FLOOR), at(a, UPPER_EDGE + 1.2, UPPER - .6), .5, .5)
        bar(m, PALE, at(a, 27, FLOOR), at(a, 27, UPPER - .6), .5, .5)
    # The gates and the dark rooms at the back.
    box(m, STEEL, a0 + 4, a1 - 10, 30.5, 31, FLOOR, UPPER - .6, (0, 1, 3, 4, 5))
    for a in np.arange(66, 82, 1.1):
        box(m, PALE, a, a + .25, 9, 10.8, FLOOR, FLOOR + 1.05, (0,))


def entrance(m, detail):
    """The flat canopy round the corner of the hall. The survey shows it at 8.2 m."""
    turn = np.linspace(-np.pi / 2, np.pi / 2, 9 if detail else 5)
    nose = [(106 + 5 * np.cos(t), .2 + 4.8 * np.sin(t)) for t in turn]
    ring = [(82, FOOT - .8), (82, -4.6), *nose, (102.4, 5.4), (102.4, 21.6), (94, 21.6), (94, FOOT - .8)]
    shape = s.Polygon(ring)
    slab(m, ROOF, shape, ENTRANCE)
    slab(m, SOFFIT, shape.buffer(-1.2) if detail else shape, ENTRANCE - .55, DOWN)
    if detail:
        # The edge is thin, and the underside curves up to it.
        ring_ = s.geometry.polygon.orient(shape)
        inner = s.geometry.polygon.orient(polygons(shape.buffer(-1.2, join_style="mitre"))[0])
        pts = np.asarray(ring_.exterior.coords)
        sides(m, PALE, shape, ENTRANCE - .2, ENTRANCE + .02)
        for p, q in zip(pts, pts[1:]):
            line = inner.exterior
            u, v = (np.asarray(line.interpolate(line.project(s.Point(x))).coords[0]) for x in (p, q))
            quad(m, SOFFIT, at(*p, ENTRANCE - .2), at(*q, ENTRANCE - .2), at(*v, ENTRANCE - .55), at(*u, ENTRANCE - .55), DOWN)
    else:
        sides(m, PALE, shape, ENTRANCE - .55, ENTRANCE)
    for a, c in ((84, -2.6), (91, -2.6), (98, -2.6), (105.5, -2), (107, 2.6), (99.5, 7.5), (99.5, 14.5)):
        ring = [at(a + .2 * np.cos(t), c + .2 * np.sin(t), z) for z in (DEEP, ENTRANCE - .5) for t in np.arange(6) * np.pi / 3]
        for k in range(6 if detail else 0):
            j = (k + 1) % 6
            t = (k + .5) * np.pi / 3
            quad(m, PALE, ring[k], ring[j], ring[j + 6], ring[k + 6], way(np.cos(t), np.sin(t)))
        if not detail:
            box(m, PALE, a - .28, a + .28, c - .28, c + .28, DEEP, ENTRANCE - .5, (0, 1))
    # A porch in front of the south west end.
    porch = s.Polygon([(-3.6, 7.9), (-3.2, -.1), (WALLS[0], -.1), (WALLS[0], 7.9)])
    slab(m, ROOF, porch, 7.7)
    slab(m, SOFFIT, porch, 7.35, DOWN)
    sides(m, PALE, porch, 7.35, 7.7)
    for c in (.2, 7.5):
        box(m, PALE, -3.1, -2.8, c, c + .3, DEEP, 7.35, (0, 1))


# The curved hall in the north, beside the stairs to the bridge.
NORTH_RING = [(98.6, 21.5), (102.3, 21.5), (111.5, 9.7), (121, 10.4), (123.5, 19.2), (126, 28.3), (126.5, 33.2), (126.9, 37), (98.6, 37)]


def north(a, c):
    return float(np.interp(c, *zip(*NORTH)))


def north_hall(m, detail):
    shape = s.Polygon(NORTH_RING)
    if detail:
        # Round the two corners towards the square, as the photo shows.
        shape = shape.buffer(-2.2).buffer(2.2, quad_segs=5).union(s.Polygon([(98.6, 21.5), (103, 21.5), (103, 37), (98.6, 37)])).union(
            s.Polygon([(98.6, 33), (126.4, 33), (126.9, 37), (98.6, 37)]))
        shape = shape.buffer(.4, join_style="mitre").buffer(-.4, join_style="mitre").simplify(.03)
    bands = [11, 14, 18, 20, 24, 28, 32, 34, 40] if detail else [11, 20, 28, 34, 40]
    cut = lambda c0, c1: s.box(90, c0, 140, c1)
    for c0, c1 in zip([0, *bands[1:-1]], bands[1:]):
        slab(m, ROOF, shape.intersection(cut(c0, c1)), north)
        slab(m, SOFFIT, shape.intersection(cut(c0, c1)), lambda a, c: north(a, c) - 1.3, DOWN)
    face = s.unary_union([s.LineString([(98.6, 0), (98.6, 60)]).buffer(.05), s.LineString([(60, 37), (140, 37)]).buffer(.05)])
    wavy = s.Polygon([p for a, b in zip(shape.exterior.coords, shape.exterior.coords[1:]) for p in np.linspace(a, b, 2 + int(abs(a[1] - b[1]) // 5))[:-1]])
    sides(m, STEEL, wavy, lambda a, c: north(a, c) - 1.3, north, but=face)
    inner = shape.buffer(-.9, join_style="mitre").union(shape.intersection(s.box(90, 21, 100, 37))).union(shape.intersection(s.box(90, 35, 130, 37)))
    glass = s.Polygon([p for a, b in zip(inner.exterior.coords, inner.exterior.coords[1:]) for p in np.linspace(a, b, 2 + int(abs(a[1] - b[1]) // 5))[:-1]])
    sides(m, GLASS, glass, 8.9, lambda a, c: north(a, c) - 1.25, but=face)
    slab(m, ROOF, shape, 8.95)
    sides(m, STEEL, shape, 8.1, 8.95, but=face)
    slab(m, SOFFIT, shape, 8.1, DOWN)
    sides(m, WALL, inner, DEEP, 8.1, but=face)
    if not detail:
        return
    line = s.LineString(s.geometry.polygon.orient(inner).exterior.coords).difference(face)
    for part in s.get_parts(line):
        n = round(part.length / 2)
        for k in range(n + 1):
            t = np.clip(part.length * k / max(n, 1), .1, part.length - .1)
            p, q = (np.asarray(part.interpolate(x).coords[0]) for x in (t - .05, t + .05))
            o = np.array([q[1] - p[1], p[0] - q[0]]) / np.linalg.norm(q - p)
            z1 = north(*p) - 1.2
            corners = [p - o * .02, q - o * .02, q + o * .14, p + o * .14]
            m.hexa(STEEL, [at(*x, z) for z in (8.95, z1) for x in corners], (0, 1))
        # The joints of the panels round the edge of the roof.
        outer = s.LineString(s.geometry.polygon.orient(shape).exterior.coords)
        for k in range(n):
            t = outer.project(part.interpolate(part.length * (k + .5) / n))
            p, q = (np.asarray(outer.interpolate(x).coords[0]) for x in (t - .05, t + .05))
            o = np.array([q[1] - p[1], p[0] - q[0]]) / np.linalg.norm(q - p) * .02
            quad(m, SOFFIT, *(at(*(x + o), north(*x) - d) for x, d in ((p, 1.25), (q, 1.25), (q, .1), (p, .1))), way(*o))
        # Dark shop windows below.
        n = max(1, round(part.length / 6))
        for k in range(n):
            p, q = (np.asarray(part.interpolate(part.length * (k + f) / n).coords[0]) for f in (.1, .9))
            if np.linalg.norm(q - p) < part.length * .75 / n:
                continue
            o = np.array([q[1] - p[1], p[0] - q[0]]) / np.linalg.norm(q - p) * .06
            quad(m, GLASS, *(at(*(x + o), z) for x, z in ((p, 4.4), (q, 4.4), (q, 7.4), (p, 7.4))), way(*o))
    for c in np.arange(12, 34, 1.5):
        inside_ = s.LineString([(90, c), (140, c)]).intersection(shape.buffer(-.1))
        if inside_.is_empty:
            continue
        a0, _, a1, _ = inside_.bounds
        quad(m, STEEL, *(at(a, c + d, north(a, c + d) + .05) for a, d in ((a0, -.05), (a1, -.05), (a1, .05), (a0, .05))), UP)


HALL = s.Polygon([(-9, -9), (98.6, -9), (98.6, edge(96)), *[(a, edge(a)) for a in (75, 50, 25)], (-9, edge(0))])
SIDE = STATION.difference(HALL).difference(s.Polygon(NORTH_RING)).difference(s.box(-200, -10, 12, 34))
SIDE = s.unary_union([p for p in polygons(SIDE) if p.bounds[3] > 38 and p.area > 5])


def side_canopies(m, detail):
    """The canopies along the platforms beside the hall, with the ways that lead to them from the upper floor."""
    top, low = 12.6, 11.7
    shape = SIDE if detail else SIDE.simplify(.4)
    slab(m, ROOF, shape, top)
    slab(m, SOFFIT, shape, low, DOWN)
    sides(m, PALE, shape, low, top)
    deck = lambda a, c: float(np.interp(c, [36.4, 41], [UPPER, PLATFORM]))
    for c0, c1 in ((0, 36.4), (36.4, 41), (41, 80)):
        slab(m, PAVING, shape.intersection(s.box(0, c0, 200, c1)), deck)
    # People walk on the simple file. There the sides stand a little above the platform, so that nobody gets in below it.
    sides(m, WALL, shape, DEEP, deck if detail else lambda a, c: deck(a, c) + .35)
    if not detail:
        return
    for p in polygons(SIDE):
        a0, _, a1, _ = p.bounds
        for a in np.arange(a0 + .75, a1, 1.5):
            cut = s.LineString([(a, 0), (a, 80)]).intersection(p.buffer(-.15))
            for part in s.get_parts(cut):
                if part.length > .5:
                    (_, c0), (_, c1) = part.coords[0], part.coords[-1]
                    quad(m, STEEL, at(a - .05, c0, top + .04), at(a + .05, c0, top + .04), at(a + .05, c1, top + .04), at(a - .05, c1, top + .04), UP)
    outer = s.LineString([(20.1, 44.9), (34.7, 45.9), (51.6, 46.3), (72, 46.5), (99.3, 47.5), (131.6, 47.7)])
    for d in np.arange(1, outer.length, 6.4):
        a, c = outer.interpolate(d).coords[0]
        for q in (c - .9, c - 3.6):
            if SIDE.buffer(-.2).contains(s.Point(a, q)):
                box(m, STEEL, a - .15, a + .15, q - .15, q + .15, PLATFORM, low, (0, 1))
    # Glass screens on both sides of the ways to the hall.
    for a, b in ((33, 51.8), (69.2, 88.4), (101.2, 110.6)):
        for q in (a + .3, b - .3):
            line = s.LineString([(q, 30), (q, 41.5)]).intersection(SIDE)
            if line.is_empty or line.length < 1:
                continue
            c0, c1 = line.bounds[1], line.bounds[3]
            quad(m, CLEAR, at(q, c0, deck(q, c0)), at(q, c1, deck(q, c1)), at(q, c1, low), at(q, c0, low), NE, True)
            for c in np.linspace(c0 + .1, c1 - .1, max(2, round((c1 - c0) / 2))):
                box(m, STEEL, q - .08, q + .08, c - .06, c + .06, PLATFORM, low, (0, 1))


def bridge_platform(m, detail):
    """The long platform on a bridge to the south west, below one narrow roof. The survey shows the deck at 8.4 m. What
    stands below the deck is a guess."""
    shape = STATION.intersection(s.box(-200, 13, 6, 32)).union(s.Polygon([(-2, 15.6), (WALLS[0], 15.8), (WALLS[0], 25), (-2, 25)]))
    shape = max(polygons(shape.difference(s.box(-3, 25.2, 10, 40)).difference(s.box(WALLS[0], 0, 20, 40))), key=lambda p: p.area)
    if not detail:
        shape = shape.simplify(.8)
    roof_z = lambda a, c: float(np.interp(a, *zip(*LONG)))
    stops = [q for q, _ in LONG] if detail else [-145, -105, -75, -45, -22, -3, 6]
    joint = s.LineString([(WALLS[0], 0), (WALLS[0], 60)]).buffer(.05)
    for a0, a1 in zip(stops, stops[1:]):
        piece = shape.intersection(s.box(a0, 0, a1, 60))
        slab(m, ROOF, piece, roof_z)
        slab(m, SOFFIT, piece, lambda a, c: roof_z(a, c) - .5, DOWN)
        cuts = s.LineString([(a0, 0), (a0, 60)]).buffer(.02).union(s.LineString([(a1, 0), (a1, 60)]).buffer(.02)).union(joint)
        sides(m, PALE, piece, lambda a, c: roof_z(a, c) - .5, roof_z, but=cuts)
    slab(m, PAVING, shape, BRIDGE)
    sides(m, PALE, shape, BRIDGE - 1, BRIDGE, but=joint)
    slab(m, SOFFIT, shape, BRIDGE - 1, DOWN)
    base = shape.buffer(-.7, join_style="mitre")
    sides(m, WALL, base, DEEP, BRIDGE - 1)
    # The door in the end wall of the hall lies 0.3 m lower.
    quad(m, PAVING, at(WALLS[0], 18, BRIDGE), at(WALLS[0], 24, BRIDGE), at(WALLS[0] + 2.5, 24, UPPER + .02), at(WALLS[0] + 2.5, 18, UPPER + .02), UP)
    sides(m, GLASS, shape.buffer(-.1), BRIDGE, BRIDGE + 1.2, but=joint)
    if not detail:
        return
    sides(m, GLASS, shape.buffer(-.14), BRIDGE, BRIDGE + 1.2, True, joint)
    sides(m, STEEL, shape.buffer(-.06), BRIDGE + 1.15, BRIDGE + 1.27, but=joint)
    sides(m, STEEL, shape.buffer(-.18), BRIDGE + 1.15, BRIDGE + 1.27, True, joint)
    mid = lambda a: s.LineString([(a, 0), (a, 60)]).intersection(shape)
    for a in np.arange(-132, 2, 8.4):
        line = mid(a)
        c0, c1 = line.bounds[1], line.bounds[3]
        z = roof_z(a, 0) - .5
        for c in ((c0 + c1) / 2,):
            box(m, STEEL, a - .18, a + .18, c - .18, c + .18, BRIDGE, z, (0, 1))
        bar(m, STEEL, at(a, c0 + .25, z - .12), at(a, c1 - .25, z - .12), .2, .26, (0, 1))
        # Dark panels and pillars below the deck.
        line = s.LineString([(a, 0), (a, 60)]).intersection(base)
        if line.is_empty:
            continue
        for c, d in ((line.bounds[1], -1), (line.bounds[3], 1)):
            box(m, PALE, a - .4, a + .4, min(c, c + d * .3), max(c, c + d * .3), DEEP, BRIDGE - 1, (0, 1))
    for a in np.arange(-141, 4, 1.5):
        line = mid(a)
        if line.is_empty:
            continue
        c0, c1 = line.bounds[1] + .1, line.bounds[3] - .1
        quad(m, STEEL, *(at(a + d, c, roof_z(a + d, c) + .04) for d, c in ((-.05, c0), (.05, c0), (.05, c1), (-.05, c1))), UP)


def build(detail):
    m = Model(MATERIALS)
    hall_roof(m, detail)
    long_wall(m, detail)
    end_wall(m, WALLS[1], NE, [(6.5, 11, FLOOR, 7.9), (14, 18.5, FLOOR, 7.9)], detail)
    end_wall(m, WALLS[0], SW, [(5.6, 7.6, FLOOR, 7.35), (9.5, 13, FLOOR, 7.35), (18, 24, UPPER, 11.6)], detail)
    low_side(m, detail)
    inside(m, detail)
    entrance(m, detail)
    north_hall(m, detail)
    side_canopies(m, detail)
    bridge_platform(m, detail)
    if detail:
        ribs(m)
    return m


here = Path(__file__)
build(True).save(here.with_suffix(".glb"))
build(False).save(here.with_name(here.stem + "-far.glb"))
