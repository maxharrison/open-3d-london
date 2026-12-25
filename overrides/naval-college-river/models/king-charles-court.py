"""King Charles Court, the west river block. OSM relation/14291263 v11 and its four parts."""
from pathlib import Path

import numpy as np
import shapely as s
from court import CAP, DEEP, EAVES, FAR, MATERIALS, MIDDLE, ROOF, TRIM, WALL, Block, Site, chimney, court_wall, far_block, far_range, hip, quads, range_front, save, slab
from kit import Model

POINT = (538500, 177930)
WEST, EAST, INNER_W, INNER_E, NORTH, SOUTH = -24.4, 19.55, -12.2, 4.85, -15.5, -81.1
C = -5.74
STAIR = s.box(-3.15, SOUTH, INNER_E, -78.2)           # a small projection in the corner of the court


def blocks(site):
    north = Block(site, C, 26.54, -4.2, NORTH, "N", 14.1,
                  [(-4.2, -5.2, 2.1, CAP, False), (-5.2, -7.2, 1.45, 4.5, True), (-7.2, NORTH, 1.6, 7.5, True)],
                  [(17.2, 1.5, 22.7), (11.2, 1.5, 22.6), (-10.9, 1.6, 22.6), (-17.3, 1.6, 22.5), (-24.4, 2, 22.4)],
                  [(-26.1, -18.66), (INNER_W - C, INNER_E - C), (EAST - C, 26.09)], (-22.6, -4.3, 4.2, 8.3))
    south = Block(site, C, 26.7, -93.15, SOUTH, "S", 14.1,
                  [(-93.15, -86, 2.1, CAP, False), (-86, SOUTH, 1.6, 7.5, True)],
                  [(16.9, 1.6, 22.7), (10.2, 1.6, 22.7), (-6.4, 3, 22), (-20.1, 1.6, 22.2)],
                  [(-26.2, -18.66), (INNER_W - C, INNER_E - C), (EAST - C, 26.25)], (-22.6, -4.3))
    return north, south


def frontispiece(site):
    """The Doric doorway set back between the giant pilasters of the river front (photos 11 and 51)."""
    w = site.front(C, -5.2, "N")
    arch = w.opening(0, 1.45, DEEP, 4.5, True, 10)
    for k, t in enumerate(np.linspace(.12, np.pi - .12, 8)):
        a, b = t - .15, t + .15
        ring = [(r * np.cos(x), 3.05 + r * np.sin(x)) for r, x in ((1.47, a), (2.0, a), (2.0, b), (1.47, b))]
        w.relief(WALL, s.Polygon(ring), 0, .14)
    w.relief("stone", s.Polygon([(-.2, 4.4), (.2, 4.4), (.3, 5.7), (-.3, 5.7)]), 0, .26)
    for q in (-1, 1):
        w.box(TRIM, *sorted((q * 1.5, q * 2.08)), 4.55, 4.85, 0, .22, (4,))
        for y in np.arange(.6, 3.3, .55):
            w.box(WALL, *sorted((q * 1.5, q * 2.08)), y, y + .47, 0, .12, (4,))
    for x in (-1.75, -1.15, -.55, .55, 1.15, 1.75):
        w.box(TRIM, x - .12, x + .12, 5.1, 5.75, 0, .14, (4,))
    w.sweep(TRIM, [(0, 5.75), (.14, 5.8), (.5, 5.95), (.55, 6.2), (0, 6.25)], -2.1, 2.1, False)
    w.relief(WALL, s.box(-1.5, 6.6, 1.5, 7.7).difference(s.box(-1.3, 6.75, 1.3, 7.55)), 0, .1)
    w.box(TRIM, -1.75, 1.75, 7.9, 8.05, 0, .35, (4,))
    w.gable(WALL, -1.75, 1.75, 8.05, .85, 0, .35)
    w.relief(WALL, s.box(-1.5, 9.3, 1.5, 11).difference(s.box(-1.3, 9.5, 1.3, 10.8)), 0, .08)


