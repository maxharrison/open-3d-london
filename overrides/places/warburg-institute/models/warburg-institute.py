"""The Warburg Institute on Woburn Square, by Charles Holden from 1957: brown brick in five storeys with bands of stone, tall windows and white
balconies, and a tower at the end of each wing.

u goes along the side on Gordon Square from east to west, v goes into the building towards the south-east and z is above sea level, all in
metres. OSM gives the plan, the survey the roofs. A photo of the western corner and one from Woburn Square, both measured with the plan, give
the bays and the storeys. The main door on Woburn Square is hidden by a tree there, and the walls of the yard are guessed."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 24.87, 20.4
BRICK, STONE, GLASS, SASH, STEEL, ROOF, DARK = "brick", "stone", "glass", "sash", "steel", "roof", "dark"
LOOKS = {BRICK: (0x7D6656, 0, .9), STONE: (0xC6C2B8, 0, .85), GLASS: (0x3B464C, .1, .2), SASH: (0xDEDCD6, 0, .7), STEEL: (0x8E9292, .1, .6),
         ROOF: (0x65676A, 0, .85), DARK: (0x2B2A29, 0, .6)}
GROUND, FIRST, SECOND, THIRD, FOURTH = (25.95, 29.3), (30.5, 32.9), (33.7, 36.15), (37.35, 39.45), (40.65, 42.6)
BAND, CORNICE, PARAPET = 29.9, 43.3, 44.4    # the stone band over the ground floor, the cornice and the edge of the terrace
SET, ATTIC = 2.2, 47.4                       # the storey on top stands back
WEST = 37.1


class Institute(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (529803.46, 182168.17), (529774.83, 182147.53), LEVEL)
        self.near = near

    def window(self, w, c, half, z0, z1, cols=3, rows=3, d=0):
        """A window in a white frame with bars."""
        if not self.near:
            w.relief(GLASS, s.box(c - half, z0, c + half, z1), d + .04, d + .04, "none")
            return
        w.box(SASH, c - half, c + half, z0, z1, d, d + .05, (0, 1))
        x, z = np.linspace(c - half + .07, c + half - .07, cols + 1), np.linspace(z0 + .07, z1 - .07, rows + 1)
        for a, b in zip(x, x[1:]):
            for e, f in zip(z, z[1:]):
                w.relief(GLASS, s.box(a + .03, e + .03, b - .03, f - .03), d + .07, d + .07, "none")

    def column(self, w, x):
        """Five windows above each other."""
        self.window(w, x, .8, *GROUND, 3, 5)
        for z in (FIRST, SECOND, THIRD):
            self.window(w, x, .74, *z)
        self.window(w, x, .74, *FOURTH, 2, 2)

    def tall(self, w, x):
        """A bay with two balconies in a tall frame of stone."""
        self.window(w, x, .8, *GROUND, 3, 5)
        self.window(w, x, .78, BAND + .1, FIRST[1], 3, 4)
        self.window(w, x, .78, 33.1, SECOND[1], 3, 4)
        self.window(w, x, .78, *THIRD)
        self.window(w, x, .74, *FOURTH, 2, 2)
        if not self.near:
            w.box(STEEL, x - 1.1, x + 1.1, BAND - .1, 31.1, 0, .6)
            return
        for q in (-1, 1):
            w.box(STONE, x + q * .95 - .13, x + q * .95 + .13, BAND, 36.45, 0, .22, (0,))
            w.box(STONE, x + q * .88 - .08, x + q * .88 + .08, THIRD[0] - .1, THIRD[1] + .15, 0, .14)
        w.box(STONE, x - .82, x + .82, 36.2, 36.45, 0, .22)
        w.box(STONE, x - .82, x + .82, THIRD[1], THIRD[1] + .15, 0, .14)
        w.box(STONE, x - .82, x + .82, 32.92, 33.1, 0, .2)
        w.box(STONE, x - 1.18, x + 1.18, BAND - .16, BAND + .02, 0, .72)
        w.box(SASH, x - 1.14, x + 1.14, 31.05, 31.15, .62, .7)      # the rail of the balcony, and flat bars below it
        n = 12
        for k in range(n):
            y = x - 1.09 + k * 2.18 / (n - 1)
            w.box(SASH, y - .05, y + .05, BAND, 31.08, .63, .69, (0, 1))
        for q in (-1, 1):
            for d in (.12, .3, .47):
                w.box(SASH, x + q * 1.1 - .03, x + q * 1.1 + .03, BAND, 31.08, d, d + .1, (0, 1))
            w.box(SASH, x + q * 1.1 - .04, x + q * 1.1 + .04, 31.05, 31.15, 0, .64)
        w.box(SASH, x - .84, x + .84, 34.2, 34.3, .1, .18)          # the rail of the upper one
        for k in range(8):
            y = x - .77 + k * 1.54 / 7
            w.box(SASH, y - .05, y + .05, 33.1, 34.22, .11, .17, (0, 1))


def edges(ring):
    ring = np.asarray(ring, float)
    return zip(ring, np.roll(ring, -1, 0))


def walls(m):
    # The street sides, from the south-western tower round to the low wing on Woburn Square, and back through the yard.
    street = [(-1.9, 39.2), (-1.9, 1.28), (0, 1.27), (0, 0), (35.29, 0), (35.29, 1.15), (WEST, 1.15), (WEST, 22.8)]
    yard = [(26.67, 22.8), (26.67, 11.26), (9.38, 11.26), (9.34, 24.1), (10.3, 24.1), (10.3, 35.95), (9.18, 35.95), (9.18, 39.2)]
    ring = [*street, *yard]
    m.sweep(BRICK, ring, [(0, FOOT), (0, PARAPET)], True)
    shape = s.Polygon(ring)
    m.flat(ROOF, shape, 44.0 if m.near else PARAPET - .03)
    if m.near:
        for z0, z1, d in ((BAND - .42, BAND, .07), (30.75, 30.95, .05), (42.85, CORNICE, .12), (PARAPET - .12, PARAPET + .03, .06)):
            m.sweep(STONE, street, [(-.02, z0), (d, z0), (d, z1), (-.02, z1)], ends=False)
        m.sweep(BRICK, ring, [(-.35, PARAPET), (-.35, 43.95)], True)
        m.sweep(STONE, ring, [(0, PARAPET), (-.35, PARAPET)], True)
    else:
        for z0, z1 in ((BAND - .42, BAND), (42.85, CORNICE)):
            m.sweep(STONE, street, [(.04, z0), (.04, z1)])
    # The storey on top with its low roof.
    attic = [(.4, 37.6), (.4, SET), (WEST - 1.95, SET), (WEST - 1.95, 23.4), (26.72, 23.4), (26.72, 9.4), (9.35, 9.4), (9.35, 24.0), (5.5, 24.0), (5.5, 37.6)]
    m.sweep(BRICK, attic, [(0, 43.9), (0, ATTIC)], True)
    if m.near:
        for z0, z1 in ((45.7, 46.0), (ATTIC - .15, ATTIC + .03)):
            m.sweep(STONE, attic, [(-.02, z0), (.07, z0), (.07, z1), (-.02, z1)], True)
        for z in (47.9, 48.5):               # the railing on the edge
            m.sweep(STEEL, attic[:6], [(-.3, z), (-.2, z), (-.2, z + .09), (-.3, z + .09), (-.3, z)], ends=False)
        for a, b in list(edges(attic))[:4]:
            n = max(1, round(np.hypot(*(b - a)) / 2.4))
            way = (b - a) / np.hypot(*(b - a))
            side = np.array([-way[1], way[0]]) * .25
            for k in range(n):
                p = a + (b - a) * k / n + side + way * .25
                m.box(STEEL, *(p - .05), *(p + .05), ATTIC, 48.55, (0, 1))
    m.sweep(ROOF, attic, [(0, ATTIC), (-1.9, 48.9)], True)
    m.flat(ROOF, s.Polygon(attic).buffer(-1.9, join_style="mitre", mitre_limit=20), 48.9)
    # The small towers in the yard.
    for box, top in (((9.34, 9.3, 12.92, 11.24), 47.7), ((23.2, 9.3, 26.67, 11.24), 47.7), ((9.34, 15.9, 11.4, 19.1), 45.5)):
        m.block(BRICK, s.box(*box), FOOT if box[2] == 11.4 else 43.9, top, ROOF)


def towers(m):
    top = 52.9                               # the tower on Torrington Square
    ring = [(21.55, 26.77), (21.55, 23.36), (26.6, 23.36), (26.6, 22.8), (WEST, 22.8), (WEST, 26.69)]
    m.sides(BRICK, s.geometry.polygon.orient(s.Polygon(ring)), FOOT, top)
    m.flat(ROOF, s.Polygon(ring), top)
    face = [(26.7, 22.8), (WEST, 22.8), (WEST, 26.7), (26.7, 26.7)]
    if m.near:
        for z0, z1 in ((46.3, 46.7), (47.5, 47.75), (49.0, 49.25), (50.2, 50.45), (top - .15, top + .03)):
            m.sweep(STONE, face, [(-.02, z0), (.07, z0), (.07, z1), (-.02, z1)], ends=False)
        for z0, z1 in ((BAND - .42, BAND), (42.85, CORNICE)):
            m.sweep(STONE, [(WEST, 22.8), (WEST, 26.7)], [(-.02, z0), (.07, z0), (.07, z1), (-.02, z1)])
        m.box(DARK, WEST, 22.95, WEST + .16, 23.15, FOOT, 43.0, (0,))
    # The low part on Woburn Square with a door, and the tower behind it.
    low = [(-1.9, 49.07), (-1.9, 39.2), (2.86, 39.2), (2.86, 49.05)]
    m.sides(BRICK, s.geometry.polygon.orient(s.Polygon(low)), FOOT, 31.0)
    m.flat(ROOF, s.Polygon(low), 30.8 if m.near else 31.0)
    front = [low[-1], low[0], low[1]]
    if m.near:
        for z0, z1 in ((BAND - .42, BAND), (30.85, 31.03)):
            m.sweep(STONE, front, [(-.02, z0), (.07, z0), (.07, z1), (-.02, z1)])
    m.block(BRICK, s.geometry.polygon.orient(s.Polygon([(2.8, 37.6), (5.45, 37.6), (5.45, 45.3), (2.8, 45.3)])), FOOT, 46.7, ROOF)
    m.block(BRICK, s.geometry.polygon.orient(s.Polygon([(5.4, 38.7), (9.15, 38.7), (9.15, 45.3), (5.4, 45.3)])), FOOT, 51.0, ROOF)
    w = m.front((-1.9, 49.07), (-1.9, 39.2), (0, 45))
    for v in (44.9, 40.7):
        m.window(w, 49.07 - v, .8, *GROUND, 3, 5)
    x = 49.07 - 43.0
    w.relief(DARK, s.box(x - .75, FOOT, x + .75, 28.1), .03, .03, "none")
    if m.near:
        w.relief(STONE, s.box(x - .95, FOOT, x + .95, 29.4).difference(s.box(x - .75, FOOT - 1, x + .75, 28.1)), 0, .16)
        w.relief(GLASS, s.box(x - .6, 25.9, x + .6, 27.95), .05, .05, "none")
        for f, at, zs in ((m.front((2.8, 45.3), (2.8, 39.3), (5, 42)), 3.9, (31.7, 35.0, 38.3, 41.6)), (m.front((9.15, 45.3), (2.8, 45.3), (5, 42)), 3.2, (31.5, 34.6, 37.8, 41.0, 44.0))):
            for z in zs:
                m.window(f, at, .42, z, z + .62, 2, 1)


def fronts(m):
    # Gordon Square: twelve bays, four of them with balconies.
    w = m.front((0, 0), (35.29, 0), (17, 9))
    c = 17.65
    for q in (-1, 1):
        for x in (6.81, 14.97):
            m.tall(w, c + q * x)
        for x in (1.26, 3.77, 9.73, 12.0):
            m.column(w, c + q * x)
    # Torrington Square: seven bays.
    w = m.front((WEST, 1.15), (WEST, 22.8), (30, 12))
    for v in (-8.77, 0, 8.4):
        m.tall(w, 12.84 + v - 1.15)
    for v in (-5.58, -3.12, 3.12, 5.58):
        m.column(w, 12.84 + v - 1.15)
    # Woburn Square: thirteen bays with the main door in the middle.
    w = m.front((-1.9, 39.2), (-1.9, 1.28), (5, 20))
    at = lambda v: 39.2 - v
    mid = 20.3
    for q in (-1, 1):
        for x in (8.09, 16.18):
            m.tall(w, at(mid + q * x))
        for x in (2.85, 5.2, 10.95, 13.3):
            m.column(w, at(mid + q * x))
    m.window(w, at(mid), .78, BAND + .1, FIRST[1], 3, 4)
    m.window(w, at(mid), .78, 33.1, SECOND[1], 3, 4)
    m.window(w, at(mid), .78, *THIRD)
    m.window(w, at(mid), .74, *FOURTH, 2, 2)
    hole = s.box(at(mid) - .95, FOOT - 1, at(mid) + .95, 28.3)
    w.relief(STONE, s.box(at(mid) - 1.82, FOOT, at(mid) + 1.82, BAND + .02).difference(hole), .02, .75)
    m.box(STONE, -2.65, mid - 1.82, -1.9, mid + 1.82, BAND, BAND + .04)
    w.relief(DARK, s.box(at(mid) - .95, FOOT, at(mid) + .95, 28.3), .05, .05, "none")
    if m.near:
        for q in (-.45, .45):
            w.relief(GLASS, s.box(at(mid) + q - .34, 25.2, at(mid) + q + .34, 27.0), .08, .08, "none")
        w.relief(GLASS, s.box(at(mid) - .8, 27.3, at(mid) + .8, 28.15), .08, .08, "none")
        w.box(DARK, at(6.4) - .09, at(6.4) + .09, FOOT, 43.1, 0, .18, (0,))
        f = m.front((0, 0), (35.29, 0), (17, 9))
        for x in (30.9 - 1.0, 5.2):          # rain pipes
            f.box(DARK, x - .09, x + .09, FOOT, 43.1, 0, .18, (0,))
    # The yard.
    for a, b, inside in (((26.67, 11.26), (9.38, 11.26), (18, 5)), ((9.34, 11.4), (9.34, 24.0), (4, 18)), ((10.3, 24.2), (10.3, 35.9), (5, 30)), ((26.67, 22.7), (26.67, 11.4), (32, 17))):
        w = m.front(a, b, inside)
        n = round(w.length / 3)
        for z0, z1 in ((26.2, 28.6), FIRST, SECOND, THIRD, FOURTH):
            if m.near:
                for k in range(n):
                    if inside == (4, 18) and k == 2:
                        continue
                    m.window(w, (k + .5) * w.length / n, .74, z0, z1, 2, 2)
            else:
                w.relief(GLASS, s.box(.9, z0 + .4, w.length - .9, z1 - .3), .04, .04, "none")


def low_walls(m):
    """The low brick wall with a rail on the pavement of Gordon Square and Torrington Square, on the line of OSM. It follows the ground of the
    map in steps. Both ends are closed, by a short wall that is guessed and by a fence that is on the photo."""
    corner = [(-4.2, 3.4), (-3.95, 2.1), (-3.45, .95), (-2.7, 0), (-1.7, -.95), (-.8, -1.65), (.15, -2.25), (1.4, -2.55)]
    west = [(33.5, -2.5), (34.9, -2.4), (35.7, -2.2), (36.5, -1.6), (37.2, -1.05), (37.8, -.3), (38.2, .35), (38.5, 1.1), (38.9, 2.1), (39.1, 4.7)]
    runs = [([(-1.85, 3.4), *corner, (14, -2.55)], 25.75), ([(14, -2.55), *west], 26.05), ([(39.1, 4.7), (39.45, 20.6)], 26.2), ([(39.45, 20.6), (39.45, 26.5)], 26.6)]
    for path, top in runs:
        line = s.LineString(path if m.near else s.LineString(path).simplify(.25))
        shape = lambda w: s.geometry.polygon.orient(line.buffer(w / 2, cap_style="flat", join_style="mitre"))
        m.block(BRICK, shape(.34), FOOT, top, STONE)
        if not m.near:
            continue
        m.block(STONE, shape(.44), top - .02, top + .1)
        m.flat(STONE, shape(.44), top - .02, False)
        m.block(STEEL, shape(.1), top + .42, top + .52)
        m.flat(STEEL, shape(.1), top + .42, False)
        n = max(1, round(line.length / 1.9))
        for k in range(n + 1):
            u, v = line.interpolate(min(max(k / n * line.length, .1), line.length - .1)).coords[0]
            m.box(STEEL, u - .05, v - .05, u + .05, v + .05, top, top + .43, (0, 1))
    w = m.front((WEST, 25.6), (39.45, 25.6), (38, 30))
    if m.near:
        n = 9
        for k in range(n + 1):
            x = .06 + k * (w.length - .12) / n
            w.box(SASH, x - .09, x + .09, FOOT, 27.75, -.12, .04, (0,))
        w.box(SASH, 0, w.length, 26.7, 26.85, -.2, -.12)
        w.box(SASH, 0, w.length, 27.4, 27.55, -.2, -.12)
    else:
        w.box(SASH, 0, w.length, FOOT, 27.75, -.12, .04, (0,))


HERE, POINT = Path(__file__).parent, (529805, 182150)
for near, end in ((True, ""), (False, "-far")):
    m = Institute(near)
    walls(m)
    towers(m)
    fronts(m)
    low_walls(m)
    m.finish(HERE / f"warburg-institute{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
