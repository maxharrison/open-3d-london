"""The President Hotel on Russell Square, next to the Imperial Hotel: a front with rows of small bays, a storey of brick above the cornice
and a steep roof with dormers. It goes round a yard.

u goes along Russell Square from left to right, v goes into the building and z is above sea level, all in metres. OSM gives the plan and the
survey the roofs. Trees hide most of the front in every photo. One photo shows its right end, and the rest repeats that. The side on
Guilford Street and the yard are guessed."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 24.44, 21.2
CREAM, BRICK, SASH, GLASS, SLATE, STONE, DARK = "render", "brick", "sash", "glass", "slate", "stone", "dark"
LOOKS = {CREAM: (0xC9C0AC, 0, .85), BRICK: (0x9A8262, 0, .9), SASH: (0xD6D4CC, 0, .7), GLASS: (0x3B464C, .1, .2), SLATE: (0x4F4A48, 0, .8),
         STONE: (0xC4BDAE, 0, .85), DARK: (0x2C2C2E, 0, .7)}
CORNICE, ATTIC, EAVE, TOP = 45.7, 46.0, 48.2, 50.1
FLOORS = tuple((z - .72, z + .72) for z in (29.5, 32.45, 35.4, 38.3, 41.2, 44.0))
UPPER = (46.45, 47.75)
SHOP = 28.2
WALL, TIP = 1.9, 1.25                        # the front wall and the bays
# The plan: the line on the streets first, then the back and the yard.
OUTER = [(33.4, WALL), (.75, WALL), (5.6, 39.6), (6.4, 46.2), (19.2, 91.1)]
INNER = [(32.9, 87.2), (28.9, 71.8), (22.0, 51.8), (34.5, 48.4), (31.9, 36.0), (19.4, 37.3), (16.9, 14.0), (33.4, 13.4)]


class Hotel(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (530195.6, 182025.8), (530247.07, 181962.9), LEVEL)
        self.near = near

    def pane(self, w, c, half, z0, z1, d=0, parts=2):
        """A white window with small lights at the bottom."""
        if not self.near:
            w.relief(GLASS, s.box(c - half, z0, c + half, z1), d + .05, d + .05, "none")
            return
        w.relief(SASH, s.box(c - half, z0, c + half, z1), d + .03, d + .03, "none")
        step = 2 * half / parts
        for k in range(parts):
            x = c - half + k * step
            for a, b in ((z0 + .06, z0 + .36), (z0 + .42, z1 - .06)):
                w.relief(GLASS, s.box(x + .04, a, x + step - .04, b), d + .05, d + .05, "none")

    def rows(self, w, cs, floors, half=.7):
        for z0, z1 in floors:
            if not self.near:
                w.relief(GLASS, s.box(cs[0] - half, z0 + .35, cs[-1] + half, z1 - .3), .05, .05, "none")
                continue
            for c in cs:
                self.pane(w, c, half, z0, z1)


def walls(m):
    plan = s.geometry.polygon.orient(s.Polygon([*OUTER, *INNER]))
    m.sides(BRICK, plan, FOOT, CORNICE)
    # Above the cornice, all outer walls stand back, and the roof is steep and then flat.
    back = plan.buffer(-.45, join_style="mitre")
    m.flat(STONE, plan, CORNICE)
    m.sides(BRICK, back, CORNICE - .1, EAVE)
    ring = np.asarray(s.geometry.polygon.orient(back).exterior.coords)[:-1]
    m.sweep(SLATE, ring, [(0, EAVE), (-1.1, TOP)], True)
    m.flat(SLATE, back.buffer(-1.1, join_style="mitre"), TOP)
    line = np.array(OUTER[::-1])             # with the building on the left
    if m.near:
        m.sweep(STONE, line, [(0, CORNICE - .4), (.2, CORNICE - .3), (.2, CORNICE - .1), (.4, CORNICE), (.4, CORNICE + .12), (0, CORNICE + .13)])
        m.sweep(STONE, line, [(-.45, EAVE - .25), (-.2, EAVE - .15), (-.2, EAVE + .05), (-.45, EAVE + .06)])
        m.sweep(STONE, line, [(0, SHOP - .1), (.15, SHOP), (.15, SHOP + .25), (0, SHOP + .3)])
    else:
        m.sweep(STONE, line, [(0, CORNICE - .4), (.35, CORNICE), (0, CORNICE + .1)])
    m.block(BRICK, s.Polygon([(29.1, 73), (41.9, 72.6), (45.2, 83.9), (32.8, 87.2)]), FOOT, 45.9, SLATE)      # the lower arm at the back
    m.block(BRICK, s.Polygon([(28.9, 72.9), (41.8, 72.5), (40.7, 68.4), (28.8, 71.8)]), FOOT, 28.6, SLATE)
    m.block(BRICK, s.Polygon([(19.2, 35.4), (31.2, 32.8), (31.9, 36.1), (19.4, 37.4)]), FOOT, 28.8, SLATE)
    middle = {0: (20, 7), 1: (10, 20), 2: (12, 43), 3: (20, 70)}
    for k, (b, a) in enumerate(zip(OUTER, OUTER[1:])):
        w = m.front(a, b, middle[k])
        long = w.length
        shops(m, w, long)
        n = max(1, round((long - 1.2) / 3.2))
        cs = [.6 + (j + .5) * (long - 1.2) / n for j in range(n)]
        if k:
            m.rows(w, cs, FLOORS)
        else:
            front(m, w)
        up = m.front(np.array(a) - np.array(w.out) * .45, np.array(b) - np.array(w.out) * .45, middle[k])
        m.rows(up, cs, (UPPER,), .62)
        for c in cs if m.near else cs[::2]:
            dormer(m, up, c)
    for a, b in zip([OUTER[-1], *INNER], INNER):
        a, b = np.array(a, float), np.array(b, float)
        way = (b - a) / np.linalg.norm(b - a)
        # The building lies on the right when the line goes from the street round the yard.
        probe = (a + b) / 2 + .3 * np.array([way[1], -way[0]])
        w = m.front(a, b, probe if plan.contains(s.Point(probe)) else (a + b) / 2 - .3 * np.array([way[1], -way[0]]))
        if a[0] > 32 and b[0] > 32 and max(a[1], b[1]) < 14:
            continue
        if a[1] > 83 and b[1] < 73:
            continue
        n = max(1, round((w.length - 1) / 3.6))
        m.rows(w, [.5 + (j + .5) * (w.length - 1) / n for j in range(n)], (*FLOORS, UPPER) if m.near else FLOORS[::2], .6)


def shops(m, w, long):
    """The ground floor: dark shop windows between stone piers."""
    n = max(1, round(long / 3.4))
    if not m.near:
        w.relief(DARK, s.box(.5, 25, long - .5, SHOP - .4), .05, .05, "none")
        return
    w.relief(STONE, s.box(0, FOOT, long, SHOP), .02, .02, "none")
    for k in range(n):
        x = k * long / n
        w.relief(DARK, s.box(x + .3, 24.6, x + long / n - .3, 27.6), .04, .04, "none")
        w.relief(GLASS, s.box(x + .42, 25.1, x + long / n - .42, 27.45), .06, .06, "none")


def front(m, w):
    """The bays on the square. The last window on each side has no bay."""
    pitch, count = 3.2, 9
    first = w.length - 4.8 - (count - 1) * pitch     # the middle of the first bay, counted from the corner
    a, b = first - pitch / 2, first + (count - .5) * pitch
    w.relief(CREAM, s.box(a, SHOP + .2, b, CORNICE - .3), .04, .04, "none")
    if first - pitch > .8:
        m.rows(w, [first - pitch], FLOORS, .6)
    m.rows(w, [w.length - 1.9], FLOORS, .65)
    if not m.near:
        for z0, z1 in FLOORS:
            w.relief(GLASS, s.box(a + .7, z0 + .3, b - .7, z1 - .25), .4, .4, "none")
        w.box(CREAM, a + .5, b - .5, SHOP + .5, CORNICE - .5, 0, .38, (3, 5))
        return
    for k in range(count):
        c = first + k * pitch
        ring = [(c - 1.2, 0), (c - .75, WALL - TIP), (c + .75, WALL - TIP), (c + 1.2, 0)]
        for (x0, d0), (x1, d1) in zip(ring, ring[1:]):
            p, q = (np.array(w.a) + x * w.along + d * w.out for x, d in ((x0, d0), (x1, d1)))
            f = m.front(p, q, np.array(w.a) + c * w.along - 3 * w.out)
            f.relief(CREAM, s.box(0, SHOP + .5, f.length, CORNICE - .45), 0, 0, "none")
            for z0, z1 in FLOORS:
                m.pane(f, f.length / 2, f.length / 2 - .04, z0, z1, 0, 2 if f.length > 1 else 1)
        top = [np.array(w.a) + x * w.along + d * w.out for x, d in ring]
        m.flat(CREAM, s.Polygon(top), CORNICE - .45)
        m.flat(CREAM, s.Polygon(top), SHOP + .5, False)


def dormer(m, w, c):
    """A white window that stands up from the steep roof."""
    w.box(SLATE, c - .75, c + .75, EAVE + .1, EAVE + 1.6, -1.6, -.15, (0,))
    f = m.front(np.array(w.a) - .15 * w.out, np.array(w.b) - .15 * w.out, np.array(w.a) - 9 * w.out + w.along)
    m.pane(f, c, .58, EAVE + .2, EAVE + 1.45)
    if m.near:
        w.box(STONE, c - .85, c + .85, EAVE + 1.6, EAVE + 1.72, -1.6, 0)


HERE, POINT = Path(__file__).parent, (530242, 182038)
for near, end in ((True, ""), (False, "-far")):
    m = Hotel(near)
    walls(m)
    m.finish(HERE / f"president-hotel{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