def roofs(site):
    """Two ridges on the east range, and three low ones behind the balustrade of the west range."""
    for u0, u1 in ((INNER_E, EAST), (WEST, INNER_W)):
        site.deck("lead", s.box(u0, SOUTH, u1, NORTH), EAVES - .1)
    for u0, u1, y in ((INNER_E, 11.35, 16.4), (11.2, 19.4, 16.35), (WEST + .5, -20.2, 15.1), (-20.2, -16.3, 15.4), (-16.3, INNER_W, 15.1)):
        hip(site, u0, SOUTH, u1, NORTH, EAVES - .1 if u0 > 0 else 14.3, y, 0)
    site.deck("lead", s.box(9.7, SOUTH, 13.4, NORTH), 15.1)
    slab(site, "lead", s.box(C - 6.3, NORTH + 1.5, C + 6.3, -5.7).exterior.coords[:-1], ROOF - .1, 19.4)      # over the river gate


STACKS = [(11.2, v) for v in (-78.7, -75.1, -70.7, -61.2, -42.9, -39.3, -34.8, -26.8, -22.3, -18.7)]
SMALL_STACKS = [(-21.4, -21.5, 14.3, 19), (-20.7, -54, MIDDLE - .1, 19.4), (-20.7, -42.3, MIDDLE - .1, 19.5), (-17, -44, MIDDLE - .1, 20.3)]


def full():
    m = Model(MATERIALS)
    site = Site(m, (538481, 177975), 30.2, POINT)
    north, south = blocks(site)
    north.build(sculpture=1)
    south.build()
    frontispiece(site)
    range_front(site, EAST, SOUTH, NORTH, "E", sculpture=True)
    range_front(site, WEST, SOUTH, NORTH, "W", order=True, bays=6)
    court = s.box(INNER_W, SOUTH, INNER_E, NORTH)
    court_wall(site, (INNER_W, SOUTH), (INNER_W, NORTH), court)
    court_wall(site, (INNER_E, -78.2), (INNER_E, NORTH), court)
    slab(site, "stone", STAIR.exterior.coords[:-1], DEEP, 13.2, "lead")
    roofs(site)
    for u, v in STACKS:
        chimney(site, u, v, 1.2, 2, 14.8, 19.65)
    for u, v, low, top in SMALL_STACKS:
        chimney(site, u, v, 1.2, 1.2, low, top)
    chimney(site, 14.4, (NORTH + SOUTH) / 2, .9, 1.3, 15, 17.4)
    pole = site.front(C + .8, -9.8, "N")
    pole.lathe("sash", 0, 0, [(.13, 19), (.09, 24), (.06, 29)], 5)
    return m


def far():
    m = Model(FAR)
    site = Site(m, (538481, 177975), 30.2, POINT)
    for b in blocks(site):
        far_block(b)
    far_range(site, EAST, SOUTH, NORTH, "E", INNER_E)
    far_range(site, WEST, SOUTH, NORTH, "W", INNER_W, order=True, bays=6)
    slab(site, "stone", STAIR.exterior.coords[:-1], DEEP, 13.2, "lead")
    roofs(site)
    mid = (NORTH + SOUTH) / 2
    for u, v, low, deep, top in [(u, v, 14.5, 1.1, 19.65) for u, v in STACKS] + [(u, v, low, .7, top) for u, v, low, top in SMALL_STACKS]:
        slab(site, "stone", s.box(u - .7, v - deep, u + .7, v + deep).exterior.coords[:-1], low, top)
    for u, side in ((INNER_W, "E"), (INNER_E, "W")):
        quads(site.front(u, mid, side), "pane", np.arange(-7, 8) * 4.1, ((1.6, 4.0), (6.7, 9.2)), .6, 0)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    save(full(), here.with_name("king-charles-court.glb"))
    save(far(), here.with_name("king-charles-court-far.glb"))
