"""The main building of Birkbeck on Torrington Square: brown brick by Charles Holden from the 1930s to 1951, with the high glass front of the
library of 2003 before it.

u goes along the square from left to right, v goes into the building towards Malet Street and z is above sea level, all in metres. OSM gives
the plan, the survey the roofs. A photo from the square, measured with the plan, gives the glass front, the bays and the storeys. The side
on Malet Street and the left end are on no photo, so their windows are guessed from the front."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 26.63, 22.6
BRICK, STONE, GLASS, GREEN, STEEL, WOOD, ROOF = "brick", "stone", "glass", "glass:green", "steel", "wood", "roof"
LOOKS = {BRICK: (0x76645A, 0, .9), STONE: (0xCECBC2, 0, .85), GLASS: (0x3B464C, .1, .2), GREEN: (0x4F9C92, .1, .2), STEEL: (0x43494F, .2, .6),
         WOOD: (0x8C7862, 0, .8), ROOF: (0x65676A, 0, .9)}
LONG, WING, BACK, REAR = 75.05, 23.45, 17.73, 29.52   # the length, where the part towards Malet Street begins, and the two back walls
PARAPET, TERRACE, EAVE = 45.2, 44.3, 53.0
ROWS = ((27.6, 30.1, 4), (31.9, 35.3, 5), (37.0, 39.5, 4), (41.4, 43.7, 3))
OUT = -3.05                                  # the front of the glass
DOOR, GLAZED = (33.7, 42.6), (42.6, 66.52)   # the entrance between its brick piers, and the long glass front


class College(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (529849.18, 181963.86), (529830.43, 181990.34), LEVEL)
        self.near = near

    def pane(self, w, c, half, z0, z1, d=0, cols=3, rows=4):
        """A window with a white frame and bars."""
        w.box(STONE, c - half, c + half, z0, z1, d, d + .05, (0, 1))
        x, z = np.linspace(c - half + .07, c + half - .07, cols + 1), np.linspace(z0 + .07, z1 - .07, rows + 1)
        for a, b in zip(x, x[1:]):
            for e, f in zip(z, z[1:]):
                w.relief(GLASS, s.box(a + .03, e + .03, b - .03, f - .03), d + .07, d + .07, "none")

    def rows(self, w, cs, rows=ROWS, half=.78):
        for z0, z1, n in rows:
            if self.near:
                for c in cs:
                    self.pane(w, c, half, z0, z1, 0, 3, n)
            else:
                w.relief(GLASS, s.box(cs[0] - half, z0 + .6, cs[-1] + half, z1 - .5), .05, .05, "none")


def even(long, n, side=2.4):
    return list(np.linspace(side, long - side, n))


def brick(m):
    ring = [(0, 0), (LONG, .39), (LONG, REAR), (WING, REAR), (WING, BACK), (0, BACK)]
    m.sweep(BRICK, ring, [(0, FOOT), (0, PARAPET)], True)
    m.flat(ROOF, s.Polygon(ring), TERRACE if m.near else PARAPET - .1)
    if m.near:
        m.sweep(STONE, ring, [(-.02, PARAPET - .1), (.1, PARAPET - .1), (.1, PARAPET + .05), (-.35, PARAPET + .05), (-.35, TERRACE)], True)
        for z0, z1, d in ((30.7, 31.25, .05), (31.55, 31.75, .1), (44.0, 44.55, .06)):
            m.sweep(STONE, ring, [(-.02, z0), (d, z0), (d, z1), (-.02, z1)], True)
        m.sweep(STEEL, ring, [(-.55, 46.1), (-.45, 46.1), (-.45, 46.2), (-.55, 46.2), (-.55, 46.1)], True)   # the railing of the terrace
    else:
        for z0, z1 in ((30.7, 31.25), (44.0, 44.55)):
            m.sweep(STONE, ring, [(.03, z0), (.03, z1)], True)
    front = m.front((0, 0), (LONG, .2), (30, 9))
    m.rows(front, [3.1 + 3.02 * k for k in range(10)])
    m.rows(front, [68.05, 70.5, 72.95])
    for a, b, n, inside in (((LONG, .39), (LONG, REAR), 8, (50, 9)), ((LONG, REAR), (WING, REAR), 16, (50, 20)), ((WING, REAR), (WING, BACK), 3, (50, 24)), ((WING, BACK), (0, BACK), 7, (10, 9)), ((0, BACK), (0, 0), 5, (10, 9))):
        w = m.front(a, b, inside)
        m.rows(w, even(w.length, n))
    if m.near:                               # rain pipes
        for u in (10.9, 25.9):
            front.box(STEEL, u - .08, u + .08, FOOT, 44.0, 0, .16, (0, 1))


def attic(m):
    """The storey on top, which stands back behind a terrace, under a thin roof that reaches far out."""
    ring = [(.6, 2.4), (72.6, 2.4), (72.6, 27.0), (25.8, 27.0), (25.8, 15.4), (.6, 15.4)]
    m.sweep(BRICK, ring, [(0, 44.2), (0, 52.75)], True)
    roof = s.Polygon(ring).buffer(1.25, join_style="mitre")
    outline = np.asarray(s.geometry.polygon.orient(roof).exterior.coords)[:-1]
    m.sweep(STEEL if m.near else WOOD, outline, [(0, EAVE - .1), (0, EAVE + .1)], True)
    m.flat(ROOF, roof, EAVE + .1)
    m.flat(WOOD, roof.difference(s.Polygon(ring).buffer(-.1)), EAVE - .1, False)
    if m.near:
        m.sweep(STONE, ring, [(-.02, 51.75), (.06, 51.75), (.06, 52.2), (-.02, 52.2)], True)
        m.sweep(GLASS, ring, [(.0, 52.72), (.0, 52.95)], True)
    high, low = ((49.2, 51.2, 3),), ((46.6, 47.5, 1),)
    for a, b, inside in (((.6, 2.4), (33, 2.4), (20, 9)), ((66.8, 2.4), (72.6, 2.4), (50, 9)), ((72.6, 2.4), (72.6, 27), (50, 9)), ((72.6, 27), (25.8, 27), (50, 20)), ((25.8, 15.4), (.6, 15.4), (10, 9)), ((.6, 15.4), (.6, 2.4), (10, 9))):
        w = m.front(a, b, inside)
        n = max(2, round(w.length / 3.05)) if w.length > 7 else 1
        cs = even(w.length, n, 2.0) if n > 1 else [w.length / 2]
        m.rows(w, cs, high, .7)
        if m.near:
            m.rows(w, cs, low, .7)
    m.block(ROOF, s.box(24.5, 7.5, 66, 16), EAVE, 55.7)
    m.block(ROOF, s.box(34, 16, 66, 21.8), EAVE, 55.2)


def fins(m, w, a, b, floors, pitch, d=.35):
    """Upright sheets of glass before the front."""
    n = round((b - a) / pitch)
    for z0, z1 in floors:
        for k in range(n + 1):
            x = a + .25 + k * (b - a - .5) / n
            w.box(GREEN, x - .05, x + .05, z0 + .1, z1 - .1, 0, d, (0, 1, 4))


def library(m):
    """The glass front: four storeys, then two more that stand a little back, over a ground floor with stone piers."""
    a, b = GLAZED
    floors = ((31.0, 33.55), (34.15, 37.0), (37.6, 40.3), (40.9, 43.75))
    path = [(a, OUT), (b, OUT), (b, .5)]
    top = [(a, OUT + .75), (b - .55, OUT + .75), (b - .55, 2.5)]
    if m.near:
        for z0, z1 in floors:
            m.sweep(GREEN, path, [(0, z0), (0, z1)])
        for z0, z1 in ((30.35, 31.0), (33.55, 34.15), (37.0, 37.6), (40.3, 40.9)):
            m.sweep(STEEL, path, [(-.1, z0), (.08, z0), (.08, z1), (-.1, z1)])
            if z0 > 31:                      # a thin shelf over each storey
                m.sweep(STEEL, [(a, OUT), (b, OUT)], [(0, z0 - .12), (.62, z0 - .12), (.62, z0 - .02), (0, z0 - .02)], ends=False)
        m.sweep(STONE, path, [(-.1, 43.75), (.15, 43.75), (.15, 44.25), (-1.0, 44.35)])
        m.sweep(GREEN, top, [(0, 44.3), (0, 50.2)])
        m.sweep(STONE, top, [(-.1, 50.2), (.15, 50.2), (.15, 50.6), (-1.0, 50.7)])
        f = m.front(path[0], path[1], (50, 5))
        fins(m, f, 0, b - a, floors, 1.02)
        g = m.front(top[0], top[1], (50, 5))
        for w, n in ((g, 15), (m.front(top[1], top[2], (50, 0)), 3)):
            for k in range(n + 1):
                x = min(max(k * w.length / n, .05), w.length - .05)
                w.box(STEEL, x - .05, x + .05, 44.3, 50.2, 0, .1, (0, 1, 4))
            w.box(STEEL, 0, w.length, 47.2, 47.32, 0, .1, (4,))
        side = m.front(path[1], path[2], (50, 0))
        for x in (1.2, 2.4):
            side.box(STEEL, x - .05, x + .05, 31, 43.75, 0, .08, (0, 1, 4))
    else:
        for name, z0, z1 in ((STEEL, 30.35, 31.0), (GREEN, 31.0, 33.55), (STEEL, 33.55, 34.15), (GREEN, 34.15, 37.0), (STEEL, 37.0, 37.6), (GREEN, 37.6, 40.3), (STEEL, 40.3, 40.9), (GREEN, 40.9, 43.75), (STONE, 43.75, 44.3)):
            m.sweep(name, path, [(0, z0), (0, z1)])
        for name, z0, z1 in ((GREEN, 44.3, 50.2), (STONE, 50.2, 50.7)):
            m.sweep(name, top, [(0, z0), (0, z1)])
    m.flat(ROOF, s.box(a, OUT, b, 1), 44.3)
    m.flat(ROOF, s.box(a, OUT + .75, b - .55, 3), 50.65)
    # The highest storey is a band of glass below the roof.
    high = [(a - 3.0, OUT + 1.6), (b - 1.4, OUT + 1.6), (b - 1.4, 2.5)]
    m.sweep(GREEN, high, [(0, 50.6), (0, EAVE - .1)])
    roof = s.box(DOOR[0] + 2.6, OUT - .1, b + .4, 1.4)
    m.flat(ROOF, roof, EAVE + .08)
    m.flat(WOOD, roof, EAVE - .12, False)
    m.sweep(STEEL if m.near else WOOD, [(DOOR[0] + 2.6, 1.4), (DOOR[0] + 2.6, OUT - .1), (b + .4, OUT - .1), (b + .4, 1.4)], [(0, EAVE - .12), (0, EAVE + .08)])
    if m.near:
        for u in np.arange(38, b, 1.55):     # the ribs of the wooden soffit
            m.box(STEEL, u - .06, OUT - .05, u + .06, 1.2, EAVE - .24, EAVE - .1, (1,))
    # The ground floor: glass between piers of stone, and a closed end.
    f = m.front((a, OUT), (b, OUT), (50, 5))
    long = b - a
    m.box(STONE, b - 6.4, OUT, b, .5, FOOT, 30.35, (0,))
    f.relief(GLASS, s.box(0, FOOT, long - 6.4, 30.35), -.7 if m.near else 0, -.7 if m.near else 0, "none")
    if m.near:
        m.flat(STEEL, s.box(a, OUT, b - 6.4, OUT + .7), 30.35, False)
        for x in (.3, 4.6, 8.9, 13.2, 17.3):
            f.box(STONE, x - .35, x + .35, FOOT, 30.35, -.75, 0, (0, 1))
        for x in np.arange(1.7, 17, 1.43):
            f.box(STEEL, x - .05, x + .05, FOOT, 30.35, -.7, -.6, (0, 1, 4))


def entrance(m):
    """A narrow glass bay between two brick piers, with the doors under a band of stone."""
    a, b = DOOR
    v = OUT - .35
    for u0, u1, top in ((a, a + 1.35, 51.6), (b - 1.3, b, 52.0)):
        m.box(BRICK, u0, v, u1, 2.6, FOOT, top, (0,))
        if m.near:
            m.box(STONE, u0 - .06, v - .06, u1 + .06, 2.6, top - .55, top - .15, ())
    p, q = a + 1.35, b - 1.3
    f = m.front((p, v + .55), (q, v + .55), (38, 5))
    long = q - p
    parts = ((GREEN, 31.2, 33.55), (STEEL, 33.55, 34.0), (GREEN, 34.0, 37.0), (STEEL, 37.0, 37.45), (GREEN, 37.45, 40.3), (STEEL, 40.3, 40.75), (GREEN, 40.75, 43.6), (STONE, 43.6, 44.4), (GREEN, 44.4, 50.6), (STONE, 50.6, 51.2))
    for name, z0, z1 in parts:
        f.relief(name, s.box(0, z0, long, z1), 0, .12 if name in (STEEL, STONE) and m.near else 0, "all" if m.near and name != GREEN else "none")
    m.flat(ROOF, s.box(p, v + .55, q, 2.6), 51.2)
    f.box(STONE, 0, long, 30.4, 31.2, 0, .6, () if m.near else (4,))
    f.relief(GLASS, s.box(0, FOOT, long, 30.4), .02, .02, "none")
    if m.near:
        for k in range(1, 4):
            f.box(STEEL, k * long / 4 - .05, k * long / 4 + .05, 31.2, 50.6, 0, .1, (0, 1, 4))
        f.box(STEEL, 0, long, 47.4, 47.52, 0, .1, (4,))
        for x in (.9, 2.1, 3.1, 4.1, 5.3):   # the doors
            f.box(STEEL, x - .06, x + .06, FOOT, 30.4, .02, .12, (0, 1, 4))
        f.box(STEEL, .9, 5.3, 29.2, 29.35, .02, .14, (4,))


HERE, POINT = Path(__file__).parent, (529815, 181988)
for near, end in ((True, ""), (False, "-far")):
    m = College(near)
    brick(m)
    attic(m)
    library(m)
    entrance(m)
    m.finish(HERE / f"birkbeck{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
