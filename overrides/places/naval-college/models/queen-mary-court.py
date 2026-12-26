"""Queen Mary Court, the eastern domed court, with the Chapel. The parts that it shares with King William Court are in courts.py."""
import sys
from pathlib import Path

import shapely as s

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from courts import BALUSTRADE, DEEP, PARAPET, TOP, Court, rail, simple

SIGN, POINT = 1, (538623, 177877)
NORTH = [35.9 + 4.2 * k for k in range(9)]          # windows of the Chapel wing
SOUTH = [37.5 + 4.07 * k for k in range(9)]         # windows of the south wing
LOW, ATTIC = 16.25, 20.3                            # the gutters without a parapet, and the raised middle of the east range
STACKS = [(u, v) for u in (38.3, 46.7, 59, 67.6, 72.2) for v in (-81.6, -73)] + [(74, -68), (79.8, -68), (74, -56), (80.2, -56), (75.7, -20.8), (76.4, -9.6)]
ATTIC_STACKS = [(74.2, -29.2), (80.8, -29.2), (74.4, -48.4), (80.8, -48.4), (74.4, -41.9), (78.2, -42.8)]


def wings(m):
    # The Chapel wing, north side, and its end pavilion
    F = m.front((34.3, 10), (71.2, 10), (50, 0))
    c = [u - 34.3 for u in NORTH]
    m.great_bays(F, c, 0, 36.9, skip=1, door=c[8])
    m.eaves((34.3, 10), (71.2, 10), (50, 0), rail=rail(c, 36.9))
    F = m.front((71.2, 10.25), (83.95, 10.25), (75, 0))
    m.great_bays(F, [3.2, 9.55], 0, 12.75)
    m.pediment(F, 6.375, 6.7, back=7)
    F.relief("dark", s.Point(6.375, 17.2).buffer(.45, quad_segs=3), .02, .02, "none")
    m.eaves((71.2, 10.25), (83.95, 10.25), (75, 0), high=16.3, past=(.6, .62))
    m.wall(m.front((71.2, 10.25), (71.2, 9.9), (75, 10)), "stone", 0, .35, DEEP, TOP)
    m.box("stone", 76.9, 78.3, 8.4, 9.8, 18, 20.1)
    # The east front: an end like the south one, plain links and a raised middle
    m.arcade_end((83.95, 10.25), (83.95, -3.1), (75, 0))
    m.eaves((83.95, 10.25), (83.95, -3.1), (75, 0), high=16.3, past=(.62, .6))
    m.arcade_end((84.2, -73.7), (84.2, -87.05), (75, -80))
    m.eaves((84.2, -73.7), (84.2, -87.05), (75, -80), high=16.3, past=(.6, .5))
    for a, b in ((-3.1, -27.3), (-49.4, -73.7)):
        F = m.front((83.6, a), (83.6, b), (75, a))
        m.plain_bays(F, [2.05 + 4.04 * k for k in range(6)], 0, F.length, detail=False)
        m.eaves((83.6, a), (83.6, b), (75, a), high=LOW)
    F = m.front((84.2, -27.3), (84.2, -49.4), (75, -38))
    bays = [2.4 + 4.32 * k for k in range(5)]
    m.plain_bays(F, bays, 0, 22.1, door=bays[2])
    m.eaves((84.2, -27.3), (84.2, -49.4), (75, -38), high=16.3, past=(.6, .6))
    m.order(F, [(.1, .9), (4.2, 4.9), (17.2, 17.9), (21.2, 22)], 3.5, 10.6, .14)
    for v, w, a in ((-3.1, -3, 83.95), (-27.3, -27.5, 84.2), (-49.4, -49.2, 84.2), (-73.7, -73.8, 84.2)):
        m.wall(m.front((83.5, v), (a, v), (80, v + (w - v) * 99)), "stone", 0, a - 83.5, DEEP, TOP)
    m.box("stone", 70.4, 84.2, -49.4, -27.3, TOP - .1, ATTIC - .1, "lead")
    for u, k in ((84.2, 1), (70.4, -1)):
        G = m.front((u, -27.3), (u, -49.4), (77, -38))
        m.lights(G, bays, 1.3, 17.2, 19.1)
        G.box("stone", 0, 22.1, ATTIC - .35, ATTIC, -.3, .3)
    # The road front
    F = m.front((34.9, -86.9), (84.2, -86.9), (50, -70))
    c = [u - 34.9 for u in SOUTH]
    m.plain_bays(F, c, 0, 36.6, door=c[5])
    m.eaves((34.9, -86.9), (71.5, -86.9), (50, -70))
    m.corner_bay(F, 36.6, 49.3)
    # The courtyard
    F = m.front((34.3, -9.95), (71, -9.95), (50, 0))
    c = [u - 34.3 for u in NORTH]
    m.great_bays(F, c, 0, 36.7, detail=False)
    m.eaves((34.3, -9.95), (71, -9.95), (50, 0), high=LOW)
    F = m.front((34.9, -67), (71.1, -67), (50, -80))
    m.plain_bays(F, [u - 34.9 for u in SOUTH], 0, 36.2, detail=False)
    m.eaves((34.9, -67), (71.1, -67), (50, -80), high=LOW)
    for a, b, u, n in ((-9.95, -27.3, 71, 4), (-27.3, -49.5, 70.4, 5), (-49.5, -67, 71, 4)):
        F = m.front((u, a), (u, b), (75, a))
        m.plain_bays(F, [F.length * (k + .5) / n for k in range(n)], 0, F.length, detail=False, door=F.length / 2 if n == 5 else None)
        m.eaves((u, a), (u, b), (75, a), high=LOW)
    for v, w in ((-27.3, -30), (-49.5, -45)):
        m.wall(m.front((70.4, v), (71.2, v), (70.8, w)), "stone", 0, .8, DEEP, TOP)
    # Roofs and chimneys
    m.roof(34.2, 83.6, -9.6, 9.7, 15.5, 18.95, 7.2, (False, True))
    m.roof(25.5, 83.8, -86.5, -67.4, 15.4, 19.6, 6.5, (False, True))
    m.roof(71.4, 83.2, -74, -3, 15.5, 19.45, 5.2, (False, False))
    m.roof(71.2, 83.4, -48.6, -28.1, ATTIC - .1, 21.15, 5.5)
    for u, v in STACKS:
        m.chimney(u, v, 20.6)
    for u, v in ATTIC_STACKS:
        m.chimney(u, v, 22.4)


