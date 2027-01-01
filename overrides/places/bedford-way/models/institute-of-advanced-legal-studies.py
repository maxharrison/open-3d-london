"""The Institute of Advanced Legal Studies: the south-east end of the long range by Denys Lasdun and Partners on Bedford Way, with the open
porch at the corner of Russell Square, its free standing columns and the stair up to the door.

OSM gives the plan and the survey the roofs. Two photos of the corner, one of them measured with the plan, give the storeys, the columns, the
closed block with its slanting top and the stair. The door behind the stair and the back are guessed. lasdun.py tells how u, v and z lie."""

from pathlib import Path

import numpy as np
import shapely as s

from lasdun import CONCRETE, DARK, FOOT, GLASS, PALE, RAIL, ROOF, UNDER, Lasdun

PARTY, END, BLOCK = 146.3, 189.72, (164.6, 175.5)
DEEP, FLOOR, LANDING = -8.4, 25.34, 27.58    # the back wall of the porch, its floor, and the landing at the head of the stair
STAIR = 176.5, 180.4                         # the stair between its two walls
EDGE = -2.95                                 # the front of the landing


def porch(m):
    """The open corner under the storeys above."""
    a, b = BLOCK[1], END
    m.flat(CONCRETE, s.box(a, DEEP, b, 0).difference(s.Polygon([(b - .6, 0), (b, -.6), (b, 0)])), UNDER, False)
    m.face(CONCRETE, [(a, DEEP, FOOT), (b, DEEP, FOOT), (b, DEEP, UNDER), (a, DEEP, UNDER)], (0, 1, 0))
    m.face(CONCRETE, [(a, DEEP, FOOT), (a, -2.9, FOOT), (a, -2.9, UNDER), (a, DEEP, UNDER)], (1, 0, 0))
    m.face(DARK, [(a - .4, -2.9, 31.6), (a - .4, 0, 31.6), (a - .4, 0, UNDER), (a - .4, -2.9, UNDER)], (1, 0, 0))
    m.block(PALE, s.box(a, DEEP, b - .1, -.05), FOOT, FLOOR)
    for u0, u1, v0, v1 in ((187.1, 189.0, -4.25, -3.8), (185.8, 186.25, -2.75, -1.35), (180.45, 180.95, -3.0, -1.5), (175.75, 176.25, -2.9, -1.3)):
        m.box(CONCRETE, u0, v0, u1, v1, FLOOR - .1, UNDER, (0, 1))
    # The stair climbs to a landing in front of the door.
    u0, u1 = STAIR
    m.stair(u0, u1, 1.55, FLOOR, EDGE, LANDING)
    m.block(PALE, s.box(a, DEEP, u1 + .25, EDGE), FLOOR - .1, LANDING)
    m.box(PALE, u1, DEEP, u1 + .25, EDGE, LANDING - .1, LANDING + 1.0)
    for u in (u0 - .25, u1):                 # a wall on each side, with a rail on it
        side = [(1.0, FOOT), (1.0, FLOOR + .55), (EDGE, LANDING + .3), (EDGE, FOOT)]
        for q, x in ((-1, u), (1, u + .25)):
            m.face(PALE, [(x, v, z) for v, z in side], (q, 0, 0))
        m.face(PALE, [(u, 1.0, FOOT), (u + .25, 1.0, FOOT), (u + .25, 1.0, FLOOR + .55), (u, 1.0, FLOOR + .55)], (0, 1, 0))
        m.face(PALE, [(u, 1.0, FLOOR + .55), (u + .25, 1.0, FLOOR + .55), (u + .25, EDGE, LANDING + .3), (u, EDGE, LANDING + .3)], (0, 1, 2))
        if m.near:
            m.slope(RAIL, u + .125, 1.9, FLOOR + .78, EDGE, LANDING + 1.0, .1, .1)
    back = m.front((a, DEEP), (END, DEEP), (180, -12))
    back.relief(DARK, s.box(.9, LANDING, 4.3, 30.4), .03, .03, "none")
    if not m.near:
        return
    for x in (1.0, 2.1, 3.2):
        back.relief(GLASS, s.box(x, LANDING + .15, x + 1.0, 30.2), .06, .06, "none")
    m.slope(RAIL, sum(STAIR) / 2, 1.6, FLOOR + 1.0, EDGE, LANDING + 1.0, .1, .1)
    for v in (1.55, -.6, -2.85):
        z = FLOOR + (1.55 - v) / (1.55 - EDGE) * (LANDING - FLOOR)
        m.box(RAIL, sum(STAIR) / 2 - .05, v - .05, sum(STAIR) / 2 + .05, v + .05, z - .1, z + 1.0)
    back.box(DARK, .02, END - BLOCK[1] - .1, 29.7, 29.82, 0, .02)


def rail(m):
    """The white rail along the end, where the pavement lies lower than the porch."""
    x = END - .22
    if not m.near:
        m.box(RAIL, x - .05, DEEP, x + .05, -4.4, FLOOR - .1, FLOOR + 1.0)
        return
    for z in (FLOOR + .45, FLOOR + .95):
        m.box(RAIL, x - .05, DEEP, x + .05, -4.4, z, z + .1, ())
    for v in np.linspace(DEEP + .1, -4.45, 3):
        m.box(RAIL, x - .05, v - .05, x + .05, v + .05, FLOOR - .1, FLOOR + .95)


HERE, POINT = Path(__file__).parent, (530017, 182077)
for near, end in ((True, ""), (False, "-far")):
    m = Lasdun(near, 24.7)
    m.upper(PARTY, END)
    m.lower(PARTY, END, DEEP - .05)
    m.colonnade(PARTY, BLOCK[0])
    m.closed_block(*BLOCK)
    m.tower(164.27)
    m.box(ROOF, 148.0, -15.5, 162.0, -9.0, 47.4, 48.6)
    porch(m)
    rail(m)
    m.finish(HERE / f"institute-of-advanced-legal-studies{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
