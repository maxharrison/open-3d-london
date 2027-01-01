"""The offices of Central Saint Giles: three blocks round a court, joined by glass. giles.py draws the fronts.
Two ways lead into the court: one under the building from Bucknall Street and one under a bridge of glass from St Giles High
Street, both from OSM. The court is the map's own ground.
No photo shows the fronts in Shaftesbury Avenue, Dyott Street and the court. OSM gives their colours, and their windows are like
those of the others."""
from pathlib import Path

import numpy as np
import shapely as s
from giles import FIRST, Block

STOREY = 4.02
# Outlines from OSM as (east, north) from the point of the entry, with the bottom and the top of each part from the survey
PARTS = [
    ([(5.37, 41.79), (-18.87, 18.98), (-12.81, 7.89), (-11.02, 9.06), (7.8, -21.21), (22.03, -27.03), (23.89, -26.33), (25.57, -28.95), (29.4, -35.58), (48.03, -24.1), (45.77, -20.54), (50.87, -17.21), (41.27, -5.17), (36.31, -8.14), (34.92, -5.55), (20.62, 17.49), (20.13, 18.37), (19.68, 19.17)], 5, 46.4),  # eleven floors
    ([(6.67, 34.58), (-9.6, 19.03), (11.86, -15.72), (27.5, -22.74), (38.69, -16.1)], 5, 50.2),  # the glass floor on the roof
    ([(4.17, 45.92), (-20.76, 22.41), (-18.87, 18.98), (5.37, 41.79), (19.68, 19.17), (25.34, 22.96), (10.6, 46.41), (5.75, 43.44)], 5, 38.5),
    ([(23.99, 19.49), (20.62, 17.49), (34.92, -5.55), (38.29, -3.47)], 5, 40.8),
    ([(-11.02, 9.06), (-12.81, 7.89), (-11.45, 5.4), (-10.42, 3.78), (2.38, -16.48), (3.98, -19.15), (4.76, -20.45), (7.47, -24.46), (7.8, -21.21)], 5, 38.5),
    ([(-40.77, 5.28), (-54.29, -0.87), (-45.84, -14.63), (-32.96, -6.47), (-33.72, -5.32), (-32.31, -4.32), (-31.49, -5.64), (-16.84, 3.47), (-17.71, 4.7), (-14.78, 6.61), (-12.81, 7.89), (-18.87, 18.98), (-19.84, 18.48), (-20.76, 17.77), (-23.75, 22.65), (-42.04, 11.35), (-39.07, 6.51)], 5, 46.4),  # the wing in Bucknall Street
    ([(-56.99, 0.64), (-59.61, -1.01), (-47.73, -15.57), (-46.92, -14.94), (-45.53, -17.16), (-30.88, -9.97), (-31.62, -8.48), (-30.51, -7.82), (-30.23, -7.66), (-15.55, 1.63), (-16.04, 2.5), (-13.42, 4.08), (-12.44, 4.76), (-11.45, 5.4), (-12.81, 7.89), (-14.78, 6.61), (-17.71, 4.7), (-16.84, 3.47), (-31.49, -5.64), (-32.31, -4.32), (-33.72, -5.32), (-32.96, -6.47), (-45.84, -14.63), (-54.29, -0.87), (-40.77, 5.28), (-42.92, 8.73), (-57.62, 1.84)], 5, 38.5),
    ([(7.47, -24.46), (6.48, -34.24), (7.97, -39.82), (23.49, -35.42), (21.83, -30.23), (25.57, -28.95), (23.89, -26.33), (22.03, -27.03), (7.8, -21.21)], 5, 42.5),  # the part in St Giles High Street
    ([(-25.62, -29.08), (-28.73, -46.25), (-25.85, -45.51), (-25.61, -46.39), (-12.44, -43.73), (1.23, -40.9), (0.93, -35.77), (0.34, -21.69), (-13.64, -25.66)], 5, 34.9),
    ([(-25.57, -28.74), (-25.62, -29.08), (-13.64, -25.66), (0.34, -21.69), (-1.31, -20.71), (-1.7, -19.47), (-25.43, -26.23)], 5, 30.6),
    ([(4.76, -20.45), (0.34, -21.69), (0.93, -35.77), (3.85, -34.98), (6.48, -34.24), (7.47, -24.46)], 9, 34.9),  # the bridge of glass over the way in
    ([(3.98, -19.15), (-1.31, -20.71), (0.34, -21.69), (4.76, -20.45)], 9, 30.6),
]
# The coloured screens: from, to, bottom, top, rows and columns of windows, the lowest floor and the height of a floor
SCREENS = [
    ("orange", (4.24, 46.57), (-21.38, 22.50), 5, 39.7, 8, 19, 6.35, 4.02),
    ("grey", (26.04, 23.01), (10.80, 47.14), 5, 39.8, 8, 15, 6.35, 4.02),
    ("green", (38.69, -3.24), (24.19, 20.15), 5, 41, 8, 14, 6.35, 4.1),
    ("orange", (51.36, -17.25), (41.19, -4.52), 5, 47.4, 10, 9, 6.35, 4.02),
    ("orange", (29.75, -36.18), (48.62, -24.28), 5, 47.4, 10, 12, 6.35, 4.02),
    ("grey", (-11.02, 3.40), (1.78, -16.86), 5, 39.6, 8, 13, 6.35, 4.02),
    ("green", (8.07, -40.39), (23.63, -35.83), 9, 43.5, 8, 9, 10.4, 4.02),
    ("red", (-25.93, -46.84), (1.97, -41.21), 5, 35.7, 7, 15, 6.35, 4.08),
    ("grey", (-25.88, -28.68), (-29.26, -46.72), 5, 35.6, 7, 10, 6.35, 4.08),
    ("grey", (-1.43, -18.91), (-25.90, -25.99), 5, 31.9, 6, 13, 6.35, 4.05),
    ("green", (-23.59, 23.34), (-42.72, 11.52), 5, 47.4, 10, 12, 6.35, 4.02),
    ("yellow", (-43.12, 9.16), (-58.15, 2.12), 5, 39.5, 8, 9, 6.35, 4.02),
    ("grey", (-60.26, -0.90), (-47.80, -16.15), 5, 39.5, 8, 10, 6.35, 4.02),
    ("grey", (-45.59, -17.92), (-30.61, -10.52), 5, 39.5, 8, 9, 6.35, 4.02),
    ("grey", (-30.14, -8.41), (-15.17, 1.09), 5, 39.5, 8, 9, 6.35, 4.02),
]
WAY = s.LineString([(-21, 20.7), (-11.2, 2.6)]).buffer(2.4, cap_style="square")      # under the building from Bucknall Street


