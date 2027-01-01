"""The Fitzrovia Chapel, by John Loughborough Pearson, 1891 to 1892, once the chapel of the Middlesex Hospital: red brick with a round east end,
a low aisle, a round turret beside the door and a slate roof behind its parapets. Only its outside is modelled.

OSM gives the plan. Two photos from the garden give the heights and the windows, and two older ones, taken when it stood free, the roof and
the west side. block.py tells how u, v and z lie."""

from pathlib import Path

import numpy as np
import shapely as s

from block import DARK, FOOT, GLASS, Block

BRICK, STONE, SLATE, TILE = "brick", "stone", "slate", "tile"
LOOKS = {BRICK: (0xA97969, 0, .9), STONE: (0xD3CCBE, 0, .85), GLASS: (0x39444C, .1, .3), SLATE: (0x5E5F63, 0, .85), TILE: (0x84584C, 0, .9), DARK: (0x3E2A20, 0, .7)}
WALL, WEST, AISLE = -18.4, -22.9, -17.75     # the walls of the nave and the outer wall of the aisle
SOUTH, BEND, END = 37.45, 55.8, 58.1         # the south end, where the round end starts, and its tip
COPING, EAVE, RIDGE = 35.8, 34.9, 37.4
MID, HALF = (WALL + WEST) / 2, (WALL - WEST) / 2


def lancet(m, w, c, half, z0, z1, stone=.16, d=0):
    """A window with a round, slightly pointed head in a stone frame."""
    spring = z1 - half * 1.2
    t = np.radians(np.linspace(0, 90, 5 if m.near else 3))[1:]
    side = [(half * np.cos(q), spring + (z1 - spring) * np.sin(q)) for q in t]
    shape = s.Polygon([(c - half, z0), (c + half, z0), (c + half, spring), *[(c + x, z) for x, z in side], *[(c - x, z) for x, z in side[-2::-1]], (c - half, spring)])
    if m.near:
        w.relief(STONE, shape.buffer(stone, join_style="mitre", mitre_limit=2).difference(shape), d, d + .08)
    w.relief(GLASS, shape, d + .03, d + .03, "none")


def curve(centre, radius, a0, a1, n):
    t = np.radians(np.linspace(a0, a1, n + 1))
    return [(centre[0] + radius * np.cos(x), centre[1] + radius * np.sin(x)) for x in t]


