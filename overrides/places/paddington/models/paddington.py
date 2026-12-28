"""Paddington station: three barrel roofs of 1854 with their two transepts, the fourth of 1916, the Lawn behind the
hotel, the canopy over the taxi road and the entrance hall by the canal.

c goes across the station from the wall beside Eastbourne Terrace, l along it from the hotel to the open end, z is up
from 24.23 m above sea level, all in metres. The survey gives every roof, OSM the outline, the photos the rest."""

from pathlib import Path

import numpy as np

from kit import Model

LEVEL = 24.33                               # the map puts y = 0 at 24.14 m, and all heights here are .2 m lower on it
CREAM, ROOF, MAROON, IRON, GLASS, PAVING, BRONZE, BALLAST = "cream", "roof", "maroon", "iron", "glass", "paving", "bronze", "ballast"
MATERIALS = {CREAM: (0xE2DCCB, 0, .7), ROOF: (0x888D90, .1, .7), MAROON: (0x7A3A30, 0, .8), IRON: (0x4C555A, .1, .7),
             GLASS: (0xB9C8CB, .2, .15), PAVING: (0xC9B595, 0, .8), BRONZE: (0x8E7F66, .3, .5), BALLAST: (0x57504A, 0, 1)}

CORNER = np.array([526563 + 54.19, 181378 - 149.93])        # c = 0, l = 0, the corner beside the hotel
ORIGIN = np.array([526563, 181378])
ALONG = np.array([-166.99, 178.23]) / np.hypot(166.99, 178.23)
ACROSS = np.array([ALONG[1], -ALONG[0]])

DEPTH = -4.5
START, END = 28.9, 242.9                    # the ends of the barrels
GUTTER, SPRING = 9.3, 5.7                   # the gutters between the barrels, and the feet of the arches
# Of each old barrel: the middle, half the width and the height above z = 6. Each is half an ellipse.
SPANS = [(12, 10.4, 7.6), (38.3, 16.2, 10.2), (64.8, 10.4, 7.6)]
ROWS = 22.3, 54.5, 75.2                     # the rows of columns
TRANSEPTS = 100.5, 170.5
# The fourth barrel is flatter on top: a share of half its width, and the height there as a share of its rise.
FOURTH = [(0, 1), (.21, .965), (.33, .925), (.45, .88), (.565, .825), (.68, .685), (.8, .49), (.92, .23), (1, 0)]
# Its rounded end: l, the c and z of the top, then c and z of the outer edge.
ROUNDED = np.array([(28.9, 82.5, 12.1, 91.9, 6), (34, 84.5, 13.2, 95.5, 6), (38, 86.3, 14.4, 98.9, 6), (42, 88, 15.6, 102.3, 6),
                    (46.7, 90.4, 16.9, 106.2, 6.2), (51, 91.2, 17.5, 107.3, 7.2), (57.3, 91.7, 17.8, 108.6, 8.6), (243, 91.7, 17.8, 108.9, 8.8)])

FLOOR, BED, RAIL = 1.22, .22, .38
# The edges of platforms and tracks from left to right. The photos show pairs of tracks between broad platforms.
PLATFORMS = [(1.7, 10.5), (17.5, 26.5), (33.5, 41), (48, 57.5), (64.5, 78), (85, 93)]
TRACKS = [(10.5, 17.5, 88), (26.5, 33.5, 88), (41, 48, 88), (57.5, 64.5, 100), (78, 85, 104)]
# People walk on the simple file. The viewer cuts its walls into level strips, so the top of a long wall that slopes can be
# missing, and a rise of .5 to .6 m neither stops people nor lets them step up. There the edges of the floors rise this much.
LIP = .35
BRIDGE = 236.5, 240.5                       # the footbridge under the glazed screens
# The street beside the station lies higher. The ground of the map climbs to it inside the station, so a raised floor
# covers it from c = 93 on. Its height at each l.
STREET = [(28, 4.65), (55, 4.7), (73, 5.1), (91, 5.4), (102, 5.8), (132, 5.8), (136, 5.25), (154, 5.05), (181, 4.75), (208, 4.55),
          (226, 4.5), (235, 4.65), (253, 4.7), (262, 5.35), (271, 6.2), (283, 6.6)]
RAISED = 93


def at(c, l, z):
    e, n = CORNER - ORIGIN + c * ACROSS + l * ALONG
    return np.array([e, z + 24.23 - LEVEL, -n])


def way(c, l, z=0):
    return at(c, l, z) - at(0, 0, 0)


UP, DOWN, RIGHT, LEFT, IN, OUT = way(0, 0, 1), way(0, 0, -1), way(1, 0), way(-1, 0), way(0, 1), way(0, -1)


def street(l):
    return np.interp(l, *zip(*STREET))


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def strip(m, name, left, right, look):
    """A ribbon between two rows of points."""
    for a, b, c, d in zip(left, right, right[1:], left[1:]):
        quad(m, name, a, b, c, d, look)


def both(m, name, left, right, look):
    strip(m, name, left, right, look)
    strip(m, name, left, right, -look)


def flat(m, name, c0, c1, l0, l1, z, look=UP):
    quad(m, name, at(c0, l0, z), at(c1, l0, z), at(c1, l1, z), at(c0, l1, z), look)


def box(m, name, c0, c1, l0, l1, z0, z1, skip=()):
    m.hexa(name, [at(c, l, z) for z in (z0, z1) for c, l in ((c0, l0), (c1, l0), (c1, l1), (c0, l1))], skip)


def bar(m, name, a, b, thick, sides=4):
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, [0, 1, 0] if abs(along[1]) < .9 else ACROSS3)
    side /= np.linalg.norm(side)
    up = np.cross(side, along)
    turn = (np.arange(sides) + .5) * 2 * np.pi / sides
    ring = thick / 2 / np.cos(np.pi / sides) * (np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * up)
    n = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + n, a + ring, b + ring], 1), np.stack([a + n, b + ring, b + n], 1)]))


