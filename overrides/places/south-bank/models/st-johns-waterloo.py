"""St John's, Waterloo. OSM nave and survey ridge. The narrow steeple is
absent from the survey, so its stages are scaled from the garden photograph."""
import numpy as np
from shapely import Point

from kit import Front
from waterloo import build


def church(m):
    a = np.radians(37)
    u = np.array([np.cos(a), np.sin(a)])
    v = np.array([-u[1], u[0]])
    f = Front(m, (0, 0), v, u)
    b = f.box
    b("stock", -11.65, 11.65, -4, 13.3, -20.8, 16)
    b("stone", -11.9, 11.9, 12.5, 13.5, -21, 21.5)
    b("stone", -11.7, 11.7, -4, 1, 16, 21.5)
    for s in (-1, 1):
        m.hexa("roof", [f.at(x, z + h, d) for h in (-.25, 0)
                for x, z, d in [(0, 15.55, -21), (11.9 * s, 13.65, -21), (11.9 * s, 13.65, 21.5), (0, 15.55, 21.5)]])
        side = Front(m, 11.65 * s * v, 11.65 * s * v + u, (0, 0))
        for x in np.linspace(-13, 18, 8):
            side.box("stone", x - 1.28, x + 1.28, 5.1, 11.95, 0, .12)
            side.box("glass", x - 1.07, x + 1.07, 5.35, 11.8, .12, .18)
            side.box("iron", x - .82, x + .82, 1.5, 3.12, 0, .13)
            if not m.far:
                for z in np.arange(6, 11.8, .68):
                    side.box("iron", x - 1.07, x + 1.07, z, z + .046, .18, .22)
                for t in (-.55, 0, .55):
                    side.box("iron", x + t, x + t + .04, 5.35, 11.8, .18, .22)
                side.box("stone", x - 2, x - 1.6, 4.5, 12.5, 0, .25)
        side.box("stone", -16, 20.8, 4.6, 5, 0, .31)
    for x in np.linspace(-10, 10, 6):
        if m.far:
            f.lathe("stone", x, 20, [(.79, 1), (.65, 12.5)], 8)
        else:
            f.column("stone", x, 1, 12.5, .77, 20, "ionic", sides=12)
    for x in (-6, 0, 6):
        b("iron", x - 1.4, x + 1.4, 1, 6, 16, 16.18)
        b("stone", x - 1.7, x + 1.7, 6, 6.45, 16, 16.47)
    for j in range(7):
        b("stone", -11.7, 11.7, -2, 1 - .17 * j, 21.5 + j * .35, 21.85 + j * .35)
    f.pediment("stone", -12, 12, 13.5, 2.65, 21.36, 21.86, inner="stock")
    for w, lo, hi in [(3.65, 14, 20), (2.92, 20, 25.6), (2.23, 25.6, 30.7)]:
        b("stone", -w, w, lo, hi, 12 - w, 12 + w)
        b("white", -w - .22, w + .22, hi - .44, hi, 11.78 - w, 12.22 + w)
        for out in (u, v, -u, -v):
            c = -12 * u + w * out
            face = Front(m, c, c + np.array([-out[1], out[0]]), -12 * u)
            if lo == 14:
                face.relief("iron", Point(0, 17.55).buffer(1.4, quad_segs=4), 0, .1)
                if not m.far:
                    face.beam("white", (0, 17.55), (.12, 18.65), .1, .08, .15)
                    face.beam("white", (0, 17.55), (-.7, 17.15), .1, .08, .15)
            else:
                face.box("iron", -.98, .98, lo + .56, hi - .91, 0, .12)
                for t in (-1.5, 1.5):
                    face.box("stone", t - .22, t + .22, lo, hi - .44, 0, .32)
    f.lathe("stone", 0, 12, [(2.3, 30.7), (1.52, 32), (.16, 40)], 8)
    f.lathe("iron", 0, 12, [(.14, 39.8), (.065, 41.6)], 6)


build(__file__, church)
