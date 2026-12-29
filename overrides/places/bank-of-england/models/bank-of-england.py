"""The Bank of England, the lower part: the long outer wall of Sir John Soane with its colonnades, gates and Tivoli Corner,
the two green domes, and the low roofs behind the wall. bank-of-england-offices.py has the high building in the middle.

OSM relation/553472 v43 with its parts, EA 1 m LiDAR and the photos in models.geojson."""

import sys
from pathlib import Path

import numpy as np
import shapely as s

from bank import (AXIS, CAPS, CORNICE, DEPTH, FRIEZE, LOW, PLINTH, RAIL, Face, arch, at, balustrade, band, block, column, count, courses,
                  figure, flat, frame, glazed, model, offset, pilaster, quad, rounded, solid, strips, turned, turned_by, urn)

HERE = Path(__file__).resolve().parent
NAMES = "stone", "stone:worn", "stone:dark", "leaded", "lead", "copper", "metal", "gold"
WALL = "stone:worn"

# The outline of OSM. The names go round the block against the clock.
SOUTH = np.array([(-16.15, -64.95), (18.12, -47.39)])
MIDDLE_FRONT = np.array([(18.77, -48.75), (40.17, -38.25)])
SOUTH_EAST = np.array([(39.53, -36.93), (77.41, -18.96)])
EAST = np.array([(78.58, -14.26), (48.60, 49.70)])
NORTH = np.array([(42.97, 52.62), (-69.14, 56.33)])
TIVOLI = np.array([(-69.14, 56.33), (-70.06, 56.36), (-70.05, 57.36), (-73.42, 57.45), (-73.46, 56.51), (-75.11, 56.33), (-76.11, 55.89),
                   (-77.08, 55.28), (-77.75, 54.42), (-78.31, 53.51), (-78.51, 52.65), (-78.58, 51.75), (-78.43, 50.65), (-77.87, 49.29),
                   (-78.86, 48.84), (-77.53, 46.18), (-76.52, 46.64), (-75.53, 44.54)])
WEST = np.array([(-75.53, 44.54), (-23.61, -62.46)])


def cross(a, b):
    """Where the lines of two walls meet."""
    d, e = a[1] - a[0], b[1] - b[0]
    t = np.linalg.solve(np.stack([d, -e], 1), b[0] - a[0])
    return a[0] + d * t[0]


SW = rounded(WEST[0], cross(WEST, SOUTH), SOUTH[1], 5.6, 8)
SE = rounded(SOUTH_EAST[0], cross(SOUTH_EAST, EAST), EAST[1], 3.2, 6)
NE = rounded(EAST[0], cross(EAST, NORTH), NORTH[1], 9.0, 8)
SOUTH[0], SOUTH_EAST[1], EAST[0], EAST[1], NORTH[0], WEST[1] = SW[-1], SE[0], SE[-1], NE[0], NE[-1], SW[0]
OUTLINE = np.vstack([SW, SOUTH[1:], MIDDLE_FRONT, SOUTH_EAST[:1], SE, NE, TIVOLI[:-1], WEST[:1]])

# The passage for people on foot behind Tivoli Corner: a round room, and an arch to each street.
ROOM, ROOM_R, OCULUS, CEILING, ARCH_TOP, ARCH = np.array([-71.72, 50.22]), 3.6, 1.94, 19.9, 19.7, 1.55
ARCH_NORTH = np.linalg.norm(NORTH[1] - NORTH[0]) - 1.95      # along each wall
ARCH_WEST = 1.95

# The building in the middle, which has its own file, and the open courts beside it.
OFFICES = s.Polygon([(-15.9, -45.57), (10.59, -33.35), (16.06, -44.78), (37.7, -39.46), (38.53, -33.53), (32.94, -22.6), (59.02, -9.5),
                     (40.59, 30.16), (33.03, 32.65), (28.57, 38.58), (6.15, 39.51), (6.64, 51.8), (-3.52, 52.2), (-4.03, 39.74),
                     (-26.91, 40.7), (-26.35, 53), (-36.37, 53.32), (-36.66, 46.97), (-39.2, 40.75), (-52.26, 41.26), (-55.7, 35.77),
                     (-37.06, -1.9), (-41.8, -4.15), (-39.83, -8.69), (-43.15, -11.71), (-42.96, -16.35), (-38.71, -19.21),
                     (-34.96, -18.19), (-32.79, -23.11), (-28, -20.94)])
COURTS = [s.Polygon(p) for p in ([(-39.33, 47.08), (-39.52, 43.36), (-49.44, 43.71), (-49.43, 41.14), (-39.2, 40.75), (-36.84, 42.96), (-36.66, 46.97)],
                                 [(-7.35, 39.88), (-6.78, 52.3), (-23.35, 52.86), (-23.79, 40.57)],
                                 [(19.03, 38.97), (19.39, 46.84), (6.46, 47.28), (6.15, 39.51)])]
GREAT_DOME, GREAT_R = np.array([-61.87, 43.87]), 8.5
SMALL_DOME, SMALL_R = np.array([41.65, 44.3]), 4.9
# Round lanterns over the old halls: the middle, the radius and the top.
LANTERNS = [(-59.5, 29.3, 4.4, 26.7), (-53.5, 16.9, 4.4, 26.7), (-47.4, 4.65, 4.4, 26.7), (54.8, 15.55, 4.4, 26.2), (49.3, 27.9, 4.1, 26.9),
            (60.9, 2.4, 4.0, 28.8), (68.1, -13.0, 4.2, 27.2), (52.5, -20.3, 4.2, 27.2), (40.4, -26.2, 4.2, 27.2)]


