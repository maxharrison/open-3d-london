"""The SOAS Gallery on Thornhaugh Street, opened in 1995 as the Brunei Gallery: a block of warm brick with a white portal between two columns.

The frame is the one of soas.py. OSM gives the plan and the survey the roofs. No photo has confirmed the building
as a whole: only the portal is on one photo, from the side, and all the windows are guessed."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 24.82, 21.5
BRICK, STONE, GLASS, DARK, ROOF = "brick", "stone", "glass", "dark", "roof"
LOOKS = {BRICK: (0x9A7F69, 0, .9), STONE: (0xCFCDC7, 0, .8), GLASS: (0x3B464C, .1, .2), DARK: (0x2A2A2B, 0, .6), ROOF: (0x65676A, 0, .9)}
FRONT = -106.35                              # the wall on the walk between the gallery and the college


class Gallery(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (529852.9, 182070.54), (529883.26, 182092.1), LEVEL)
        self.near = near

    def mass(self, ring, top, edge=.9, name=BRICK):
        """A block with a stone edge and a flat roof behind it."""
        shape = s.geometry.polygon.orient(s.Polygon(ring))
        path = np.asarray(shape.exterior.coords)[:-1]
        self.sides(name, shape, FOOT, top)
        if self.near:
            self.sweep(STONE, path, [(0, top - .3), (.06, top - .3), (.06, top), (-.3, top), (-.3, top - edge)], True)
            self.flat(ROOF, shape.buffer(-.3, join_style="mitre"), top - edge)
        else:
            self.flat(ROOF, shape, top - .1)

    def windows(self, a, b, cs, half, floors, inside):
        w = self.front(a, b, inside)
        for z0, z1 in floors:
            if not self.near:
                w.relief(GLASS, s.box(cs[0] - half, z0 + .3, cs[-1] + half, z1 - .3), .04, .04, "none")
                continue
            for c in cs:
                w.box(STONE, c - half - .08, c + half + .08, z0 - .18, z0, 0, .1, (0,))
                w.relief(DARK, s.box(c - half, z0, c + half, z1), .015, .015, "none")
                for x0, x1 in ((c - half + .08, c - .05), (c + .05, c + half - .08)):
                    w.relief(GLASS, s.box(x0, z0 + .08, x1, z1 - .08), .035, .035, "none")


def build(m):
    # The high block to the north, a lower part behind it on Russell Square, and the low wing with the garden on its roof.
    m.mass([(8.6, -105.05), (28.66, -104.0), (34.6, -103.88), (35.4, -119.55), (19.4, -120.33), (19.6, -121.5), (8.6, -122.1)], 45.2)
    m.mass([(34.6, -103.88), (39.03, -103.76), (40.34, -119.27), (35.4, -119.55)], 42.6)
    m.mass([(13.6, -122), (19.65, -121.5), (19.85, -128.69), (13.31, -129.03), (13.33, -124)], 32.4)
    low = [(-3.5, -106.7), (-4.1, -108.4), (-3.3, -122.6), (-2.8, -138.2), (-2.5, -147.4), (3.8, -147.1), (13.0, -146.4), (12.6, -138.0), (10.0, -137.4), (9.95, -129.9), (13.31, -129.7), (13.4, -122.0), (8.7, -122.0), (8.65, -106.05), (5.0, -106.25)]
    m.sides(BRICK, s.geometry.polygon.orient(s.Polygon(low)), FOOT, 37.2)
    hole = s.box(.6, -145.0, 7.6, -124.5)
    m.flat(ROOF, s.Polygon(low).difference(hole), 37.0 if m.near else 37.15)
    m.sweep(BRICK, np.asarray(s.geometry.polygon.orient(hole, -1).exterior.coords)[:-1], [(0, 32.3), (0, 37.15)], True)
    m.flat(ROOF, hole, 32.4)
    if m.near:
        m.sweep(STONE, low[::1] if s.Polygon(low).exterior.is_ccw else low[::-1], [(0, 36.95), (.06, 36.95), (.06, 37.25), (-.3, 37.25), (-.3, 36.95)], True)
    m.box(ROOF, 14.0, -116.5, 29.5, -109.5, 44.0, 46.8)
    # The portal: a deep opening with a white beam on two columns, and stairs in front.
    a, b, floor, head = -2.6, 5.0, 27.3, 32.4
    w = m.front((b, FRONT + .12), (a, FRONT + .12), (0, -115))
    long = w.length
    w.box(STONE, 0, long, head, 33.2, 0, .55, ())
    w.relief(DARK, s.box(0, FOOT, long, head), .03, .03, "none")
    if m.near:
        for k in range(1, 8):
            x = k * long / 8
            w.box(DARK, x - .05, x + .05, floor, head, .03, .12, (0, 1, 4))
            w.relief(GLASS, s.box(x - long / 8 + .08, floor + .1, x - .08, 30.0), .05, .05, "none")
            w.relief(GLASS, s.box(x - long / 8 + .08, 30.15, x - .08, head - .1), .05, .05, "none")
        w.box(STONE, 0, long, 30.0, 30.12, .03, .14)
    for x in (long * .3, long * .72):
        w.lathe(STONE, x, .28, [(.27, floor - .1), (.27, head)], 12 if m.near else 4)
    out, top = -102.6, -104.9
    if m.near:
        for k in range(7):
            m.box(STONE, a - .6, -106.4, b + .6, out - k * .38, FOOT, 25.95 + (k + 1) * (floor - 25.95) / 7, (0,))
        for u in (a - .3, 1.2, b + .3):      # rails
            for v, z in ((-102.8, 26.2), (-104.9, 27.3), (-106.1, 27.3)):
                m.box(DARK, u - .05, v - .05, u + .05, v + .05, z - .3, z + .95, (0,))
            m.box(DARK, u - .05, -106.1, u + .05, -104.9, 28.2, 28.3)
    else:
        m.face(STONE, [(b + .6, out, 25.8), (a - .6, out, 25.8), (a - .6, top, floor), (b + .6, top, floor)], (0, 1, 2))
        m.flat(STONE, s.box(a - .6, -106.4, b + .6, top), floor)
        for u, q in ((a - .6, -1), (b + .6, 1)):
            m.face(STONE, [(u, out, FOOT), (u, -106.4, FOOT), (u, -106.4, floor), (u, top, floor)], (q, 0, 0))
            m.face(STONE, [(u, out, FOOT), (u, top, floor), (u, out, 25.8)], (q, 0, 0))
    # Guessed windows on the sides that people see.
    m.windows((28.66, -104.0), (8.6, -105.05), [2.6 + 3.7 * k for k in range(5)], .75, ((35.4, 37.4), (39.0, 41.0), (42.0, 43.6)), (18, -112))
    m.windows((39.03, -103.76), (34.6, -103.88), [2.2], .75, ((28.4, 30.6), (32.0, 34.2), (35.6, 37.6), (39.0, 40.8)), (37, -110))
    m.windows((40.34, -119.27), (39.03, -103.76), [2.2 + 3.7 * k for k in range(4)], .75, ((28.4, 30.6), (32.0, 34.2), (35.6, 37.6), (39.0, 40.8)), (36, -112))
    m.windows((-4.1, -108.4), (-2.8, -138.2), [4.0 + 5.4 * k for k in range(5)], .7, ((33.6, 35.6),), (5, -120))


HERE, POINT = Path(__file__).parent, (529930, 181982)
for near, end in ((True, ""), (False, "-far")):
    m = Gallery(near)
    build(m)
    m.finish(HERE / f"soas-gallery{end}.glb", POINT)