def far(m):
    for a in ((34.3, 83.95, -9.95, 10.1), (34.9, 84.2, -86.9, -67)):
        m.box("stone", *a, DEEP, LOW, "lead", True)
        m.hip(a[0] - .2, a[1], a[2], a[3], 16.2, 19 if a[2] > -20 else 19.6, 6)
    m.box("stone", 71, 83.6, -67.5, -9.5, DEEP, LOW, "lead", True)
    m.hip(71, 83.6, -73, -4, 16.1, 19.45, 4.8)
    m.box("stone", 70.4, 84.2, -49.4, -27.3, DEEP, ATTIC, "lead", True)
    m.hip(71, 83.6, -49, -27.7, ATTIC - .1, 21.15, 5.5)
    m.box("stone", 34.3, 71.2, 9.5, 10.12, 16.2, BALUSTRADE, under=True)
    m.gable((71, 10.6), (84.2, 10.6), (0, -6), TOP, 3.3)
    m.gable((71.3, -87.4), (84.4, -87.4), (0, 6), TOP, 3.3)
    m.gable((84.6, 10.4), (84.6, -3.3), (-6, 0), TOP, 3.3)
    m.gable((84.7, -73.5), (84.7, -87.2), (-6, 0), TOP, 3.3)
    F = m.front((34.3, 10.1), (84, 10.1), (50, 0))
    c = [u - 34.3 for u in NORTH] + [40.1, 46.45]
    m.lights(F, c[1:], 1.9, 3.95, 9); m.lights(F, c, 2, 11.5, 14.1)
    F = m.front((34.9, -86.9), (84.2, -86.9), (50, -70))
    c = [u - 34.9 for u in SOUTH] + [43]
    m.lights(F, c, 1.45, 12.1, 14.4); m.lights(F, c[1:], 1.4, 4, 7); m.lights(F, c[1:-1], 1.25, 8.5, 9.6)
    F = m.front((83.95, 10), (83.95, -86.9), (50, -40))
    c = [3.1, 7, 11] + [15.2 + 4.04 * k for k in range(6)] + [39.8 + 4.32 * k for k in range(5)] + [61.5 + 4.04 * k for k in range(6)] + [87, 90.8, 94]
    for a, b in ((12.1, 14.4), (4, 7)):
        for i, w in ((0, .06), (1, .31)):
            for k in c:
                if (abs(k - 48.4) < 11 or k > 83.7) == bool(i):
                    F.relief("glass", s.box(k - .7, a, k + .7, b), w, w, "none")
    for stacks, low, top in ((STACKS, 16, 20.6), (ATTIC_STACKS, 20, 22.4)):
        for u, v in stacks:
            m.box("stone", u - .8, u + .8, v - .8, v + .8, low, top)


if __name__ == "__main__":
    m = Court(SIGN, POINT)
    m.court_window = "oval"
    m.shared()
    wings(m)
    m.save(HERE / "queen-mary-court.glb")
    simple(SIGN, POINT, far).save(HERE / "queen-mary-court-far.glb")
