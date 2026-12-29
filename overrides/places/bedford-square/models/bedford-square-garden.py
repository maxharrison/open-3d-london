"""The railing round the garden of Bedford Square with its two gates, and the open garden house.

OSM gives the line of the railing, the gates and the plan of the garden house. The heights along the railing are those of the
ground of the map, which comes from the survey. The photos give the height of the railing and the look of the garden house.
Places are (east, north) from the origin of the entry, and z is above sea level, all in metres."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 27.1                                # where the entry puts y = 0
FOOT = 24.8
STONE, IRON, WHITE, GREEN, BACK, RED = "stone", "iron", "white", "green", "back", "red"
MATERIALS = {STONE: (0x9C9A92, 0, .9), IRON: (0x222327, .1, .6), WHITE: (0xE3E0D6, 0, .75), GREEN: (0x5F8A7C, 0, .7), BACK: (0x17453B, 0, .8), RED: (0xB4505A, 0, .7)}

RING = np.array([(-52.78, -16.31), (-51.98, -21.01), (-49.97, -26.74), (-48.81, -29.35), (-46.44, -32.92), (-43.30, -36.53), (-39.08, -40.60), (-34.57, -43.67), (-28.16, -46.32),
                 (-21.22, -47.48), (-13.14, -47.28), (-5.00, -45.50), (5.19, -41.67), (12.78, -37.52), (19.97, -33.00), (25.60, -28.72), (29.53, -25.42), (33.84, -21.21),
                 (38.37, -16.20), (42.40, -11.06), (45.57, -6.83), (47.69, -3.58), (49.33, 0.07), (50.44, 3.34), (51.18, 7.35), (51.76, 11.40), (51.66, 16.67),
                 (50.57, 21.93), (49.71, 24.91), (48.19, 28.73), (46.08, 32.68), (44.82, 34.33), (42.85, 36.61), (39.77, 39.61), (36.11, 42.54), (32.01, 45.18),
                 (27.71, 46.66), (22.16, 47.58), (14.38, 47.74), (8.46, 47.07), (0.68, 45.09), (-5.74, 42.51), (-13.11, 38.64), (-20.18, 34.45), (-26.05, 30.22),
                 (-26.30, 30.03), (-32.68, 24.36), (-36.39, 20.56), (-40.10, 16.20), (-44.27, 10.76), (-47.52, 5.54), (-50.04, 0.47), (-51.84, -5.04), (-52.80, -11.72)])
GROUND = [27.25, 27.31, 27.23, 27.23, 27.22, 27.18, 27.18, 27.17, 27.17, 27.15, 27.10, 27.07, 27.05, 27.12, 27.11, 27.08, 27.11, 27.20, 27.17, 27.19,
          27.16, 27.11, 27.06, 27.12, 27.11, 27.15, 27.19, 27.22, 27.22, 27.19, 27.09, 27.05, 27.03, 27.09, 27.18, 27.11, 27.07, 27.07, 27.07, 27.10,
          27.17, 27.15, 27.15, 27.12, 27.13, 27.13, 27.15, 27.08, 27.12, 27.17, 27.21, 27.19, 27.22, 27.21]
GATES = 14, 44                              # the corners of the ring with a gate
KERB, TALL, WIDE = .14, 1.7, 1.2            # the kerb and the points of the railing above the ground, and the width of a gate
HOUSE = np.array([(-29.34, -18.56), (-29.01, -21.10), (-26.45, -22.27), (-24.26, -20.88), (-24.48, -18.07), (-27.16, -16.68)])
FLOOR, BEAM, EAVES, TOP = 27.2, 29.55, 29.85, 31    # the garden house. The survey gives the eaves and the top.
CLOSED = (0, 1, 5)                          # its sides with a wall look west, away from the lawn


def at(p, z):
    return np.array([p[0], z - LEVEL, -p[1]])


def face(m, name, points, look):
    """A flat face with three or four corners that looks the given way."""
    p = np.array([at(q, z) for q, z in points])
    t = p[[[0, 1, 2], [0, 2, 3]]] if len(p) == 4 else p[None]
    way = at(look[0], look[1] + LEVEL)
    m.add(name, t if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), way) > 0 else t[:, ::-1])


def line():
    """The ring as a line, the height of the ground at each distance along it, and the distances of the gates."""
    path = s.LineString([*RING, RING[0]])
    marks = [0, *np.cumsum(np.linalg.norm(np.diff([*RING, RING[0]], axis=0), axis=1))]
    return path, lambda d: float(np.interp(d % path.length, marks, [*GROUND, GROUND[0]])), marks[:-1], [marks[k] for k in GATES]


def corner(points, k, d):
    """A corner of a closed line, moved out by d."""
    a, b, c = points[k - 1], points[k], points[(k + 1) % len(points)]
    n = [np.array([q[1], -q[0]]) / np.linalg.norm(q) for q in (b - a, c - b)]
    return b + d * (n[0] + n[1]) / (1 + n[0] @ n[1])


def band(m, name, points, sections):
    """Run a closed section, as (out, z) for each point, round a closed line. The outside is on the right."""
    n = len(points)
    rows = [[at(corner(points, k, d), z) for d, z in sections[k]] for k in range(n)]
    for k in range(n):
        a, b = rows[k], rows[(k + 1) % n]
        for i in range(len(a) - 1):
            m.add(name, [[a[i], b[i], b[i + 1]], [a[i], b[i + 1], a[i + 1]]])


def fence(m):
    path, ground, marks, gates = line()
    ring = np.array([[*path.interpolate(d).coords[0]] for d in marks])
    band(m, STONE, ring, [[(.22, FOOT), (.22, ground(d) + KERB - .05), (.17, ground(d) + KERB), (-.12, ground(d) + KERB), (-.12, FOOT)] for d in marks])
    for low, high in ((.22, .26), (.62, .67), (1.45, 1.5)):
        band(m, IRON, ring, [[(.02, ground(d) + low), (.02, ground(d) + high), (-.02, ground(d) + high), (-.02, ground(d) + low), (.02, ground(d) + low)] for d in marks])
    n = round(path.length / .3)
    turn = np.pi / 2 + np.arange(3) * 2 * np.pi / 3
    for k in range(n):                      # bars with three sides
        d = k * path.length / n
        if min(abs((d - g + 5) % path.length - 5) for g in gates) < WIDE / 2 + .1:
            continue
        p, z = np.array(path.interpolate(d).coords[0]), ground(d)
        foot = [p + .022 * np.array([np.cos(t), np.sin(t)]) for t in turn]
        for a, b in zip(foot, foot[1:] + foot[:1]):
            face(m, IRON, [(a, z + KERB), (b, z + KERB), (b, z + TALL), (a, z + TALL)], (a + b - 2 * p, 0))
    for g in gates:                         # two posts with a ball, and a closed gate with more bars
        for side in (-1, 1):
            p = np.array(path.interpolate(g + side * (WIDE / 2 + .06)).coords[0])
            post(m, IRON, p, .07, ground(g) + KERB, ground(g) + 1.85)
            ball(m, IRON, p, ground(g) + 1.95, .11)
        for k in range(9):
            post(m, IRON, np.array(path.interpolate(g - WIDE / 2 + (k + .5) * WIDE / 9).coords[0]), .016, ground(g) + .16, ground(g) + TALL)
        for z in (1.05, 1.1):
            a, b = (np.array(path.interpolate(g + q * WIDE / 2).coords[0]) for q in (-1, 1))
            m.beam(IRON, at(a, ground(g) + z), at(b, ground(g) + z), .05, .05, np.array([0, 1, 0]))


def post(m, name, p, half, z0, z1, turn=0):
    c = [p + half * 2 ** .5 * np.array([np.cos(turn + np.pi / 4 + k * np.pi / 2), np.sin(turn + np.pi / 4 + k * np.pi / 2)]) for k in range(4)]
    m.hexa(name, [at(q, z) for z in (z0, z1) for q in c], (0,))


def ball(m, name, p, z, r, sides=6):
    """A ball, or any other turned shape if r lists (radius, height above z)."""
    rows = r if isinstance(r, list) else [(0, -r), (.7 * r, -.7 * r), (r, 0), (.7 * r, .7 * r), (0, r)]
    t = np.arange(sides + 1) * 2 * np.pi / sides
    rings = [np.array([at(p + q * np.array([np.cos(a), np.sin(a)]), z + h) for a in t]) for q, h in rows]
    for low, high in zip(rings, rings[1:]):
        v = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
        m.add(name, v[np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1) > 1e-7])


class Wall(Front):
    """One side of the garden house. It counts from its first corner, and heights are above sea level."""
    def __init__(self, m, a, b, inside):
        super().__init__(m, a, a + (b - a) / np.linalg.norm(b - a), inside)
        self.size = np.linalg.norm(b - a)

    def at(self, a, h, d):
        return super().at(a, h - LEVEL, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [0, LEVEL], d)


def house(m, simple=False):
    n, middle = len(HOUSE), HOUSE.mean(0)
    for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(HOUSE))):
        face(m, STONE, [(np.array(q), FLOOR) for q in t.exterior.coords[:3]], ((0, 0), 1))
    rim = [corner(HOUSE, k, .28) for k in range(n)]
    for k in range(n):
        a, b, c, d = HOUSE[k], HOUSE[(k + 1) % n], rim[k], rim[(k + 1) % n]
        f = Wall(m, a, b, middle)
        f.box(STONE, 0, f.size, FOOT, FLOOR, -.1, 0, (0, 1, 4))
        out = f.out
        post(m, WHITE, a, .07, FLOOR, BEAM, np.arctan2(*(a - middle)[::-1]))
        f.box(WHITE, 0, f.size, BEAM, EAVES, -.1, .03, ())
        face(m, GREEN, [(c, EAVES), (d, EAVES), (middle, TOP)], (out, 1))
        face(m, BACK, [(c, EAVES), (d, EAVES), (middle, TOP)], (-out, -1))       # the roof from below
        if k in CLOSED:
            f.box(BACK, .05, f.size - .05, FLOOR, BEAM, -.08, 0, (0, 1))
            if not simple:
                f.box(WHITE, .15, f.size - .15, FLOOR + .4, FLOOR + .47, -.5, -.08, ())
        if simple:
            continue
        for u in np.linspace(.35, f.size - .35, 5):     # stripes that run up the roof from the eaves
            p = a + f.along * u + out * .28
            top = seam(p, -out, [(c, middle), (d, middle)])
            z = lambda q: EAVES + (TOP - EAVES) * ((p - q) @ out) / ((p - middle) @ out)
            w = f.along * .035
            face(m, RED, [(p - w, EAVES + .02), (p + w, EAVES + .02), (top + w, z(top) + .02), (top - w, z(top) + .02)], (out, 1))
        m.beam(RED, at(c, EAVES + .015), at(middle, TOP + .015), .07, .03, np.array([0, 1, 0]))
        drops = round(f.size / .34)
        for i in range(drops):              # red and green drops below the eaves
            p = a + f.along * (i + .5) * f.size / drops + out * .16
            ball(m, (RED, GREEN)[i % 2], p, EAVES - .02, [(0, -.17), (.05, -.08), (.03, .02)], 4)
        if k not in CLOSED:                 # pierced brackets in the corners
            for q, turn in ((.07, 1), (f.size - .07, -1)):
                arc = [(q + turn * (.55 - .5 * np.sin(t)), BEAM - .55 + .5 * np.cos(t)) for t in np.linspace(0, np.pi / 2, 5)]
                shape = s.Polygon([(q, BEAM), *arc, (q, BEAM - .6)]).buffer(0)
                shape = shape.difference(s.union_all([s.Point(q + turn * x, BEAM - y).buffer(r, quad_segs=2) for x, y, r in ((.13, .13, .07), (.3, .08, .045), (.08, .3, .045))]))
                f.relief(WHITE, shape, -.03, .01)
                Wall(m, b, a, a + 2 * out).relief(WHITE, s.transform(shape, lambda v: v * [-1, 1] + [f.size, 0]), 0, .03, "none")
    ball(m, GREEN, middle, TOP, [(.16, -.1), (.07, .05), (.07, .2), (.2, .3), (.24, .45), (.16, .62), (.05, .7), (.03, 1.05), (0, 1.1)], 4 if simple else 8)


def seam(p, way, edges):
    """Where a line from p meets the first of some edges."""
    ray = s.LineString([p, p + way * 9])
    hits = [ray.intersection(s.LineString(e)) for e in edges]
    return min((np.array(h.coords[0]) for h in hits if not h.is_empty), key=lambda q: np.linalg.norm(q - p))


def far():
    """The simple file. The railing is a thin dark wall that nobody can pass, with fewer corners."""
    m = Model(MATERIALS)
    path, ground, *_ = line()
    ring = np.array(path.simplify(.2).coords)[:-1]
    marks = [path.project(s.Point(q)) for q in ring]
    band(m, IRON, ring, [[(.03, FOOT), (.03, ground(d) + TALL - .15), (-.03, ground(d) + TALL - .15), (-.03, FOOT)] for d in marks])
    house(m, True)
    return m


m = Model(MATERIALS)
fence(m)
house(m)
here = Path(__file__)
m.save(here.with_suffix(".glb"))
far().save(here.with_name(here.stem + "-far.glb"))
