"""The eastern offices of Fitzroy Place on the corner of Mortimer Street and Cleveland Street: a white grid with a slanting stone panel beside
the window in each field, and glass storeys that step back on top.

OSM gives the plan and the survey the heights. A photo from Mortimer Street, measured with the plan, gives the grid, and others show its
fields from near. The other sides follow it and are guessed. block.py tells how u, v and z lie."""

from pathlib import Path

import numpy as np
import shapely as s

from block import DARK, FOOT, GLASS, RIB, LOOKS, SLATE, STONE, WHITE, Block

A, B, SOUTH, NORTH = .3, 42.9, .3, 44.0
LINES = 31.9, 35.8, 39.6, 43.2, 46.8, 51.2
STREET = 27.5


def grid(m, w, n, corner=0):
    """The front: frames, and in each field a window beside a panel that slants out to the frame.
    corner keeps the first field clear of the one round the corner."""
    step, bar, deep = w.length / n, .17, .7
    fields = [s.box(k * step + bar + (corner if k == 0 else 0), z0 + bar, (k + 1) * step - bar, z1 - bar) for k in range(n) for z0, z1 in zip(LINES, LINES[1:])]
    lower = [s.box(k * step + .3 + (corner if k == 0 else 0), FOOT - 1, (k + 1) * step - .3, LINES[0] - bar) for k in range(n)]
    wall = s.box(0, FOOT, w.length, LINES[-1])
    if not m.near:
        w.relief(WHITE, wall, 0, 0, "none")
        for k in range(n):
            for z0, z1 in zip(LINES, LINES[1:]):
                w.relief(GLASS, s.box(k * step + .3, z0 + .3, (k + .45) * step, z1 - .3), .05, .05, "none")
            w.relief(GLASS, s.box(k * step + .3, STREET, (k + 1) * step - .3, LINES[0] - .3), .05, .05, "none")
        return
    w.relief(WHITE, wall.difference(s.union_all([*fields, *lower])), 0, 0, "none")
    for hole in fields:
        w.reveal(WHITE, hole, -deep)
        x0, z0, x1, z1 = hole.bounds
        mid = x0 + (x1 - x0) * .47
        w.relief(DARK, s.box(x0, z0, mid, z1), -deep, -deep, "none")
        w.relief(GLASS, s.box(x0 + .08, z0 + .08, mid - .1, z1 - .08), -deep + .02, -deep + .02, "none")
        t = np.array([w.at(mid, z0, -deep), w.at(x1, z0, -.05), w.at(x1, z1, -.05), w.at(mid, z1, -deep)])
        t = t[[[0, 1, 2], [0, 2, 3]]]
        m.add(STONE, t[:, ::-1] if w.flip else t)
    for hole in lower:
        w.reveal(WHITE, hole, -1.0)
        w.relief(DARK, hole, -1.0, -1.0, "none")
        x0, _, x1, z1 = hole.bounds
        w.relief(GLASS, s.box(x0 + .1, STREET + .2, x1 - .1, z1 - .5), -.97, -.97, "none")
    m.sweep(WHITE, [w.a, w.b], [(0, FOOT), (0, STREET + .05), (-1.0, STREET + .05)])


def glazed(m, w, z0, z1):
    """A storey of glass between white fins."""
    m.pane(w, .3, w.length - .3, z0, z1, max(1, round(w.length / 1.5)))
    if m.near:
        n = round(w.length / 3.05)
        for k in range(n + 1):
            x = .15 + k * (w.length - .3) / n
            w.box(WHITE, x - .12, x + .12, z0 - .2, z1 + .4, 0, .5, (0, 4))


def plain(m, w, n):
    """A side with a window in each field of a flat grid."""
    step = w.length / n
    for k in range(n):
        for z0, z1 in zip(LINES, LINES[1:]):
            m.pane(w, (k + .5) * step - 1.1, (k + .5) * step + 1.1, z0 + .5, z1 - .4, 2)
        m.pane(w, (k + .5) * step - 1.2, (k + .5) * step + 1.2, STREET + .2, LINES[0] - .4, 2)


HERE, POINT = Path(__file__).parent, (529317, 181654)
for near, end in ((True, ""), (False, "-far")):
    m = Block(near, 27.61, LOOKS | {STONE: (0xC6C3BD, 0, .9)})
    plan = s.Polygon([(A, SOUTH), (B, SOUTH), (42.5, 44.6), (42.2, 54.1), (8.8, 53.5), (9.0, NORTH), (A, NORTH)])
    ring = np.asarray(plan.exterior.coords)[:-1]
    m.sweep(WHITE, [ring[2], ring[3], ring[4], ring[5], ring[6], ring[0]], [(0, FOOT), (0, LINES[-1])])
    m.flat(SLATE, plan, LINES[-1] - .02)
    for box, z0, z1 in (((A + .2, 3.2, 40.8, 53.2), 51.1, 57.9), ((A + .3, 7.4, 38.4, 53.1), 57.8, 61.0), ((7.8, 12.0, 35.0, 53.0), 60.9, 63.7)):
        shape = s.box(*box).intersection(plan.buffer(-.15, join_style="mitre"))
        m.block(WHITE if z1 < 63 else SLATE, shape, z0, z1, SLATE)
    south, east = m.front((A, SOUTH), (B, SOUTH), (20, 20)), m.front((B, SOUTH), (42.5, 44.6), (20, 20))
    grid(m, south, 14)
    grid(m, east, 14, 1.0)
    w = m.front((A, NORTH), (A, SOUTH), (20, 20))
    plain(m, w, 12)
    if near:                                 # the dark slots beside the corner on Mortimer Street
        for z0, z1 in zip(LINES, LINES[1:]):
            w.relief(DARK, s.box(w.length - 1.9, z0 + .15, w.length - .8, z1 - .15), .06, .06, "none")
    glazed(m, m.front((A + .2, 3.2), (40.8, 3.2), (20, 20)), 51.6, 54.2)
    glazed(m, m.front((A + .2, 3.2), (40.8, 3.2), (20, 20)), 54.9, 57.4)
    glazed(m, m.front((40.8, 3.2), (40.8, 53), (20, 20)), 51.6, 54.2)
    glazed(m, m.front((40.8, 3.2), (40.8, 53), (20, 20)), 54.9, 57.4)
    glazed(m, m.front((A + .3, 7.4), (38.4, 7.4), (20, 20)), 58.2, 60.5)
    m.finish(HERE / f"fitzroy-place-east-offices{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
