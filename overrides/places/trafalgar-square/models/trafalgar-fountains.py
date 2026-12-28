"""The two fountains of Trafalgar Square. The basins are the quatrefoils of OSM, idealised. The bowls are measured on
the photo from the front of the western one, where the round base of OSM (6.4 m) gives the scale.

The survey has the water 0.4 m and the rim about 0.7 m above the paving. The map's ground lies up to 0.5 m higher here,
so both are raised: the water stands clear of the ground and the rim is too high to step on."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Model
from sculpt import ball, cover, finish, lathe, limb, loft, melt, stand, statue

HERE = Path(__file__).parent
POINT = np.array([530008, 180452])
FOUNTAINS = [(-24.8, -26.62), (25.7, -26.99)]
DEEP = -3
RIM, WATER = 1.2, .85
# The middle of a bronze group from the middle of its fountain, to the east and to the west.
GROUP = 10.75
COLOURS = {"rim": (0x7d7b75, 0, .8), "basin": (0x978b71, 0, .7), "bowl": (0x6b6251, 0, .7), "bronze": (0x66716a, .15, .55),
           "spray": (0xd3dcde, 0, .5), "water": (0x808f80, 0, .12)}


def outline(u, v, inset, h, steps=14):
    """A square with a round lobe on each side, anticlockwise. It is up to 0.3 m larger than OSM, so that no water of
    the map shows outside the rim."""
    side, r, middle = 9.45 - inset, 5.6 - inset, 8.6
    low = np.arcsin((side - middle) / r)
    a = np.linspace(low, np.pi - low, steps + 1)
    lobe = [(r * np.cos(q), middle + r * np.sin(q)) for q in a] + [(-side, side)]
    ring = []
    for turn in range(4):
        for x, y in lobe:
            for _ in range(turn):
                x, y = -y, x
            ring.append((u + x, h, v + y))
    return ring


def pool(m, u, v, steps, rows):
    loft(m, "rim", [outline(u, v, i, h, steps) for i, h in rows])
    cover(m, "water", s.Polygon([(a, b) for a, _, b in outline(u, v, rows[-1][0] - .01, 0, steps)]), WATER)


def stream(m, u, h, v, way, path, n=5):
    """Falling water, as rows of distance, height and radius. It ends in a point."""
    a = np.radians(way)
    path = np.asarray(path, float)
    along = np.gradient(path[:, :2], axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    t = np.arange(n) * 2 * np.pi / n
    rings = []
    for (x, y, r), (dx, dy) in zip(path, along):
        out, side = x - r * np.cos(t) * dy, r * np.sin(t)
        rings.append(np.column_stack([u + out * np.cos(a) + side * np.sin(a), h + y + r * np.cos(t) * dx, v + out * np.sin(a) - side * np.cos(a)]))
    loft(m, "spray", rings, low=True)


def merman():
    """A merman leans on a fish and holds a dolphin that spouts. x goes to the middle of the basin."""
    loop = limb((-.15, .95, .28, .27), (.4, .95, .42, .25), (.72, .55, .46, .23), (.45, .2, .46, .2), (.12, .4, .5, .15))
    scales = lambda p: loop(p) - .012 * np.sin(22 * p[..., 0]) * np.sin(22 * p[..., 1])
    return melt(.05, limb((-.05, .1, 0, .5), (-.5, .85, 0, .47), (-.72, 1.35, 0, .36), (-.55, 1.62, 0, .2)),
                limb((-.25, 1, 0, .3), (.3, 1.3, 0, .27), (.72, 1.55, 0, .29)), ball((.72, 1.58, 0), (.27, .25, .38)), limb((.85, 1.68, 0, .1), (1.1, 1.9, 0, .1)),
                ball((1.17, 1.98, 0), (.18, .2, .15)), ball((1.05, 2.07, 0), (.2, .13, .18)),
                limb((.8, 1.62, .33, .15), (1.35, 1.5, .36, .12), (1.8, 1.6, .12, .1)),
                limb((.7, 1.6, -.33, .15), (.2, 1.45, -.55, .12), (-.35, 1.4, -.45, .1)),
                limb((.3, .85, .1, .16), (.95, 1.2, .1, .21), (1.6, 1.5, .08, .16), (2, 1.63, .06, .06)),
                scales, melt(.05, limb((.1, .3, .52, .13), (.4, .02, .6, .06)), limb((.1, .3, .52, .13), (.75, .1, .62, .05))),
                limb((-.1, .3, -.25, .3), (.65, .35, -.3, .24), (1.2, .5, -.3, .07)),
                limb((-.55, 1.45, -.1, .12), (-.95, 1.75, -.35, .05)), limb((-.55, 1.45, -.1, .12), (-.95, 1.75, .3, .05)))


def mermaid():
    """A young triton lies across two curled tails, over a dolphin that spouts."""
    return melt(.05, limb((-1.15, 1.6, .05, .13), (-.6, 1.55, 0, .19), (-.1, 1.55, 0, .21), (.5, 1.68, 0, .26)),
                limb((-1.1, 1.6, .1, .15), (-1.6, 2, .25, .09)), limb((-1.1, 1.55, .1, .15), (-1.7, 1.4, .3, .09)), limb((-1.1, 1.6, -.05, .13), (-1.55, 1.8, -.3, .08)),
                ball((.98, 1.82, 0), (.2, .19, .17)), limb((.55, 1.7, 0, .14), (.85, 1.78, 0, .12)),
                limb((.5, 1.6, .24, .11), (.35, 1.1, .42, .09), (.5, .72, .45, .1)),
                limb((.45, 1.8, -.22, .1), (0, 1.98, -.35, .08), (-.4, 2.05, -.4, .07)),
                limb((-1.05, 1.15, .25, .16), (-1.05, .55, .28, .27), (-.55, .2, .25, .32), (-.1, .6, .22, .3), (-.2, 1.15, .1, .22)),
                limb((-.2, 1.2, -.2, .22), (-.05, .45, -.2, .33), (.5, .3, -.15, .33), (.85, .8, -.1, .25), (.6, 1.25, -.05, .16)),
                limb((.1, 1.15, .1, .2), (.85, 1.25, .1, .21), (1.35, 1.3, .1, .13), (1.55, 1.3, .1, .06)),
                limb((-1.05, 1.15, .25, .14), (-1.4, 1.2, .5, .05)), ball((0, .1, 0), (.62, .22, .62)), ball((.45, .22, .3), (.5, .1, .3)))


def full():
    m = Model(COLOURS)
    moulds = [statue(make(), (-1.9, -.12, -1), (2.2, 2.4, 1), .042, 2500) for make in (merman, mermaid)]
    for k, (u, v) in enumerate(FOUNTAINS):
        pool(m, u, v, 14, [(-.2, DEEP), (-.2, .5), (-.14, .56), (.1, .64), (.17, .74), (.2, .9), (.2, .98), (.13, 1.02), (.06, 1.05), (.04, 1.1),
                           (.07, 1.17), (.14, RIM), (.6, RIM), (.67, 1.17), (.7, 1.1), (.7, .4)])
        # The base has eight sides and leans out at its top. On it stands a drum with two round mouldings.
        eighth = np.pi / 8
        lathe(m, "basin", u, v, [(3.68, .4), (3.68, .9), (3.74, 1.1), (3.9, 1.27), (4.04, 1.33), (4.04, 1.4), (3.4, 1.42)], 8, eighth, high=False)
        lathe(m, "basin", u, v, [(3.46, 1.4), (3.5, 1.46), (3.46, 1.54), (3.34, 1.58), (3.28, 1.6), (3.28, 2.02), (3.36, 2.06), (3.3, 2.12), (3.3, 2.18),
                                 (3.4, 2.26), (3.42, 2.38), (3.34, 2.5), (3.26, 2.54), (3.26, 2.64), (3.34, 2.7), (3.34, 2.75), (3.16, 2.76), (3.12, 2.5)], 40, high=False)
        lathe(m, "water", u, v, [(3.14, 2.6), (3.14, 2.68)], 40)
        # A low dish, and the high bowl with ribs below.
        ribs = np.tile([1, .955], 24)
        lathe(m, "bowl", u, v, [(.8, 2.6), (.78, 2.8), (.62, 2.9), (.66, 3.1), (.75, 3.25), (1.15, 3.36), (1.22, 3.42), (1.16, 3.46), (.5, 3.62), (.36, 3.75), (.4, 3.85)], 20, high=False)
        lathe(m, "bowl", u, v, [(.4, 3.84), (.95, 3.94), (1.5, 4.16), (1.86, 4.42)], 48, r=ribs, high=False)
        lathe(m, "bowl", u, v, [(1.8, 4.4), (1.96, 4.46), (2, 4.52), (1.97, 4.6), (1.86, 4.6), (1.84, 4.45)], 40, high=False)
        lathe(m, "water", u, v, [(1.85, 4.5), (1.85, 4.56)], 24)
        # The jet: a strong stream in the middle, and lower ones round it that lean out.
        lathe(m, "spray", u, v, [(.2, 4.5), (.13, 5.4), (.15, 6.3), (.12, 6.9), (.03, 7.2)], 7)
        for j in range(16):
            a = 2 * np.pi * (j + .3) / 8 + .4 * (j // 8)
            top, out = 1.75 - .6 * (j // 8) + .5 * ((j * 3) % 7) / 7, .5 + .6 * (j // 8)
            stream(m, u, 4.5, v, np.degrees(a), [(.12, 0, .09), (.45 * out, .55 * top, .08), (.75 * out, .92 * top, .07), (.95 * out, top, .05), (1.12 * out, .85 * top, .01)])
        for j in range(26):
            a = 2 * np.pi * (j + .5 * np.sin(5 * j)) / 26
            stream(m, u, 2.68, v, np.degrees(a), [(1.9, 1.9, .05), (2.06, 1.8, .06), (2.15, 1.2, .055), (2.2, 0, .05)])
        for side in (0, 1):
            x, way = u + GROUP * (1 - 2 * side), 180 - 180 * side
            lathe(m, "rim", x, v, [(.8, .4), (.8, 1.02), (.76, 1.08), (.7, 1.12)], 16)
            mould, mouth = moulds[(side + k) % 2], ((2, 1.63), (1.55, 1.3))[(side + k) % 2]
            stand(m, "bronze", mould, x, 1.1, v, way)
            t = np.linspace(0, 1, 5)
            stream(m, x, 1.1, v, way, [(mouth[0] - .08 + 1.6 * q, mouth[1] + .25 * q - (mouth[1] + .55) * q * q, .05) for q in t])
    return m


def far():
    m = Model(COLOURS)
    moulds = [statue(make(), (-1.9, -.12, -1), (2.2, 2.4, 1), .08, 170) for make in (merman, mermaid)]
    for k, (u, v) in enumerate(FOUNTAINS):
        pool(m, u, v, 5, [(-.2, DEEP), (-.2, .5), (.1, RIM), (.67, RIM), (.67, .7)])
        lathe(m, "basin", u, v, [(3.7, .4), (3.74, 1.1), (4.02, 1.38), (3.35, 1.45), (3.32, 2.75)], 14, np.pi / 14, high=False)
        lathe(m, "water", u, v, [(3.32, 2.7), (3.32, 2.75)], 14, np.pi / 14)
        lathe(m, "bowl", u, v, [(.75, 2.7), (.68, 3.2), (1.2, 3.42), (.42, 3.85), (1.45, 4.16), (1.98, 4.55)], 12, high=False)
        lathe(m, "water", u, v, [(1.98, 4.54), (1.98, 4.58)], 12)
        lathe(m, "spray", u, v, [(.4, 4.5), (.45, 5.5), (.1, 7.2)], 5)
        for side in (0, 1):
            x, way = u + GROUP * (1 - 2 * side), 180 - 180 * side
            lathe(m, "rim", x, v, [(.76, .4), (.76, 1.1)], 8)
            stand(m, "bronze", moulds[(side + k) % 2], x, 1.1, v, way)
    return m


if __name__ == "__main__":
    finish(full(), POINT, HERE / "trafalgar-fountains.glb", {"bronze": 85, "rim": 35, "basin": 35, "bowl": 35, "spray": 60})
    finish(far(), POINT, HERE / "trafalgar-fountains-far.glb")
