"""The Sainsbury Wing of the National Gallery, by Robert Venturi and Denise Scott Brown, 1991: a folded front of pale
stone that repeats the columns and the blind windows of the old building, with a dark wall of glass beside it.

s goes along the front of the old Gallery to the east, v into the building, z is above sea level, all in metres, as in
national-gallery.py. OSM gives the outline and the survey the roofs, but the survey stops 20 m from the west end. The front
was measured in one photo. No photo shows the west and the north side, so they are plain."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 12.61                               # where the map puts y = 0
DEPTH = 8.5                                 # the foot of all walls
STONE, WORN, BRICK, METAL, GLASS, TEAL, IRON = "stone", "worn", "brick", "metal", "glass", "teal", "iron"
MATERIALS = {STONE: (0xC5BDAE, 0, .85), WORN: (0xA79F90, 0, .9), BRICK: (0x9F917C, 0, .9), METAL: (0x5B636B, .2, .6), GLASS: (0x2F383E, .1, .2),
             TEAL: (0x86A19B, 0, .4), IRON: (0x202226, .2, .6)}

TURN = np.radians(15.95)
U, V = np.array([np.cos(TURN), np.sin(TURN)]), np.array([-np.sin(TURN), np.cos(TURN)])
CORNER = np.array([529992 - 529885, 180511 - 180510])       # s = 0, v = 0, seen from the origin of the entry

FLOOR = 11.92                               # the paving of the open porch
OPENING, BASE, CAP, CORNICE, ATTIC = 17.3, 15.9, 24.5, 26.7, 28
FLAT = 27.9
# The front from the south-west corner to the lane, with the outside on the right.
FOLDS = [(-110.1, -8.55), (-91.91, -3.88), (-86.95, .77), (-85.39, 3.98), (-82.81, 9.29), (-80.55, 12.03), (-78.49, 13.62)]
# The rest of the outline: the lane, the round link to the old building, the north and the west side.
LANE = [(-78.49, 13.62), (-78.98, 39.29)]
BACK = [(-79.1, 46.54), (-79.14, 56.44), (-80.09, 56.52), (-80.13, 59.92), (-111.81, 57.75), (-120.42, 57.16), (-118.3, 18.64), (-111.59, -3.62), (-110.1, -8.55)]
LINK = (-73.95, 42.9), 6.45                 # the round room over the lane
LINK_FOOT, LINK_TOP = 17.6, 28.5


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
    """A level face of any outline in s and v."""
    for part in s.get_parts(shape):
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
            m.add(name, [at(*p, z) for p in (c if up else c[::-1])])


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


class Slant(Front):
    """A wall between two points of a line that has the outside on its right. It counts from the first point."""
    def __init__(self, m, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        step = (b - a) / np.linalg.norm(b - a)
        super().__init__(m, en(*a), en(*(a + step)), en(*(a + np.array([-step[1], step[0]]))))
        self.size = np.linalg.norm(b - a)

    def at(self, a, h, d):
        return super().at(a, h - LEVEL, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [0, LEVEL], d)


def folds(m, line=FOLDS):
    return [Slant(m, a, b) for a, b in zip(line, line[1:])]


# What each piece of the front has, counted from its west end: the openings of the porch, the upright slits, the double
# pilasters and the blind windows. The photo gives them, stretched to fit the folds in OSM.
OPENINGS = [[(4.2, 5.7), (6.5, 8), (8.8, 10.3), (11.1, 12.6), (17.5, 18.78)], [(0, 3.5), (6.3, 6.8)], [(0, 3.57)], [(0, 1.4), (3.4, 5.1)], [(1.1, 2.1)], []]
SLITS = [[4.95, 7.25, 9.55, 11.85], [], [], [], [], []]
PILASTERS = [[], [], [], [(1.6, 3.1)], [(-.55, .9), (2.3, 3.3)], [(1.4, 2.4)]]
BLIND = [[], [(1.7, .5)], [(2.6, .62)], [(4.25, .5)], [], []]


def front(m, far=False):
    for k, f in enumerate(folds(m)):
        holes = [s.box(a, DEPTH - 1, b, OPENING if k or a > 15 else 14.6) for a, b in OPENINGS[k]]
        slits = [s.box(c - .5, z0, c + .5, z1) for c in SLITS[k] for z0, z1 in ((15.1, 19.2), (19.5, 21.8))]
        blind = [s.box(c - w, 21.2, c + w, 23.4) for c, w in BLIND[k]]
        shape = s.box(0, DEPTH, f.size, ATTIC).difference(s.union_all([*holes, *slits, *([] if far else blind)]) if holes or slits else s.Polygon())
        f.relief(STONE, shape, -.9, 0, "all" if holes else "holes")
        if slits:
            f.relief(GLASS, s.union_all(slits), -.6, -.6, "none")
        for hole, (c, w) in zip(blind, BLIND[k]):
            if far:
                f.relief(WORN, hole, .03, .03, "none")
                continue
            f.relief(WORN, hole, -.22, -.22, "none")
            f.relief(STONE, hole.buffer(.28, join_style="mitre").difference(hole), 0, .1)
            f.box(STONE, c - w - .45, c + w + .45, 23.75, 23.95, 0, .24)
            f.box(STONE, c - w - .6, c + w + .6, 20.75, 20.95, 0, .16)
        for a, b in PILASTERS[k]:
            if far:
                f.box(STONE, a, b, DEPTH, CAP, 0, .3, (0, 4))
                continue
            f.box(STONE, a - .12, b + .12, DEPTH, BASE - 1.2, 0, .5, (0, 4))
            f.box(STONE, a - .06, b + .06, BASE - 1.2, BASE, 0, .42, (4,))
            f.box(STONE, a - .14, b + .14, BASE - .15, BASE, 0, .55)
            n = 2 if b - a > 1.2 else 1
            for j in range(n):
                x0, x1 = a + (b - a) * j / n, a + (b - a) * (j + 1) / n
                f.pilaster(STONE, x0 + .04, x1 - .04, BASE, CAP, .22 + .12 * j, None, "corinthian", 1.1)
    # The one round column, on a tall pedestal.
    f = folds(m)[1]
    p = FOLDS[1] + (np.array(FOLDS[2]) - FOLDS[1]) / f.size * 5.25 + np.array([.684, -.73]) * .45
    c = [p + np.array([.73, .684]) * a + np.array([.684, -.73]) * b for a, b in ((-.7, .5), (.7, .5), (.7, -.6), (-.7, -.6))]
    m.hexa(STONE, [at(*q, z) for z in (DEPTH, BASE) for q in c], (0,))
    if far:
        turned(m, STONE, *p, [(.48, BASE), (.44, CAP)], 6)
    else:
        turned(m, STONE, *p, [(.62, BASE), (.62, BASE + .2), (.52, BASE + .35), (.48, BASE + .5)], 14)
        turned(m, STONE, *p, [(.48, BASE + .5), (.42, CAP - 1.1)], 14, 0, True)
        turned(m, WORN, *p, [(.42, CAP - 1.1), (.58, CAP - .75), (.47, CAP - .7), (.7, CAP - .36), (.8, CAP - .15), (.8, CAP), (0, CAP)], 8, 0, True)
    # The mouldings, and the plain top on which the name stands in reality.
    band(m, STONE, FOLDS, [(0, CAP), (.3, CAP + .02), (.3, 24.8), (.38, 24.85), (.38, 25.1), (.28, 25.15), (.28, 25.9), (.4, 25.95), (.5, 26.3), (.75, 26.4), (.75, CORNICE), (.1, CORNICE + .1), (.1, ATTIC), (-.5, ATTIC), (-.5, FLAT - .1)]
         if not far else [(0, CAP), (.3, CAP), (.3, 25.9), (.75, CORNICE), (0, CORNICE), (0, ATTIC), (-.5, ATTIC), (-.5, FLAT - .1)])


def porch(m):
    """The open porch behind the front: its floor, its ceiling and the wall of glass at its back."""
    line = FOLDS[:]
    inner = [tuple(q) for q in offset(line, -4)]
    # Both ends meet the side walls, or people get in behind the glass.
    inner[0], inner[-1] = (-111.29, -4.6), (-78.53, 16)
    area = s.Polygon([*line, *inner[::-1]]).buffer(0)
    flat(m, STONE, area, FLOOR)
    flat(m, STONE, area, OPENING, False)
    band(m, GLASS, inner, [(0, FLOOR - 2), (0, OPENING)])
    return inner


def lane(m, far=False):
    """The dark wall of glass along the lane."""
    band(m, STONE, LANE, [(0, DEPTH), (0, 12.9)])
    band(m, GLASS, LANE, [(0, 12.9), (0, 27.2)])
    band(m, METAL, LANE, [(0, 27.2), (.12, 27.22), (.12, ATTIC), (-.4, ATTIC), (-.4, FLAT - .1)])
    if far:
        return
    f = Slant(m, *LANE)
    n = round(f.size / 1.9)
    for k in range(n + 1):
        x = np.clip(f.size * k / n, .06, f.size - .06)
        f.box(METAL, x - .06, x + .06, 12.9, 27.2, 0, .12, (0, 1, 4))
    for z in (13, 15.6, 18.2, 20.8, 23.4, 26):
        f.box(METAL, 0, f.size, z - .06, z + .06, 0, .08, (3, 4, 5))


def link(m, far=False):
    """The round room on the way to the old building. People walk below it."""
    c, r = LINK
    ring = s.Point(c).buffer(r, quad_segs=4 if far else 8).intersection(s.box(-79.05, 30, -68.35, 60))
    points = np.asarray(s.geometry.polygon.orient(ring).exterior.coords)[:-1].tolist()
    if far:
        band(m, STONE, points, [(0, LINK_FOOT), (0, LINK_TOP)], True)
        flat(m, METAL, ring, LINK_TOP)
    else:
        band(m, STONE, points, [(0, LINK_FOOT), (0, 25.6), (.1, 25.65), (.1, 25.9), (0, 25.95), (0, 27), (.35, 27.2), (.35, 27.5), (0, 27.6), (0, LINK_TOP), (-.4, LINK_TOP), (-.4, 28)], True)
        flat(m, METAL, ring.buffer(-.4), 28)
    flat(m, STONE, ring, LINK_FOOT, False)


def tops(m, far=False):
    """The roofs, all from the survey: a dark metal storey with windows, long roofs of green glass and a higher block."""
    plan = s.Polygon([*FOLDS, LANE[1], *BACK]).buffer(0)
    flat(m, METAL, plan.buffer(-.4, join_style="mitre"), FLAT - .05)
    storey = [(-113, -1.5), (-94, 1.5), (-90, 5.5), (-87.6, 11), (-86.6, 26), (-87.6, 44.5), (-116.5, 44.5), (-116.5, 18)]
    band(m, METAL, storey, [(0, FLAT - .1), (0, 30.7)], True)
    flat(m, METAL, s.Polygon(storey), 30.7)
    if not far:
        for a, b in zip(storey[:5], storey[1:6]):       # its windows
            f = Slant(m, a, b)
            n = max(1, round(f.size / 1.9))
            for k in range(n):
                x0, x1 = f.size * k / n + .12, f.size * (k + 1) / n - .12
                f.relief(TEAL, s.box(x0, 28.7, x1, 30.3), .03, .03, "none")
                f.box(METAL, x0, x1, 29.45, 29.55, 0, .08, (3, 4, 5))
    for s0, s1, v0, v1, foot, ridge in ((-100, -92.6, 3, 28, 30.7, 33.4), (-111.5, -101.5, .5, 27, 30.7, 32.7), (-104, -96, 28, 44, 30.7, 33.3), (-94.5, -89, 29, 44, 30.7, 31.9)):
        w = .5
        a = (s0 + s1) / 2
        r0, r1 = [(s0, v0), (s1, v0), (s1, v1), (s0, v1)], [(a - w, v0 + 2.6), (a + w, v0 + 2.6), (a + w, v1 - 2.6), (a - w, v1 - 2.6)]
        for i, look in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
            j = (i + 1) % 4
            quad(m, TEAL, at(*r0[i], foot), at(*r0[j], foot), at(*r1[j], ridge), at(*r1[i], ridge), way(*look, 1))
            if far:
                continue
            n = max(2, round(np.linalg.norm(np.subtract(r0[j], r0[i])) / 1.8))
            for k in range(n + 1):
                e = k / n
                p, t = (at(*(np.array(x[i]) * (1 - e) + np.array(x[j]) * e), z) + way(0, 0, .05) for x, z in ((r0, foot), (r1, ridge)))
                out = np.cross(t - p, way(*np.subtract(r0[j], r0[i])))
                tape(m, METAL, p, t, .14, out * np.sign(out[1]) / np.linalg.norm(out))
        flat(m, METAL, s.Polygon(r1), ridge)
    block = [(-119.9, 47.3), (-111.28, 51.32), (-100.64, 52.48), (-98.09, 49.73), (-93.19, 50.36), (-90.26, 45.43), (-79.15, 45.8), (-79.14, 56.44), (-80.09, 56.52), (-80.13, 59.92), (-111.81, 57.75), (-120.3, 57.16)]
    block = block[1:-1]
    band(m, BRICK, block, [(0, FLAT - .1), (0, 36.4), (-.35, 36.4), (-.35, 36)] if not far else [(0, FLAT - .1), (0, 36.4)], True)
    flat(m, METAL, s.Polygon(block).buffer(-.35 if not far else 0, join_style="mitre"), 36 if not far else 36.4)


def model(far=False):
    m = Model(MATERIALS)
    front(m, far)
    porch(m)
    lane(m, far)
    link(m, far)
    band(m, BRICK, [LANE[1], *BACK], [(0, DEPTH), (0, ATTIC), (-.4, ATTIC), (-.4, FLAT - .1)])
    if not far:
        band(m, STONE, [LANE[1], *BACK], [(0, 14.6), (.12, 14.65), (.12, 14.9), (0, 14.95)])
        band(m, STONE, [LANE[1], *BACK], [(0, 26.6), (.2, 26.7), (.2, 27), (0, 27.05)])
    tops(m, far)
    return m


here = Path(__file__)
model().save(here.with_suffix(".glb"))
model(True).save(here.with_name(here.stem + "-far.glb"))
