"""King Charles Court, the west river block. OSM relation/14291263 v11 and its four parts."""
from pathlib import Path

import numpy as np
import shapely as s
from court import CAP, DEEP, EAVES, FAR, MATERIALS, TRIM, WALL, Block, Site, chimney, court_wall, far_block, far_range, hip, quads, range_front, save, slab
from kit import Model

POINT = (538500, 177930)
WEST, EAST, INNER_W, INNER_E, NORTH, SOUTH = -24.4, 19.55, -12.2, 4.85, -15.5, -81.1
C = -5.74
STAIR = s.box(-3.15, SOUTH, INNER_E, -78.2)           # a small projection in the corner of the court


def blocks(site):
    north = Block(site, C, 26.54, -4.2, NORTH, "N", 14.1,
                  [(-4.2, -5.2, 2.1, CAP, False), (-5.2, -7.2, 1.45, 4.5, True), (-7.2, NORTH, 1.6, 7.5, True)],
                  [(18.4, 1.5, 23.7), (11.9, 1.5, 23.7), (-9.6, 1.6, 23.7), (-15.9, 1.6, 23.7), (-21.9, 2, 23.7)],
                  [(-26.1, -18.66), (INNER_W - C, INNER_E - C), (EAST - C, 26.09)], (-22.6, -4.3, 4.2, 8.3))
    south = Block(site, C, 26.7, -93.15, SOUTH, "S", 14.1,
                  [(-93.15, -86, 2.1, CAP, False), (-86, SOUTH, 1.6, 7.5, True)],
                  [(18.4, 1.6, 23.7), (11.9, 1.6, 23.7), (-9.6, 1.6, 23.7), (-15.9, 1.6, 23.7), (22.4, 2, 22.4)],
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
    hip(site, INNER_E, SOUTH, EAST, NORTH, EAVES, 17.4, 0)
    hip(site, WEST, SOUTH, INNER_W, NORTH, EAVES - .02, 16.6, 0)
    mid = (NORTH + SOUTH) / 2
    for v in (-25, -18, -11, 11, 18, 25):
        chimney(site, 10.6, mid + v, 1.2, 2, 15, 19.7)
    chimney(site, 14.4, mid, .9, 1.3, 15, 18.3)
    for v in (-22, 22):
        chimney(site, -15.5, mid + v, 1.2, 2, 15, 18.9)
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
    hip(site, INNER_E, SOUTH, EAST, NORTH, EAVES, 17.4, 0)
    hip(site, WEST, SOUTH, INNER_W, NORTH, EAVES, 16.6, 0)
    mid = (NORTH + SOUTH) / 2
    for u, v, top in [(10.6, k, 19.7) for k in (-25, -18, -11, 11, 18, 25)] + [(-15.5, k, 18.9) for k in (-22, 22)]:
        slab(site, "stone", s.box(u - .7, mid + v - 1.1, u + .7, mid + v + 1.1).exterior.coords[:-1], 14.5, top)
    for u, side in ((INNER_W, "E"), (INNER_E, "W")):
        quads(site.front(u, mid, side), "pane", np.arange(-7, 8) * 4.1, ((1.6, 4.0), (6.7, 9.2)), .6, 0)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    save(full(), here.with_name("king-charles-court.glb"))
    save(far(), here.with_name("king-charles-court-far.glb"))
