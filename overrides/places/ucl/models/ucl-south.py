"""The south side of the main quad of University College London: the end of the Wilkins Building, the South Wing with its round bay, the
Chadwick Building on Gower Street, the southern lodge at the gate and the small round observatory. quad.py has the frame and the walls."""

from pathlib import Path

import numpy as np
import shapely as s

from quad import CORNICE, FOOT, LOW, MAIN, SLATE, SMALL, STONE, WALL, Quad, bow, middle, raised

GATE, OUT = 10.3, 75.6                      # the ends of the block on Gower Street
STREET, BACK = -81.0, -64.0                 # its two long fronts
QUAD, EAST = 51.4, 67.6                     # the front of the South Wing on the quad, and its other side


def street(m):
    """The block on Gower Street."""
    u = GATE + 8
    m.pavilion(GATE, -82, u, -74.1, [((GATE, -82), (u, -82)), ((GATE, -74.1), (GATE, -82))])
    m.pavilion(GATE, -70.2, u, -62.7, [((GATE, -62.7), (GATE, -70.2)), ((u, -62.7), (GATE, -62.7))])
    middle(m, GATE, 1)
    cs = [c for c in np.arange(.75, OUT - u - 1, 3.5) if not 41 < c < 54.4]
    m.stone_front((u, STREET), (OUT, STREET), (u, -70), cs, (LOW, MAIN, SMALL), "mixed", False)
    raised(m, u + 42.6, u + 52.6, STREET, [2, 5, 8])
    m.stone_front((QUAD, BACK), (u, BACK), (u, -70), list(np.arange(2.4, QUAD - u - 1, 3.5)), (LOW, MAIN, SMALL))
    w = m.front((OUT, STREET), (OUT, BACK), (0, -72))
    m.wall(w, 0, BACK - STREET, FOOT, CORNICE)
    m.string([(u, STREET), (OUT, STREET)])
    m.cornice([(u, STREET), (OUT, STREET)])
    m.cornice([(QUAD, BACK), (u, BACK)])
    m.string([(QUAD, BACK), (u, BACK)])
    back = m.front((EAST, BACK), (OUT, BACK), (70, -70))
    m.wall(back, 0, OUT - EAST, FOOT, CORNICE)
    m.rows(back, [2.2, 5.8], (LOW, MAIN, SMALL), frame=False)
    m.flat(SLATE, s.box(u, STREET, OUT, BACK), CORNICE - .05)
    m.ridge(SLATE, u, STREET + .6, OUT - .4, BACK - .6, 41.0, 44.3, WALL)


def wing(m):
    """The South Wing."""
    bay = -36.7
    for a, b in ((bay - 4.4, BACK), (-11.7, bay + 4.4)):
        m.stone_front((QUAD, a), (QUAD, b), (60, -30), list(np.arange(2.4, a - b - 1, 3.5)), (LOW, MAIN, SMALL))
        m.string([(QUAD, a), (QUAD, b)])
        m.cornice([(QUAD, a), (QUAD, b)])
    bow(m, QUAD, bay, 4.5, 1)
    w = m.front((EAST, BACK), (EAST, -9), (60, -30))
    m.wall(w, 0, 55, FOOT, CORNICE)
    m.rows(w, list(np.arange(2, 54, 3.6)), ((25.6, 27.8), LOW, MAIN, SMALL) if m.near else (MAIN,), frame=False)
    m.flat(SLATE, s.box(QUAD, BACK, EAST, -9), CORNICE - .05)
    m.ridge(SLATE, QUAD + .3, BACK - 1, 59, -9, 41.0, 43.0, WALL)
    m.ridge(SLATE, 59, BACK - 1, EAST - .3, -9, 41.0, 43.4, WALL)


def corner(m):
    """The end of the Wilkins Building, with a lantern on its roof."""
    m.block(WALL, s.box(48.8, -8.6, 53.5, 11.6), FOOT, CORNICE - .05, SLATE)
    f = m.front((48.8, -8.65), (QUAD, -8.65), (55, 5))
    m.wall(f, 0, 3, FOOT, CORNICE)
    side = m.front((QUAD, -8.6), (QUAD, -11.8), (60, 0))
    m.wall(side, 0, 3.2, FOOT, CORNICE)
    high = s.union(s.box(53.5, -8.5, 68, 7.8), s.box(53.5, 7, 62.8, 11.7)).union(s.box(60, -13, 69, -8))
    m.block(WALL, high, FOOT, 44.4, SLATE)
    m.sweep(STONE, np.asarray(s.geometry.polygon.orient(high).exterior.coords)[:-1], [(0, 44), (.25, 44.15), (.25, 44.45), (0, 44.47)], True)
    m.hip(SLATE, [(55, -5.8), (64.7, -5.8), (64.7, 3.7), (55, 3.7)], 44.4, 47.0, 2.4)
    for a, b, inside, long in (((68, 7.8), (68, -8), (60, 0), 15), ((62.8, 11.7), (48.8, 11.7), (55, 0), 14)):
        w = m.front(a, b, inside)
        m.rows(w, list(np.arange(2.4, long - 1, 3.7)), ((25.6, 27.8), LOW, MAIN, SMALL) if m.near else (MAIN,), frame=False)


HERE, POINT = Path(__file__).parent, (529575, 182230)
for near, end in ((True, ""), (False, "-far")):
    m = Quad(near)
    street(m)
    wing(m)
    corner(m)
    m.lodge(1.5, 7.4, -81.3, -75.3)
    m.observatory(16.6, -39.4)
    m.finish(HERE / f"ucl-south{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
