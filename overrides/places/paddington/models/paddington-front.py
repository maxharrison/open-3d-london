"""Paddington station outside its shed: the long building in Eastbourne Terrace with the ways through it, the glass canopy of
the Elizabeth line in front of it, the taxi road, and the hall by the canal with its glass box. paddington.py has the roofs
over them. station.py explains the axes.

OSM gives the outlines, and the survey the height of each part and of the canopy. The photos show the main way in, the
canopy, the glass box and the taxi road. The windows of the long building are guessed, because no photo shows more of it than
a few bays. The canopy is open below and its pit is not dug, because the ground of the map cannot be cut."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model
from station import (DEPTH, DOORS, DOWN, FLOOR, IN, LEFT, OUT, RIGHT, UP, at, bar, board, box, flat, lawn, panel, post, quad, rail, shop, sides, sign, slab, street, way)

STUCCO, FRIT, DARK, GLASS, CLEAR, GREY, BLUE, WHITE = "stucco", "frit", "dark", "glass", "clear", "grey", "blue", "white"
MATERIALS = {STUCCO: (0xBDB39D, 0, .85), FRIT: (0xB4BDBF, 0, .35), DARK: (0x33373B, .1, .65), GLASS: (0x3C464C, .1, .2), CLEAR: (0xA9BABC, 0, .1),
             GREY: (0x7E7C78, 0, .9), BLUE: (0x1E2C63, 0, .7), WHITE: (0xCFCFC9, 0, .7)}
# Lit goods, benches and bands in the shops use the colours that are here.
STAND_IN = {"steel": GREY, "wood": STUCCO, "amber": WHITE, "red": BLUE}

# The long building: its outline, the height of the ground in front of it, its top, and the height of a storey.
BLOCKS = [([(-14.4, -27.9), (-2.6, -27.9), (-2.6, -23.7), (0, -23.7), (0, 25), (-14.4, 25)], .3, 31.4, 4.5),
          ([(-14.4, 25), (0, 25), (0, 46.6), (-14.4, 46.6)], .1, 26.3, 4.3),
          ([(-12.2, 98.8), (0, 98.8), (0, 180.3), (-12.2, 180.3)], .05, 21.7, 4.1),
          ([(-9.1, 180.3), (-.3, 180.3), (-.3, 235.2), (-9.1, 235.2)], .05, 21.4, 4.1),
          ([(-15.1, 235.2), (-.3, 235.2), (-1, 271.8), (-15.1, 271.8)], 1.6, 27.8, 4.4),
          ([(-16, 271.8), (-3.1, 271.8), (-3.8, 314.4), (-6, 314.4), (-7.8, 322.3), (-7.9, 327.3), (-16, 327.2)], 2.8, 23.9, 4.2)]
LOW = 46.6, 98.8, 7.2                       # the low part in the middle with the main way in
STREET_SIDE = -12.1                         # the face of the building under the canopy
MAIN = 84.2, 97                             # the main way in
# The ways through the building: the l of both sides, and the wall that each has towards the street.
WAYS = [(5.4, 8.6, -14.4), (*MAIN, STREET_SIDE), (126.4, 135.4, -12.2), (159.4, 162.6, -12.2)]
CANOPY = 50.4, 176, -35.6, -12.3            # l from and to, c from and to
PITCH = 5.98                                # from beam to beam
VOID = 75, 150, -28.2, -20.4                # the pit of the Elizabeth line, which stays closed


def outward(p, q):
    d = np.array(q, float) - p
    return np.array([d[1], -d[0]]) / np.linalg.norm(d)


def pierced(m, name, p, q, z0, z1, holes, both=False):
    """A wall with openings from z0 up. holes has the distance along the wall to each side, and the top."""
    p, q = np.array(p, float), np.array(q, float)
    d = (q - p) / np.linalg.norm(q - p)
    look = None if both else way(*outward(p, q))
    x = 0.
    for a, b, top in sorted(holes):
        panel(m, name, p + d * x, p + d * a, z0, z1, look)
        panel(m, name, p + d * a, p + d * b, top, z1, look)
        x = b
    panel(m, name, p + d * x, q, z0, z1, look)


def holes_of(p, q):
    """The openings of the ways in a wall along the station."""
    found = []
    for a, b, face in WAYS:
        if p[0] == q[0] and abs(p[0] - face) < .3 and min(p[1], q[1]) < a and max(p[1], q[1]) > b:
            u, v = sorted(abs(x - p[1]) for x in (a, b))
            found.append((u, v, 4.3))
    return found


def windows(m, p, q, ground, top, storey, holes, arches):
    """Rows of windows, with an arcade on the ground floor if arches is set."""
    p, q = np.array(p, float), np.array(q, float)
    long = np.linalg.norm(q - p)
    d, look, out = (q - p) / long, way(*outward(p, q)), outward(p, q)
    n = max(1, round(long / 2.35))
    mid = lambda k: long * (k + .5) / n
    free = lambda x: not any(a - .9 < x < b + .9 for a, b, _ in holes)
    if arches:
        for k in range(n):
            x, w = mid(k), .72
            if not free(x):
                continue
            t = np.linspace(np.pi, 0, 7)
            head = [(x + w * np.cos(a), ground + 3.3 + w * np.sin(a)) for a in t]
            shape = [(x - w, ground + .5), *head, (x + w, ground + .5)]
            for grow, name, off in ((1.18, DARK, .02), (1, GLASS, .05)):
                pts = [at(*(p + d * (x + (a - x) * grow) + out * off), z) for a, z in shape]
                middle = at(*(p + d * x + out * off), ground + .5)
                for a, b in zip(pts, pts[1:]):
                    f = np.array([middle, a, b])
                    m.add(name, f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), look) > 0 else f[::-1])
        for k in range(n + 1):
            x = min(long - .2, max(.2, long * k / n))
            if free(x):
                slab(m, STUCCO, p + d * (x - .2) + out * .08, p + d * (x + .2) + out * .08, .16, ground - .2, ground + 4.5, (0, 1, 4))
    first = ground + (5 if arches else 1.2)
    rows = max(1, round((top - 1.2 - first) / storey))
    storey = (top - 1.2 - first) / rows
    for z in first + storey * np.arange(rows):
        slab(m, STUCCO, p + out * .1, q + out * .1, .2, z - .45, z - .15, (0, 4))
        for k in range(n):
            a, b = p + d * (mid(k) - .55), p + d * (mid(k) + .55)
            wide = d * .16
            panel(m, WHITE, a - wide + out * .02, b + wide + out * .02, z + .55, z + storey * .74, look)
            panel(m, GLASS, a + out * .05, b + out * .05, z + .7, z + storey * .7, look)
            panel(m, WHITE, a + out * .07, b + out * .07, z + storey * .38, z + storey * .38 + .1, look)
    slab(m, STUCCO, p + out * .25 - d * .2, q + out * .25 + d * .2, .6, top - .9, top - .4, (4,))


def terrace(m, detail):
    """The long building in Eastbourne Terrace."""
    for ring, ground, top, storey in BLOCKS:
        for p, q in zip(ring, ring[1:] + ring[:1]):
            long = np.hypot(q[0] - p[0], q[1] - p[1])
            holes = holes_of(p, q)
            shed = max(p[0], q[0]) > -.6 and min(p[1], q[1]) < 243         # the side towards the station
            if shed and p[1] != q[1]:
                # The doors of paddington.py go through this wall. It shows only above the roofs.
                doors = [(abs(l - w / 2 - p[1]), abs(l + w / 2 - p[1]), high) for l, w, high in DOORS if p[1] < l < q[1]]
                pierced(m, STUCCO, p, q, DEPTH, top, doors)
                if detail and long > 6:
                    windows(m, p, q, 11.5, top, storey, [], False)
                continue
            pierced(m, STUCCO, p, q, DEPTH, top, holes)
            if not detail and long > 6 and p[0] == q[0] and p[0] < 0:
                # Each window stands for two, so that the wall has the right shade from afar.
                n, rows = round(long / 4.7), round((top - ground - 5) / storey)
                for k in range(n):
                    l = p[1] + (q[1] - p[1]) * (k + .5) / n
                    for z in ground + 5 + (top - 1.2 - ground - 5) / rows * np.arange(rows):
                        panel(m, GLASS, (p[0] - .06, l - .9), (p[0] - .06, l + .9), z + .8, z + storey * .68, LEFT)
            if detail and long > 6 and not (abs(p[0]) > 9 and p[1] == q[1] and p[1] in (25, 180.3)):
                windows(m, p, q, ground, top, storey, holes, True)
        for tri in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring))):
            f = np.array([at(*p, top) for p in np.array(tri.exterior.coords)[:3]])
            m.add(DARK, f if np.cross(f[1] - f[0], f[2] - f[0])[1] > 0 else f[::-1])
    l0, l1, top = LOW
    flat(m, DARK, STREET_SIDE, 0, l0, l1, top)
    doors = [(l - w / 2 - l0, l + w / 2 - l0, high) for l, w, high in DOORS if l0 < l < l1]
    pierced(m, STUCCO, (0, l0), (0, l1), DEPTH, 10.4, doors)
    # The face of the low part: pale printed glass above, black panels below.
    pierced(m, DARK, (STREET_SIDE, l1), (STREET_SIDE, l0), DEPTH, 4.3, [(l1 - MAIN[1], l1 - MAIN[0], 4.3)])
    panel(m, FRIT, (STREET_SIDE, l0), (STREET_SIDE, l1), 4.3, 10.1)
    if detail:
        for l in np.arange(l0 + 1.3, l1, 1.3):
            panel(m, GREY, (STREET_SIDE - .03, l - .025), (STREET_SIDE - .03, l + .025), 4.3, 10.1, LEFT)
        for z in (4.3, 7.2, 10):
            box(m, DARK, STREET_SIDE - .06, STREET_SIDE + .02, l0, l1, z - .05, z + .05, (3,))
        for l in np.arange(l0 + 2.2, l1, 2.2):
            if not MAIN[0] < l < MAIN[1]:
                panel(m, GREY, (STREET_SIDE - .03, l - .04), (STREET_SIDE - .03, l + .04), 0, 4.2, LEFT)


def passages(m, detail):
    """The ways through the long building, from the street up to the floor of the station."""
    for k, (a, b, face) in enumerate(WAYS):
        high = lawn((a + b) / 2) if a < 28 else FLOOR
        low = .42 if a < 28 else .1
        top = 4.3 if k in (1, 2) else 3.9
        head, foot = -.5, -3.4 if k else -4
        for l, look in ((a, IN), (b, OUT)):
            panel(m, STUCCO, (0, l), (face, l), DEPTH, top, look)
        flat(m, WHITE, face, 1.7, a, b, top, DOWN)
        more = 0 if detail else .02         # so that nobody falls through a seam
        flat(m, GREY, head - more, 1.7 + more, a, b, high)
        steps = max(2, round((high - low) / .16))
        flat(m, GREY, face - .6, foot + (head - foot) / steps if detail else foot + more, a, b, low)
        quad(m, GREY, at(face - .6, a, DEPTH), at(face - .6, b, DEPTH), at(face - .6, b, low), at(face - .6, a, low), LEFT)
        for l, w, door in DOORS:            # the sides of the doors in the old wall
            if a < l < b:
                for q, look in ((-1, IN), (1, OUT)):
                    panel(m, STUCCO, (0, l + q * w / 2), (1.7, l + q * w / 2), .3, door, look)
                flat(m, STUCCO, 0, 1.7, l - w / 2, l + w / 2, door, DOWN)
        inner = [a, *[x for l, w, _ in DOORS if a < l < b for x in (l - w / 2, l + w / 2)], b]
        for u, v in zip(inner[::2], inner[1::2]):
            panel(m, STUCCO, (0, u), (0, v), .3, top, LEFT)
        for l, w, door in DOORS:
            if a < l < b and door < top:
                panel(m, STUCCO, (0, l - w / 2), (0, l + w / 2), door, top, LEFT)
        if not detail:
            quad(m, GREY, at(head, a, high), at(head, b, high), at(foot, b, low), at(foot, a, low), UP)
            continue
        n, step = steps, (foot - head) / steps
        for j in range(n):
            c, z = head + step * j, high - (high - low) * j / n
            quad(m, GREY, at(c, a, z), at(c, b, z), at(c, b, z - (high - low) / n), at(c, a, z - (high - low) / n), LEFT)
            if j < n - 1:
                flat(m, GREY, c + step, c, a, b, z - (high - low) / n)
                flat(m, WHITE, c - .05, c, a, b, z + .01)
        for l in np.arange(a + 1.6, b, 3.2):
            flat(m, WHITE, face + .8, -1, l - .1, l + .1, top - .02, DOWN)
    if not detail:
        return
    a, b = MAIN
    for p, q in (((-4, b - .7), (-11.6, b - .7)), ((-11.6, a + .7), (-4, a + .7))):
        shop(m, p, q, .1, 3.9, int(a + q[1]), DARK, .55, 2.5, 3)
    slab(m, BLUE, (STREET_SIDE + .5, a + .3), (STREET_SIDE + .5, b - .3), .3, 3.35, 4.15)
    for l in (a + 1.5, b - 1.5):
        board(m, (STREET_SIDE + .3, l + .9), (STREET_SIDE + .3, l - .9), 3.5, 4, int(l), False, .1, 2)
    for k in range(5):                      # dark feet of the piers between the doors
        for l in (85.4 + 2.6 * k - 1.3, 85.4 + 2.6 * k + 1.3)[k > 0:]:
            box(m, DARK, -.12, -.01, max(a, l - .5), min(b, l + .5), FLOOR, FLOOR + .35, (0, 3))
    for l in (130.9,):                      # the hall behind the clock: screens and a poster on its wall
        board(m, (-6, 126.5), (-4, 126.5), 2.6, 3.4, 3), board(m, (-6, 135.3), (-4, 135.3), 2.6, 3.4, 4)
        slab(m, BLUE, (-9.6, 126.5), (-7.6, 126.5), .1, 1.3, 3.2)
        slab(m, BLUE, (-12.4, 128.4), (-12.4, 133.4), .2, 3.4, 4.1)
    slab(m, BLUE, (-12.5, 159.6), (-12.5, 162.4), .2, 3.2, 3.8), slab(m, BLUE, (-14.6, 5.6), (-14.6, 8.4), .2, 3.2, 3.8)


def slope(c):
    """The underside of the glass of the canopy. It rises towards the road."""
    return 10.15 + (-13 - c) * .04


def canopy(m, detail):
    l0, l1, c0, c1 = CANOPY
    flat_ = [at(c0, l0, slope(c0) + .55), at(c1, l0, slope(c1) + .55), at(c1, l1, slope(c1) + .55), at(c0, l1, slope(c0) + .55)]
    for look in (UP, DOWN):
        quad(m, CLEAR if detail else FRIT, *flat_, look)
    beams = np.linspace(l0 + .2, l1 - .2, round((l1 - l0) / PITCH) + 1)
    if not detail:
        for l, look in ((l0, OUT), (l1, IN)):
            quad(m, DARK, at(c0, l, slope(c0)), at(c1, l, slope(c1)), at(c1, l, slope(c1) + .55), at(c0, l, slope(c0) + .55), look)
        for c, look in ((c0, LEFT), (c1, RIGHT)):
            panel(m, DARK, (c, l0), (c, l1), slope(c), slope(c) + .55, look)
        for l in beams:
            box(m, WHITE, -14.4, -14, l - .2, l + .2, DEPTH, slope(-14.2), (0, 1))
            box(m, DARK, c0, c0 + .8, l - .2, l + .2, DEPTH, slope(c0), (0, 1))
        return
    for l in beams:
        low, high = [], []
        for c in (c0, c1):
            low.append([at(c, l + q, slope(c) - .1) for q in (-.15, .15)]), high.append([at(c, l + q, slope(c) + .52) for q in (-.15, .15)])
        m.hexa(DARK, [low[0][0], low[1][0], low[1][1], low[0][1], high[0][0], high[1][0], high[1][1], high[0][1]])
        post(m, WHITE, -14.2, l, [(.5, DEPTH), (.5, .3), (.24, 1.5), (.15, 1.55), (.15, slope(-14.2))], 8)
        ring = [(-14.2 + .72 * np.cos(t), l + .72 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 9)]
        for p, q in zip(ring, ring[1:]):
            bar(m, GREY, at(*p, .75), at(*q, .75), .08, 3)
        box(m, DARK, c0, c0 + .85, l - .17, l + .17, DEPTH, slope(c0), (0,))
    for c in np.linspace(c0 + .1, c1 - .1, 10):
        box(m, DARK, c - .07, c + .07, l0, l1, slope(c) + .2, slope(c) + .52, ())
    # A row of small lamps under each second beam.
    for l in beams[::2]:
        for c in np.arange(c0 + 4, c1 - 2, 4.6):
            post(m, DARK, c, l + .3, [(0, slope(c) - .35), (.1, slope(c) - .35), (.1, slope(c) + .2)], 5)


# The ground of the map at the pit, a hand's breadth higher, at every 15 m and for five c.
PIT_C = [-28.2, -26.2, -24.2, -22.2, -20.4]
PIT = {75: [2.2, 1.85, 1.4, .95, .65], 90: [2.1, 1.75, 1.4, .95, .65], 105: [2.05, 1.7, 1.35, .95, .65], 120: [2.05, 1.7, 1.35, .95, .65], 135: [2.05, 1.65, 1.3, .9, .6],
       150: [1.95, 1.5, 1.05, .7, .45]}


def elizabeth(m, detail):
    """The two ways down to the Elizabeth line, with a closed gate in each, and the glass round the pit between them."""
    l0, l1, c0, c1 = VOID
    ground = lambda c, l: float(np.interp(l, list(PIT), [np.interp(c, PIT_C, row) for row in PIT.values()]))
    for l, face in ((l0, -1), (l1, 1)):
        a, b = ((c1, l), (c0, l)) if face > 0 else ((c0, l), (c1, l))
        panel(m, DARK, a, b, 0, 4.4)
        if detail:
            slab(m, BLUE, (c0 - .3, l), (c1 + .3, l), .5, 4.4, 5.3)
            for c in (c0 - .15, c1 + .15):
                box(m, GREY, c - .3, c + .3, l - .3, l + .3, 0, 4.4, (0,))
            for c in np.arange(c0 + .55, c1, .56):
                box(m, GREY, c - .05, c + .05, l - .08, l + .08, 0, 4.4, (0, 1))
        else:
            box(m, BLUE, c0 - .45, c1 + .45, l - .3, l + .3, 4.4, 5.3)
    for c in (c0, c1):
        if detail:
            rail(m, [(c, l) for l in PIT], lambda c, l: ground(c, l) - .1, 1.3, posts=2)
        for p, q in zip([*PIT], [*PIT][1:]):
            if not detail:
                panel(m, CLEAR, (c, p), (c, q), 0, (ground(c, p) + 1.2, ground(c, q) + 1.2))
    if not detail:
        return
    rows = list(PIT)
    for p, q in zip(rows, rows[1:]):
        for i in range(4):
            quad(m, DARK, at(PIT_C[i], p, PIT[p][i]), at(PIT_C[i + 1], p, PIT[p][i + 1]), at(PIT_C[i + 1], q, PIT[q][i + 1]), at(PIT_C[i], q, PIT[q][i]), UP)
    for l in (111, 114):                    # two lifts in glass
        z = ground(-24, l)
        for p, q in (((-25, l - 1.1), (-23, l - 1.1)), ((-23, l - 1.1), (-23, l + 1.1)), ((-23, l + 1.1), (-25, l + 1.1)), ((-25, l + 1.1), (-25, l - 1.1))):
            panel(m, CLEAR, p, q, z, 6)
            box(m, GREY, p[0] - .08, p[0] + .08, p[1] - .08, p[1] + .08, 0, 6, (0,))
        box(m, FRIT, -25, -23, l - 1.1, l + 1.1, 5, 6.2, ())


# The hall by the canal. The map draws the road of the taxis on a deck through it, from E526613 N181523 to the bridge, so the
# hall lies on both sides of that road, and people walk under it, as they do there.
INSIDE = [(107, 273.5), (116.6, 273.35), (117, 280.6), (117, 290.4), (112.9, 300.2), (112, 302.3), (108.3, 310.8), (107.9, 311.8), (101.6, 311.8), (104.6, 300)]
GLASS_BOX = 119.2, 129.7, 302.3, 310.8
LOWER, STREET_DOOR, UNDER = 4.2, 5.6, 7.0    # the floor of the hall, that of the glass box, and the ceiling under the road
STEPS = 123.4, 120                          # the c of the head and the foot of the steps between the two floors
CEILING = 12.2
# The ground in front of the glass box dips in the map, so a floor covers it: its height for six l and seven c.
APRON_C = [129.7, 131, 132.3, 133.6, 134.9, 136.2, 137.4]
APRON = {299.5: [5.67, 5.9, 6.16, 6.21, 6.19, 6.29, 6.35], 302: [5.6, 5.68, 5.76, 5.92, 6.09, 6.23, 6.34], 304.5: [5.6, 5.68, 5.76, 5.83, 5.91, 6.05, 6.27],
         307: [5.6, 5.68, 5.76, 5.83, 5.91, 5.99, 6.09], 309.5: [5.6, 5.68, 5.76, 5.83, 5.91, 5.99, 6.06], 312: [5.6, 5.68, 5.76, 5.83, 5.91, 5.99, 6.06]}


def sinking(l):
    """The floor of the hall, which falls from the raised road to the level of the hall."""
    return float(np.interp(l, [273.35, 290.4], [street(273.35), LOWER]))


def level(m, name, ring, z, up=1):
    """A flat or slanting face of any outline."""
    high = z if callable(z) else lambda l: z
    for tri in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring) if not hasattr(ring, "area") else ring)):
        f = np.array([at(*p, high(p[1])) for p in np.array(tri.exterior.coords)[:3]])
        m.add(name, f if np.cross(f[1] - f[0], f[2] - f[0])[1] * up > 0 else f[::-1])


def canal_hall(m, detail):
    """The walls with the ways in, and the inside. People come from the canal through the glass box, go down a few steps and
    under the road of the taxis, and turn left in the hall to the raised road and the trains."""
    # Outside: the wall towards the taxi road with a wide opening, and the short wall beside it.
    pierced(m, STUCCO, (103.8, 273.6), (120.8, 273.3), DEPTH, 12.4, [(3.2, 12.8, 9.6)])
    panel(m, STUCCO, (120.8, 273.3), (117.8, 280.4), DEPTH, 12.4, way(*outward((120.8, 273.3), (117.8, 280.4))))
    # Inside: a floor that falls, white panels and a ceiling.
    whole = s.Polygon(INSIDE)
    more = 0 if detail else .02                 # so that nobody falls through a seam
    level(m, GREY, whole.intersection(s.box(90, 270, 140, 290.4 + more)), sinking)
    level(m, GREY, whole.intersection(s.box(90, 290.4, 140, 320)), LOWER)
    level(m, WHITE, whole, CEILING, -1)
    for k, (p, q) in enumerate(zip(INSIDE, INSIDE[1:] + INSIDE[:1])):
        inward = -way(*outward(p, q))
        if k == 0:
            panel(m, WHITE, p, q, 9.6, CEILING, inward)
        elif k == 5:                            # over the way under the road
            panel(m, FRIT, p, q, UNDER, CEILING, inward)
        else:
            panel(m, FRIT, p, q, LOWER - .1, CEILING, inward)
            n = round(np.hypot(q[0] - p[0], q[1] - p[1]) / 1.9) if detail else 0
            for j in range(1, n):
                c = np.array(p) + (np.array(q) - p) * j / n - outward(p, q) * .03
                d = (np.array(q) - p) / np.hypot(q[0] - p[0], q[1] - p[1]) * .035
                panel(m, GREY, c - d, c + d, LOWER, CEILING, inward)
    # The way under the road, and the steps up to the glass box.
    c0, c1, l0, l1 = GLASS_BOX
    head, foot = STEPS
    a, b = INSIDE[5], INSIDE[6]
    level(m, GREY, [(a[0] - more, a[1]), (foot + more, l0), (foot + more, l1), (b[0] - more, b[1])], LOWER)
    level(m, WHITE, [a, (c0, l0), (c0, l1), b], UNDER, -1)
    for p, q, look in ((a, (c0, l0), IN), (b, (c0, l1), OUT)):
        panel(m, FRIT, p, q, LOWER - .1, UNDER, look)
    for l, look in ((l0, IN), (l1, OUT)):
        panel(m, FRIT, (c0, l), (head, l), LOWER - .1, STREET_DOOR, look)
    if detail:
        n = 9
        for k in range(n):
            c, z = foot + (head - foot) * k / n, LOWER + (STREET_DOOR - LOWER) * k / n
            d, h = (head - foot) / n, (STREET_DOOR - LOWER) / n
            quad(m, DARK, at(c, l0, z), at(c, l1, z), at(c, l1, z + h), at(c, l0, z + h), LEFT)
            flat(m, GREY, c, c + d, l0, l1, z + h)
        for l in (l0 + 3.1, l1 - 3.1):          # handrails
            for c, z in ((foot, LOWER), (head, STREET_DOOR)):
                box(m, BLUE, c - .05, c + .05, l - .05, l + .05, z, z + 1, (0,))
            bar(m, BLUE, at(foot, l, LOWER + 1), at(head, l, STREET_DOOR + 1), .09)
    else:
        quad(m, GREY, at(foot - .02, l0, LOWER), at(foot - .02, l1, LOWER), at(head + .02, l1, STREET_DOOR), at(head + .02, l0, STREET_DOOR), UP)
    glass_box(m, detail)
    apron(m, detail)
    # The way down to the Circle and Hammersmith & City lines, closed, on the side towards the tracks.
    a, b = np.array((103.65, 303.2)), np.array((102.05, 309.5))
    off = np.array([.12, .03])
    panel(m, DARK, b + off, a + off, LOWER, LOWER + 2.7, way(1, .2))
    if not detail:
        return
    slab(m, BLUE, a + off, b + off, .3, LOWER + 2.7, LOWER + 3.4)
    d = (b - a) / np.linalg.norm(b - a)
    for x in np.arange(0, 6.5, .56):
        c = a + d * x + off * 1.3
        slab(m, GREY, c - d * .05, c + d * .05, .12, LOWER, LOWER + 2.7, (0, 1))
    # A sign over the way to the trains, lights and benches.
    sign(m, (108.5, 281), (115, 281), 9.2, 10.1)
    sign(m, (104, 300.5), (109.5, 300.5), 7.3, 8.2)
    for c in (108, 111, 114):
        flat(m, DARK, c - .1, c + .1, 275, 288 if c > 112 else 300, CEILING - .02, DOWN)
    for l in (292, 295.5):
        for c in (106, 108.5):
            box(m, BLUE, c - .25, c + .25, l - 1.2, l + 1.2, LOWER + .4, LOWER + .48, ())
            box(m, DARK, c - .2, c + .2, l - .05, l + .05, LOWER, LOWER + .4, (0, 1))


def glass_box(m, detail):
    c0, c1, l0, l1 = GLASS_BOX
    top, sill, head = 15.05, STREET_DOOR, 8.5
    level(m, DARK, [(121, l0), (c1, l0), (c1, l1), (117, l1)], top)
    flat(m, WHITE, c0, c1, l0, l1, top - .5, DOWN)
    flat(m, GREY, STEPS[0], c1 + (0 if detail else .02), l0, l1, sill)
    panel(m, WHITE, (c0, l0), (c0, l1), UNDER, top - .5, RIGHT)     # white panels that hide the road
    door = l0 + .9, l1 - .9
    for l, look, start in ((l0, OUT, 121), (l1, IN, 117)):
        panel(m, CLEAR if detail else FRIT, (max(start, STEPS[0]), l), (c1, l), sill, top)
        panel(m, FRIT, (max(start, c0), l), (STEPS[0], l), sill - .1, top)
        if start < c0:
            panel(m, FRIT, (start, l), (c0, l), DEPTH, top, look)
        panel(m, STUCCO, (max(start, c0), l), (c1, l), DEPTH, sill, look)
    panel(m, STUCCO, (c1, l0), (c1, l1), DEPTH, sill, RIGHT)
    panel(m, CLEAR if detail else FRIT, (c1, l0), (c1, l1), head, top)
    for a, b in ((l0, door[0]), (door[1], l1)):
        panel(m, WHITE, (c1, a), (c1, b), sill, head)
    if not detail:
        box(m, FRIT, 124, 126.6, l0, l0 + 2.4, sill - .1, sill + 3.4, (0,))
        return
    # The lift beside the door.
    box(m, FRIT, 124, 126.6, l0 + .05, l0 + 2.4, sill - .1, sill + 3.4, (0,))
    box(m, GREY, 124.6, 126, l0 + 2.4, l0 + 2.46, sill, sill + 2.3, (0, 4))
    box(m, BLUE, 124.4, 126.2, l0 + 2.4, l0 + 2.5, sill + 2.35, sill + 2.8, (0,))
    for a, b in ((l0, l0 + .9), (l1 - .9, l1)):
        box(m, WHITE, c1 - .5, c1 + .12, a, b, DEPTH, top, (0,))
    box(m, WHITE, c1 - .5, c1 + .12, l0, l1, top - .45, top + .15)
    box(m, BLUE, c1 - .1, c1 + .2, door[0], door[1], head, head + .75, ())
    for l in (l0 + 3.4, l1 - 3.4):
        box(m, GREY, c1 - .05, c1 + .1, l - .05, l + .05, head + .7, top - .4, (0, 1))
    box(m, GREY, c1 - .05, c1 + .1, *door, 11.7, 11.82)
    for l in (l0, l1):
        for c in np.arange(121.3, c1 - .6, 1.35):
            box(m, WHITE, c - .06, c + .06, *sorted((l, l + (.35 if l == l0 else -.35))), sill if c > STEPS[0] else LOWER, top - .5, (0, 1))
    for l in (l0 + 2, (l0 + l1) / 2, l1 - 2):
        flat(m, DARK, 120, c1 - .8, l - .1, l + .1, top - .52, DOWN)
    for l in np.linspace(300.4, 311.6, 7):  # steel posts in front
        post(m, GREY, 135.4, l, [(.16, 5.6), (.16, 7), (0, 7.05)], 8)


def apron(m, detail):
    rows = list(APRON)
    n = len(APRON_C)
    for p, q in zip(rows, rows[1:]):
        for i in range(n - 1):
            quad(m, GREY, at(APRON_C[i], p, APRON[p][i]), at(APRON_C[i + 1], p, APRON[p][i + 1]), at(APRON_C[i + 1], q, APRON[q][i + 1]), at(APRON_C[i], q, APRON[q][i]), UP)
    for l, look in ((rows[0], OUT), (rows[-1], IN)):
        for i in range(n - 1):
            quad(m, STUCCO, at(APRON_C[i], l, DEPTH), at(APRON_C[i + 1], l, DEPTH), at(APRON_C[i + 1], l, APRON[l][i + 1]), at(APRON_C[i], l, APRON[l][i]), look)
    for p, q in zip(rows, rows[1:]):
        quad(m, STUCCO, at(APRON_C[-1], p, DEPTH), at(APRON_C[-1], q, DEPTH), at(APRON_C[-1], q, APRON[q][-1]), at(APRON_C[-1], p, APRON[p][-1]), RIGHT)
    if detail:
        rail(m, [(129.9, 312), (137.4, 312)], lambda c, l: 5.6 + (c - 129.7) * .06, posts=2)
    else:
        panel(m, CLEAR, (129.7, 312), (137.4, 312), 5.5, 7.2)
    panel(m, STUCCO, (129.7, 299.5), (129.7, 302.3), DEPTH, 5.65, LEFT), panel(m, STUCCO, (129.7, 310.8), (129.7, 312), DEPTH, 5.6, LEFT)


def taxi_road(m):
    """What stands and lies on the raised floor under the long canopy."""
    ls = [136, 154, 181, 208, 226, 235, 242, 253, 262, 268]
    for a, b in zip(ls, ls[1:]):
        for c0, c1, name, up in ((113.6, 118.6, DARK, .02), (120.4, 123.4, DARK, .02), (113.3, 113.6, WHITE, .05), (118.6, 118.9, WHITE, .05)):
            quad(m, name, at(c0, a, street(a) + up), at(c1, a, street(a) + up), at(c1, b, street(b) + up), at(c0, b, street(b) + up), UP)
    for l in np.arange(140, 262, 6):
        quad(m, WHITE, at(116, l, street(l) + .05), at(116.15, l, street(l) + .05), at(116.15, l + 2.4, street(l + 2.4) + .05), at(116, l + 2.4, street(l + 2.4) + .05), UP)
    for l in (112, 150, 198, 246, 268):     # blue signs that hang from the canopy
        z = street(l) + 3.1
        sign(m, (106.6 if l > 243 else 104.5, l), (112.4, l), z, z + .9)
        for c in (107.5, 111.4):
            bar(m, GREY, at(c, l, z + .9), at(c, l, 10.5), .08, 3)
    for l in (156, 206):
        board(m, (106, l), (108.4, l), street(l) + 2.6, street(l) + 3.5, int(l))
    # High panes of glass between dark posts, towards the tracks beyond the shed.
    line = [(105.9, 244), (105.6, 253), (105.4, 262), (104.4, 272)]
    for p, q in zip(line, line[1:]):
        a, b = street(p[1]), street(q[1])
        panel(m, CLEAR, p, q, (a + 1.1, b + 1.1), (a + 2.5, b + 2.5))
        for k in range(5):
            t = k / 5
            c, l = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            box(m, DARK, c - .07, c + .07, l - .07, l + .07, a + (b - a) * t, a + (b - a) * t + 2.6, (0,))
    for l in np.arange(140, 240, 3.4):      # posts along the road
        post(m, GREY, 112.6, l, [(.09, street(l)), (.09, street(l) + .95), (0, street(l) + 1)], 5)
    for l in (120, 170, 190, 220):          # benches
        for q in (-1, 1):
            box(m, GREY, 109.4 + min(0, .45 * q), 109.4 + max(0, .45 * q), l - 1.3, l + 1.3, street(l) + .4, street(l) + .46, ())
        box(m, GREY, 109.36, 109.44, l - 1.3, l + 1.3, street(l) + .1, street(l) + .9, (0,))


class Named(Model):
    """A model that draws the colours of station.py which it does not have with others."""
    def add(self, name, tris):
        super().add(STAND_IN.get(name, name), tris)


def full():
    m = Named(MATERIALS)
    terrace(m, True), passages(m, True), canopy(m, True), elizabeth(m, True), canal_hall(m, True), taxi_road(m)
    return m


def simple():
    m = Named(MATERIALS)
    terrace(m, False), passages(m, False), canopy(m, False), elizabeth(m, False), canal_hall(m, False)
    return m


here = Path(__file__).resolve()
model = full()
print({k: sum(map(len, v)) for k, v in model.tris.items()})
model.save(here.with_suffix(".glb"))
simple().save(here.with_name("paddington-front-far.glb"))