ACROSS3 = RIGHT


def column(m, c, l, z0, z1, r, sides=6):
    """A round column that widens under its load."""
    turn = np.arange(sides + 1) * 2 * np.pi / sides
    rows = [[at(c + q * np.cos(t), l + q * np.sin(t), z) for t in turn] for q, z in ((r, z0), (r, z1 - 1), (r * 1.9, z1))]
    for low, high in zip(rows, rows[1:]):
        for k in range(sides):
            t = turn[k] + np.pi / sides
            quad(m, CREAM, low[k], low[k + 1], high[k + 1], high[k], way(np.cos(t), np.sin(t)))


# The shape of the roofs.
def nodes(n):
    """The corners across the old barrels and the gutters beside them, with n faces to a barrel, as rows of (c, z)."""
    spans = []
    for middle, half, rise in SPANS:
        # Even steps of the angle keep the steep sides as smooth as the top.
        limit = np.arccos((GUTTER - 6) / rise)
        spans.append([(middle + half * np.sin(limit * s), 6 + rise * np.cos(limit * s)) for s in np.linspace(-1, 1, n + 1)])
    return spans


def transept(c, l):
    """The roofs that cross the old barrels. They rise in the middle one, and stop before the fourth."""
    if c > 66:
        return 0
    top = np.interp(c, [22, 30, 46, 54, 58, 66], [14.2, 16.6, 16.6, 15.5, 14.8, 13.4])
    away = min(abs(l - x) for x in TRANSEPTS)
    return top - np.interp(away, [0, 1.3, 1.5, 4.5, 6, 7.2, 8], [0, 0, .7, 1.8, 3, 4.9, 20])


def fourth(l, n):
    """The outline of the fourth barrel at l, as rows of (c, z)."""
    top, high, edge, low = (np.interp(l, ROUNDED[:, 0], ROUNDED[:, k]) for k in range(1, 5))
    rows = []
    for s in np.linspace(-1, 1, n + 1):
        c = top + s * (top - 75.3 if s < 0 else edge - top)
        base = GUTTER if s < 0 else low
        rows.append((c, base + (high - base) * np.interp(abs(s), *zip(*FOURTH))))
    return rows


def bays():
    """Where the arches stand: every 4.6 m, but not inside the transepts."""
    a, b = (x - 7.2 for x in TRANSEPTS)
    c, d = (x + 7.2 for x in TRANSEPTS)
    return [np.linspace(START + .3, a, 15), np.linspace(c, b, 13), np.linspace(d, END - .4, 15)]


def skin(m, faces, thick):
    """Both sides of pieces of roof, each between two pairs of (c, l, z)."""
    for (p, q), (r, t), name in faces:
        a, b, c, d = (at(*x) for x in (p, q, t, r))
        quad(m, name, a, b, c, d, UP)
        if thick:
            low = [x - [0, thick, 0] for x in (a, b, c, d)]
            quad(m, MAROON if name == ROOF else name, *low, DOWN)


def old_barrels(m, n, under=.3):
    """The outside and the inside of the three old roofs."""
    parts = bays()
    edges = [START, parts[0][-1], parts[1][0], parts[1][-1], parts[2][0], END]
    spans = nodes(n)
    for l0, l1 in zip(edges[::2], edges[1::2]):
        for row in spans:
            for k, ((a, za), (b, zb)) in enumerate(zip(row, row[1:])):
                name = GLASS if abs((k + .5) / n * 2 - 1) < .42 else ROOF
                skin(m, [(((a, l0, za), (b, l0, zb)), ((a, l1, za), (b, l1, zb)), name)], under)
        for c0, c1 in zip([1.7, *[row[-1][0] for row in spans]], [*[row[0][0] for row in spans], 75.4]):
            flat(m, ROOF, c0, c1, l0, l1, GUTTER)
            if under:
                flat(m, CREAM, c0, c1, l0, l1, GUTTER - under, DOWN)


def crossings(m, steps, n, under=.3):
    """The transepts, where they stand higher than the barrels."""
    row = np.array([(1.7, GUTTER), *[p for span in nodes(n) for p in span], (75.4, GUTTER)])
    cs, low = row.T
    shares = [min([abs(c - middle) / half for middle, half, _ in SPANS if abs(c - middle) < half], default=1) for c in cs]
    for x in TRANSEPTS:
        ls = [x + d for d in steps]
        # The first and the last row meet the barrels, so that no gap stays open.
        high = np.array([[transept(c, l) if l not in (ls[0], ls[-1]) else 0 for l in ls] for c in cs])
        z = np.maximum(high, low[:, None])
        faces = []
        for i in range(len(cs) - 1):
            for j in range(len(ls) - 1):
                over = (high - low[:, None])[i:i + 2, j:j + 2].mean() > .05
                l = (ls[j] + ls[j + 1]) / 2
                name = GLASS if (1.3 < abs(l - x) < 4.6 if over else (shares[i] + shares[i + 1]) / 2 < .38) else ROOF
                p = lambda a, b: (cs[a], ls[b], z[a, b])
                faces.append(((p(i, j), p(i + 1, j)), (p(i, j + 1), p(i + 1, j + 1)), name))
        skin(m, faces, under)


def new_barrel(m, stations, n, under=.3):
    rows = [[(c, l, z) for c, z in fourth(l, n)] for l in stations]
    for p, q in zip(rows, rows[1:]):
        skin(m, [((p[k], p[k + 1]), (q[k], q[k + 1]), GLASS if abs((k + .5) / n * 2 - 1) < .4 and p[0][1] > 40 else ROOF)
                 for k in range(n)], under)