def along(rel, wall):
    """Where a point on the front lies along one of its three walls. rel counts from the middle of the front."""
    f = wall[1] - wall[0]
    p = turned_by(AXIS + rel, -51.3)
    return float((p - wall[0]) @ f / np.linalg.norm(f))


# Pieces of the outer wall.
def plinth(f, a, b):
    if b - a > .02:
        f.sweep(WALL, [(.1, DEPTH), (.1, PLINTH - .2), (0, PLINTH), (-.22, PLINTH)], a, b, False)


def wall(m, line, items):
    """One straight wall. items lists what stands in it: (kind, middle, more)."""
    f = Face(m, *line)
    free, low = [], []                      # stretches without courses, and without a plinth
    for kind, c, *more in items:
        if kind == "pilaster":
            pilaster(f, WALL, c)
        elif kind == "recess":              # an open gallery with columns
            a, b = c, more[0]
            free.append((a, b))
            courses(f, WALL, a, b, PLINTH, CAPS, -1.5)
            f.floor(WALL, a, b, -1.5, -.2, PLINTH)
            f.floor("stone:dark", a, b, -1.5, -.2, CAPS, False)
            f.box(WALL, a - .02, a, PLINTH, CAPS, -1.5, -.2, (0, 1, 2, 4, 5))
            f.box(WALL, b, b + .02, PLINTH, CAPS, -1.5, -.2, (0, 1, 2, 3, 4))
            for k in more[1]:
                column(m, WALL, f.spot(k, -.52), f.way, PLINTH, CAPS, .44, True)
        elif kind == "panel":               # a tall blank panel in two frames
            half = more[0]
            free.append((c - half, c + half))
            hole = s.box(c - half * .58, PLINTH + .1, c + half * .58, 19.45)
            f.plate(WALL, s.box(c - half, PLINTH, c + half, CAPS).difference(hole), -.22)
            f.reveal(WALL, hole, -.75, -.22)
            f.plate("stone:dark", hole, -.75)
            frame(f, WALL, s.box(c - half * .8, PLINTH, c + half * .8, 19.95), .22, -.22, .12, False)
        elif kind in ("gate", "niche", "door", "arch"):
            half, top, plain = more[:3]
            free.append((c - plain, c + plain))
            foot = PLINTH + .8 if kind == "niche" else DEPTH
            if kind != "niche":
                low.append((c - half, c + half))
            hole = arch(c, half, foot, top, 9 if half > 1 else 7)
            f.plate(WALL, s.box(c - plain, PLINTH, c + plain, CAPS).difference(hole), -.22)
            if kind == "arch":
                f.reveal(WALL, hole, -.9, -.22)
                for q in (-1, 1):           # the plinth at the sides of the passage
                    a, b = sorted((c + q * half, c + q * (half + .02)))
                    f.box(WALL, a, b, DEPTH, PLINTH, -.9, .1, (0, 1, 2, 3 if q > 0 else 5, 4))
                continue
            deep = -.7
            f.reveal(WALL, hole, deep, -.22)
            f.plate("metal" if kind != "niche" else "stone:dark", hole, deep)
            if kind != "niche":
                for q in (-1, 1):
                    f.box(WALL, c + q * half - .01, c + q * half + .01, DEPTH, PLINTH, deep, .1, (0, 1, 2, 4))
                if half > 1:                # the leaves of a gate
                    f.box("metal", c - .06, c + .06, DEPTH, top - half, deep, deep + .1, (0,))
                    f.box("metal", c - half, c + half, top - half - .12, top - half + .12, deep, deep + .12, (0,))
            frame(f, WALL, hole, .32, -.22, .12, False)
            if len(more) > 3:               # a pediment: half its width, its foot and its height
                w, z, rise = more[3:]
                f.pediment(WALL, c - w, c + w, z, rise, -.22, .3)
    free, low = sorted(free), sorted(low)
    a = 0.
    for p, q in [*free, (f.size, f.size)]:
        courses(f, WALL, a, p, PLINTH, CAPS, -.22)
        a = q
    a = 0.
    for p, q in [*low, (f.size, f.size)]:
        plinth(f, a, p)
        a = q
    return f


def round_corner(m, arc, columns=True):
    """A rounded corner of the wall with two columns in a recess."""
    line = np.asarray(arc)
    band(m, WALL, line, [(.1, DEPTH), (.1, PLINTH - .2), (0, PLINTH), (-1.5 if columns else -.22, PLINTH)])
    n = 12
    joints = [(d, PLINTH + (CAPS - PLINTH) * k / n + e) for k in range(1, n) for d, e in ((0, -.05), (-.06, 0), (0, .05))]
    deep = -1.5 if columns else -.22
    band(m, WALL, line, [(deep + d, z) for d, z in ((0, PLINTH), *joints, (0, CAPS))])
    if not columns:
        return
    band(m, "stone:dark", line, [(deep, CAPS), (-.2, CAPS)])
    size = np.cumsum([0, *np.linalg.norm(np.diff(line, axis=0), axis=1)])
    for q in (.33, .67):
        k = int(np.searchsorted(size, q * size[-1]))
        w = (q * size[-1] - size[k - 1]) / (size[k] - size[k - 1])
        f = Face(m, line[k - 1], line[k])
        column(m, WALL, f.spot(w * f.size, -.52), f.way, PLINTH, CAPS, .44, True)
    for end, f in ((0, Face(m, line[0], line[1])), (1, Face(m, line[-2], line[-1]))):
        c = f.size - .25 if end else .25
        f.box(WALL, c - .5, c + .5, PLINTH, CAPS, deep, -.02, (0, 1))
        pilaster(f, WALL, c, wide=1.)


