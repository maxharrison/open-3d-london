"""The hotel in Bloomsbury Street between Great Russell Street and Streatham Street, late Victorian: red brick and stone, with big
gables, canted bays, a wide arched porch and a round stone corner under a dome of lead.
OSM way/28416571 gives the plan, the porch and the round corner, way/424281002 the low part in the south. The 1 m survey gives
the flat roof at 50.2 m above the sea, the cornice at 45.5 m and the yard at 30.5 m, with the ground at 26.05 m. Cameras fitted to
three photos of Bloomsbury Street give the floors, the bays, the gable, the porch and the corner. The survey cuts off thin tall
parts, so the gables, the chimneys and the dome (57.5 m) come from the photos. The photo of Great Russell Street gives the bays
and windows there, with places that follow the front in Bloomsbury Street.
Not in any photo, so guessed and kept plain: the south gable beyond its first bay, the fronts to Streatham Street and Dyott
Street, and the yard."""
from pathlib import Path

import numpy as np
import shapely as s
from fronts import (ATTIC, BAND, CORNICE, FLAT, FOOT, ROWS, Axis, Hotel, attic, bay, ccw, chimney, cornice, dormers, drum, flat, floors,
                    gable, ground, loft, rail, shift, wall)

E0, N0, LIFT = 529998, 181503, .12
p = lambda e, n: (529000 + e - E0, 181000 + n - N0)
SE, NW, SW = p(1026.45, 482.1), p(962.09, 510.99), p(968.6, 499.63)
EAST = Axis(SE, p(1013.58, 505.47))
_n = Axis(p(996.18, 523.91), NW)
# The corner where both fronts would meet without the round tower
_t = np.linalg.solve(np.array([EAST.u, -_n.u]).T, _n.o-EAST.o)
NE = tuple(EAST.o + EAST.u*_t[0])
NORTH = Axis(NE, NW)
TOWER, RADIUS = p(1001.3, 522.17), 4.72
LONG, WEST = EAST.of(NE)[0], NORTH.of(NW)[0]                # The lengths of the two fronts up to that corner
PORCH, SOUTH = 33.9, 5.2                                    # The middles of the two gables in Bloomsbury Street
GRS = 19.6                                                  # The middle of the gable in Great Russell Street
DEEP, WING = 11.6, 10.8                                     # The depth of the two wings


def porch(m, w, c, far):
    """The arch over the pavement, on two piers. People can walk in under it, up to the doors."""
    half, inner, spring, rise = 4.1, 2.85, 3.9, 2.25
    t = np.linspace(0, np.pi, 7 if far else 17)
    hole = [(c+inner*np.cos(q), spring+rise*np.sin(q)) for q in t]
    top = [(c+(inner+.75)*np.cos(q), 4.75+2.55*np.sin(q)) for q in t]
    ring = [(c+inner, FOOT), (c+half, FOOT), (c+half, 4.9), *top, (c-half, 4.9), (c-half, FOOT), (c-inner, FOOT), *hole[::-1]]
    w.relief("grey", s.Polygon(ring).buffer(0), 0, 2.2)
    back = s.box(c-inner-.05, FOOT, c+inner+.05, spring).union(s.Polygon(hole))
    w.relief("iron", back, 0, .05, "none")
    for x0, x1 in ((-2.5, -1.35), (-1.05, 1.05), (1.35, 2.5)):
        w.relief("glass", s.box(c+x0, .15, c+x1, 2.75), .05, .08, "none")
    if far:
        return
    for x in (-.35, .35):
        w.box("iron", c+x-.04, c+x+.04, .1, 2.75, .05, .12, (0, 1, 4))
    for k in (-1, 1):                                       # The piers of big blocks, with a capital
        a, b = sorted((c+k*half, c+k*inner))
        for j in range(4):
            w.box("grey", a-.09, b+.09, .35+j*.86, .87+j*.86, .1, 2.32)
        w.box("grey", a-.14, b+.14, FOOT, .22, .1, 2.36)
        w.box("stone", a-.1, b+.1, 3.62, 3.9, .1, 2.34)
        w.box("grey", a-.18, b+.18, 4.62, 4.92, .02, 2.45)
        w.box("stone", c+k*3.75-.42, c+k*3.75+.42, 4.92, 5.6, .3, 2.0)
    rim = s.Polygon([(c+(inner+.9)*np.cos(q), 4.85+2.62*np.sin(q)) for q in t]).difference(s.Polygon([(c+(inner+.62)*np.cos(q), 4.7+2.48*np.sin(q)) for q in t] + [(c-3.5, 4), (c+3.5, 4)]))
    w.relief("grey", rim, 0, 2.42)
    # The dark round canopy over the doors
    u = np.linspace(0, np.pi, 9)
    out = [w.at(c+2.7*np.cos(q), 0, .1+2.5*np.sin(q)) for q in u]
    m.prism("iron", ccw([(q[0], -q[2]) for q in out]), 3.05, 3.6)
    flat(m, "iron", s.Polygon([(q[0], -q[2]) for q in out]), 3.05, True)