HERE, POINT = Path(__file__).parent, (529267, 181648)
for near, end in ((True, ""), (False, "-far")):
    m = Block(near, 28.01, LOOKS)
    # The nave with its round end, its parapet and its roof.
    tip = curve((MID, BEND), HALF, 0, 180, 14 if near else 10)
    walls = [(WALL, SOUTH), *tip, (WEST, SOUTH)]
    m.sweep(BRICK, walls, [(0, FOOT), (0, COPING)], True)
    if near:
        m.sweep(STONE, [(WALL, 45.0), *tip, (WEST, 45.0)], [(0, COPING - .22), (.1, COPING - .2), (.1, COPING), (-.3, COPING + .02), (-.3, COPING - .4)], ends=False)
    inside = (lambda p: (MID + (p[0] - MID) * .88, p[1] - (.28 if p[1] > BEND else 0))) if near else (lambda p: p)
    low = COPING - .3 if near else COPING
    peak = (MID, BEND - .4)
    for q in (-1, 1):
        x = MID + q * (HALF - (.28 if near else 0))
        m.face(SLATE, [(x, 44.9, low), (x, BEND, low), (*peak, RIDGE), (MID, 44.9, RIDGE)], (q, 0, 2))
    rim = [inside(p) for p in tip]
    for a, b in zip(rim, rim[1:]):
        m.face(SLATE, [(*a, low), (*b, low), (*peak, RIDGE)], ((a[0] + b[0]) / 2 - MID, .5, 2))
    # The older south part: eaves of tiles without a parapet, and a hipped end.
    x0, x1, y0, y1 = WEST - .35, WALL + .35, SOUTH, 45.0
    hip = SOUTH + 2.2
    m.face(TILE, [(x1, y0, COPING), (x1, y1, COPING), (MID, y1, 37.9), (MID, hip, 37.9)], (1, 0, 2))
    m.face(TILE, [(x0, y0, COPING), (x0, y1, COPING), (MID, y1, 37.9), (MID, hip, 37.9)], (-1, 0, 2))
    m.face(TILE, [(x0, y0, COPING), (x1, y0, COPING), (MID, hip, 37.9)], (0, -1, 2))
    m.face(BRICK, [(x0, y1, COPING), (x1, y1, COPING), (MID, y1, 37.9)], (0, 1, 0))
    for x, q in ((x0, -1), (x1, 1)):
        m.box(DARK, min(x, x - q * .35), y0, max(x, x - q * .35), y1, COPING - .15, COPING, (1,))
    # The low aisle under a roof of tiles, with a pier at its end.
    m.box(BRICK, WALL - .05, 44.3, AISLE, 55.6, FOOT, 30.3, (0, 1))
    m.face(TILE, [(AISLE + .12, 44.3, 30.25), (AISLE + .12, 55.6, 30.25), (WALL, 55.6, 30.95), (WALL, 44.3, 30.95)], (1, 0, 2))
    m.face(BRICK, [(AISLE, 55.6, 30.3), (WALL, 55.6, 30.3), (WALL, 55.6, 30.93)], (0, 1, 0))
    m.box(BRICK, WALL - .05, 55.4, AISLE + .1, 56.2, FOOT, 31.0, (0,))
    if near:
        m.box(STONE, WALL - .05, 55.3, AISLE + .2, 56.3, 31.0, 31.15, ())
    # The round turret beside the door.
    middle, r = (-18.0, 41.75), 2.25
    round_ = [(WALL, 39.5), *curve(middle, r, -78, 78, 12 if near else 8), (WALL, 44.0)]
    m.sweep(BRICK, round_, [(0, FOOT), (0, 34.1)])
    m.flat(SLATE, s.Polygon(round_), 34.0)
    if near:
        m.sweep(STONE, round_, [(0, 33.95), (.09, 33.97), (.09, 34.15), (-.25, 34.17), (-.25, 34.0)])
    # The lower west side, as an older photo shows it.
    m.block(BRICK, s.Polygon([(WEST + .05, 39.6), (-24.7, 39.65), (-24.4, SOUTH), (WEST + .05, SOUTH)]), FOOT, 33.2, SLATE)
    # Windows and the door.
    w = m.front((WALL, 44.5), (WALL, BEND), (MID, 50))
    for v in (46.1, 48.8, 51.5, 54.2):
        lancet(m, w, v - 44.5, .52, 31.35, 34.2)
        if near:
            w.relief(STONE, s.box(v - 44.5 - .05, 31.35, v - 44.5 + .05, 33.7), .05, .05, "none")
    w = m.front((WEST, BEND), (WEST, 45.5), (MID, 50))
    for v in (46.1, 48.8, 51.5, 54.2):
        lancet(m, w, BEND - v, .52, 31.35, 34.2)
    for t in (24, 57, 90, 123, 156):
        c, x = np.radians(t), np.radians(9)
        a, b = ((MID + HALF * np.cos(c + q * x) * 1.0, BEND + HALF * np.sin(c + q * x) * 1.0) for q in (-1, 1))
        w = m.front(a, b, (MID, BEND))
        lancet(m, w, w.length / 2, .22, 31.4, 33.9, .13, .05)
    for t in (-32, 12):
        c, x = np.radians(t), np.radians(8)
        a, b = ((middle[0] + r * np.cos(c + q * x), middle[1] + r * np.sin(c + q * x)) for q in (-1, 1))
        w = m.front(a, b, middle)
        lancet(m, w, w.length / 2, .2, 30.9, 32.1, .12, .05)
    w = m.front((WALL, SOUTH), (WALL, 39.5), (MID, 40))
    w.relief(DARK, w.opening(1.0, .62, FOOT, 30.35, True, 8 if near else 2), .04, .04, "none")
    if near:
        w.relief(BRICK, w.opening(1.0, .8, FOOT, 30.6, True, 8).difference(w.opening(1.0, .62, FOOT - 1, 30.35, True, 8)), 0, .1)
    m.finish(HERE / f"fitzrovia-chapel{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
