"""The Philips Building of SOAS, by Denys Lasdun from 1973, a square of concrete frames, and the brick College Buildings of 1938 to 1941 behind
it, by Charles Holden.

u goes along the north-west side of the Philips Building from west to north, v points away from the building there, so all of it has
negative v, and z is above sea level, all in metres. OSM gives the plan, the survey the roofs. A photo from Torrington Square, measured with
the plan, gives the storeys of the Philips Building. The windows of the brick building are measured in photos of its front and round end."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 24.66, 20.5
CONCRETE, BRICK, STONE, GLASS, RED, DARK, ROOF, BROWN = "concrete", "brick", "stone", "glass", "red", "dark", "roof", "concrete:brown"
SASH = STONE                                 # the white window frames share the colour of the stone, because eight materials are the limit
LOOKS = {CONCRETE: (0x9F9A90, 0, .95), BRICK: (0x877366, 0, .9), STONE: (0xCECBC2, 0, .85), GLASS: (0x3B464C, .1, .2), RED: (0x5E2A20, 0, .6),
         DARK: (0x27292B, 0, .6), ROOF: (0x65676A, 0, .9), BROWN: (0xA2917A, 0, .95)}
A, B, C, D = -6.0, 43.8, -53.8, -3.7         # the square of the upper storeys: u from A to B, v from C to D
TOP, UNDER, PITCH = 49.4, 37.1, 3.65         # its highest edge, its underside and the height of a storey
CORNER, GAP = 4.75, 1.3                      # the corner boxes, and the narrow gap beside each
BAYS = 7


class Soas(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (529852.9, 182070.54), (529883.26, 182092.1), LEVEL)
        self.near = near

    def edges(self, ring, closed=True):
        """The walls over the sides of a ring that runs anticlockwise."""
        ring = np.asarray(ring, float)
        for a, b in zip(ring, np.roll(ring, -1, 0)) if closed else zip(ring, ring[1:]):
            way = b - a
            yield self.front(a, b, (a + b) / 2 + np.array([-way[1], way[0]]))

    def pane(self, w, c, half, z0, z1, d=0, cols=3, rows=4):
        """A window with a white frame and bars. From afar only its glass."""
        if not self.near:
            w.relief(GLASS, s.box(c - half, z0, c + half, z1), d + .05, d + .05, "none")
            return
        w.box(SASH, c - half, c + half, z0, z1, d, d + .04, (0, 1))
        x, z = np.linspace(c - half + .07, c + half - .07, cols + 1), np.linspace(z0 + .07, z1 - .07, rows + 1)
        for a, b in zip(x, x[1:]):
            for e, f in zip(z, z[1:]):
                w.relief(GLASS, s.box(a + .03, e + .03, b - .03, f - .03), d + .06, d + .06, "none")


def square(d=0):
    """The outline of the upper storeys, moved in by d."""
    return [(A + d, C + d), (B - d, C + d), (B - d, D - d), (A + d, D - d)]


def upper(m):
    """The three storeys that stand out, with bands of concrete, a dark slot below each and windows between fins."""
    ring = square()
    tops = [TOP, TOP - 3.85, TOP - 3.85 - PITCH, TOP - 3.85 - 2 * PITCH]
    if m.near:
        m.sweep(GLASS, ring, [(-.45, UNDER), (-.45, TOP - .2)], True)
    else:
        for k in range(3):
            m.sweep(GLASS, ring, [(0, tops[k + 1]), (0, tops[k] - 1.35)], True)
    for k, z in enumerate(tops):
        low = UNDER if k == 3 else z - 1.35
        if not m.near:
            m.sweep(CONCRETE, ring, [(0, low), (0, z)], True)
            continue
        z -= .7 * (k == 0)                   # the highest band is lower between the corner boxes
        m.sweep(CONCRETE, ring, [(-.6, low), (0, low), (0, z), (-1.0, z)], True)
        if k < 3:
            m.sweep(DARK, ring, [(-.4, low - .35), (-.4, low)], True)
            m.sweep(CONCRETE, ring, [(-.6, low - 1.1), (-.06, low - 1.1), (-.06, low - .33), (-.4, low - .33)], True)
    inner = s.box(5.1, -42.0, 31.6, -15.6)
    m.flat(ROOF, s.Polygon(ring if not m.near else square(.95)).difference(inner), TOP - .06)
    # The yard in the middle, with a low roof of sloping lights.
    hole = np.asarray(s.geometry.polygon.orient(inner, -1).exterior.coords)[:-1]
    m.sweep(CONCRETE, hole, [(0, 44.3), (0, TOP - .06)], True)
    m.flat(ROOF, inner, 44.4)
    if m.near:
        for v in np.arange(-41.0, -17, 2.7):
            m.face(GLASS, [(6, v, 44.45), (31, v, 44.45), (31, v + .9, 45.6), (6, v + .9, 45.6)], (0, -1, 1))
            m.face(ROOF, [(6, v + .9, 45.6), (31, v + .9, 45.6), (31, v + 2.1, 44.45), (6, v + 2.1, 44.45)], (0, 1, 1))
    for w in m.edges(ring) if m.near else ():
        long = w.length
        bay = (long - 2 * (CORNER + GAP)) / BAYS
        joints = [CORNER, CORNER + GAP, *[CORNER + GAP + k * bay for k in range(1, BAYS)], long - CORNER - GAP, long - CORNER]
        for k in range(3):
            z0, z1 = tops[k + 1], tops[k] - 2.4
            for x in joints:
                w.box(CONCRETE, x - .15, x + .15, z0, z1 + .1, -.5, -.02, (0, 1, 4))
            for a, b, n in [(0, CORNER, 4), (long - CORNER, long, 4), *[(CORNER + GAP + i * bay, CORNER + GAP + (i + 1) * bay, 4) for i in range(BAYS)]]:
                for i in range(1, n):
                    x = a + i * (b - a) / n
                    w.box(DARK, x - .05, x + .05, z0, z1, -.45, -.33, (0, 1, 4))
                w.box(DARK, a + .15, b - .15, z1 - .1, z1 + .02, -.45, -.3, (4,))
            for a, b in ((CORNER, CORNER + GAP), (long - CORNER - GAP, long - CORNER)):
                w.relief(DARK, s.box(a + .15, z0, b - .15, z1 + .05), -.42, -.42, "none")
        w.box(CONCRETE, 0, CORNER, TOP - .75, TOP, -1.0, 0)
        w.box(CONCRETE, long - CORNER, long, TOP - .75, TOP, -1.0, 0)
        for i in range(BAYS):                # slanting lights behind the lower edge, between fins of concrete
            a = CORNER + GAP + i * bay
            w.box(DARK, a - .1, a + bay + .1, TOP - .75, TOP - .2, -1.6, -.75, (0, 1, 4))
            w.box(CONCRETE, a - .1, a + bay + .1, TOP - .2, TOP + .02, -1.7, -.6)
        for x in joints[1:-1]:
            w.relief(CONCRETE, s.box(x - .14, TOP - .75, x + .14, TOP + .1), -1.7, -.35)


def lower(m):
    """What stands below the upper storeys: walls set back, deep notches at the corners and piers beside them."""
    cut = lambda u, v: s.box(min(u, u + (CORNER if u < 20 else -CORNER)), min(v, v + (CORNER if v < -20 else -CORNER)),
                             max(u, u + (CORNER if u < 20 else -CORNER)), max(v, v + (CORNER if v < -20 else -CORNER)))
    corners = [cut(u, v) for u in (A, B) for v in (C, D)]
    piers = [s.box(a, C, a + GAP, D) for a in (A + CORNER, B - CORNER - GAP)] + [s.box(A, a, B, a + GAP) for a in (C + CORNER, D - CORNER - GAP)]
    shape = s.union_all([s.Polygon(square(2.2)), *piers]).difference(s.union_all(corners))
    shape = s.geometry.polygon.orient(shape.buffer(0).simplify(.001))
    m.sides(CONCRETE, shape, FOOT, UNDER)
    m.flat(CONCRETE, s.Polygon(square()).difference(shape), UNDER, False)
    if m.near:
        for u, x in ((A + CORNER, 1), (B - CORNER, -1)):     # a dark slot in the inner corner of each notch
            for v, y in ((C + CORNER, 1), (D - CORNER, -1)):
                f = m.front((u, v - y * .02), (u, v - y * 1.0), (20, v - y * .5))
                f.relief(DARK, s.box(0, 22.5, .55, UNDER), .03, .03, "none")
                f = m.front((u - x * .02, v), (u - x * 1.0, v), (u - x * .5, -25))
                f.relief(DARK, s.box(0, 22.5, .55, UNDER), .03, .03, "none")
                for a, b in (((u, v), (u, v - y * CORNER)), ((u, v), (u - x * CORNER, v))):
                    f = m.front(a, b, (20, -28))
                    for z in (29.6, 33.4):   # joints
                        f.relief(DARK, s.box(.55, z, CORNER, z + .06), .02, .02, "none")
                    f.relief(DARK, s.box(2.5, 22, 2.56, UNDER), .02, .02, "none")
    # Two storeys of deep bays on the sides without a glass wing.
    for a, b in (((A + 2.2, D), (A + 2.2, C)), ((A, C + 2.2), (B, C + 2.2))):
        w = m.front(a, b, (20, -28))
        long = w.length
        bay = (long - 2 * (CORNER + GAP)) / BAYS
        lo, hi = CORNER + GAP, long - CORNER - GAP
        for z0, z1 in ((30.2, 32.7), (33.6, 36.7)):
            w.relief(GLASS, s.box(lo, z0, hi, z1), .04, .04, "none")
        w.box(CONCRETE, lo, hi, 32.8, 33.5, 0, 1.4, (4,))
        for k in range(1, BAYS) if m.near else ():
            x = lo + k * bay
            w.box(CONCRETE, x - .17, x + .17, 30.0, UNDER, 0, 1.9, (0, 1, 4))
            for i in (1, 2, 3):
                w.box(DARK, x - i * bay / 4 - .05, x - i * bay / 4 + .05, 30.2, 36.7, .04, .12, (0, 1, 4))


def glass_wing(m, a, b, deep):
    """A long glass box on a band of concrete, with a row of small windows below. a and b are the ends of its front."""
    f = m.front(a, b, (20, -28))
    long = f.length
    if not m.near:
        for name, z0, z1 in ((DARK, FOOT, 27.2), (CONCRETE, 27.2, 28.9), (GLASS, 28.9, 30.55), (CONCRETE, 30.55, 32.1), (GLASS, 32.1, 36.8)):
            f.box(name, 0, long, z0, z1, -deep, 0, (0, 1, 4))
        f.box(ROOF, 0, long, 36.7, 36.8, -deep, 0, (0, 4))
        return
    f.box(DARK, .8, long - .8, FOOT, 27.3, -deep, -.9, (0, 1, 4))
    f.box(CONCRETE, .15, long - .15, 27.2, 28.9, -deep, -.15, (4,))
    f.box(GLASS, .6, long - .6, 28.9, 30.55, -deep, -.6, (0, 1, 4))
    f.box(CONCRETE, 0, long, 30.55, 32.1, -deep, 0, (4,))
    f.box(GLASS, .25, long - .25, 32.1, 36.6, -deep, -.25, (0, 1, 4))
    f.box(DARK, .15, long - .15, 36.5, 36.8, -deep, -.15, (4,))
    f.box(ROOF, .4, long - .4, 36.8, 36.86, -deep, -.5, (0, 4))
    n = round(long / 1.24)
    for k in range(n + 1):
        x = .25 + k * (long - .5) / n
        wide = .12 if k % 3 == 0 else .05
        f.box(DARK, x - wide, x + wide, 32.1, 36.5, -.3, -.15 if k % 3 == 0 else -.19, (0, 1, 4))
        if k % 2 == 0 and 0 < k < n:
            f.box(CONCRETE, x - .14, x + .14, 28.9, 30.55, -.6, -.2, (0, 1, 4))
    f.box(DARK, .25, long - .25, 34.35, 34.45, -.25, -.19, (4,))
    for x, side in ((.25, -1), (long - .25, 1)):             # the ends
        g = m.front(f.a + f.along * x - f.out * .25, f.a + f.along * x - f.out * deep, f.a + f.along * long / 2 - f.out * deep / 2)
        for k in range(4):
            y = k * g.length / 3
            g.box(DARK, max(0, y - .07), min(g.length, y + .07), 32.1, 36.5, 0, .08, (0, 1, 4))
        g.box(DARK, 0, g.length, 34.35, 34.45, 0, .06, (4,))


def strip(m, a, b):
    """A low storey in front of the deep bays, with a terrace on top."""
    f = m.front(a, b, (20, -28))
    long, deep = f.length, 4.4
    f.box(CONCRETE, 0, long, FOOT, 27.0, -deep, 0, (0, 4))
    if m.near:
        f.box(GLASS, .3, long - .3, 27.0, 28.8, -deep, -.35, (0, 1, 4))
        n = round(long / 2.7)
        for k in range(n + 1):
            x = .2 + k * (long - .4) / n
            f.box(CONCRETE, x - .2, x + .2, 27.0, 28.8, -deep if k in (0, n) else -.4, -.05, (0, 1, 4))
    else:
        f.box(GLASS, 0, long, 27.0, 28.8, -deep, 0, (0, 1, 4))
    f.box(CONCRETE, 0, long, 28.8, 30.4, -deep, 0, (1, 4))
    f.box(ROOF, .2, long - .2, 29.5, 30.41, -deep, -.2, (0, 4))


def towers(m):
    """The lift and water towers on the roof."""
    for u0, v0, u1, v1, top in ((.5, -46.6, 5.95, -43.2, 64.5), (.6, -50.6, 5.95, -46.6, 59.4), (.5, -43.2, 5.2, -41.3, 49.9), (.5, -15.6, 5.3, -10.3, 54.8),
                                (.5, -21.2, 5.05, -16.0, 52.5), (32.2, -47.2, 37.7, -42.0, 54.8), (26.5, -47.5, 31.2, -42.0, 52.5)):
        m.box(BROWN, u0, v0, u1, v1, TOP - .1, top)


# The brick building. The front looks at the walk in the south-east, and the wing goes back on the left.
SILLS = ((28.1, 30.8, 4), (32.9, 36.1, 5), (38.0, 40.3, 4), (41.5, 43.3, 3))
ROUND, RADIUS = (28.8, -79.0), 5.85


def bend(m, r, start=-np.pi / 2, end=np.pi / 2):
    n = 12 if m.near else 4
    return [(ROUND[0] + r * np.cos(t), ROUND[1] + r * np.sin(t)) for t in np.linspace(start, end, n + 1)]


def college(m):
    ring = [(-25.35, -84.9), *bend(m, RADIUS), (-13.6, -73.0), (-13.7, -50.5), (-25.55, -50.5)]
    ring[-3] = (-13.6, ring[-4][1])
    m.sweep(BRICK, ring, [(0, FOOT), (0, 45.1)], True)
    m.flat(ROOF, s.Polygon(ring), 44.9)
    if m.near:
        m.sweep(BRICK, ring, [(0, 45.1), (-.35, 45.1), (-.35, 44.9)], True)
        for z0, z1, d in ((30.95, 31.5, .05), (32.5, 32.68, .1), (43.6, 44.2, .06), (45.0, 45.14, .06)):
            m.sweep(STONE, ring, [(-.02, z0), (d, z0), (d, z1), (-.02, z1)], True)
    else:
        for z0, z1 in ((30.95, 31.5), (43.6, 44.2)):
            m.sweep(STONE, ring, [(.03, z0), (.03, z1)], True)
    attic = [(-24.0, -83.2), (26.0, -83.2), *bend(m, 4.2), (26.0, -74.8), (-15.4, -74.8), (-15.7, -52.0), (-24.0, -52.0)]
    m.sweep(BRICK, attic, [(0, 44.8), (0, 46.9)], True)
    m.sweep(STONE if m.near else ROOF, attic, [(-.02, 46.8), (.25, 46.8), (.25, 47.0)], True)
    m.flat(ROOF, s.Polygon(attic).buffer(.25, join_style="mitre"), 47.0)
    # The attic of the round end is all glass under a thin roof.
    arc = bend(m, 4.24)
    m.sweep(GLASS, arc, [(0, 45.5), (0, 46.65)])
    if m.near:
        m.sweep(DARK, arc, [(0, 46.65), (.5, 46.75), (.5, 47.02), (0, 47.03)])
        for (u, v), t in zip(arc, np.linspace(-np.pi / 2, np.pi / 2, len(arc))):
            m.lathe(SASH, u + .02 * np.cos(t), v + .02 * np.sin(t), [(.07, 45.5), (.07, 46.7)], 4)
    for a, b, at in (((-25.35, -84.9), (ROUND[0], -84.85), None), ((ROUND[0] - .4, -73.15), (14.0, -73.15), 5), ((-13.6, -73), (-13.7, -50.5), 6), ((-13.7, -50.5), (-25.55, -50.5), 3), ((-25.55, -50.5), (-25.35, -84.9), 10)):
        w = m.front(a, b, (-20, -80) if a[0] < -13.7 or b[0] < -13.7 else (a[0], -78) if a[1] == b[1] or at is None else (-20, -65))
        long = w.length
        cs = [.5 + 3.3 * k + 25.35 for k in range(-7, 9)] if at is None else [(k + .5) * long / at for k in range(at)]
        for n, (z0, z1, rows) in enumerate(SILLS):
            if not m.near:
                w.relief(GLASS, s.box(cs[0] - .8, z0 + .6, cs[-1] + .8, z1 - .5), .05, .05, "none")
                continue
            for c in cs:
                if at is None and n == 0 and abs(c - 25.85) < 5 or n == 0 and at is None and 45.4 < c < 53.6:
                    continue
                m.pane(w, c, .88, z0, z1, 0, 3, rows)
    for t in (-52, 0, 52) if m.near else ():
        g = np.radians(t)
        way = np.array([np.cos(g), np.sin(g)])
        side = np.array([-way[1], way[0]])
        p = np.array(ROUND) + RADIUS * way
        w = m.front(p - side * 1.2, p + side * 1.2, ROUND)
        for z0, z1, rows in SILLS:
            w.box(SASH, .2, 2.2, z0, z1, -.3, 0)
            m.pane(w, 1.2, 1.0, z0, z1, 0, 4, rows)
    attics = m.front((-24, -83.2), (26, -83.2), (0, -80))
    if m.near:
        for k in range(15):
            c = 1.9 + k * 3.3
            attics.relief(SASH, s.box(c - 1.25, 45.5, c + 1.25, 46.4), .03, .03, "none")
            for q in (-.6, .6):
                attics.relief(GLASS, s.box(c + q - .55, 45.57, c + q + .55, 46.33), .05, .05, "none")
    else:
        attics.relief(GLASS, s.box(1, 45.4, 49, 46.4), .05, .05, "none")
    # The higher and lower parts behind.
    m.block(BRICK, s.union(s.box(-2.8, -77.6, 8.5, -70.6), s.box(5.7, -79.2, 13.7, -74.9)), 44.8, 49.9, ROOF)
    m.block(BRICK, s.box(-2.9, -73.05, 11.4, -59.3), FOOT, 47.0, ROOF)
    m.block(STONE, s.box(11.4, -70.5, 22.2, -59.3), FOOT, 43.2, ROOF)
    m.block(BRICK, s.box(1.5, -59.4, 4.8, C - .1), FOOT, 45.7, ROOF)
    m.block(GLASS, s.Polygon([(-13.7, -62.4), (-2.9, -62.4), (-2.9, -59.4), (1.5, -59.4), (1.5, C + 1), (-5.8, C + 1), (-5.8, -51.0), (-13.7, -51.0)]), FOOT, 34.8, GLASS)
    m.block(BRICK, s.box(-13.65, -73.0, -2.9, -62.4), FOOT, 32.7, ROOF)
    m.block(BRICK, s.box(19.6, -89.3, 28.5, -84.8), FOOT, 31.3, ROOF)
    if m.near:
        m.sweep(STONE, [(19.6, -84.8), (19.6, -89.3), (28.5, -89.3), (28.5, -84.8)], [(0, 30.3), (.05, 30.3), (.05, 30.8), (0, 30.8)])
        for a, b, floors, n in (((22.2, -70.5), (22.2, -59.3), SILLS[1:3], 4), ((22.2, -59.3), (11.4, -59.3), SILLS[1:3], 4), ((11.4, -59.3), (4.8, -59.3), SILLS[1:], 2)):
            w = m.front(a, b, (10, -66))
            for z0, z1, rows in floors:
                for k in range(n):
                    m.pane(w, (k + .5) * w.length / n, .8, z0, z1, 0, 3, rows)
        w = m.front((-13.7, -51.0), (-13.7, -62.4), (0, -58))
        for k in range(10):
            w.box(DARK, k * w.length / 9 - .06, k * w.length / 9 + .06, FOOT, 34.8, 0, .08, (0, 1, 4))
        for z in (28, 31, 34.5):
            w.box(DARK, 0, w.length, z, z + .15, 0, .1, (4,))


def entrance(m):
    """Three doors in a frame of stone at the top of eight steps."""
    w = m.front((-25.35, -84.9), (ROUND[0], -84.85), (0, -80))
    x, floor = 25.85, 27.3
    w.relief(STONE, s.box(x - 5.5, FOOT, x + 5.5, 31.5), 0, .1)
    for q in (-3.3, 3.3):
        w.relief(RED, s.box(x + q - .95, floor, x + q + .95, 30.85), .12, .12, "none")
    w.relief(RED, s.box(x - 1.25, floor, x + 1.25, 30.95), .13, .13, "none")
    if m.near:
        w.relief(STONE, s.box(x - 1.95, floor, x + 1.95, 31.75).difference(s.box(x - 1.25, floor - 1, x + 1.25, 30.95)), .1, .35)
        for q in (-3.3, 3.3):
            w.relief(STONE, s.box(x + q - 1.15, floor, x + q + 1.15, 31.05).difference(s.box(x + q - .95, floor - 1, x + q + .95, 30.85)), .1, .2)
        for q in (-.47, .47):                # the left door is shut, with panels
            for k in range(7):
                w.box(RED, x - 3.3 + q - .37, x - 3.3 + q + .37, floor + .32 + k * .45, floor + .69 + k * .45, .12, .16)
            w.box(RED, x - 3.3 + q - .46, x - 3.3 + q + .46, floor + .05, floor + .22, .12, .15)
        for c, half, top in ((0, 1.05, 30.75), (3.3, .8, 30.7)):   # the other two stand open
            w.relief(DARK, s.box(x + c - half, floor, x + c + half, top), .15, .15, "none")
            for a, b in ((-half + .1, -.05), (.05, half - .1)):
                w.relief(GLASS, s.box(x + c + a, floor + .1, x + c + b, 30.1), .17, .17, "none")
            w.box(RED, x + c + half - .22, x + c + half, floor, top, .15, .24)
        w.relief(STONE, s.box(x - 6.4, 31.95, x + 6.4, 32.5), 0, .08)
        w.box(STONE, x - 1.75, x + 1.75, 37.0, 37.6, 0, .18)     # the arms, without the picture
        w.box(STONE, x - 1.1, x + 1.1, 36.85, 37.85, 0, .3)
        w.relief(STONE, s.Polygon([(x - .6, 37.75), (x - .6, 37.35), (x, 36.95), (x + .6, 37.35), (x + .6, 37.75)]), .3, .4)
    a, b = -3.8, 5.3
    out, top = -90.7, -88.0
    if m.near:
        for k in range(8):                   # the steps
            m.box(STONE, a, out + k * .34, b, -84.8, FOOT, 25.95 + (k + 1) * (floor - 25.95) / 8, (0,))
        for u in (a - .25, b + .25):         # low walls beside them with a rail
            m.box(BRICK, u - .25, out + .5, u + .25, -84.8, FOOT, 27.75)
            m.box(STONE, u - .3, out + .45, u + .3, -84.8, 27.75, 27.9)
            for v in (-90.0, -88.6, -87.2, -85.8):
                m.box(DARK, u - .05, v - .05, u + .05, v + .05, 27.9, 28.7, (0, 1))
            m.box(DARK, u - .05, -90.05, u + .05, -85.0, 28.7, 28.8)
    else:
        m.face(STONE, [(a, out, 25.75), (b, out, 25.75), (b, top, floor), (a, top, floor)], (0, -1, 2))
        m.flat(STONE, s.box(a, top, b, -84.8), floor)
        for u in (a - .25, b + .25):
            m.box(BRICK, u - .25, out + .5, u + .25, -84.8, FOOT, 28.6)


HERE, POINT = Path(__file__).parent, (529893, 182043)
for near, end in ((True, ""), (False, "-far")):
    m = Soas(near)
    upper(m)
    lower(m)
    glass_wing(m, (37.2, 0), (0, 0), 3.8)
    glass_wing(m, (48.65, -48.6), (48.65, -10.0), 4.95)
    strip(m, (-8.1, -10.2), (-8.1, -41.3))
    strip(m, (9.6, -56.1), (37.9, -56.1))
    towers(m)
    college(m)
    entrance(m)
    m.finish(HERE / f"soas{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
