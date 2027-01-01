"""Student Central on Malet Street, built for the students' union of the University of London in 1955 to 1957: brown brick with bands of stone,
a porch with square piers on Malet Street, and tall windows of the hall towards Byng Place.

u goes along Malet Street from north to south, v goes into the building towards the east and z is above sea level, all in metres. OSM gives
the plan, the survey the roofs. A photo of the corner and an older one of the porch, both measured with the plan, give the bays and the
storeys of the two street sides. The sides to the east and the south are guessed."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 25.43, 21.4
BRICK, STONE, GLASS, SASH, RED, ROOF, DARK = "brick", "stone", "glass", "sash", "red", "roof", "dark"
LOOKS = {BRICK: (0x856A57, 0, .9), STONE: (0xC9C5BB, 0, .85), GLASS: (0x3B464C, .1, .2), SASH: (0xDEDCD6, 0, .7), RED: (0x8E2F2C, 0, .6),
         ROOF: (0x65676A, 0, .85), DARK: (0x2B2A29, 0, .6)}
LONG, SIDE, NORTH = 51.62, 2.24, -3.08       # the front, the step at the corner, and the wall towards Byng Place
GROUND, FIRST, SECOND, THIRD = (27.4, 29.85), (31.65, 34.15), (36.0, 38.6), (40.3, 42.65)
MID, PITCH = 25.8, 2.79
BAYS = [2.5, 5.29, 8.08, *[MID + k * PITCH for k in range(-5, 6)], 43.52, 46.31, 49.1]
PARAPET, ATTIC, FLOOR = 44.3, 47.4, 26.9


class Union(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (529729.09, 182080.74), (529759.37, 182038.96), LEVEL)
        self.near = near

    def window(self, w, c, half, z0, z1, cols=3, rows=4, d=0):
        """A window in a white frame with bars."""
        if not self.near:
            w.relief(GLASS, s.box(c - half, z0, c + half, z1), d + .04, d + .04, "none")
            return
        w.box(SASH, c - half, c + half, z0, z1, d, d + .06, (0, 1))
        x, z = np.linspace(c - half + .08, c + half - .08, cols + 1), np.linspace(z0 + .08, z1 - .08, rows + 1)
        for a, b in zip(x, x[1:]):
            for e, f in zip(z, z[1:]):
                w.relief(GLASS, s.box(a + .03, e + .03, b - .03, f - .03), d + .08, d + .08, "none")


OUTLINE = [(0, SIDE), (0, 0), (LONG, 0), (51.66, 29.2), (44.91, 29.2), (44.92, 32.32), (-3.03, 32.32), (NORTH, SIDE)]


def shell(m):
    """The walls with their bands, the terrace behind the parapet, the storey on top and the lower hall in the middle."""
    high = s.Polygon([*OUTLINE[:4], (44.91, 29.2), (44.4, 29.2), (44.4, 17.6), (11.7, 17.6), (11.7, 32.32), *OUTLINE[6:]])
    ring = np.asarray(s.geometry.polygon.orient(high).exterior.coords)[:-1]
    openings = s.box(MID - 4.35, FOOT - 1, MID + 4.35, 30.05)
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        way = b - a
        w = m.front(a, b, (a + b) / 2 + np.array([-way[1], way[0]]))
        shape = s.box(0, FOOT, w.length, PARAPET)
        if abs(a[1]) + abs(b[1]) < .1:       # the porch and the side door are open recesses
            shape = shape.difference(openings)
            if m.near:
                shape = shape.difference(s.box(1.15, 27.2, 6.75, 30.05))
        w.relief(BRICK, shape, 0, 0, "none")
    m.flat(ROOF, high, 43.9 if m.near else PARAPET - .03)
    street = [(-3.03, 32.32), (NORTH, SIDE), (0, SIDE), (0, 0), (LONG, 0), (51.66, 29.2)]
    if m.near:
        for z0, z1, d in ((30.08, 30.5, .07), (31.42, 31.55, .05), (43.1, 43.5, .1), (PARAPET - .1, PARAPET + .03, .06)):
            m.sweep(STONE, street, [(-.02, z0), (d, z0), (d, z1), (-.02, z1)], ends=False)
        m.sweep(BRICK, ring, [(-.35, PARAPET), (-.35, 43.85)], True)
        m.sweep(STONE, ring, [(0, PARAPET), (-.35, PARAPET)], True)
    else:
        for z0, z1 in ((30.08, 30.5), (43.1, 43.5)):
            m.sweep(STONE, street, [(.04, z0), (.04, z1)])
    attic = [(1.6, 3.7), (1.6, 1.75), (49.9, 1.75), (49.9, 28.0), (45.6, 28.0), (45.6, 16.4), (11.0, 16.4), (11.0, 30.7), (-1.55, 30.7), (-1.55, 3.7)]
    m.sweep(BRICK, attic, [(0, 43.8), (0, ATTIC)], True)
    m.flat(ROOF, s.Polygon(attic), ATTIC)
    if m.near:
        m.sweep(STONE, attic, [(-.02, ATTIC - .12), (.07, ATTIC - .12), (.07, ATTIC + .03), (-.1, ATTIC + .03)], True)
        for a, b, cs in (((1.6, 1.75), (49.9, 1.75), [c - 1.6 for c in BAYS]), ((-1.55, 30.7), (-1.55, 3.7), [2.9, 6.1, 9.1, 12.2, 15.3, 21.5, 25.0])):
            w = m.front(a, b, (20, 10))
            for c in cs:
                m.window(w, c, .85, 44.6, 45.15, 3, 1)
    m.block(ROOF, s.box(20.8, 9.9, 33.4, 14.6), ATTIC - .05, 51.4)
    m.block(ROOF, s.box(10.6, 14.4, 13.2, 18.6), 43.8, 49.3)
    m.block(ROOF, s.box(41.0, 14.6, 45.0, 19.4), 43.8, 49.6)
    # The low roofs between the wings.
    m.flat(ROOF, s.box(11.7, 17.6, 44.4, 22.8), 34.6)
    m.box(ROOF, 14, 22.8, 41.4, 28.6, 34.5, 36.5)
    m.flat(ROOF, s.Polygon([(11.7, 22.8), (44.4, 22.8), (44.4, 29.2), (44.92, 29.2), (44.92, 32.32), (11.7, 32.32)]), 34.6)
    m.sides(BRICK, s.geometry.polygon.orient(s.Polygon([(11.7, 17.6), (44.4, 17.6), (44.4, 29.2), (44.92, 29.2), (44.92, 32.32), (11.7, 32.32)])), FOOT, 34.6)


def malet(m):
    """The front on Malet Street with the main porch in the middle and a second door beside the corner."""
    w = m.front((0, 0), (LONG, 0), (20, 9))
    for k, c in enumerate(BAYS):
        if k > 2 and abs(c - MID) > 4.5:
            m.window(w, c, .85, *GROUND)
        for z in (FIRST, SECOND, THIRD):
            m.window(w, c, .85, *z)
    if m.near:
        for x in (10.0, LONG - 10.0):        # rain pipes
            w.box(DARK, x - .09, x + .09, FOOT, 43.0, 0, .18, (0,))
            w.box(DARK, x - .22, x + .22, 42.95, 43.4, 0, .3)
    # The porch: three openings between square piers of stone, two steps above the pavement.
    a, b, deep = MID - 4.35, MID + 4.35, 1.9
    back = m.front((a, deep), (b, deep), (MID, 9))
    back.relief(STONE, s.box(0, FOOT, b - a, 30.05), 0, 0, "none")
    for u, q in ((a, 1), (b, -1)):
        m.face(STONE, [(u, 0, FOOT), (u, deep, FOOT), (u, deep, 30.05), (u, 0, 30.05)], (q, 0, 0))
    m.flat(STONE, s.box(a, 0, b, deep), 30.05, False)
    for x in (-4.05, -1.35, 1.35, 4.05):
        m.box(STONE, MID + x - .36, -.12, MID + x + .36, .6, FOOT, 30.08, (0,))
    for x in (1.65, 4.35, 7.05):
        back.relief(DARK, s.box(x - .85, FLOOR, x + .85, 29.6), .03, .03, "none")
        if m.near:
            for q in (-.41, .41):
                back.relief(GLASS, s.box(x + q - .33, FLOOR + .15, x + q + .33, 29.0), .06, .06, "none")
            back.relief(GLASS, s.box(x - .75, 29.1, x + .75, 29.5), .06, .06, "none")
    out = 1.3
    if m.near:
        m.flat(STONE, s.box(a, -.35, b, deep), FLOOR)
        for k in range(4):
            m.box(STONE, a - .3, -out + k * .32, b + .3, .02, FOOT, 26.3 + (k + 1) * (FLOOR - 26.3) / 4, (0,))
        w.box(STONE, MID - 4.3, MID + 4.3, 30.75, 31.2, 0, .1)      # the slab of the name, without its letters
        w.box(STONE, MID - 1.9, MID + 1.9, 34.9, 35.1, 0, .12)
    else:
        m.flat(STONE, s.box(a, -.3, b, deep), FLOOR)
        m.face(STONE, [(a - .3, -out - .3, 26.25), (b + .3, -out - .3, 26.25), (b + .3, -.3, FLOOR), (a - .3, -.3, FLOOR)], (0, -1, 2))
        for u, q in ((a - .3, -1), (b + .3, 1)):
            m.face(STONE, [(u, -out - .3, FOOT), (u, -.3, FOOT), (u, -.3, FLOOR), (u, -out - .3, 26.25)], (q, 0, 0))
    # The second door, behind three piers and a low wall.
    if not m.near:
        w.relief(DARK, s.box(1.15, 27.2, 6.75, 30.05), .04, .04, "none")
        w.box(STONE, 3.6, 4.3, 27.2, 30.05, 0, .1, (0, 1))
        return
    back = m.front((1.15, 1.4), (6.75, 1.4), (4, 9))
    back.relief(GLASS, s.box(0, 27, 5.6, 30.05), 0, 0, "none")
    for u, q in ((1.15, 1), (6.75, -1)):
        m.face(STONE, [(u, 0, 27.2), (u, 1.4, 27.2), (u, 1.4, 30.05), (u, 0, 30.05)], (q, 0, 0))
    m.flat(STONE, s.box(1.15, 0, 6.75, 1.4), 30.05, False)
    m.flat(STONE, s.box(1.15, 0, 6.75, 1.4), 27.2)
    for x in (1.4, 3.95, 6.5):
        m.box(STONE, x - .27, -.1, x + .27, .45, 27.0, 30.08)
    for x in (.7, 1.4, 2.1, 3.5, 4.2, 4.9):
        back.box(DARK, x - .05, x + .05, 27.2, 30.05, 0, .1, (0, 1))
    w.box(STONE, 1.05, 6.85, 26.95, 27.2, 0, .16)
    w.box(STONE, 1.1, 6.8, 30.75, 31.2, 0, .1)
    m.window(w, 8.08, .85, *GROUND)


def byng(m):
    """The side towards Byng Place: small windows at the corner, a column of balconies, and the tall windows of the hall."""
    w = m.front((-3.03, 32.32), (NORTH, SIDE), (9, 17))
    at = lambda v: 32.32 - v
    for z0, z1 in ((29.25, 29.7), (32.75, 34.15), (35.8, 37.2), (38.85, 40.2), (41.9, 42.5)):
        m.window(w, at(4.5), .62, z0, z1, 3, 1 if z1 - z0 < 1 else 3)
    x = at(9.15)
    for z0, z1 in ((30.55, 33.35), (33.75, 36.1), (36.65, 39.1), (39.55, 42.6)):
        m.window(w, x, .85, z0, z1, 3, 4)
    for z in (33.6, 36.5, 39.4) if m.near else ():
        w.box(STONE, x - 1.15, x + 1.15, z - .2, z + .02, 0, .95)
        w.box(SASH, x - 1.1, x + 1.1, z + .1, z + 1.12, .82, .9)
        for q in (-1, 1):
            w.box(SASH, x + q * 1.07 - .04, x + q * 1.07 + .04, z + .1, z + 1.12, 0, .82)
        for k in range(12):                  # the ribs of the white panels
            y = x - 1.05 + k * 2.1 / 11
            w.box(SASH, y - .05, y + .05, z, z + 1.15, .9, .95, (1,))
    for z in (33.6, 36.5, 39.4) if not m.near else ():
        w.box(SASH, x - 1.1, x + 1.1, z - .2, z + 1.12, 0, .92)
    # The side door, with a landing and steps along the wall.
    w.relief(RED, s.box(x - .95, 27.1, x + .95, 28.6), .04, .04, "none")
    w.relief(DARK, s.box(x - .95, 28.6, x + .95, 29.85), .04, .04, "none")
    if m.near:
        w.relief(SASH, s.box(x - 1.05, 27.1, x + 1.05, 29.95).difference(s.box(x - .95, 27, x + .95, 29.85)), 0, .08)
        w.relief(DARK, s.box(x - .03, 27.1, x + .03, 28.6), .05, .05, "none")
    out, landing, low = NORTH - 1.5, 27.05, 26.1
    m.box(STONE, out, 7.8, NORTH, 10.5, FOOT, landing, (0,))
    if m.near:
        for k in range(5):
            m.box(STONE, out, 10.5, NORTH, 10.5 + (5 - k) * .36, FOOT, low + (k + 1) * (landing - low) / 6, (0,))
        for v0, v1, z0, z1 in ((7.85, 10.5, landing, landing), (10.5, 12.3, landing, low + .1)):
            m.beam(DARK, (out + .07, z0 + .95, -v0), (out + .07, z1 + .95, -v1), .08, .08, (1, 0, 0))
        for v, z in ((7.9, landing), (10.5, landing), (12.25, low)):
            m.box(DARK, out + .02, v - .05, out + .12, v + .05, z - .1, z + .95, (0,))
    else:
        m.face(STONE, [(out, 10.5, landing), (NORTH, 10.5, landing), (NORTH, 12.6, low - .05), (out, 12.6, low - .05)], (0, 1, 2))
        m.face(STONE, [(out, 10.5, FOOT), (out, 12.6, FOOT), (out, 12.6, low - .05), (out, 10.5, landing)], (-1, 0, 0))
        m.face(STONE, [(out, 12.6, FOOT), (NORTH, 12.6, FOOT), (NORTH, 12.6, low - .05), (out, 12.6, low - .05)], (0, 1, 0))
    # The hall.
    for v in (15.4, 27.8):
        m.window(w, at(v), .72, 35.2, 37.85, 3, 4)
        m.window(w, at(v), .92, 40.25, 42.05, 3, 3)
    for v in (18.5, 21.6, 24.6):
        x = at(v)
        if m.near:                           # a pale strip over both storeys, with a carved panel between the windows
            w.relief(STONE, s.box(x - 1.0, 33.4, x + 1.0, 42.2), .03, .03, "none")
            w.box(STONE, x - .82, x + .82, 38.05, 40.15, .03, .1)
            for z, h, e in ((38.3, .5, -.3), (38.95, .45, .25), (39.55, .4, -.15)):
                w.box(STONE, x + e - .42, x + e + .42, z, z + h, .1, .22)
        else:
            w.relief(STONE, s.box(x - 1.0, 33.4, x + 1.0, 42.2), .02, .02, "none")
        m.window(w, x, .84, 33.5, 37.9, 3, 6, .03)
        m.window(w, x, .84, 40.3, 42.05, 3, 3, .03)
    a, b = at(26.2), at(16.9)
    w.box(STONE, a, b, 32.95, 33.2, 0, .75)
    if m.near:
        for z in (33.3, 33.95):
            w.box(DARK, a, b, z, z + .08, .62, .7)
        for x in np.linspace(a + .05, b - .05, 19):
            w.box(SASH, x - .09, x + .09, 33.2, 34.05, .63, .69, (0,))
        for v in (12.4, 30.7):               # rain pipes with wide heads
            x = at(v)
            w.box(DARK, x - .09, x + .09, FOOT, 43.0, 0, .18, (0,))
            w.box(DARK, x - .5, x + .5, 42.95, 43.35, 0, .3)
    for v, half in ((15.4, .8), (18.5, .92), (21.6, .92), (24.6, .92), (27.8, .8)):
        m.window(w, at(v), half, 27.9, 28.85, 3, 2)


def others(m):
    """The sides that no photo shows, with plain windows."""
    for a, b, inside, rows in (((LONG, 11), (51.66, 29.2), (48, 20), (GROUND, FIRST, SECOND, THIRD)), ((51.66, 29.2), (44.91, 29.2), (48, 20), (GROUND, FIRST, SECOND, THIRD)),
                               ((11.7, 32.32), (-3.03, 32.32), (4, 20), (GROUND, FIRST, SECOND, THIRD)), ((44.92, 32.32), (12, 32.32), (30, 25), (GROUND, (31.0, 33.4))),
                               ((11.7, 17.8), (11.7, 32.2), (4, 25), (SECOND, THIRD)), ((44.4, 17.6), (11.7, 17.6), (30, 9), (SECOND, THIRD)), ((44.4, 29.1), (44.4, 19.6), (48, 24), (SECOND, THIRD))):
        w = m.front(a, b, inside)
        n = max(1, round((w.length - 1) / 3))
        for z0, z1 in rows:
            if m.near:
                for k in range(n):
                    m.window(w, .5 + (k + .5) * (w.length - 1) / n, .85, z0, z1, 3, 3)
            else:
                w.relief(GLASS, s.box(1, z0 + .5, w.length - 1, z1 - .4), .04, .04, "none")


HERE, POINT = Path(__file__).parent, (529756, 182072)
for near, end in ((True, ""), (False, "-far")):
    m = Union(near)
    shell(m)
    malet(m)
    byng(m)
    others(m)
    m.finish(HERE / f"student-central{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
