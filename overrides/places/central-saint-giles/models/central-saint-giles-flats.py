"""The flats of Central Saint Giles: two towers in red and yellow with a joint of glass between them. giles.py draws the fronts.
A way leads under the joint from St Giles High Street to the court, as in OSM. The photo from the west gives the red and the yellow
front, the balconies between them and the number of windows. The grey fronts to the court are in no photo near enough, so their
windows are like the others."""
from pathlib import Path

import numpy as np
import shapely as s
from giles import FIRST, Block
from kit import Front

STOREY = 3.0
# Outlines from OSM as (east, north) from the point of the entry, with the bottom and the top of each part from the survey
PARTS = [
    ([(-13.19, 15.04), (-15.05, 14.41), (-13.83, 11.21), (-12.79, 8.49), (-10.69, 2.67), (-8.65, -3.05), (-7.57, -2.68), (-5.96, -6.87), (-4.73, -6.47), (-2.5, -5.37), (6.46, -0.93), (8.1, -0.12), (9.09, 0.49), (6.83, 4.15), (2.93, 10.47), (1.27, 13.08), (0.87, 14.58), (0.04, 15.84), (-3.99, 21.77), (-4.73, 21.35), (-6.05, 23.25), (-14.12, 17.22)], 5, 46.6),  # fifteen floors
    ([(-11.43, 14.44), (-12.24, 12.36), (-7.69, 0.09), (-4, -2.29), (3.61, 1.57), (2.22, 6.09), (-3, 15.79), (-6.65, 20.31), (-12.02, 16.5)], 5, 48.6),  # the glass floor on the roof
    ([(-8.46, -3.59), (-8.95, -3.74), (-7.62, -7.4), (-5.96, -6.87), (-7.57, -2.68), (-8.65, -3.05)], 5, 45.6),
    ([(-2.5, -5.37), (-4.73, -6.47), (-3.9, -8.24), (-3.28, -9.4), (9.54, -3.13), (8.82, -1.57), (8.1, -0.12), (6.46, -0.93)], 5, 40.2),  # the joint over the way through
    ([(9.54, -3.13), (-3.28, -9.4), (-2.79, -10.32), (1.48, -18.12), (17.24, -18), (20.23, -16.53), (13.78, -5.05), (12.17, -2.23)], 5, 38.6),  # twelve floors
    ([(6.46, -0.93), (-2.5, -5.37), (2.4, -14.78), (15.16, -14.73), (9.64, -3.98), (8.33, -4.55)], 5, 40.4),  # the glass floor on the roof
    ([(-2.79, -10.32), (-5.09, -11.62), (-1.13, -19.3), (-0.98, -19.12), (2, -19.1), (2.07, -20.89), (20.94, -20.64), (20.92, -20.04), (20.79, -17.58), (22.82, -16.44), (15.9, -3.79), (13.78, -5.05), (20.23, -16.53), (17.24, -18), (1.48, -18.12)], 5, 35.4),
    ([(-0.98, -19.12), (-1.13, -19.3), (0.09, -20.87), (1.59, -20.9), (2.07, -20.89), (2, -19.1)], 5, 33),
    ([(22.82, -16.44), (20.79, -17.58), (20.92, -20.04), (23.72, -18.54)], 5, 33),
]
# The coloured screens: from, to, bottom, top, rows and columns of windows, the lowest floor and the height of a floor
SCREENS = [
    ("red", (-6.25, 23.59), (-14.34, 17.52), 4.4, 47.5, 14, 6, 5.2, 2.98),
    ("red", (-15.43, 14.27), (-8.94, -3.76), 4.4, 47.5, 14, 12, 5.2, 2.98),
    ("grey", (1.33, 14.85), (-3.73, 22.26), 4.4, 47.2, 14, 5, 5.2, 2.98),
    ("grey", (7.26, 4.42), (1.70, 13.35), 4.4, 47.2, 14, 6, 5.2, 2.98),
    ("yellow", (-5.69, -11.47), (-1.54, -19.51), 4.4, 37.5, 10, 5, 5.2, 3.08),
    ("yellow", (1.60, -21.43), (21.28, -21.12), 4.4, 37.5, 10, 11, 5.2, 3.08),
    ("grey", (23.32, -16.17), (16.23, -3.09), 4.4, 37.5, 10, 8, 5.2, 3.08),
]
WAY = s.Polygon(PARTS[3][0]).buffer(.6, join_style="mitre")


def build(far):
    b = Block(far, LIFT)
    b.stack(PARTS, STOREY, [(c, p, q, lo, hi) for c, p, q, lo, hi, *_ in SCREENS])
    for c in SCREENS:
        b.screen(*c, 1.65, .65)
    whole = s.union_all([s.Polygon(r) for k, (r, *_) in enumerate(PARTS) if k != 3]).buffer(.03, join_style="mitre")
    b.ground(s.simplify(whole.buffer(-1.2, join_style="mitre").difference(WAY), .05), posts())
    balconies(b)
    for k, h in ((1, 48.7), (5, 40.5)):                 # the steel grids on the roofs
        b.flat("frame", s.Polygon(PARTS[k][0]).buffer(-.8, join_style="mitre"), h)
    return b


def posts():
    out = []
    for _, p, q, lo, *_ in SCREENS:
        p, q = np.array(p), np.array(q)
        size = np.linalg.norm(q-p)
        t = (q-p)/size
        n = max(1, round(size/5.5))
        out += [(*(p + t*(1+k*(size-2)/n) + np.array([-t[1], t[0]])*.7), lo) for k in range(n+1)]
    return [c for c in out if WAY.distance(s.Point(c[:2])) > .4]


def balconies(b):
    """Balconies at the south end of the red tower, one on each floor."""
    a, e = np.array([-8.9, -3.9]), np.array([-7.62, -7.4])
    f = Front(b.m, a, e, (0, 0))
    for k in range(1, 14):
        h = 5.2+2.98*k
        f.box("grey", 0, f.width, h-.25, h, 0, 1.5, (4,))
        if not b.far:
            f.box("frame", 0, f.width, h+1.0, h+1.06, 1.4, 1.48)
            for x in np.linspace(.05, f.width-.05, 4):
                f.box("frame", x-.03, x+.03, h, h+1, 1.4, 1.46, (0, 1))
            f.relief("glass", s.box(.05, h+.1, f.width-.05, h+.95), 1.43, 1.43, "none")


LIFT = .1

if __name__ == "__main__":
    here = Path(__file__).parent
    build(False).save(here / "central-saint-giles-flats.glb")
    build(True).save(here / "central-saint-giles-flats-far.glb")
