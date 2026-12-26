"""Queen Anne Court, the east river block. OSM relation/3206883 v23, which has no parts."""
from pathlib import Path

import numpy as np
import shapely as s
from court import CAP, DEEP, EAVES, FAR, MATERIALS, ROOF, Block, Site, chimney, court_wall, far_block, far_range, hip, quads, range_front, save, slab, solid
from kit import Model

POINT = (538617, 177998)
WEST, EAST, NORTH, SOUTH = -48.35, 0, -6.31, -69.97
C = -21.71
GATES = (-9.8, -66.43)                                 # where the ways through the blocks reach the court
COURT = s.Polygon([(-30.23, -62.86), (-25.94, -62.86), (-25.94, GATES[1]), (-17.57, GATES[1]), (-17.57, -62.86),
                   (-13.32, -62.86), (-13.32, -45.2), (-14.27, -45.2), (-14.27, -31), (-13.32, -31), (-13.32, -13.4),
                   (-17.57, -13.4), (-17.57, GATES[0]), (-25.94, GATES[0]), (-25.94, -13.4), (-30.23, -13.4),
                   (-30.23, -30.84), (-29.25, -30.84), (-29.25, -45.2), (-30.23, -45.2)])


def blocks(site):
    # Both ways through are open to the sky behind the front wall (photo 39 and the survey).
    north = Block(site, C, 27, 6.7, NORTH, "N", 14.5, [(6.7, 3.9, 2.1, CAP, False), (3.9, -3.1, 2.1, ROOF, False), (-3.1, GATES[0], 1.6, 7.5, True)],
                  [(22.5, 2.4, 21.5), (17.2, 2.6, 22.6), (10.6, 2.6, 22.6), (-11.3, 2.6, 22.6), (-17.3, 2.6, 22.6), (-23.5, 2.6, 21.6)], [(EAST - C, 26.55)], [24.2])
    south = Block(site, C, 27, -83.15, SOUTH, "S", 14.5, [(-83.15, -80.3, 2.1, CAP, False), (-80.3, -73.6, 2.1, ROOF, False), (-73.6, GATES[1], 1.6, 7.5, True)],
                  [(17.1, 2.4, 22.5), (10.9, 2.4, 22.5), (7.2, 1.6, 22.2), (-5.3, 1.6, 22.5), (-10.8, 2.4, 22.6), (-17.9, 2.4, 22.6), (-23.7, 2, 22.5)], [(EAST - C, 26.55)], [24.2])
    return north, south


def roofs(site):
    """Two ridges on the west range and one on the east range."""
    site.deck("lead", s.box(WEST, SOUTH, EAST, NORTH).difference(COURT), EAVES - .1)
    for u0, u1, y in ((-46.9, -39.7, 16.1), (-39.1, -31.9, 16.35), (-13.32, -.4, 16.4)):
        hip(site, u0, SOUTH, u1, NORTH, EAVES - .15, y, 0)
    site.deck("lead", s.box(-41, SOUTH, -38, NORTH), 14.5)


# The survey has the chimneys of the west range only at its ends. Photos 10 and 19 show three on each half.
STACKS = [(-39.1, v) for v in (-68, -59.9, -52.1, -24.3, -16.6, -8.6)] + [(-6.8, v) for v in (-60.1, -52.1, -24.3, -16.2)]


def full():
    m = Model(MATERIALS)
    site = Site(m, (538617, 178042), 30.14, POINT)
    for b in blocks(site):
        b.build()
    range_front(site, WEST, SOUTH, NORTH, "W")
    range_front(site, EAST, SOUTH, NORTH, "E")
    c = np.array(COURT.exterior.coords)
    for a, b in zip(c, c[1:]):
        court_wall(site, a, b, COURT, abs(a[1] - b[1]) < .01 and any(abs(a[1] - g) < .01 for g in GATES))
    roofs(site)
    mid = (NORTH + SOUTH) / 2
    for u, v in STACKS:
        chimney(site, u, v, 1.3, 2, 14.3, 19.4)
    chimney(site, -43.4, mid, .9, 1.3, 15, 17.4)
    return m


def far():
    m = Model(FAR)
    site = Site(m, (538617, 178042), 30.14, POINT)
    for b in blocks(site):
        far_block(b)
    far_range(site, WEST, SOUTH, NORTH, "W", -30.23)
    far_range(site, EAST, SOUTH, NORTH, "E", -13.32)
    for v, back, side in ((GATES[0], NORTH, "S"), (GATES[1], SOUTH, "N")):   # the links between the ranges
        w = site.front(-21.755, v, side)
        solid(w, "stone", s.box(-4.18, DEEP, 4.18, EAVES).difference(w.opening(0, 1.6, DEEP, 7.5, True, 4)), -abs(back - v), 0)
        for q in (-1, 1):
            u0, u1 = sorted((-21.755 + q * 4.18, -21.755 + q * 8.45))
            v0, v1 = sorted((back, -13.4 if side == "S" else -62.86))
            slab(site, "stone", s.box(u0, v0, u1, v1).exterior.coords[:-1], DEEP, EAVES)
    for u, x, side in ((-30.23, -29.25, "E"), (-13.32, -14.27, "W")):
        slab(site, "stone", s.box(min(u, x), -45.2, max(u, x), -31).exterior.coords[:-1], DEEP, EAVES)
        for v, n in ((-22.2, (-1, 0, 1)), (-54, (-1, 0, 1))):
            quads(site.front(u, v, side), "pane", [4.3 * k for k in n], ((1.6, 4.0), (6.7, 9.2)), .6, 0)
    roofs(site)
    for u, v in STACKS:
        slab(site, "stone", s.box(u - .75, v - 1.1, u + .75, v + 1.1).exterior.coords[:-1], 14, 19.4)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    save(full(), here.with_name("queen-anne-court.glb"))
    save(far(), here.with_name("queen-anne-court-far.glb"))