def arch_line(span, l, n):
    """The line of an arch from foot to foot, as (c, z), under the roof."""
    if span < 3:
        middle, half, rise = SPANS[span]
        t = np.linspace(np.pi, 0, n + 1)
        return [(middle + (half - .1) * np.cos(x), max(SPRING, 6 + rise * np.sin(x) - .32)) for x in t]
    line = [(c, z - .32) for c, z in fourth(l, n)]
    return [(line[0][0], SPRING), *line, (line[-1][0], line[-1][1] - 1.2)]


def arches(m, n):
    """The arches: a pale flange below, and pierced iron at the feet, which shows as dark plates between pale edges."""
    for span in range(4):
        for l in np.concatenate(bays()):
            line = np.array(arch_line(span, l, n))
            c = np.gradient(line, axis=0)
            c /= np.linalg.norm(c, axis=1)[:, None]
            inward = np.stack([c[:, 1], -c[:, 0]], 1)
            low = np.linspace(-1, 1, len(line))
            deep = .42 + (.75 if span < 3 else .2) * abs(low) ** 3
            inner = line + inward * deep[:, None]
            flange = [[at(*(p[0], l + d, p[1])) for p in inner] for d in (-.2, .2)]
            for k in range(len(line) - 1):
                look = way(inward[k][0], 0, inward[k][1])
                quad(m, CREAM, flange[0][k], flange[0][k + 1], flange[1][k + 1], flange[1][k], look)
                pierced = span < 3 and abs((k + .5) / (len(line) - 1) * 2 - 1) > .55
                for d, face in ((-.12, OUT), (.12, IN)):
                    if pierced:
                        # An edge beside the roof and one slanting bar. The gaps between them stay open.
                        a, b = (line[j] + inward[j] * .2 for j in (k, k + 1))
                        s, e = (line[k], inner[k + 1]) if k % 2 else (inner[k], line[k + 1])
                        w = (inner[k] - inner[k + 1]) / np.linalg.norm(inner[k] - inner[k + 1]) * .13
                        for f in ((line[k], line[k + 1], b, a), (s - w, s + w, e + w, e - w)):
                            quad(m, IRON, *(at(x[0], l + d, x[1]) for x in f), face)
                        continue
                    quad(m, CREAM, at(line[k][0], l + d, line[k][1]), at(line[k + 1][0], l + d, line[k + 1][1]),
                         at(inner[k + 1][0], l + d, inner[k + 1][1]), at(inner[k][0], l + d, inner[k][1]), face)


def ribs_outside(m):
    """The seams of the roof sheets and the bars of the glass, at each arch."""
    spans = nodes(14)
    for span in range(4):
        for l in np.concatenate(bays()):
            line = spans[span][3:12] if span < 3 else fourth(l, 16)[3:14]
            strip(m, CREAM, [at(c, l - .11, z + .09) for c, z in line], [at(c, l + .11, z + .09) for c, z in line], UP)
    # The walkways along the ridges.
    for c, z, l0 in ((12, 13.6, START), (38.3, 16.2, START), (64.8, 13.6, START), (91.7, 17.7, 58)):
        box(m, ROOF, c - .5, c + .5, l0, END - 1, z - .1, z + .5, (0,))


def purlins(m):
    """Thin bars along the inside of the roofs."""
    for middle, half, rise in SPANS:
        for x in (-.72, -.42, -.21, 0, .21, .42, .72):
            c, z = middle + half * x, 6 + rise * np.sqrt(1 - x * x) - .4
            wide = .3 if x == 0 else .08
            for part in bays():
                flat(m, IRON if x == 0 else CREAM, c - wide, c + wide, part[0], part[-1], z, DOWN)
    for k in (5, 7, 9, 11, 13, 15):
        rows = [(fourth(l, 20)[k], l) for l in (58, END - .5)]
        a, b = (at(c, l, z - .42) for (c, z), l in rows)
        quad(m, CREAM, a - .09 * RIGHT, a + .09 * RIGHT, b + .09 * RIGHT, b - .09 * RIGHT, DOWN)


def supports(m):
    """The rows of columns, with the girders and the crossed bars between the feet of the arches."""
    for c in ROWS:
        for part in bays():
            for l in part[::2]:
                base = FLOOR if part[0] < l + 1 else FLOOR
                column(m, c, l, base - .1, SPRING, .3)
            for a, b in zip(part, part[1:]):
                for s, t in (((a, SPRING + .3), (b, 8.9)), ((a, 8.9), (b, SPRING + .3))):
                    for look, d in ((LEFT, -.08), (RIGHT, .08)):
                        p, q = at(c + d, *s), at(c + d, *t)
                        quad(m, IRON, p - .11 * UP, p + .11 * UP, q + .11 * UP, q - .11 * UP, look)
        for l0, l1 in zip([START, *[x + 7.2 for x in TRANSEPTS]], [*[x - 7.2 for x in TRANSEPTS], END]):
            box(m, CREAM, c - .25, c + .25, l0, l1, SPRING, SPRING + .4)
        for x in TRANSEPTS:
            box(m, CREAM, c - .25, c + .25, x - 7.2, x + 7.2, SPRING, SPRING + .4)


def arched(m, c, l, wide, z0, z1, look, name, n=5):
    """A flat arched shape on a wall that runs along the station."""
    t = np.linspace(np.pi, 0, n + 1)
    head = [(l + wide / 2 * np.cos(x), z1 - wide / 2 + wide / 2 * np.sin(x)) for x in t]
    points = [at(c, *p) for p in [(l - wide / 2, z0), *head, (l + wide / 2, z0)]]
    middle = at(c, l, z0)
    for a, b in zip(points, points[1:]):
        f = np.array([middle, a, b])
        m.add(name, f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), look) > 0 else f[::-1])