def high(d=0):
    """The tall part, anticlockwise from the south-east corner. The round corner is not in it."""
    side = Axis(SE, p(1013.37, 474.86))
    x = 12.6                                                # The west wing, along Dyott Street
    return [SE, NE, NW, SW, p(972.32, 501.2), p(979.13, 491.43), p(981.9, 493.3), NORTH.at(WEST-x, -WING), EAST_IN, tuple(np.array(SE) + side.u*DEEP)]


_side = Axis(SE, p(1013.37, 474.86))
_inner = Axis(tuple(np.array(SE) + _side.u*DEEP), tuple(np.array(SE) + _side.u*DEEP + EAST.u))
_t = np.linalg.solve(np.array([_inner.u, -NORTH.u]).T, NORTH.o - NORTH.n*WING - _inner.o)
EAST_IN = tuple(_inner.o + _inner.u*_t[0])
OUTLINE = [p(*q) for q in ((1026.45, 482.1), (1013.58, 505.47), (996.18, 523.91), (962.09, 510.99), (968.6, 499.63), (972.32, 501.2), (979.13, 491.43),
                           (984.46, 494.97), (982.89, 497.44), (991.24, 503.04), (994.7, 497.99), (997.45, 499.68), (1003.23, 489.91),
                           (1004.19, 490.26), (1009.59, 480.69), (1007.45, 479.4), (1011.0, 473.55))]


