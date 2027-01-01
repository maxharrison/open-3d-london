"""The north side of the main quad of University College London: the end of the Wilkins Building, the North Wing with its round bay, the
North-West Wing on Gower Street, the northern lodge at the gate and the small round observatory. quad.py has the frame and the walls."""

from pathlib import Path

import numpy as np
import shapely as s

from quad import CORNICE, FOOT, LOW, MAIN, SLATE, SMALL, STONE, WALL, Quad, bow, middle, raised

GATE, OUT = -12.2, -80.6                    # the ends of the block on Gower Street
STREET, BACK = -80.7, -63.8                 # its two long fronts
QUAD = -50.4                                # the front of the North Wing on the quad


def street(m):
    """The block on Gower Street."""
    u = GATE - 8
    m.pavilion(u, -82, GATE, -74.1, [((u, -82), (GATE, -82)), ((GATE, -82), (GATE, -74.1))])
    m.pavilion(u, -70.2, GATE, -62.4, [((GATE, -70.2), (GATE, -62.4)), ((GATE, -62.4), (u, -62.4))])
    middle(m, GATE, -1)
    # The long wing, with a raised part in its middle.
    cs = lambda a, b, pitch: list(np.arange(a, b, pitch))
    long = u - OUT
    windows = [c for c in cs(2.0, long - 1, 3.18)]
    m.stone_front((OUT, STREET), (u, STREET), (u, -70), [c for c in windows if not 21.5 < c < 31.6], (LOW, MAIN, SMALL), "mixed", False)
    raised(m, OUT + 21.6, OUT + 31.6, STREET, [2, 5, 8])
    m.stone_front((u, BACK), (QUAD, BACK), (u, -70), cs(2, u - QUAD - 1, 3.5), (LOW, MAIN, SMALL))
    w = m.front((OUT, STREET), (OUT, BACK), (0, -72))
    m.wall(w, 0, BACK - STREET, FOOT, CORNICE)
    m.rows(w, cs(2.4, 15.5, 4), (LOW, MAIN, SMALL), frame=False)
    m.string([(OUT, STREET), (u, STREET)])
    m.cornice([(OUT, BACK), (OUT, STREET), (u, STREET)])
    m.cornice([(u, BACK), (QUAD, BACK)])
    m.string([(u, BACK), (QUAD, BACK)])
    m.flat(SLATE, s.box(OUT, STREET, u, BACK), CORNICE - .05)
    m.ridge(SLATE, OUT + .4, STREET + .6, u, BACK - .6, 41.0, 44.8, WALL)


def wing(m):
    """The North Wing, and the low rooms behind it."""
    bay = -35.8
    for a, b in ((BACK, bay - 4.5), (bay + 4.5, -8.4)):
        cs = list(np.arange(2.4, b - a - 1, 3.5))
        m.stone_front((QUAD, a), (QUAD, b), (-60, -30), cs, (LOW, MAIN, SMALL))
        m.string([(QUAD, a), (QUAD, b)])
        m.cornice([(QUAD, a), (QUAD, b)])
    bow(m, QUAD, bay, 4.6, -1)
    w = m.front((-65.7, BACK), (-65.7, -8), (0, -30))
    m.wall(w, 0, 55.8, FOOT, 44)
    m.rows(w, list(np.arange(2, 54, 3.6)), (MAIN, SMALL), frame=False)
    m.flat(SLATE, s.box(-65.7, BACK, QUAD, -8), CORNICE - .05)
    m.face(SLATE, [(QUAD, BACK, 41), (QUAD, -8, 41), (-57.2, -8, 42.6), (-57.2, BACK, 42.6)], (0, 0, 1))
    m.box(WALL, -65.7, BACK + .3, -57.2, -8, 40, 43.7, (0, 1))
    m.box(SLATE, -65.8, BACK + .2, -57.0, -8, 43.7, 44.0)
    m.block(WALL, s.Polygon([(-80, -63.6), (-65.7, -63.6), (-65.7, -21.9), (-71.7, -22), (-71.9, -18.6), (-73.5, -18.7), (-79.8, -59.8)]), FOOT, 29.9, SLATE)
    m.block(WALL, s.Polygon([(-68.2, -20.7), (-65.7, -20.5), (-65.7, -9.2), (-67.9, -9.2), (-70.4, -11.3), (-70.3, -18.4)]), FOOT, 33.4, SLATE)


def corner(m):
    """The end of the Wilkins Building, with a lantern on its roof."""
    m.block(WALL, s.box(-53.3, -8.6, -48.8, 8.1), FOOT, CORNICE - .05, SLATE)
    high = s.union(s.box(-67.3, -8.1, -53.3, 8.2), s.box(-61, 8, -48.7, 13.7))
    m.block(WALL, high, FOOT, 43.9, SLATE)
    m.sweep(STONE, np.asarray(s.geometry.polygon.orient(high).exterior.coords)[:-1], [(0, 43.5), (.25, 43.65), (.25, 43.95), (0, 43.97)], True)
    f = m.front((QUAD, -8.65), (-48.8, -8.65), (0, 5))
    m.wall(f, -3, 1.7, FOOT, CORNICE)
    m.hip(SLATE, [(-64.6, -3.3), (-56.8, -3.3), (-56.8, 4.3), (-64.6, 4.3)], 43.9, 46.7, 2.2)
    for a, b, inside, long in (((-67.3, -8.1), (-67.3, 8.2), (0, 0), 16), ((-61, 13.7), (-48.7, 13.7), (-55, 0), 12), ((-48.7, 8.1), (-48.7, 13.7), (-55, 10), 5)):
        w = m.front(a, b, inside)
        m.rows(w, list(np.arange(2.4, long - 1, 3.7)), ((25.6, 27.8), LOW, MAIN, SMALL) if m.near else (MAIN,), frame=False)


HERE, POINT = Path(__file__).parent, (529510, 182300)
for near, end in ((True, ""), (False, "-far")):
    m = Quad(near)
    street(m)
    wing(m)
    corner(m)
    m.lodge(-9.2, -3.3, -80.8, -74.9)
    m.observatory(-17.2, -39.4)
    m.finish(HERE / f"ucl-north{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