def long_walls(m, detail):
    """The wall beside Eastbourne Terrace, and the wall that carries the raised floor on the other side."""
    quad(m, CREAM, at(1.7, 0, 0), at(1.7, END, 0), at(1.7, END, 10.4), at(1.7, 0, 10.4), RIGHT)
    flat(m, CREAM, 0, 1.7, 0, END, 10.4)
    quad(m, CREAM, at(0, 0, DEPTH), at(0, END, DEPTH), at(0, END, 10.4), at(0, 0, 10.4), LEFT)
    quad(m, CREAM, at(0, END, DEPTH), at(1.7, END, DEPTH), at(1.7, END, 10.4), at(0, END, 10.4), IN)
    ls = [30.8, 55, 73, 91, 102, 132, 136, 154, 181, 208, 226, 235, END]
    foot, head = [at(RAISED, l, 0) for l in ls], [at(RAISED, l, street(l)) for l in ls]
    strip(m, CREAM, foot, head, LEFT)
    if not detail:
        return
    for part in bays():
        for a, b in zip(part, part[1:]):
            l = (a + b) / 2
            arched(m, 1.76, l, 2.5, FLOOR, 5, RIGHT, IRON)
            arched(m, 1.82, l, 1.9, FLOOR, 4.6, RIGHT, GLASS)
            box(m, CREAM, 1.7, 1.95, a - .25, a + .25, FLOOR, SPRING + .3, (0, 4))
            if l > 48:
                arched(m, RAISED - .05, l, 2.3, floor(90, l), street(l) - .7, LEFT, IRON)
                arched(m, RAISED - .1, l, 1.8, floor(90, l), street(l) - 1, LEFT, GLASS)
        box(m, CREAM, 1.7, 2.05, part[0], part[-1], 5.5, 5.8, (4,))
    # The clock above platform 1.
    box(m, IRON, 1.7, 4.3, 128.8, 130.4, 4.7, 7)
    for l, look in ((128.75, OUT), (130.45, IN)):
        t = np.linspace(0, 2 * np.pi, 13)
        for a, b in zip(t, t[1:]):
            f = np.array([at(3.2, l, 5.85), at(3.2 + .85 * np.cos(a), l, 5.85 + .85 * np.sin(a)), at(3.2 + .85 * np.cos(b), l, 5.85 + .85 * np.sin(b))])
            m.add(CREAM, f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), look) > 0 else f[::-1])
        for a, long in ((2.2, .5), (.6, .75)):
            p, q = at(3.2, l, 5.85) + .03 * look, at(3.2 + long * np.cos(a), l, 5.85 + long * np.sin(a)) + .03 * look
            side = np.cross(q - p, look) * .05 / long
            quad(m, IRON, p - side, p + side, q + side, q - side, look)
    # The rail of the raised floor.
    for look in (LEFT, RIGHT):
        strip(m, GLASS, [p + .05 * UP for p in head[2:]], [p + 1.1 * UP for p in head[2:]], look)
    strip(m, CREAM, [p + 1.1 * UP - .06 * RIGHT for p in head[2:]], [p + 1.1 * UP + .06 * RIGHT for p in head[2:]], UP)


# The ground of the map is higher in the corner by London Street, so the floor rises there.
CORNER_L = [28.9, 33, 37, 41, 45, 50]
CORNER_C = [75, 78, 81, 84, 87, 90, 93]
CORNER_Z = np.array([[1, 1, .9, 1.1, 1.4, 2.0, 2.9], [1.22, 1.22, 1.22, 1.35, 1.7, 2.2, 3.05], [1.22, 1.22, 1.22, 1.5, 1.8, 2.15, 2.9],
                     [1.22, 1.22, 1.22, 1.22, 1.5, 1.85, 2.35], [1.22, 1.22, 1.22, 1.22, 1.22, 1.45, 1.9],
                     [1.22, 1.22, 1.22, 1.22, 1.22, 1.22, 1.35]])


def floor(c, l):
    if c < 75 or l > 50:
        return np.interp(l, [0, START], [.78, FLOOR])
    row = [np.interp(c, CORNER_C, z) for z in CORNER_Z]
    return np.interp(l, CORNER_L, row)


