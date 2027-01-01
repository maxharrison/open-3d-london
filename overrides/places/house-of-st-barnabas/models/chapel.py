"""The chapel of the House of St Barnabas, in the yard behind the house: a small Gothic church of pale stone from the 1860s, with a round east end.

OSM way/279088486 gives the plan, and the 1 m survey the ridge, the eaves and the low parts to the south. No photo shows the chapel, so its
walls, windows and colours are guessed and kept plain. The ground is 25.3 m above the sea."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

STONE, TRIM = "stone", "stone:pale"
MATERIALS = {STONE: (0x9F9580, 0, .9), TRIM: (0xC0B8A4, 0, .85), "glass": (0x353B40, .1, .3), "slate": (0x5D6064, 0, .85)}
FOOT = -3
O = np.array([529780-529794, 181190-181197])
RING = [np.array(q)+O for q in ((7.55, 9.55), (18.28, 13.34), (20.3, 12.64), (21.26, 11.08), (21.65, 9.21), (21.39, 8), (20.27, 7.17), (18.64, 6.5), (19.28, 4.93), (18.96, 3.84),
                                (17.8, 3), (17.16, 2.95), (15.73, 3.11), (15.09, 2.4), (13.89, 1.47), (12.37, 1.36), (11.13, 1.92), (10.45, 3.79), (9.79, 3.57))]
W, E = RING[0], RING[1]
ALONG = (E-W)/np.linalg.norm(E-W)
SOUTH = np.array([ALONG[1], -ALONG[0]])
NAVE = 6.4                                              # its width
EAVES, RIDGE, LOW = 8.6, 12.7, 5.0


def pt(u, v):
    return W+ALONG*u+SOUTH*v


def face(m, name, *q):
    """A flat face through (point, height) pairs that looks up."""
    p = [np.array([a[0], h, -a[1]]) for a, h in q]
    t = np.array([[p[0], p[k], p[k+1]] for k in range(1, len(p)-1)])
    n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
    m.add(name, np.where((n[:, 1] >= 0)[:, None, None], t, t[:, ::-1]))


def lancet(c, half, lo, hi):
    return s.Polygon([(c-half, lo), (c+half, lo), (c+half, hi-1.5*half), (c+.6*half, hi-.55*half), (c, hi), (c-.6*half, hi-.55*half), (c-half, hi-1.5*half)])


def light(f, shape, far):
    if not far:
        f.relief(TRIM, shape.buffer(.16, join_style="mitre").difference(shape), 0, .07)
    f.relief("glass", shape, .02, .02, "none")


def build(far=False):
    m = Model(MATERIALS)
    plan = s.Polygon(RING)
    round_end = [E, *RING[2:7], pt(11.3, NAVE)]         # the east end from north to south
    nave = s.Polygon([W, *round_end, pt(0, NAVE)]).buffer(0).intersection(plan.buffer(.01))
    m.prism(STONE, list(nave.exterior.coords)[:-1], FOOT, EAVES, "slate")
    for part in s.get_parts(plan.difference(nave.buffer(.005))):
        if part.area > .2:
            m.prism(STONE, list(part.exterior.coords)[:-1], FOOT, LOW, "slate")
    # The roof: two slopes, and a fan over the round end
    a, b = pt(0, NAVE/2), pt(10.2, NAVE/2)
    over = lambda q, d: q+SOUTH*d
    face(m, "slate", (over(W, -.25), EAVES-.3), (over(E, -.25), EAVES-.3), (b, RIDGE), (a, RIDGE))
    face(m, "slate", (pt(0, NAVE+.25), EAVES-.3), (pt(11.3, NAVE+.25), EAVES-.3), (b, RIDGE), (a, RIDGE))
    for p, q in zip(round_end, round_end[1:]):
        face(m, "slate", (p, EAVES), (q, EAVES), (b, RIDGE))
    f = Front(m, pt(0, NAVE), W, b)                     # the west gable
    f.relief(STONE, s.Polygon([(0, EAVES-.3), (NAVE, EAVES-.3), (NAVE/2, RIDGE+.25)]), -.4, 0)
    for c, half, hi in ((NAVE/2, .55, 9.6), (NAVE/2-1.6, .4, 8.4), (NAVE/2+1.6, .4, 8.4)):
        light(f, lancet(c, half, 4.6, hi), far)
    # The walls with lancets and buttresses
    f = Front(m, W, E, b)
    for k in range(4):
        c = f.width*(k+.5)/4
        light(f, lancet(c, .45, 3.6, 7.3), far)
        if k and not far:
            f.box(STONE, f.width*k/4-.25, f.width*k/4+.25, FOOT, 6.4, 0, .4, (0, 4))
    f.box(TRIM, 0, f.width, EAVES-.45, EAVES-.25, 0, .15, (4,))
    for p, q in zip(round_end[:-1], round_end[1:]):
        g = Front(m, p, q, b)
        if g.width > 1.2:
            light(g, lancet(g.width/2, .36, 3.6, 7.3), far)
        g.box(TRIM, 0, g.width, EAVES-.45, EAVES-.25, 0, .12, (4,))
    if not far:
        for q in (W, b):                                # a stone cross on each end of the ridge
            c = pt(.2, NAVE/2) if q is W else b
            for x, y in ((ALONG*.06, SOUTH*.06),):
                m.prism(TRIM, [tuple(c-x-y), tuple(c+x-y), tuple(c+x+y), tuple(c-x+y)], RIDGE, RIDGE+1.2)
            m.prism(TRIM, [tuple(c-SOUTH*.32-ALONG*.05), tuple(c+SOUTH*.32-ALONG*.05), tuple(c+SOUTH*.32+ALONG*.05), tuple(c-SOUTH*.32+ALONG*.05)], RIDGE+.7, RIDGE+.82)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "chapel.glb")
    build(True).save(here / "chapel-far.glb")
