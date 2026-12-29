"""Capital Tower, Waterloo Road. The survey separates the two stair cores
from the office slab. Window spacing estimated from the Waterloo Road view."""
import numpy as np

from waterloo import build


def tower(m):
    slab = [(1.6, 16.3), (-15.9, 3), (-1.8, -15.4), (15.6, -2.1)]
    south = [(-.4, -14.4), (9.6, -6.7), (10.6, -7.9), (12.5, -7.7),
             (15.4, -11.5), (14.9, -14), (4.6, -21), (3.3, -20.9), (.3, -17)]
    east = [(6.1, 10.5), (6.7, 12.7), (9.4, 15), (10.9, 14.6), (13, 11.9),
            (13, 10.5), (10.3, 8.4), (8.7, 8.8), (7.8, 8.3)]
    for f in m.walls(slab, "brick", 60):
        f.box("glass", .7, f.length - .7, 2, 59.2, 0, .06)
        f.box("iron", 0, f.length, 59.1, 60.2, 0, .32)
        for x in np.linspace(.72, f.length - .72, 5):
            f.box("brick", x - .54, x + .54, 0, 60, .02, .56)
        if not m.far:
            for z in np.linspace(3.8, 59, 15):
                f.box("iron", .5, f.length - .5, z - .88, z, .06, .19)
                f.box("roof", .5, f.length - .5, z, z + .12, .07, .32)
            for x in np.linspace(1, f.length - 1, 17):
                f.box("iron", x, x + .085, 2, 59.2, .06, .23)
    for ring, z in [(south, 70.4), (east, 64.1)]:
        for f in m.walls(ring, "brick", z):
            if f.length < 2.4:
                continue
            x = f.length / 2
            f.box("iron", x - .6, x + .6, .4, z - 1, 0, .12)
            f.box("roof", 0, f.length, z - .23, z, 0, .18)
            if not m.far:
                for h in np.arange(4, z, 4):
                    f.box("brick", x - .61, x + .61, h - .68, h, .12, .2)


build(__file__, tower)