def ground(m, detail):
    """Platforms, tracks and the raised floor beside the street."""
    lip = 0 if detail else LIP
    tops = [at(1.7, 0, .78), at(60, 0, .78), at(60, START, FLOOR), at(1.7, START, FLOOR)]
    quad(m, PAVING, *tops, UP)
    flat(m, PAVING, 1.7, 75, START, 50, FLOOR)
    for i in range(len(CORNER_L) - 1):
        for j in range(len(CORNER_C) - 1):
            p = lambda a, b: at(CORNER_C[b], CORNER_L[a], CORNER_Z[a, b])
            quad(m, PAVING, p(i, j), p(i, j + 1), p(i + 1, j + 1), p(i + 1, j), UP)
    strip(m, PAVING, [at(c, START, DEPTH) for c in CORNER_C], [at(c, START, z) for c, z in zip(CORNER_C, CORNER_Z[0])], OUT)
    flat(m, PAVING, 1.7, RAISED, 50, 88, FLOOR)
    ramp = END - 8                          # the platforms slope down at their open ends
    for c0, c1 in PLATFORMS:
        flat(m, PAVING, c0, c1, 88, ramp, FLOOR)
        quad(m, PAVING, at(c0, ramp, FLOOR), at(c1, ramp, FLOOR), at(c1, END, BED), at(c0, END, BED), UP)
    for c0, c1, l0 in TRACKS:
        if l0 > 88:
            flat(m, PAVING, c0, c1, 88, l0, FLOOR)
        flat(m, BALLAST, c0, c1, l0, END, BED)
        quad(m, BALLAST, at(c0, l0, BED), at(c1, l0, BED), at(c1, l0, FLOOR), at(c0, l0, FLOOR), IN)
        for c, look, d in ((c0, RIGHT, -1), (c1, LEFT, 1)):
            m.add(BALLAST, [f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), look) > 0 else f[::-1] for f in np.array(
                [[at(c, l0, BED), at(c, ramp, BED), at(c, ramp, FLOOR + lip)], [at(c, l0, BED), at(c, ramp, FLOOR + lip), at(c, l0, FLOOR + lip)],
                 [at(c, ramp, BED), at(c, END, BED), at(c, ramp, FLOOR + lip)]])])
            if detail:
                flat(m, CREAM, min(c, c + d * .45), max(c, c + d * .45), l0, ramp, FLOOR + .02)
                flat(m, BRONZE, min(c + d * 1.1, c + d * 1.25), max(c + d * 1.1, c + d * 1.25), l0, ramp, FLOOR + .02)
        if detail:
            for middle in (c0 + 1.75, c1 - 1.75):
                for d in (-.72, .72):
                    box(m, ROOF, middle + d - .06, middle + d + .06, l0 + 1.5, END, BED, RAIL, (0, 2))
                box(m, IRON, middle - 1.1, middle + 1.1, l0 + .6, l0 + 1.4, BED + .75, BED + 1.15)
                for d in (-.72, .72):
                    box(m, IRON, middle + d - .15, middle + d + .15, l0, l0 + 1.3, BED, BED + .8, (0,))
    # A short ramp leads down to the ground outside.
    foot = END + 4
    for c0, c1, z in ((0, 78, -.75), (78, RAISED, -1)):
        quad(m, BALLAST, at(c0, END, BED), at(c1, END, BED), at(c1, foot, z), at(c0, foot, z), UP)
        quad(m, BALLAST, at(c0, foot, DEPTH), at(c1, foot, DEPTH), at(c1, foot, z + lip), at(c0, foot, z + lip), IN)
    for c, z, look in ((0, -.75, LEFT), (RAISED, -1, RIGHT)):
        quad(m, BALLAST, at(c, END, DEPTH), at(c, foot, DEPTH), at(c, foot, z + lip), at(c, END, BED + lip), look)
    # The raised floor, under the fourth barrel and under the canopy.
    ls = [30.8, 46.7, 55, 57.3, 73, 91, 102, 132, 136, 154, 181, 208, 226, 235, END]
    outer = lambda l: np.interp(l, [30.8, 46.7, 57.3, 97.3, 102], [93, 106.5, 108.9, 109.8, 109.9])
    strip(m, PAVING, [at(RAISED, l, street(l)) for l in ls], [at(outer(l), l, street(l)) for l in ls], UP)
    right = lambda l: np.interp(l, [102, 132, 273], [124.8, 124.8, 123])
    edge = lambda l: np.interp(l, [242, 267, 273.8], [105.8, 105.3, 103.9])
    for left, ls in ((lambda l: 109.9, [102, 132, 136, 154, 181, 208, 226, 235, END]), (edge, [END, 253, 262, 273.5])):
        strip(m, PAVING, [at(left(l), l, street(l)) for l in ls], [at(right(l), l, street(l)) for l in ls], UP)
    ls = [102, 132, 136, 154, 181, 208, 226, 235, 253, 262, 273]
    strip(m, CREAM, [at(right(l), l, DEPTH) for l in ls], [at(right(l), l, street(l)) for l in ls], RIGHT)
    flat(m, PAVING, 124.8, 138.5, 102, 131.8, 5.8)
    for a, b, look in (((109.9, 102), (138.5, 102), OUT), ((138.5, 102), (138.5, 131.8), RIGHT), ((138.5, 131.8), (124.8, 131.8), IN)):
        quad(m, CREAM, at(*a, DEPTH), at(*b, DEPTH), at(*b, 5.8), at(*a, 5.8), look)
    # Its wall above the tracks, beyond the end of the barrels.
    quad(m, CREAM, at(RAISED, END, DEPTH), at(109.9, END, DEPTH), at(109.9, END, street(END)), at(RAISED, END, street(END)), IN)
    ls = [END, 253, 262, 273.5]
    strip(m, CREAM, [at(edge(l), l, DEPTH) for l in ls], [at(edge(l), l, street(l) + 1.1) for l in ls], LEFT)
    strip(m, CREAM, [at(edge(l) + .25, l, street(l)) for l in ls], [at(edge(l) + .25, l, street(l) + 1.1) for l in ls], RIGHT)
    strip(m, CREAM, [at(edge(l), l, street(l) + 1.1) for l in ls], [at(edge(l) + .25, l, street(l) + 1.1) for l in ls], UP)


