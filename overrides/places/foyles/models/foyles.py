"""The bookshop at 107 Charing Cross Road, built in 1939 as Saint Martin's School of Art: a long brick front with wide steel windows,
a stone part at each end, a stone band over the shop windows, a long attic of steel and glass, and two floors set back on top.

OSM way/96237045 and its six parts give the plan, and the 1 m survey the height of each part. A camera fitted to a photo of the whole front from
2015 gives its windows, the stone parts, the attic and the shop, within about .3 m. A second photo, from Phoenix Street, checks the south end.
NOTES.md says what is guessed. The ground is 24.1 m above the sea."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

BRICK, STONE, FRAME, IRON = "brick", "stone", "frame", "iron"
MATERIALS = {BRICK: (0xA67262, 0, .9), STONE: (0xC2BBAB, 0, .85), "glass": (0x3D4A52, .15, .2), FRAME: (0xD2D3D0, 0, .6), IRON: (0x24272A, .1, .5),
             "panel": (0x737A7F, .1, .6), "lead": (0x74736F, 0, .9)}
FOOT = -3
O = np.array([529820-529860, 181110-181140])
at = lambda *q: np.array(q, float)+O
poly = lambda *qs: s.Polygon([at(*q) for q in qs])
S, N = at(53.33, 14.67), at(41.8, 56.75)                # the front in Charing Cross Road, from south to north
ALONG = (N-S)/np.linalg.norm(N-S)
IN = np.array([-ALONG[1], ALONG[0]])
# The parts of the plan
FRONT = poly((41.8, 56.75), (53.33, 14.67), (51.28, 14.35), (40.22, 55.7))
SECOND = poly((40.22, 55.7), (51.28, 14.35), (41.08, 11.57), (40.22, 15.07), (49.1, 17.5), (39.54, 52.74), (33.07, 50.92))
THIRD = poly((31.63, 47.17), (30.99, 49.53), (33.07, 50.92), (39.54, 52.74), (49.1, 17.5), (40.22, 15.07), (34.77, 35.36), (28.58, 33.68), (27.9, 33.49), (25.35, 42.86))
INNER = poly((25.35, 42.86), (27.9, 33.49), (28.58, 33.68), (34.14, 12.37), (25.59, 10.1), (21.72, 24.68), (20.75, 24.46), (17.29, 37.33))
WEST = poly((17.29, 37.33), (20.75, 24.46), (16.26, 23.47), (13.46, 34.69))
LOW = poly((13.46, 34.69), (16.26, 23.47), (20.75, 24.46), (21.72, 24.68), (25.59, 10.1), (34.14, 12.37), (28.58, 33.68), (34.77, 35.36), (40.22, 15.07), (41.08, 11.57), (15.48, 4.6), (8.52, 31.31))
FLOORS = ((5.6, 7.45), (9.1, 11.5), (12.75, 15.2))       # the three rows of windows in the brick
ATTIC, TOP, TOP2, TOP3 = 17.6, 21.15, 24.45, 27.65
MIDDLES = (2.2, 5.6, 9.0, 12.7, 15.9, 19.1, 22.4, 25.9, 29.4, 33.7, 37.3, 40.95)      # the windows from the south to the north
HALF = 1.27
DOOR = 20.75                                            # the middle of the entrance, under the pier with the flagpole


def solid(m, name, shape, lo, hi, top="lead"):
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .05:
            m.prism(name, list(part.exterior.coords)[:-1], lo, hi, top)


def steel(m, f, shape, d, far, cols=3, rows=4):
    """A steel window with a pale frame and thin bars."""
    if far:
        f.relief("glass", shape, .05, .05, "none")
    else:
        f.window(shape, d, cols, rows, .05, .1, wood=FRAME)


def road(m, far):
    f = Front(m, S, N, S+IN)
    w = f.width
    parts = ((.8, 10.4), (31.8, 43.0))                  # the stone parts, seen on a photo at both ends
    high, band = 7.9, 5.45
    # Their windows on the first floor as (middle, half): narrow, wide and narrow
    old = [(2.3, 1.05), (5.65, 1.35), (8.85, 1.0), (33.8, .97), (37.6, 1.4), (41.2, 1.06)]
    rows = [s.box(c-HALF, lo, c+HALF, hi) for c in MIDDLES for lo, hi in FLOORS if lo > 6 or parts[0][1] < c < parts[1][0]]
    lights = [s.box(c-h, 5.45, c+h, 7.4) for c, h in old]
    shops = [s.box(10.9, .8, DOOR-2.5, 4.1), s.box(DOOR+2.5, .8, 30.4, 4.1)]
    porch = s.box(DOOR-2.5, 0, DOOR+2.5, 4.1)
    doors = [s.box(36.9, 0, 38.95, 3.25), s.box(40.4, 0, 42.4, 3.2), s.box(4.65, 0, 6.65, 3.25)]
    tall = [s.box(33.1, 1.0, 34.6, 4.0), s.box(8.1, 1.0, 9.6, 4.0), s.box(1.6, 1.0, 3.0, 4.0)]
    stone = s.union_all([s.box(0, FOOT, w, band), *(s.box(a, FOOT, b, high) for a, b in parts)])
    shield = s.Polygon([(36.55, 7.9), (38.05, 7.9), (38.05, 9.05), (36.55, 9.05)])
    if far:
        f.relief(BRICK, s.box(0, band, w, ATTIC-.2), 0, 0, "none")
        f.relief(STONE, stone, .06, .06, "none")
        f.relief("glass", s.union_all([*shops, porch, *tall]), .1, .1, "none")
        f.relief(IRON, s.union_all(doors), .1, .1, "none")
        for q in (*rows, *lights):
            f.relief(FRAME, q.buffer(.05, join_style="mitre"), .1, .1, "none")
            f.relief("glass", q.buffer(-.12, join_style="mitre"), .13, .13, "none")
        f.box(BRICK, 0, w, 16.75, 17.45, 0, .2, (4,))
    else:
        cut = s.union_all([*rows, *lights, *shops, porch, *doors, *tall])
        f.relief(BRICK, s.box(0, band, w, ATTIC).difference(s.union_all([cut, stone])), 0, 0, "none")
        f.relief(STONE, stone.difference(cut), 0, .06, "all")
        for q in rows:
            f.reveal(BRICK, q, -.14)
            f.window(q, -.14, 3, 5 if q.bounds[1] > 6 else 4, .05, .11, wood=FRAME)
            f.box(FRAME, q.bounds[0]-.04, q.bounds[2]+.04, q.bounds[1]-.07, q.bounds[1], -.1, .06, (4,))
        for q in lights:
            f.reveal(STONE, q, -.24, .06)
            f.window(q, -.24, 4 if q.bounds[2]-q.bounds[0] > 2.4 else 3, 5, .05, .09, wood=FRAME)
        for q in tall:
            f.reveal(STONE, q, -.24, .06)
            f.window(q, -.24, 3, 6, .05, .09, wood=FRAME)
        for q in doors:
            f.reveal(IRON, q, -.24, .06)
            f.relief(IRON, q, -.24, -.24, "none")
            c = (q.bounds[0]+q.bounds[2])/2
            for x in (q.bounds[0]+.06, c+.05):
                f.box(IRON, x, x+(q.bounds[2]-q.bounds[0])/2-.11, .1, 2.3, -.24, -.19, (4,))
        for a, b in parts:                              # a raised edge, two pilasters, and a ledge below the wide window
            f.relief(STONE, s.box(a, band, b, high).difference(s.box(a+.35, band-1, b-.35, high-.4)), .05, .14)
            c = 37.6 if a > 20 else 5.65
            for x in (c-1.9, c+1.9):
                f.box(STONE, x-.33, x+.33, .35, high-.4, .05, .14, (0, 4))
                f.box(STONE, x-.36, x+.36, 6.75, 7.45, .1, .2, (4,))
                f.box(STONE, x-.4, x+.4, FOOT, .35, .05, .2, (0, 4))
            f.box(STONE, c-1.5, c+1.5, 5.2, 5.4, .05, .3, (4,))
            f.box(STONE, c-1.45, c+1.45, 3.75, 3.95, .05, .2, (4,))
        f.relief(STONE, shield, 0, .1)                  # the shield, without its carving
        f.relief(STONE, s.Polygon([(36.85, 8.9), (37.75, 8.9), (37.75, 8.2), (37.3, 7.8), (36.85, 8.2)]), .1, .17)
        a, b = parts[0][1], parts[1][0]                 # the band over the shop
        f.box(STONE, a, b, 5.2, 5.45, 0, .16, (4,))
        f.box(STONE, a, b, 4.62, 4.7, .05, .1, (4,))
        f.box(IRON, a+.4, b-1.3, 4.1, 4.2, 0, .1, (4,))
        for q in shops:                                 # shop windows on a dark ribbed foot
            x0, y0, x1, y1 = q.bounds
            f.reveal(IRON, q, -.25, .06)
            f.window(q, -.25, max(1, round((x1-x0)/2.1)), 1, .07, .08, wood=IRON)
            f.box(IRON, x0, x1, .12, .8, 0, .1, (0, 4))
            f.box(STONE, x0, x1, FOOT, .12, 0, .14, (0, 4))
            for k in range(int((x1-x0)/.6)):
                f.box(IRON, x0+.3+.6*k-.05, x0+.3+.6*k+.05, .16, .7, .1, .13, (0, 1, 4))
        # The entrance: a dark frame that narrows to glass doors 1.1 m behind the front
        x0, x1 = DOOR-2.5, DOOR+2.5
        f.reveal(IRON, porch, -.25, .06)
        f.box(IRON, x0, x1, 3.2, 4.1, -1.1, -.1, ())
        for side in (-1, 1):
            p = [f.at(DOOR+side*2.5, h, -.1) for h in (0, 3.3)]
            q = [f.at(DOOR+side*1.85, h, -1.1) for h in (0, 3.3)]
            t = np.array([[p[0], q[0], q[1]], [p[0], q[1], p[1]]])
            inward = f.at(DOOR, 0, 0)-f.at(DOOR+side*2.5, 0, 0)
            m.add("glass", t if np.dot(np.cross(t[0][1]-t[0][0], t[0][2]-t[0][0]), inward) > 0 else t[:, ::-1])
        f.window(s.box(DOOR-1.85, .05, DOOR+1.85, 3.2), -1.1, 4, 1, .07, .08, wood=IRON)
        f.box(STONE, x0, x1, FOOT, .05, -1.1, .02, (0, 4))
        # The edge of the brick: courses that step out, and a row of small arches
        for h, d in ((15.75, .05), (16.45, .1), (17.0, .2), (17.2, .26)):
            f.box(BRICK, 0, w, h, h+.2, 0, d, (4,))
        f.row(BRICK, 0, w, .42, .2, 16.65, 17.0, 0, .17)
        for a, b in ((0, .02), (w-.02, w)):
            f.box(BRICK, a, b, 15.7, 17.4, -.3, .02, (0,))
    # The attic: twelve bays of steel and glass between grey posts, .3 m behind the brick
    f.box("panel", 0, w, 17.4, ATTIC, -.4, .1, (0,))
    f.box(FRAME, 0, w, TOP-.2, TOP+.06, -.45, -.12)
    for k in range(12):
        x0, x1 = .15+(w-.3)*k/12, .15+(w-.3)*(k+1)/12
        q = s.box(x0+.17, ATTIC, x1-.17, TOP-.2)
        if far:
            f.relief("glass", q, -.28, -.28, "none")
        else:
            f.window(q, -.32, 5, 7, .05, .09, wood=FRAME)
    for k in range(13):
        x = .15+(w-.3)*k/12
        f.box("panel", x-.17, x+.17, ATTIC, TOP-.2, -.4, -.2, (0, 1, 4))


def set_back(m, far):
    """The two floors on top, seen from across the road."""
    f = Front(m, at(51.28, 14.35), at(40.22, 55.7), at(30, 30))
    if not far:
        f.box(FRAME, 0, f.width, TOP2-.12, TOP2+.05, -.3, .1)
    f = Front(m, at(49.1, 17.5), at(39.54, 52.74), at(30, 30))
    w = f.width
    n = 9
    f.box("panel", 0, w, TOP3-.35, TOP3+.05, -.5, .35)  # the roof hangs over a row of glass bays
    for k in range(n):
        x0, x1 = w*k/n, w*(k+1)/n
        f.relief("glass", s.box(x0+.35, TOP2+.05, x1-.35, TOP3-.35), .03, .03, "none")
        if not far:
            f.box("panel", x0-.3 if k else 0, x0+.3, TOP2, TOP3-.35, 0, .3, (0, 1, 4))
            f.box("panel", (x0+x1)/2-.04, (x0+x1)/2+.04, TOP2, TOP3-.35, .02, .08, (0, 1, 4))
    if not far:
        f.box("panel", w-.3, w, TOP2, TOP3-.35, 0, .3, (0, 1, 4))


def manette(m, far):
    """The side in Manette Street, with the windows of the front."""
    for a, b, n in ((at(41.8, 56.75), at(33.07, 50.92), 3), (at(31.63, 47.17), at(17.29, 37.33), 5)):
        f = Front(m, a, b, at(36, 40))
        w = f.width
        holes = [s.box(w*(k+.5)/n-1.15, lo, w*(k+.5)/n+1.15, hi) for k in range(n) for lo, hi in (*FLOORS, (18.2, 20.4))]
        for q in holes:
            steel(m, f, q, .02, far)
        f.relief("glass", s.box(w/n*.5-1, .8, w/n*.5+1, 3.6), .03, .03, "none")
        f.relief(IRON, s.box(w/n*1.5-.8, 0, w/n*1.5+.8, 2.7), .03, .03, "none")
        f.box(STONE, 0, w, 4.75, 5.02, 0, .12, (4,))


def body(m, far):
    strip = s.Polygon([S-ALONG-IN, N+ALONG-IN, N+ALONG+IN*(.04 if far else .32), S-ALONG+IN*(.04 if far else .32)])
    front = FRONT.difference(strip)
    if not far:
        porch = s.Polygon([S+ALONG*x+IN*y for x, y in ((DOOR-2.5, -1), (DOOR+2.5, -1), (DOOR+2.5, 1.12), (DOOR-2.5, 1.12))])
        solid(m, BRICK, front.difference(porch), FOOT, 4.1)
        solid(m, BRICK, front, 4.1, ATTIC)
        for a, t in ((S, 1), (N, -1)):                  # the ends of the front wall
            q = [a, a+ALONG*t*.3, a+ALONG*t*.3+IN*.4, a+IN*.4]
            solid(m, BRICK, s.Polygon(q).intersection(FRONT), FOOT, ATTIC-.2)
    else:
        solid(m, BRICK, front, FOOT, ATTIC)
    solid(m, "panel", FRONT.difference(s.Polygon([S-ALONG-IN, N+ALONG-IN, N+ALONG+IN*.38, S-ALONG+IN*.38])), ATTIC-.1, TOP)
    solid(m, BRICK, SECOND, FOOT, TOP2)
    solid(m, "panel", THIRD, FOOT, TOP3)
    solid(m, BRICK, INNER, FOOT, 24.65)
    # The higher roof at the north-west, and the roofs that lie low between the wings
    solid(m, "panel", poly((25.9, 41), (27.8, 34.2), (32.5, 35.5), (30.6, 42.6)), 24.6, 29.3)
    solid(m, BRICK, WEST, FOOT, 26.3)
    north = LOW.intersection(poly((0, 27), (24, 27), (24, 45), (0, 45)))
    pit = LOW.intersection(poly((27, 40), (45, 40), (41.2, 11.4), (34.14, 12.37), (28.58, 33.68)))
    east = LOW.difference(s.union_all([north, pit]).buffer(.005)).intersection(poly((16.8, 28), (22.5, 5), (45, 10), (45, 13), (24, 28)))
    rest = LOW.difference(s.union_all([north, pit, east]).buffer(.005))
    for shape, h in ((north, 21.2), (pit, 16.4), (east, 17.4), (rest, 9.6)):
        solid(m, BRICK, shape, FOOT, h)
    # The sloping roof over the third floor at the south end
    a, b, c, d = at(40.6, 16.2), at(46.6, 17.8), at(43, 31), at(37, 29.4)
    lo, hi = TOP3-.05, 29.45
    v = lambda q, h: (q[0], h, -q[1])
    m.add("panel", [[v(a, lo), v(b, lo), v(a, hi)], [v(c, lo), v(d, lo), v(d, hi)], [v(d, lo), v(a, lo), v(a, hi)], [v(d, lo), v(a, hi), v(d, hi)]])
    m.add("lead", [[v(a, hi), v(b, lo), v(c, lo)], [v(a, hi), v(c, lo), v(d, hi)]])


def build(far=False):
    m = Model(MATERIALS)
    road(m, far)
    set_back(m, far)
    manette(m, far)
    body(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "foyles.glb")
    build(True).save(here / "foyles-far.glb")