def scroll(m, arc, top=25.25, size=1.):
    """The closed parapet of a round corner, with an ornament of scrolls on it."""
    line = np.asarray(arc)
    band(m, WALL, line, [(-.02, CORNICE), (-.02, top - .25), (.06, top - .25), (.06, top), (-.5, top), (-.5, LOW)])
    f = Face(m, line[len(line) // 2 - 1], line[len(line) // 2 + 1])
    c, z = f.size / 2, top
    k = size
    shape = s.union_all([*[s.Point(c + x * k, z + y * k).buffer(r * k, quad_segs=3) for x, y, r in
                           ((0, .75, .72), (-1.5, .42, .5), (1.5, .42, .5), (-2.5, .2, .32), (2.5, .2, .32))], s.box(c - 2.4 * k, z - .3, c + 2.4 * k, z + .3 * k)])
    f.relief(WALL, shape, -.45, -.1)
    f.m.add(WALL, [[f.at(*p, -.45) for p in np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3][::-1 if not f.flip else 1]] for q in s.get_parts(s.constrained_delaunay_triangles(shape))])
    for x, y, r in ((0, .75, .45), (-1.5, .42, .28), (1.5, .42, .28)):
        f.bump(WALL, c + x * k, z + y * k, r * k, -.1, .15)


def entablature(m):
    """The mouldings above the columns, all round the block, and the walk behind the parapet."""
    band(m, WALL, OUTLINE, [(-.24, CAPS), (0, CAPS), (0, FRIEZE), (-.05, FRIEZE), (-.05, 22.45), (.16, 22.5), (.62, 22.66), (.66, CORNICE), (-.1, CORNICE)], True)


def key_pattern(m, line, pitch=.72, shade=True):
    """The bands of the Greek key on the front."""
    f = Face(m, *line)
    n = max(1, int(f.size / pitch))
    if shade:
        f.plate("stone:dark", s.box(0, FRIEZE + .06, f.size, FRIEZE + .5), .0)
    for k in range(n):
        c = (k + .5) * f.size / n
        f.box(WALL, c - .28, c + .28, FRIEZE + .1, FRIEZE + .46, 0, .06, (0, 4))


def parapet(m, line, bay, solids=(), blank=False):
    f = Face(m, *line)
    f.box(WALL, 0, f.size, CORNICE - .02, 23.3, -1.9, -.04, (0, 3, 4, 5))
    quad(m, WALL, f.at(0, 23.3, -1.9), f.at(f.size, 23.3, -1.9), f.at(f.size, LOW, -1.9), f.at(0, LOW, -1.9), [*(-f.way), 0])
    balustrade(f, WALL, 0, f.size, 23.3, RAIL, -.28, bay, solids=solids, blank=blank)


def front(m):
    """The middle of Threadneedle Street: six columns, three bronze doors and the steps."""
    f = Face(m, *MIDDLE_FRONT)
    mid = f.size / 2
    a, b, back = .75, f.size - .75, -1.75
    spots = [mid + x for x in (-8.5, -5.25, -2, 2, 5.25, 8.5)]
    for k in spots:
        block(m, WALL, f.spot(k, -.5), f.way, 1.35, 1.35, DEPTH, PLINTH)
        column(m, WALL, f.spot(k, -.5), f.way, PLINTH, CAPS, .47, True, 12)
    for c, q in ((a - .3, 0), (b + .3, 1)):
        f.box(WALL, 0 if not q else b, a if not q else f.size, PLINTH, CAPS, back, -.2, (0, 1))
        pilaster(f, WALL, a / 2 if not q else f.size - a / 2, wide=.75)
    # Between the plinths: steps in front of the doors, and a stone bench at the ends.
    edges = [0, *[k + e for k in spots for e in (-.675, .675)], f.size]
    for i in range(0, len(edges), 2):
        p, q = edges[i], edges[i + 1]
        if 0 < i < 10:
            for k in range(4):
                f.box(WALL, p, q, DEPTH if k == 0 else 14.42 + .15 * (k - 1), 14.42 + .15 * k, back, .1 - .32 * k, (0, 3, 4, 5))
        else:
            f.box(WALL, p, q, DEPTH, PLINTH, back, 0, (0, 3, 4, 5))
    f.floor(WALL, a, b, back, -.95, 14.88)
    f.floor("stone:dark", a, b, back, -.2, CAPS, False)
    # The wall behind the columns.
    doors = [(mid, 1.32, 19.8), (mid - 3.5, .78, 17.75), (mid + 3.5, .78, 17.75)]
    blind = [(mid + q * x, .82, 17.9) for q in (-1, 1) for x in (6.85, 10.2)]
    holes = [arch(c, h, 14.7, z, 11 if h > 1 else 7) for c, h, z in doors + blind]
    panes = [s.box(mid + q * x - .66, 19.4, mid + q * x + .66, 20.75) for q in (-1, 1) for x in (3.5, 6.85, 10.1)]
    f.plate(WALL, s.box(a, 14.7, b, CAPS).difference(s.union_all([*holes, *panes])), back)
    for k, hole in enumerate(holes):
        f.reveal(WALL, hole, back - .4, back)
        f.plate("metal" if k < 3 else WALL, hole, back - .4)
        frame(f, WALL, hole, .26, back, .1, False)
    for p in panes:
        glazed(f, WALL, p, .25, back, 4, 3, "leaded", "metal", .06)
        frame(f, WALL, p, .2, back, .08)
    c, h, z = doors[0]                      # the two leaves of the great door, with lions and staffs
    d = back - .4
    f.box("metal", c - .05, c + .05, 14.8, z - .1, d, d + .08, (0,))
    for q in (-1, 1):
        f.bump("metal", c + q * .66, 16.55, .26, d, .14, 8)
        f.box("metal", c + q * .66 - .05, c + q * .66 + .05, 17.2, 19.0, d, d + .07, (0,))
        f.bump("metal", c + q * .66, 18.9, .2, d, .09, 6)
        f.bump("metal", c + q * 3.5, 16.3, .3, d, .12, 8)
        f.box("metal", c + q * 3.5 - .6, c + q * 3.5 + .6, 16.85, 16.97, d, d + .08, (0,))
        for e in (-1, 1):                   # the handrails of the steps
            for x in (c + q * 3.5 + e * .9,):
                f.beam("metal", (x, 14.4), (x, 15.35), .07, .07, -.1)
                f.beam("metal", (x, 14.9), (x, 15.85), .07, .07, -1.2)
                m.beam("metal", f.at(x, 15.35, -.1), f.at(x, 15.85, -1.2), .07, .07, [0, 1, 0])
        f.beam("metal", (c + q * 1.33, 14.4), (c + q * 1.33, 15.35), .07, .07, -.1)
        m.beam("metal", f.at(c + q * 1.33, 15.35, -.1), f.at(c + q * 1.33, 15.85, -1.2), .07, .07, [0, 1, 0])
    # The short returns of this part, which stands out from the walls beside it.
    for x, y in ((SOUTH[1], MIDDLE_FRONT[0]), (MIDDLE_FRONT[1], SOUTH_EAST[0])):
        g = Face(m, x, y)
        g.box(WALL, 0, g.size, DEPTH, CAPS, -.6, 0, (0, 1, 3, 4, 5))


# Tivoli Corner.
def room():
    """The passage in plan, up to the backs of the two arches."""
    n, w = Face(None, *NORTH), Face(None, *WEST)
    halls = []
    for f, c in ((n, ARCH_NORTH), (w, ARCH_WEST)):
        end = (ROOM - f.spot(c, 0)) @ f.way
        halls.append(s.Polygon([f.spot(c - ARCH, -.9), f.spot(c + ARCH, -.9), f.spot(c + ARCH, end), f.spot(c - ARCH, end)]))
    shape = s.union_all([s.Point(ROOM).buffer(ROOM_R, quad_segs=5), *halls]).convex_hull
    return shape.difference(s.Point(GREAT_DOME).buffer(GREAT_R + .2, quad_segs=8)), n, w


def passage(m, far=False):
    shape, n, w = room()
    p = path_in(shape)
    mouths = [s.LineString([f.spot(c - ARCH, -.9), f.spot(c + ARCH, -.9)]).buffer(.05) for f, c in ((n, ARCH_NORTH), (w, ARCH_WEST))]
    name = "stone:dark"
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        if any(q.covers(s.LineString([a, b])) for q in mouths):
            continue
        quad(m, name, at(*a, DEPTH), at(*b, DEPTH), at(*b, CEILING), at(*a, CEILING), [a[1] - b[1], b[0] - a[0], 0])
    hole = s.Point(ROOM).buffer(OCULUS, quad_segs=2 if far else 4)
    flat(m, name, shape.difference(hole), CEILING, False)
    ring = path_in(hole)
    band(m, name, ring[::-1], [(0, CEILING), (0, 23.7)], True)
    return shape, hole


def path_in(shape):
    return np.asarray(s.geometry.polygon.orient(shape).exterior.coords)[:-1]


def tivoli(m):
    gallery = 2.3
    band(m, WALL, TIVOLI, [(.1, DEPTH), (.1, PLINTH - .2), (0, PLINTH)])
    inner = np.array([(-69.5, 54.0), (-73.6, 53.9), (-75.6, 52.2), (-75.9, 49.4), (-74.3, 45.6)])
    zone = s.Polygon([*TIVOLI, *inner[::-1]]).buffer(0)
    flat(m, WALL, zone, PLINTH)
    flat(m, "stone:dark", zone, CAPS, False)
    line = np.vstack([TIVOLI[:1], inner, TIVOLI[-1:]])
    # The back of the gallery looks out, so it runs the way of the outline.
    n = 12
    joints = [(d, PLINTH + (CAPS - PLINTH) * k / n + e) for k in range(1, n) for d, e in ((0, -.05), (-.06, 0), (0, .05))]
    band(m, WALL, line, [(d, z) for d, z in ((0, PLINTH), *joints, (0, CAPS))])
    f = Face(m, inner[1], inner[2])         # a tall dark opening, as the photos show it between the columns
    for g, c, half in ((f, f.size / 2, .8), (Face(m, *inner[0:2]), 2., .7), (Face(m, *inner[3:5]), 2., .7)):
        g.box("stone:dark", c - half, c + half, PLINTH, 19.4, 0, .07, (0, 1))
        for q in (-1, 1):
            pilaster(g, WALL, c + q * (half + .55), wide=.7, d0=0, d1=.2)
    for x, y in ((-70.65, 56.75), (-72.75, 56.8), (-74.55, 55.75), (-76.35, 54.75), (-77.5, 53.0), (-77.65, 50.85), (-78.1, 48.75), (-77.25, 46.95)):
        way = np.array([x, y]) - (-71.7, 50.2)
        if y > 56.4:
            way = np.array([.03, 1.])
        elif y < 49:
            way = np.array([-.9, -.437])
        column(m, WALL, (x, y), way, PLINTH, CAPS, .44, True)
        urn(m, WALL, *(np.array([x, y]) + way / np.linalg.norm(way) * .05), 24.0, 1.5)
    # The parapet: a plain step with the urns, and a higher wall behind it.
    band(m, WALL, TIVOLI, [(-.12, CORNICE - .02), (-.12, 23.75), (0, 23.8), (0, 24.0), (-.95, 24.0), (-.95, 24.75), (-1.35, 24.75), (-1.35, 23.7)])
    shape, hole = passage(m)
    flat(m, "lead", s.Polygon([*offset(TIVOLI, -1.3), (-74.2, 43.6), (-66.5, 47), (-65, 54.6)]).buffer(0).difference(hole), 23.7)


# Roofs and domes.
def lantern(m, x, y, r, top, sides=16):
    turned(m, "stone", x, y, [(r, LOW), (r, top - 2.3)], sides)
    turned(m, "leaded", x, y, [(r - .12, top - 2.3), (r - .12, top - 1.1)], sides)
    for k in range(8):
        a = (k + .5) * np.pi / 4
        block(m, "stone", (x + r * .985 * np.cos(a), y + r * .985 * np.sin(a)), (np.cos(a), np.sin(a)), .3, .16, top - 2.3, top - 1.1, (0, 1))
    turned(m, "stone", x, y, [(r - .12, top - 1.12), (r + .2, top - 1.1), (r + .2, top - .85)], sides)
    turned(m, "copper" if top > 28 else "lead", x, y, [(r + .2, top - .85), (r * .55, top - .2), (0, top)], sides)


def great_dome(m, far=False):
    x, y = GREAT_DOME
    n = 12 if far else 32
    turned(m, WALL, x, y, [(GREAT_R, LOW), (GREAT_R, 25.6), (GREAT_R + .12, 25.65), (GREAT_R + .12, 25.95), (GREAT_R - .4, 25.95), (GREAT_R - .4, 24.6), (7.9, 24.6)][:7 if not far else 4], n)
    shell = [(8.0, 24.6), (7.65, 26.0), (6.75, 27.5), (5.5, 28.9), (4.3, 29.9), (3.2, 30.6)]
    turned(m, "copper", x, y, shell if not far else shell[::2] + shell[-1:], n)
    if far:
        turned(m, "stone", x, y, [(3.2, 30.6), (2.7, 31.2), (2.5, 35.6), (3.0, 36.2), (2.3, 36.4), (2.2, 37.6), (1.4, 38.9), (0, 39.4)], 8)
        turned(m, "gold", x, y, [(.35, 39.2), (.5, 41.4), (0, 42.6)], 4)
        return
    for k in range(8):
        a = (k + .5) * np.pi / 4
        w = np.array([np.cos(a), np.sin(a)])
        q = np.array([-w[1], w[0]])
        c = GREAT_DOME + w * 8.02           # a round-headed window that stands out from the dome
        f = Face(m, c - q * 1.7, c + q * 1.7)
        head = arch(1.7, 1.5, 24.7, 27.35)
        f.plate("leaded", head, -.12)
        f.relief("copper", arch(1.7, 1.7, 24.7, 27.6).difference(head), -.15, .08)
        curve = [(1.7 - 1.7 * np.cos(t), 25.9 + 1.7 * np.sin(t)) for t in np.linspace(0, np.pi, 7)]
        for (h, z), (h1, z1) in zip(curve, curve[1:]):
            quad(m, "copper", f.at(h, z, 0), f.at(h1, z1, 0), f.at(h1, z1, -2.6), f.at(h, z, -2.6), [*(q * ((h + h1) / 2 - 1.7)), 1.2])
        for e in (-1, 1):
            f.box("stone:dark", 1.7 + e * .75 - .05, 1.7 + e * .75 + .05, 24.7, 26.9, -.12, -.02, (0, 1, 4))
        for e in (-.07, .07):               # two ribs between the windows
            b = a + np.pi / 8 + e
            u, v = np.array([np.cos(b), np.sin(b)]), np.array([-np.sin(b), np.cos(b)])
            for (r0, z0), (r1, z1) in zip(shell[1:], shell[2:]):
                p = [GREAT_DOME + u * (r + .1) + v * h for r, h in ((r0, -.16), (r0, .16), (r1, .16), (r1, -.16))]
                quad(m, "copper", at(*p[0], z0), at(*p[1], z0), at(*p[2], z1), at(*p[3], z1), [*u, 1])
    # The stone lantern, with columns and small urns, and the golden Ariel.
    turned(m, "stone:dark", x, y, [(3.25, 30.5), (3.25, 30.9), (2.9, 31.0), (2.9, 31.5), (2.2, 31.5)], 16)
    turned(m, "stone", x, y, [(2.2, 31.5), (2.2, 35.4), (2.45, 35.5), (2.45, 36.1), (2.75, 36.3), (2.75, 36.45), (2.15, 36.5), (2.15, 37.4), (2.35, 37.5), (2.35, 37.65)], 16, np.pi / 16)
    for k in range(8):
        a = k * np.pi / 4
        w, q = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        b = a + np.pi / 8
        u = np.array([np.cos(b), np.sin(b)])
        block(m, "leaded", GREAT_DOME + u * 2.14, u, 1.02, .16, 31.9, 35.0, (0, 1, 2))
        block(m, "stone", GREAT_DOME + w * 2.65, w, .95, .8, 35.4, 36.35, ())
        block(m, "stone", GREAT_DOME + w * 2.65, w, .95, .8, 31.4, 32.0)
        for e in (-.27, .27):
            turned(m, "stone", *(GREAT_DOME + w * 2.75 + q * e), [(.2, 32.0), (.15, 32.2), (.13, 35.0), (.22, 35.4)], 6)
        urn(m, "stone", *(GREAT_DOME + w * 2.65), 36.35, 1.2)
    turned(m, "stone:dark", x, y, [(2.3, 37.6), (2.05, 38.3), (1.45, 38.9), (.7, 39.25), (.3, 39.4), (.25, 39.75)], 16)
    way = np.array([-.8, .6])
    turned(m, "gold", x, y, [(.3, 39.7), (.34, 39.85), (.12, 40.1), (.14, 40.5)], 6)
    p = lambda out, z: at(*(GREAT_DOME + way * out), z)
    for a, b, wide in (((0, 40.4), (.1, 41.2), .2), ((.1, 41.1), (.35, 41.9), .34), ((.1, 41.2), (-.85, 41.45), .18), ((.3, 41.75), (.85, 41.6), .12),
                       ((.35, 41.9), (.5, 42.2), .22), ((.25, 41.8), (.1, 42.9), .3)):
        m.beam("gold", p(*a), p(*b), wide, wide, [-way[1], 0, -way[0]])


def small_dome(m, far=False):
    x, y = SMALL_DOME
    n = 10 if far else 24
    turned(m, "stone", x, y, [(SMALL_R, LOW), (SMALL_R, 30.2), (SMALL_R + .4, 30.5), (SMALL_R + .4, 30.8)], n)
    turned(m, "copper", x, y, [(SMALL_R + .4, 30.8), (4.6, 31.5), (3.5, 32.7), (2., 33.5), (0, 33.9)][::2 if far else 1], n)
    turned(m, "gold", x, y, [(.35, 33.8), (.5, 34.6), (0, 36.0)] if far else [(.35, 33.7), (.35, 34.0), (.62, 34.5), (.5, 35.1), (.22, 35.5), (0, 36.1)], 4 if far else 8)
    if far:
        return
    for k in range(8):
        a = (k + .5) * np.pi / 4
        w, q = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        c = SMALL_DOME + w * (SMALL_R + .02)
        f = Face(m, c - q * 1.35, c + q * 1.35)
        pane = s.box(.35, 26.6, 2.35, 29.5)
        f.relief("stone", s.box(.15, 26.4, 2.55, 29.7).difference(pane), -.2, .12)
        glazed(f, "stone", pane, .06, .12, 3, 4, "leaded", "metal", .07)


def low_roofs(m, far=False):
    inner = s.Polygon(OUTLINE).buffer(-1.85, join_style="mitre")
    corner = s.Polygon([*offset(TIVOLI, -1.3), (-74.2, 43.6), (-66.5, 47), (-65, 54.6)]).buffer(.05)
    roof = inner.difference(s.union_all([OFFICES, *COURTS, corner])).difference(room()[0])
    if far:
        roof = roof.simplify(.4)
    flat(m, "lead", roof, LOW)
    for c in COURTS:
        p = path_in(c)[::-1]
        for a, b in zip(p, np.roll(p, -1, axis=0)):
            if OFFICES.exterior.distance(s.Point((a + b) / 2)) > .3:
                Face(m, a, b).box("stone", 0, np.linalg.norm(b - a), DEPTH, LOW, -.1, 0, (0, 1, 3, 4, 5))
    # Rooms that stand up from the low roofs.
    p = np.array([(-28.86, -22.6), (-16.1, -48.64), (10.37, -35.71), (14.59, -44.33), (-20.61, -61.51), (-37.59, -26.86)])
    hip = s.Polygon(p)
    top = hip.buffer(-1.4, join_style="mitre")
    ring, high = path_in(hip), path_in(top)
    order = [int(np.argmin(np.linalg.norm(high - q, axis=1))) for q in ring]
    high = high[order]
    rows = [np.array([at(*q, z) for q in np.vstack([r, r[:1]])]) for r, z in ((ring, LOW), (ring, 24.3), (high, 25.9))]
    strips(m, "stone", rows[:2])
    strips(m, "lead", rows[1:])
    flat(m, "lead", top, 25.9)
    if not far:                             # a glass strip along the top of that roof
        f = Face(m, turned_by(-40.7, -42), turned_by(-40.7, -11))
        f.box("leaded", 0, f.size, 25.9, 26.5, -1.2, 1.2)
    east = s.Polygon([turned_by(*q) for q in ((22, -46.3), (59.5, -46.3), (59.5, -37.8), (22, -37.8))])
    solid(m, "stone", east, LOW, 25.0, "lead")
    west = s.Polygon([(-55.17, 50.94), (-55.2, 53.0), (-36.45, 52.5), (-36.66, 46.97), (-39.33, 47.08), (-39.52, 43.36), (-49.44, 43.71), (-49.43, 41.14), (-52.26, 41.26), (-54.2, 47.9)])
    north = s.Polygon([(6.64, 51.0), (24.5, 50.4), (35.4, 50.0), (37.3, 47.4), (36.9, 43.2), (37.8, 40.6), (34.6, 37.6), (33.2, 40.76), (19.14, 41.25), (19.39, 46.84), (6.46, 47.28)])
    solid(m, "stone", west, LOW, 26.5, "lead")
    solid(m, "stone", north, LOW, 26.7, "lead")
    if far:
        return
    f = Face(m, (-36.45, 52.5), (-55.2, 53.0))
    balustrade(f, "stone", 0, f.size, 26.5, 27.6, -.25, 3.8, .8)
    for k in range(6):
        pane = s.box(1.4 + k * 2.9, 24.4, 2.9 + k * 2.9, 25.8)
        f.relief("stone", pane.buffer(.16, join_style="mitre").difference(pane), 0, .08)
        f.box("leaded", *pane.bounds[::2], *pane.bounds[1::2], 0, .03, (0, 1, 3, 5))
    f = Face(m, (24.5, 50.4), (6.64, 51.0))
    for k in range(5):
        f.box("leaded", 1.2 + k * 3.4, 2.7 + k * 3.4, 24.6, 26.0, 0, .06, (0,))
    f.box("stone", 0, f.size, 26.6, 27.1, -.3, .1, (0,))


def full():
    m = model(*NAMES)
    entablature(m)
    niche = lambda c: ("panel", c, 1.72)
    columns = [along(-37.05 + 2.27 * k, SOUTH) for k in range(7)]
    wall(m, SOUTH, [("door", 1.15, .55, 16.35, .75), ("pilaster", along(-48.2, SOUTH)), ("pilaster", along(-45.9, SOUTH)), niche(along(-43.8, SOUTH)),
                    ("pilaster", along(-41.6, SOUTH)), ("pilaster", along(-39.1, SOUTH)), ("recess", columns[0] - 1.1, columns[-1] + .75, columns),
                    ("pilaster", along(-22.0, SOUTH)), niche(along(-18.6, SOUTH)), ("pilaster", along(-15.2, SOUTH))])
    columns = [along(37.05 - 2.27 * k, SOUTH_EAST) for k in range(6, -1, -1)]
    wall(m, SOUTH_EAST, [("pilaster", along(15.2, SOUTH_EAST)), niche(along(18.6, SOUTH_EAST)), ("pilaster", along(22, SOUTH_EAST)),
                         ("recess", columns[0] - .75, columns[-1] + 1.1, columns), ("pilaster", along(39.1, SOUTH_EAST)), ("pilaster", along(41.6, SOUTH_EAST)),
                         niche(along(43.8, SOUTH_EAST)), ("pilaster", along(45.9, SOUTH_EAST)), ("pilaster", along(48.6, SOUTH_EAST))])
    front(m)
    size = np.linalg.norm(EAST[1] - EAST[0])
    wall(m, EAST, [("pilaster", 1.2), ("pilaster", 20.6), ("gate", 24.8, 1.2, 17.9, 2.5, 2.3, 19.6, 1.), ("pilaster", 29.0), ("pilaster", 44),
                   ("niche", 48.2, 1.1, 18.3, 2.4, 2.3, 19.9, .95), ("pilaster", 52.4), ("pilaster", size - 3.2), ("pilaster", size - .6)])
    size = np.linalg.norm(NORTH[1] - NORTH[0])
    c = size - 112.2 + 56.4                 # the gate in the middle of Lothbury
    group = [("gate", c, 1.55, 19.0, 3.35, 3.2, 20.35, 1.05)]
    for q in (-1, 1):
        a, b = sorted((c + q * 5.0, c + q * 9.55))
        group += [("pilaster", c + q * 4.25), ("recess", a, b, [c + q * 6.15, c + q * 8.4]), ("pilaster", c + q * 10.3)]
    wall(m, NORTH, [("pilaster", .6), ("pilaster", 3.2), ("pilaster", c - 34.7), ("gate", c - 30.4, 1.05, 18.0, 2.5, 2.45, 19.75, .95), ("pilaster", c - 26.1), *group,
                    ("door", c + 16.9, .6, 15.6, .9), ("pilaster", c + 26.1), ("niche", c + 30.4, 1.1, 18.3, 2.5, 2.45, 19.75, .95), ("pilaster", c + 34.7),
                    ("arch", ARCH_NORTH, ARCH, ARCH_TOP, 1.94)])
    size = np.linalg.norm(WEST[1] - WEST[0])
    wall(m, WEST, [("arch", ARCH_WEST, ARCH, ARCH_TOP, 1.94), ("pilaster", 35.6), ("niche", 39.7, 1.1, 18.3, 2.5, 2.45, 19.75, .95), ("pilaster", 43.8),
                   ("pilaster", 68.9), ("gate", 72.4, 1.5, 18.6, 2.6, 2.6, 20.2, 1.), ("pilaster", 75.9),
                   ("pilaster", size - 2.4), ("door", size - 1.15, .55, 16.35, .75)])
    round_corner(m, SW)
    round_corner(m, NE)
    round_corner(m, SE, False)
    scroll(m, SW)
    for arc in (NE, SE):
        scroll(m, arc, 24.75, .6)
    for line in (SOUTH, MIDDLE_FRONT, SOUTH_EAST):
        key_pattern(m, line)
    for line in (SW, TIVOLI):
        for a, b in zip(line, line[1:]):
            if np.linalg.norm(np.subtract(a, b)) > .6:
                key_pattern(m, (a, b), shade=False)
    for line, bay in ((SOUTH, 4.8), (MIDDLE_FRONT, 3.4), (SOUTH_EAST, 4.8), (EAST, 5.0), (NORTH, 5.0), (WEST, 5.0)):
        parapet(m, line, bay)
    tivoli(m)
    great_dome(m)
    small_dome(m)
    low_roofs(m)
    for p in LANTERNS:
        lantern(m, *p)
    return m


def far():
    m = model(*NAMES)
    shape, n, w = room()
    # The wall, with the two arches and the steps to the doors left open.
    crown = [(0, CAPS), (.5, CORNICE), (0, CORNICE), (0, RAIL), (-.5, RAIL), (-1.85, 23.4), (-1.85, LOW)]
    foot = [(.1, DEPTH), (.1, PLINTH), (0, CAPS)]
    for line, gap in ((np.vstack([WEST[:1], SW[::2], SOUTH[1:]]), 0), (np.vstack([SOUTH_EAST[:1], SE[::2], NE[::2], NORTH[1:]]), -1)):
        band(m, WALL, line, foot, gaps=(gap % (len(line) - 1),))    # the wall with an arch follows
        band(m, WALL, line, crown)
    for line in (NORTH, WEST):
        f = Face(m, *line)
        c = ARCH_NORTH if line is NORTH else ARCH_WEST
        hole = arch(c, ARCH, DEPTH, ARCH_TOP, 5)
        f.plate(WALL, s.box(0, DEPTH, f.size, CAPS).difference(hole), .05)
        f.reveal(WALL, hole, -.9, .05)
    f = Face(m, *NORTH)
    for c, half, top in ((f.size - 55.8, 1.55, 19.0), (f.size - 86.2, 1.05, 18.0)):
        f.plate("metal", s.box(c - half, DEPTH, c + half, top), .2)
    f = Face(m, *WEST)
    f.plate("metal", s.box(70.9, DEPTH, 73.9, 18.6), .2)
    passage(m, True)
    keep = TIVOLI[[0, 1, 2, 3, 4, 6, 8, 11, 13, 14, 15, 16, 17]]
    band(m, WALL, keep, [(.1, DEPTH), (.1, PLINTH), (-.3, PLINTH)])
    band(m, "stone:dark", keep, [(-.3, PLINTH), (-.3, CAPS)])
    band(m, WALL, keep, [(-.3, CAPS), (0, CAPS), (.5, CORNICE), (0, CORNICE), (0, 24.4), (-1.3, 24.4), (-1.3, 23.7)])
    for x, y in ((-70.65, 56.9), (-72.75, 56.95), (-74.7, 55.9), (-76.6, 54.9), (-77.9, 53.0), (-78.0, 50.85), (-78.25, 48.7), (-77.3, 46.8)):
        turned(m, WALL, x, y, [(.45, PLINTH), (.45, CAPS)], 4)
    flat(m, "lead", s.Polygon([*offset(keep, -1.3), (-74.2, 43.6), (-66.5, 47), (-65, 54.6)]).buffer(0).difference(s.Point(ROOM).buffer(OCULUS, quad_segs=2)), 23.7)
    for line, rel in ((SOUTH, -1), (SOUTH_EAST, 1)):
        f = Face(m, *line)
        a, b = sorted(along(rel * x, line) for x in (22.9, 38.2))
        f.plate("stone:dark", s.box(a, PLINTH, b, CAPS), .16)
        for k in range(7):
            c = a + (b - a) * (k + .5) / 7
            f.plate(WALL, s.box(c - .5, PLINTH, c + .5, CAPS), .3)
    f = Face(m, *MIDDLE_FRONT)
    mid = f.size / 2
    a, b = mid - 4.55, mid + 4.55
    gaps = [(mid - 4.55, mid - 2.7), (mid - 1.3, mid + 1.3), (mid + 2.7, mid + 4.55)]
    edge = 0.
    for p, q in [*gaps, (f.size, f.size)]:
        f.box(WALL, edge, p, DEPTH, CAPS, -1.7, .1, (0, 1))
        if q > p:
            quad(m, WALL, f.at(p, 14.3, .5), f.at(q, 14.3, .5), f.at(q, 14.88, -1.1), f.at(p, 14.88, -1.1), [*f.way, 2])
            f.floor(WALL, p, q, -1.7, -1.1, 14.88)
            f.plate(WALL, s.box(p, DEPTH, q, 14.3), .5)
            for x, e in ((p, -1), (q, 1)):
                quad(m, WALL, f.at(x, DEPTH, .5), f.at(x, 14.3, .5), f.at(x, 14.88, -1.1), f.at(x, DEPTH, -1.1), [*(f.step * e), 0])
            f.plate("metal", s.box(p, 14.7, q, 19.8 if abs(p + q - 2 * mid) < .1 else 17.7), -1.62)
            f.plate(WALL, s.box(p, 14.7, q, CAPS), -1.7)
            f.floor("stone:dark", p, q, -1.7, .1, CAPS, False)
        edge = q
    f.plate("stone:dark", s.box(.4, PLINTH, mid - 4.7, CAPS), .16)
    f.plate("stone:dark", s.box(mid + 4.7, PLINTH, f.size - .4, CAPS), .16)
    for x in (-8.5, -5.25, 5.25, 8.5):
        f.plate(WALL, s.box(mid + x - .5, PLINTH, mid + x + .5, CAPS), .3)
    f.sweep(WALL, [(.1, CAPS), (.6, CORNICE), (0, CORNICE), (0, RAIL), (-.5, RAIL), (-1.85, 23.4), (-1.85, LOW)], 0, f.size)
    for x, y in ((SOUTH[1], MIDDLE_FRONT[0]), (MIDDLE_FRONT[1], SOUTH_EAST[0])):
        g = Face(m, x, y)
        g.plate(WALL, s.box(0, DEPTH, g.size, RAIL), .1)
    great_dome(m, True)
    small_dome(m, True)
    low_roofs(m, True)
    for x, y, r, top in LANTERNS:
        turned(m, "stone", x, y, [(r, LOW), (r, top - 1.)], 8)
        turned(m, "copper" if top > 28 else "lead", x, y, [(r, top - 1.), (0, top)], 8)
    return m


if __name__ == "__main__":
    for make, file in ((full, "bank-of-england.glb"), (far, "bank-of-england-far.glb")):
        make().save(HERE / file)