def build(far=False):
    m = Hotel(far, LIFT)
    ring = high()
    gap = .0 if far else .3
    core = shift(ring, [-gap, -gap, -gap, 0, 0, 0, 0, 0, 0, -gap])
    m.prism("brick", core, FOOT, CORNICE, "slate")
    m.prism("brick", ring, CORNICE-.1, ATTIC, "slate")
    loft(m, "slate", ring, ATTIC, shift(ring, [-2.8, -2.8, -2.8, 0, 0, 0, 0, 0, 0, -2.8]), FLAT, "slate")
    low = s.Polygon(OUTLINE).buffer(0).difference(s.Polygon(ring).buffer(.01, join_style="mitre"))
    for part in s.get_parts(low):
        if part.area > 3:
            m.prism("brick", list(part.simplify(.05).exterior.coords)[:-1], FOOT, 4.6, "slate")

    # Bloomsbury Street, x from the south
    w = wall(m, SE, NE)
    cols = [13.6, 16.35, 20.95, 23.7, 42.3]
    spots = [(x, h, "arc" if h == ROWS[2] and x < 40 else None) for x in cols for h in ROWS if x < 40]
    spots += [(PORCH+k*1.85, h, "arc" if h == ROWS[2] else None) for k in (-1, 1) for h in ROWS]
    spots += [(SOUTH, h, "arc" if h == ROWS[2] else None) for h in ROWS]
    floors(w, "brick", spots, far)
    ground(w, [(1.2, 3.6, "shop"), (4.2, 6.6, "shop"), (7.2, 9.6, "shop"), (12.6, 14.8, "arch"), (16.4, 18.6, "arch"), (21.2, 23.4, "arch"), (26.6, 28.8, "arch"),
               (39.6, 41.8, "arch")], far)
    for c, half in ((PORCH-5.85, 1.8), (PORCH+6.1, 1.95), (SOUTH-3.25, 1.7), (SOUTH+3.25, 1.7)):
        bay(m, EAST, c, far, half)
    cornice(w, -.3, 43.6, far)
    attic(w, [13.6, 16.35, 20.95, 23.7], far)
    if not far:
        for x in (-2.7, -.9, .9, 2.7):
            w.box("stone", PORCH+x-.2, PORCH+x+.2, 18.0, 18.75, -.1, .55, (4,))
    gable(m, w, PORCH, 8.4, 20.6, 28.5, far)
    gable(m, w, SOUTH, 5.2, 20.6, 26.6, far, False)
    for c, half, apex in ((PORCH, 8.4, 28.5), (SOUTH, 5.2, 26.6)):
        w.relief("slate", s.Polygon([(c-half*.8, 21), (c+half*.8, 21), (c, apex-.35)]), -8, -.45)
    w.box("brick", 17.4, 19.9, BAND, 26.6, -1.1, .3, (0,))
    w.box("stone", 17.25, 20.05, 26.6, 26.95, -1.25, .45)
    if not far:
        w.box("stone", 17.38, 19.92, 25.3, 25.65, -1.12, .32)
    for x in (12.2, 25.0):
        chimney(m, EAST, x, -1.4, 2.6, 1.1, 21, 26.6, far)
    dormers(w, [14.9, 22.3], far)
    porch(m, w, PORCH, far)
    rail(w, PORCH+4.1, 43.2, 2.1, far)
    rail(w, 10.8, PORCH-4.1, 2.1, far)
    end = wall(m, EAST.at(10.8, 0), EAST.at(10.8, 2.1))
    rail(end, 0, 2.1, 0, far)

    # Great Russell Street, x from the corner to the west
    w = wall(m, NE, NW)
    cols = [30.6, 33.5, 37.7, 40.6]
    spots = [(x, h, "arc" if h == ROWS[2] else None) for x in cols + [GRS-1.85, GRS+1.85] for h in ROWS]
    floors(w, "brick", spots, far)
    ground(w, [(x, x+2.3, "shop") for x in np.arange(13.4, 41, 3.0)], far)
    for k in (-1, 1):
        bay(m, NORTH, GRS+k*5.85, far)
    cornice(w, 11, w.width+.3, far)
    attic(w, cols, far)
    gable(m, w, GRS, 8.4, 20.6, 28.5, far)
    w.relief("slate", s.Polygon([(GRS-6.7, 21), (GRS+6.7, 21), (GRS, 28.15)]), -8, -.45)
    w.box("brick", 34.5, 36.8, BAND, 26.6, -1.1, .3, (0,))
    w.box("stone", 34.35, 36.95, 26.6, 26.95, -1.25, .45)
    for x in (28.9, 41.6):
        chimney(m, NORTH, x, -1.4, 2.6, 1.1, 21, 26.6, far)
    dormers(w, [32.0, 39.2], far)
    rail(w, 11.2, w.width, 1.25, far)
    end = wall(m, NORTH.at(w.width, 1.25), NW)
    rail(end, 0, 1.25, 0, far)

    # The other two streets, plain
    for a, b in ((NW, SW), (tuple(np.array(SE) + _side.u*DEEP), SE)):
        w = wall(m, a, b)
        n = round(w.width/3.2)
        floors(w, "brick", [(w.width*(k+.5)/n, h, None) for k in range(n) for h in ROWS], far, plain=True)
        ground(w, [], far)
        cornice(w, -.2, w.width+.2, far, .5)
        attic(w, [w.width*(k+.5)/n for k in range(n)], far, plain=True)

    # The round corner
    def street(t):
        q = np.array(TOWER) + 4.9*np.array([np.cos(t), np.sin(t)])
        return EAST.of(q)[1] > .35 or NORTH.of(q)[1] > .35
    drum(m, TOWER, RADIUS, [(5.6, 2.0), (9.0, 2.0), (12.05, 2.0), (14.75, 1.7), (18.0, 1.9), (20.9, 1.9)], 17.3, 24.1, 31.4, far, street)
    n = 4 if far else 16                                    # The railing round it
    turn = [TOWER + 6.1*np.array([np.cos(t), np.sin(t)]) for t in np.linspace(np.radians(14), np.radians(126), n+1)]
    for a, b in zip([EAST.at(43.2, 2.1)] + turn, turn + [NORTH.at(11.2, 1.25)]):
        q = wall(m, tuple(a), tuple(b))
        rail(q, 0, q.width, 0, far)
    return m.finish()


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "radisson-bloomsbury-street.glb")
    build(True).save(here / "radisson-bloomsbury-street-far.glb")