def screen(m, line, l, low, look, detail, tracery=True):
    """A glazed screen under the end of a barrel. line is the underside of the roof there."""
    line = np.array(line)
    c, z = line[:, 0], line[:, 1]
    keep = z > low + .05
    c, z = c[keep], z[keep]
    foot, head = [at(x, l, low) for x in c], [at(x, l, y) for x, y in zip(c, z)]
    both(m, GLASS, foot, head, look)
    if not detail:
        return
    top = lambda x: np.interp(x, c, z)
    def line_strip(points, wide):
        p = np.array(points)
        d = np.gradient(p, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        side = np.stack([-d[:, 1], d[:, 0]], 1) * wide / 2
        for face, off in ((look, .07), (-look, -.07)):
            strip(m, CREAM, [at(x, l, y) + off * look for x, y in p - side], [at(x, l, y) + off * look for x, y in p + side], face)
    left, right = c[0], c[-1]
    n = max(4, round((right - left) / 1.75))
    for k in range(1, n):
        x = left + (right - left) * k / n
        line_strip([(x, low), (x, top(x))], .2 if k % 3 == 0 else .11)
    for y in np.arange(low + 1.6, z.max() - .5, 1.7):
        reach = c[z > y]
        line_strip([(reach[0], y), (reach[-1], y)], .11)
    box(m, CREAM, left, right, l - .2, l + .2, low - .35, low + .15)
    if tracery:
        # Curves like a lyre, two to a panel.
        for k in range(0, n - 1, 2):
            x = left + (right - left) * (k + 1) / n
            high = min(top(x - 1.3), top(x + 1.3)) - low
            if high < 2:
                continue
            for hand in (-1, 1):
                t = np.linspace(0, 1, 8)
                line_strip([(x + hand * 1.35 * np.sin(1.6 * np.pi * q) * (1 - .3 * q), low + high * q) for q in t], .13)


def rim(m, line, l, look, wide=.75):
    """The pale arch round a screen."""
    line = np.array(line)
    middle = np.array([line[:, 0].mean(), 5])
    inner = line - (line - middle) / np.linalg.norm(line - middle, axis=1)[:, None] * wide
    p, q = ([at(c, l, z) + .25 * look for c, z in x] for x in (line, inner))
    strip(m, CREAM, p, q, look)
    strip(m, CREAM, p, [x - .5 * look for x in p], UP)


def ends(m, detail):
    n = 14 if detail else 6
    low = 6.7
    for span in range(4):
        middle, half, rise = SPANS[span] if span < 3 else (0, 0, 0)
        t = np.linspace(np.pi, 0, n + 1)
        if span < 3:
            line = [(middle + half * .985 * np.cos(x), 6 + rise * np.sin(x)) for x in t]
        else:
            line = fourth(END, n)
        under = [(c, z - .1) for c, z in line]
        if span == 3:
            under = [(under[0][0], low + .06), *under, (under[-1][0], low + .06)]
        screen(m, under, END - .15, low, IN, detail, span < 3)
        rim(m, line, END, IN)
        if span < 2:
            screen(m, under, START + .15, 8.2, OUT, detail, False)
            rim(m, line, START, OUT)
        elif span == 3:
            line = fourth(START, n)
            screen(m, [(c, z - .1) for c, z in line], START + .15, 6.6, OUT, detail, False)
            rim(m, line, START, OUT, .8)
            box(m, CREAM, 75.4, 91.9, START - .1, START + .5, 5.7, 6.6)
            for c in (75.9, 91.4):
                box(m, CREAM, c - .5, c + .5, START - .05, START + .8, DEPTH, 5.8, (0,))
        else:
            # The office block in front hides this end.
            foot = [at(c, START + .1, 0) for c, z in under]
            both(m, CREAM, foot, [at(c, START + .1, z) for c, z in under], IN)
    for c in ROWS:
        box(m, CREAM, c - .7, c + .7, END - .3, END + .1, SPRING, GUTTER + .3)
    box(m, CREAM, 1.7, 2.6, END - .3, END, SPRING, 10.3)


def footbridge(m, detail):
    """The black bridge that crosses the platforms under the screens, with stairs."""
    a, b = BRIDGE
    floor_ = 4.95
    c0, c1 = 1.7, RAISED
    flat(m, PAVING, c0, c1, a, b, floor_)
    flat(m, IRON, c0, c1, a, b, 4.45, DOWN)
    stairs = [(5, 8), (18.4, 21), (36, 38.6), (49.4, 52), (69.5, 72.1), (88, 90.6)]
    box(m, IRON, c0, c1, b - .3, b, 4.45, 6.35)
    edges = [c0, *[x for s in stairs for x in s], c1]
    for x, y in zip(edges[::2], edges[1::2]):
        box(m, IRON, x, y, a, a + .3, 4.45, 6.2)
    for x, y in stairs:
        box(m, IRON, x, y, a, a + .3, 4.45, floor_)
        foot = a - 7.5
        if detail:
            steps = 14
            for k in range(steps):
                l0, l1 = foot + 7.5 * k / steps, foot + 7.5 * (k + 1) / steps
                z0, z1 = (FLOOR + (floor_ - FLOOR) * (k + q) / steps for q in (0, 1))
                flat(m, PAVING, x, y, l0, l1, z1)
                quad(m, IRON, at(x, l0, z0), at(y, l0, z0), at(y, l0, z1), at(x, l0, z1), OUT)
        else:
            quad(m, PAVING, at(x, foot, FLOOR), at(y, foot, FLOOR), at(y, a, floor_), at(x, a, floor_), UP)
        for c, look in ((x, LEFT), (y, RIGHT)):
            p, q = at(c, foot, FLOOR), at(c, a, floor_)
            for face in (look, -look):
                quad(m, CREAM, p - .35 * UP, q - .35 * UP, q + 1.05 * UP, p + 1.05 * UP, face)
        quad(m, IRON, at(x, foot, FLOOR - .3), at(y, foot, FLOOR - .3), at(y, a, floor_ - .35), at(x, a, floor_ - .35), DOWN)


def lawn(m, detail):
    """The concourse behind the hotel: a roof of small glass ridges on white trusses."""
    pitch, first = 4.27, 2.0
    last = 25.3
    if detail:
        for k in range(14):
            a = first + k * pitch
            b = min(a + pitch, 60)
            c = min(a + pitch / 2 + .4, 60)
            for p, q, zp, zq, name in ((a, c, 10.95, 11.95, GLASS), (c, b, 11.95, 10.95, ROOF)):
                if q - p < .1:
                    continue
                face = [at(p, .1, zp), at(q, .1, zq), at(q, last, zq), at(p, last, zp)]
                quad(m, name, *face, UP)
                quad(m, name, *[x - .15 * UP for x in face], DOWN)
                both(m, GLASS, [at(p, last, 8.1), at(q, last, 8.1)], [at(p, last, zp), at(q, last, zq)], IN)
            box(m, ROOF, b - .15, min(b + .15, 60), .1, last, 10.6, 10.95, (1,))
            for l in (4, 11, 18, 24.6):
                bar(m, CREAM, at(a, l, 10.7), at((a + b) / 2, l, 9.6), .13)
                bar(m, CREAM, at(b, l, 10.7), at((a + b) / 2, l, 9.6), .13)
        for l in (4, 11, 18, 24.6):
            bar(m, CREAM, at(1.7, l, 9.6), at(60, l, 9.6), .15)
        for l in (4, 11, 18, 24.6):
            for c in (12, 31, 45):
                column(m, c, l, .7, 9.6, .16)
    else:
        for z, look in ((11.5, UP), (10.6, DOWN)):
            flat(m, GLASS, 1.7, 60, 0, last, z, look)
        quad(m, GLASS, at(1.7, last, 8.1), at(60, last, 8.1), at(60, last, 11.5), at(1.7, last, 11.5), IN)
    for look in (UP, DOWN):
        flat(m, GLASS, 1.7, 60, last, START, 8.1, look)
    # The walls towards the hotel and the office block.
    quad(m, CREAM, at(1.7, .1, 0), at(60, .1, 0), at(60, .1, 11), at(1.7, .1, 11), IN)
    quad(m, CREAM, at(59.9, 0, 0), at(59.9, START, 0), at(59.9, START, 11), at(59.9, 0, 11), LEFT)
    # The gallery with its shops below.
    box(m, CREAM, 47, 59.9, 0, 24, 5.2, 5.65)
    box(m, IRON, 51, 59.9, 0, 23, .5, 5.2, (0, 1, 3, 4))
    if detail:
        for l in np.arange(1, 22, 4.4):
            quad(m, GLASS, at(50.95, l, 1.3), at(50.95, l + 3.8, 1.3), at(50.95, l + 3.8, 4.4), at(50.95, l, 4.4), LEFT)
        both(m, GLASS, [at(47.1, 0, 5.65), at(47.1, 24, 5.65), at(59.9, 24, 5.65)], [at(47.1, 0, 6.75), at(47.1, 24, 6.75), at(59.9, 24, 6.75)], LEFT + IN)


def outer_wall(m, detail):
    """The wall towards London Street, below the rounded end of the fourth barrel."""
    corners = [(91.9, 28.9, 6), (95.5, 34, 6), (98.9, 38, 6), (102.3, 42, 6), (106.2, 46.7, 6.2), (107.3, 51, 7.2), (108.6, 57.3, 8.6),
               (109.3, 77, 8.8), (109.6, 101.8, 8.8)]
    foot, head = [at(c, l, DEPTH) for c, l, _ in corners], [at(*p) for p in corners]
    strip(m, CREAM, foot, head, RIGHT)
    inner = [at(c - .4, l, 4) for c, l, _ in corners]
    strip(m, CREAM, inner, [p - .4 * RIGHT for p in head], LEFT)
    if detail:
        strip(m, ROOF, [p + .3 * RIGHT + .1 * UP for p in head], [p - .5 * RIGHT + .12 * UP for p in head], UP)
        strip(m, ROOF, [p + .3 * RIGHT - .3 * UP for p in head], [p + .3 * RIGHT + .1 * UP for p in head], RIGHT)
        for l in np.arange(61, 101, 4.6):
            c = np.interp(l, [57.3, 77, 101.8], [108.6, 109.3, 109.6]) + .05
            arched(m, c, l, 2.2, street(l) + 1, 8, RIGHT, GLASS)
            box(m, CREAM, c - .1, c + .2, l + 2.1, l + 2.5, DEPTH, 8.6, (0, 5))


def canopy(m, detail):
    """The flat roof over the taxi road, on white columns that fork."""
    top, low = 11.25, 10.55
    for c0, c1, l0, l1 in ((107.4, 124.2, 102.6, END + .4), (105.4, 123.4, END + .4, 273.4), (124.2, 138.4, 102.6, 131.6)):
        flat(m, ROOF, c0, c1, l0, l1, top)
        flat(m, CREAM, c0, c1 - (1.6 if c1 < 130 else 0), l0, l1, low, DOWN)
        quad(m, ROOF, at(c0, l0, low), at(c0, l1, low), at(c0, l1, top), at(c0, l0, top), LEFT)
        if c0 < 124:
            # The edge towards the street curves up to a thin lip.
            quad(m, BRONZE, at(c1 - 1.6, l0, low), at(c1, l0, top - .15), at(c1, l1, top - .15), at(c1 - 1.6, l1, low), RIGHT + DOWN)
            quad(m, CREAM, at(c1, l0, top - .15), at(c1, l0, top), at(c1, l1, top), at(c1, l1, top - .15), RIGHT)
    quad(m, CREAM, at(107.4, 102.6, low), at(138.4, 102.6, low), at(138.4, 102.6, top), at(107.4, 102.6, top), OUT)
    quad(m, CREAM, at(138.4, 102.6, low), at(138.4, 131.6, low), at(138.4, 131.6, top), at(138.4, 102.6, top), RIGHT)
    quad(m, CREAM, at(124.2, 131.6, low), at(138.4, 131.6, low), at(138.4, 131.6, top), at(124.2, 131.6, top), IN)
    if not detail:
        return
    for l in np.arange(106, 271, 3.05):
        a, b = (110, 121.5) if l < END else (107, 120.5)
        for q in (0, 1.1):
            flat(m, GLASS, a, b, l + q, l + q + .6, top + .03)
            flat(m, GLASS, a, b, l + q, l + q + .6, low - .03, DOWN)
    for l in np.arange(107.2, 271, 9.15):
        for c in (111.6, 119.6) + ((134,) if l < 131 else ()):
            z = street(l)
            bar(m, CREAM, at(c, l, z - .2), at(c, l, z + 2.9), .42, 6)
            for dc in (-1, 1):
                for dl in (-1.6, 1.6):
                    bar(m, CREAM, at(c, l, z + 2.8), at(c + 1.7 * dc, l + dl, low), .2, 3)
    for c in (109.9, 113.3, 117.9, 121.3):
        box(m, CREAM, c - .12, c + .12, 102.8, 273 if c < 121 else 270, low - .3, low, (1,))


def hall(m, detail):
    """The entrance hall by the canal: bronze panels on pale stone, and a glass box in front."""
    # A plan in c and l, as eastings and northings from the origin.
    ring = lambda points: [tuple(CORNER - ORIGIN + c * ACROSS + l * ALONG) for c, l in points]
    y = lambda z: z + 24.23 - LEVEL
    lower = [(103.8, 273.6), (120.8, 273.3), (117.8, 280.4), (90.1, 346.1), (84.5, 344.2), (75.6, 343.4), (79.5, 334)]
    upper = [(117.8, 280.4), (124.2, 283.5), (128.3, 285.2), (121, 302.4), (117, 310.9), (105.7, 336.9), (105.7, 346.3), (97.2, 346.2), (90.1, 346.1)]
    front = [(121, 302.4), (129.5, 302.1), (129.8, 310.9), (117, 310.9)]
    for points, low, high in ((lower, 6.4, 12.4), (upper, 8.4, 15.1)):
        m.prism(CREAM if points is upper else IRON, ring(points), y(DEPTH), y(low), CREAM)
        m.prism(BRONZE, ring(points), y(low), y(high), ROOF)
    m.prism(GLASS, ring(front), y(DEPTH), y(15.05), ROOF)
    if not detail:
        return
    # The joints of the panels.
    for points, low, high in ((lower, 6.4, 12.4), (upper, 8.4, 15.1)):
        middle = np.mean(points, axis=0)
        for a, b in zip(points, points[1:] + points[:1]):
            a, b = np.array(a), np.array(b)
            long = np.linalg.norm(b - a)
            if long < 4:
                continue
            out = np.array([b[1] - a[1], a[0] - b[0]]) / long
            d = (b - a) / long
            look = way(*out)
            for s in np.arange(long / max(1, round(long / 3.3)), long - 1, long / max(1, round(long / 3.3))):
                p = a + d * s + out * .05
                quad(m, IRON, at(*(p - d * .06), low), at(*(p + d * .06), low), at(*(p + d * .06), high), at(*(p - d * .06), high), look)
            half = (low + high) / 2 + .2
            for h0, h1, name in ((half - .06, half + .06, IRON), (high - .35, high + .12, CREAM)):
                p, q = a + out * .08, b + out * .08
                quad(m, name, at(*p, h0), at(*q, h0), at(*q, h1), at(*p, h1), look)
    # The frame of the glass box and its door.
    for c in (129.65,):
        for l0, l1, z0, z1 in ((302.1, 303, 5, 15.1), (310, 310.9, 5, 15.1), (302.1, 310.9, 14.5, 15.15), (302.1, 310.9, 8.5, 9.1),
                               (305.6, 305.75, 9, 14.6), (307.9, 308.05, 9, 14.6), (302.1, 310.9, 11.9, 12.05)):
            box(m, CREAM, c - .1, c + .12, l0, l1, z0, z1)
        quad(m, IRON, at(c + .16, 303, 5), at(c + .16, 310, 5), at(c + .16, 310, 8.5), at(c + .16, 303, 8.5), RIGHT)
    for l, look in ((302.15, OUT), (310.95, IN)):
        for c in np.arange(121.5, 129.6, 1.6):
            p, q = at(c, l, 5) + .1 * look, at(c, l, 15.05) + .1 * look
            quad(m, CREAM, p - .08 * RIGHT, p + .08 * RIGHT, q + .08 * RIGHT, q - .08 * RIGHT, look)


def fences(m):
    """Walls below the floors where the map draws a road under them: the taxi road, and the road that goes through the hall by
    the canal. The page starts people and cars on roads, and would put them under the floor. The walls stand closer than a car
    is wide, so nothing fits there."""
    for c, ls in ((112.3, (165, 181, 213)), (114, (165, 181, 213)), (115.7, (165, 181, 213)), (117.4, (165, 179)), (119, (165, 179)),
                  (117.4, (206, 214)), (119, (206, 214))):
        strip(m, CREAM, [at(c, l, DEPTH) for l in ls], [at(c, l, street(l) + LIP) for l in ls], RIGHT)
    for shift in (-1.8, 0, 1.8):
        a, b = ((c + shift, l, 10) for c, l in ((123.7, 284), (117.4, 301)))
        quad(m, CREAM, at(*a[:2], DEPTH), at(*b[:2], DEPTH), at(*b), at(*a), RIGHT)


def full():
    m = Model(MATERIALS)
    old_barrels(m, 14)
    crossings(m, (-7.2, -6, -4.5, -1.4, 0, 1.4, 4.5, 6, 7.2), 14)
    new_barrel(m, [*ROUNDED[:-1, 0], END], 16)
    arches(m, 14)
    ribs_outside(m)
    purlins(m)
    supports(m)
    long_walls(m, True)
    ground(m, True)
    ends(m, True)
    footbridge(m, True)
    lawn(m, True)
    outer_wall(m, True)
    canopy(m, True)
    hall(m, True)
    return m


def simple():
    """The same shapes for afar, and the solid shape for people."""
    m = Model(MATERIALS)
    old_barrels(m, 8)
    crossings(m, (-7.2, -1.3, 1.3, 7.2), 8, 0)
    new_barrel(m, [28.9, 38, 46.7, 57.3, END], 8)
    long_walls(m, False)
    ground(m, False)
    ends(m, False)
    footbridge(m, False)
    lawn(m, False)
    outer_wall(m, False)
    canopy(m, False)
    hall(m, False)
    fences(m)
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
simple().save(here.with_name(here.stem + "-far.glb"))
