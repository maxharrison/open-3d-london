"""Old Vic. OSM front canopy and survey stage roof. Classical details and
the spacing of windows are estimates. The fascia is left blank."""
import numpy as np

from kit import Front
from waterloo import build


def theatre(m):
    ring = [(-26.4, 15.3), (-26.2, 16.6), (-13.6, 25.2), (-12.4, 25.1), (27.1, -8.4), (8.9, -29.9)]
    for f in m.walls(ring, "brick", 14.4):
        if f.length < 9:
            continue
        m.windows(f, 4.7, 13.5, 3, 3, "stone")
        for z in (3.8, 13.8):
            f.box("stone", 0, f.length, z, z + .53, 0, .43)
        if not m.far:
            for x in np.arange(1.6, f.length - 1, 5):
                f.box("iron", x - .9, x + .9, 0, 3.5, 0, .1)
                f.box("stone", x - 1.1, x + 1.1, 3.5, 3.77, 0, .28)
    f = Front(m, (-26.2, 16.6), (-13.6, 25.2), (0, 0))
    w = f.length
    f.box("stone", 0, w, -.5, 14.7, .04, .48)
    f.box("red", 1.6, w - 1.6, 3.55, 4.27, .48, 2.72)
    f.box("iron", 1.5, w - 1.5, 4.27, 4.45, .48, 2.84)
    for x in np.linspace(2.55, w - 2.55, 5):
        f.box("iron", x - .91, x + .91, -.2, 3.55, .48, .62)
        f.box("glass", x - .74, x + .74, 5.1, 9.2, .48, .61)
        f.box("glass", x - .74, x + .74, 10.4, 12.68, .48, .61)
        if not m.far:
            f.column("white", x - 1.06, 4.5, 13.17, .22, .78, sides=8)
            f.pediment("stone", x - .97, x + .97, 9.2, .54, .53, .85, inner="white")
    f.box("white", -.18, w + .18, 13.2, 13.88, .45, 1)
    f.pediment("stone", -.12, w + .12, 14.5, 2.27, .15, .87, inner="white")
    m.prism("roof", [(-19, 13), (-12, 19), (17, -6), (8, -17)], 14.4, 17.1)
    m.prism("brick", [(-3, -10), (9, -25), (23, -9), (10, 1)], 14.4, 19.5, "roof")
    m.prism("roof", [(-8, 1), (-1, -6), (6, 0), (-2, 7)], 17, 20.2)


build(__file__, theatre)