def build(far):
    b = Block(far, LIFT)
    b.stack(PARTS, STOREY, [(c, p, q, lo, hi) for c, p, q, lo, hi, *_ in SCREENS])
    for c in SCREENS:
        b.screen(*c)
    whole = s.union_all([s.Polygon(r) for r, lo, _ in PARTS if lo == FIRST]).buffer(.03, join_style="mitre")
    floor = s.simplify(whole.buffer(-1.3, join_style="mitre").difference(WAY), .05)
    b.ground(floor, posts())
    roof(b)
    return b


def posts():
    """Round posts under the screens, about 6 m apart."""
    out = []
    for _, p, q, lo, *_ in SCREENS:
        p, q = np.array(p), np.array(q)
        size = np.linalg.norm(q-p)
        t = (q-p)/size
        n = max(1, round(size/6.5))
        out += [(*(p + t*(1.2+k*(size-2.4)/n) + np.array([-t[1], t[0]])*.75), lo) for k in range(n+1)]
    return [c for c in out if WAY.distance(s.Point(c[:2])) > .4]


def roof(b):
    """The steel grid over the plant on the highest roof, and the lines of planting on the others."""
    top = s.Polygon(PARTS[1][0])
    b.flat("frame", top.buffer(-1.2, join_style="mitre"), 50.3)
    if b.far:
        return
    u = np.array([.534, -.845])
    v = np.array([.845, .534])
    core = top.buffer(-1.2, join_style="mitre")
    for w, z, h in ((u, v, 50.55), (v, u, 50.5)):
        c = np.array(core.centroid.coords[0])
        for k in range(-12, 13):
            line = s.LineString([c+z*k*3-w*60, c+z*k*3+w*60]).intersection(core)
            if line.length > 2:
                b.walls("grey", line.buffer(.09, cap_style="flat"), 50.3, h)
                b.flat("grey", line.buffer(.09, cap_style="flat"), h)


LIFT = .1

if __name__ == "__main__":
    here = Path(__file__).parent
    build(False).save(here / "central-saint-giles.glb")
    build(True).save(here / "central-saint-giles-far.glb")
