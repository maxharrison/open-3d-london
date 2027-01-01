"""26 Bedford Way: the north-west end of the long range by Denys Lasdun and Partners.

No photo at hand shows this end from near. OSM gives the plan, the entrance and its steps, and the survey the roofs. All the rest is guessed:
the front of the Institute of Education and of the other end goes on here. lasdun.py tells how u, v and z lie."""

from pathlib import Path

import shapely as s

from lasdun import CONCRETE, DARK, FOOT, GLASS, PALE, RAIL, ROOF, WALL, Lasdun

END, BLOCK = -40.52, (-26.5, -15.34)
DOOR, LANDING = -30.35, 26.6                 # the middle of the entrance, and its floor at the head of the steps


def entrance(m):
    """Steps from the pavement to the door under the storeys above."""
    a, b = DOOR - 1.6, DOOR + 1.6
    m.stair(a, b, 2.9, 25.25, 0, LANDING)
    m.block(PALE, s.box(a, WALL, b, 0), FOOT, LANDING)
    w = m.front((a, WALL), (b, WALL), (DOOR, -9))
    if not m.near:
        return
    for x in (.05, 1.6, 3.15):
        w.box(DARK, x - .05, x + .05, LANDING, 29.2, 0, .1, (0, 1))
    w.box(DARK, 0, b - a, 29.2, 29.4, 0, .12)
    for u in (a + .1, b - .1):
        m.slope(RAIL, u, 2.85, 26.2, .1, LANDING + 1.0, .1, .1)
        m.box(RAIL, u - .05, 2.8, u + .05, 2.9, 25.1, 26.2)
        m.box(RAIL, u - .05, .1, u + .05, .2, LANDING - .1, LANDING + 1.0)


HERE, POINT = Path(__file__).parent, (529912, 182220)
for near, end in ((True, ""), (False, "-far")):
    m = Lasdun(near, 25.1)
    m.upper(0, END)
    m.lower(0, END, WALL)
    m.colonnade(END, BLOCK[0], DOOR)
    m.colonnade(BLOCK[1], 0)
    m.closed_block(*BLOCK)
    m.tower(-26.74)
    m.box(ROOF, -13.5, -15.5, -2.0, -9.0, 47.4, 48.6)
    entrance(m)
    m.finish(HERE / f"26-bedford-way{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
