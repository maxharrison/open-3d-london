"""The stone statue of Charles II in Soho Square, by Caius Gabriel Cibber, 1681. OSM node/3089750365 gives the place.
Only its height was judged from the photos, with a figure of 2 m. It is a simple shape: two steps, a carved block, and the king in
boots with one hand on his hip. He looks away from the hut."""
from pathlib import Path

import numpy as np
from kit import Model

MATERIALS = {"stone": (0xB1A98F, 0, .9), "stone:dark": (0x7D7964, 0, .95)}
LOOK = np.array([-.4478, .8942])                        # to the north-west
SIDE = np.array([-LOOK[1], LOOK[0]])                    # to the left of the king
SOCLE = 1.25                                            # his feet


def at(x, y):
    """x to the left of the king, y to his front."""
    return SIDE*x + LOOK*y


def v(x, y, h):
    e, n = at(x, y)
    return np.array([e, h, -n])


def block(m, name, wide, deep, h0, h1):
    m.prism(name, [at(a*wide/2, b*deep/2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], h0, h1)


def tube(m, rows, n=8):
    """A rounded shape through rows of (x, y, height, half its width, half its depth)."""
    t = np.arange(n)*2*np.pi/n
    rings = [[v(x+a*np.cos(q), y+b*np.sin(q), h) for q in t] for x, y, h, a, b in rows]
    middle = [v(x, y, h) for x, y, h, *_ in rows]
    for low, high, c, d in zip(rings, rings[1:], middle, middle[1:]):
        for k in range(n):
            j = (k+1) % n
            for f in ([low[k], low[j], high[j]], [low[k], high[j], high[k]]):
                f = np.array(f)
                turn = np.cross(f[1]-f[0], f[2]-f[0])
                if np.linalg.norm(turn) > 1e-7:
                    m.add("stone", f if np.dot(turn, f.mean(0)-(c+d)/2) > 0 else f[::-1])
    for r, c, up in ((rings[0], middle[0], -1), (rings[-1], middle[-1], 1)):
        for k in range(n):
            f = np.array([r[k], r[(k+1) % n], c])
            m.add("stone", f if np.cross(f[1]-f[0], f[2]-f[0])[1]*up > 0 else f[::-1])


def build(far=False):
    m = Model(MATERIALS)
    block(m, "stone:dark", 1.5, 1.5, -1.5, .2)
    block(m, "stone:dark", .9, .9, .2, .48)
    block(m, "stone:dark", 1.05, 1.05, .48, .62)
    block(m, "stone", .66, .66, .62, 1.13)
    block(m, "stone", .74, .74, 1.13, SOCLE)
    n = 5 if far else 8
    legs = [(.13, .02, 0, .1, .2), (.13, -.02, .12, .08, .1), (.12, -.02, .42, .1, .11), (.1, 0, .85, .13, .14)]
    for k in (-1, 1):
        tube(m, [(k*x, y+.06*(k > 0), h+SOCLE, a, b) for x, y, h, a, b in (legs[::3] if far else legs)], n)
    body = [(0, 0, .72, .29, .24), (0, 0, 1.05, .25, .2), (0, 0, 1.38, .31, .21), (0, 0, 1.52, .26, .18), (0, 0, 1.6, .12, .12)]
    tube(m, [(x, y, h+SOCLE, a, b) for x, y, h, a, b in body], n)
    head = [(0, .02, 1.42, .22, .2), (0, 0, 1.7, .2, .18), (0, .02, 1.88, .17, .17), (0, .02, 2, .08, .08)]    # with the long wig
    tube(m, [(x, y, h+SOCLE, a, b) for x, y, h, a, b in head], n)
    arms = [[(-.26, 0, 1.5, .1, .1), (-.36, .06, 1.14, .09, .09), (-.06, .24, 1.14, .07, .07)],
            [(.26, 0, 1.5, .1, .1), (.43, -.03, 1.14, .09, .09), (.24, .1, .95, .07, .07)]]
    for arm in arms:
        tube(m, [(x, y, h+SOCLE, a, b) for x, y, h, a, b in arm], n)
    cloak = [(.02, -.2, 0, .26, .1), (.02, -.18, .8, .24, .09), (0, -.16, 1.45, .2, .06)]
    tube(m, [(x, y, h+SOCLE, a, b) for x, y, h, a, b in cloak], n)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "charles-ii.glb")
    build(True).save(here / "charles-ii-far.glb")
