"""65 to 67 Cornhill, two fronts side by side. 66 to 67 is a stone front of the 19th century over the passage to
Sun Court. 65 is brick over pink granite. Footprint and outline from OSM.
Sizes measured on a photo straightened to the 17.9 m front, heights checked against LiDAR."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model, inset

DEEP = -2
m = Model({"stone": (0xdbd4c6, 0, .8), "stone:pink": (0xb89a90, 0, .6), "brick": (0xdcb7a1, 0, .85), "brick:gold": (0xc6b08a, 0, .7),
           "sash": (0xe6e4de, 0, .6), "glass": (0x55636c, .7, .08), "iron": (0x24272a, .4, .5), "slate": (0x858d92, .1, .7)})
foot = s.Polygon([(-8.84, 1.34), (-8.59, 9.22), (-8.78, 9.95), (-9.32, 10.5), (-10.06, 10.77), (-11.31, 10.73), (-11.73, 18.68), (-3.2, 19.43), (11.71, 19.0),
                  (12.62, 17.3), (12.4, 2.85), (12.03, -7.69), (9.92, -7.65), (5.13, -7.53), (-9.09, -8.61), (-11.58, -9.16), (-12.23, .74)])
# The outline bends where the two buildings meet, so each has its own wall line.
f = Front(m, *inset((-11.58, -8.8), (6.25, -7.45), (0, 0), .45), inside=(0, 0))
g = Front(m, *inset((6.25, -7.56), (12.03, -7.69), (0, 0), .3), inside=(0, 0))
W, V = f.width, g.width
box = s.box


# Parts the kit does not have.
def blob(w, name, c, h, rs, rh, d, out, tilt=0, sides=5):
    """A stretched lump for figures and leaves, tilted in degrees."""
    t, a = np.arange(sides) * 2 * np.pi / sides + np.pi / 2, np.radians(tilt)
    ring = lambda q: [(c + q * (rs * np.cos(k) * np.cos(a) - rh * np.sin(k) * np.sin(a)), h + q * (rs * np.cos(k) * np.sin(a) + rh * np.sin(k) * np.cos(a))) for k in t]
    low, high = w.map(ring(1), d), w.map(ring(.6), d + out)
    v = [x for k in range(sides) for j in [(k + 1) % sides] for x in ([low[k], low[j], high[j]], [low[k], high[j], high[k]])]
    v += [[high[0], high[k], high[k + 1]] for k in range(1, sides - 1)]
    m.add(name, np.array(v)[:, ::-1] if w.flip else np.array(v))


def studs(w, name, s0, s1, h0, h1, nx, ny, d, out=.04, fill=.42):
    """A field of small pyramids, for vermiculated stone and patterned brick."""
    x, y, v = (s1 - s0) / nx, (h1 - h0) / ny, []
    for i in range(nx):
        for j in range(ny):
            c, h = s0 + (i + .5) * x, h0 + (j + .5) * y
            p = w.map([(c - fill * x, h), (c, h - fill * y), (c + fill * x, h), (c, h + fill * y)], d)
            v += [[p[k], p[(k + 1) % 4], w.at(c, h, d + out)] for k in range(4)]
    m.add(name, np.array(v)[:, ::-1] if w.flip else np.array(v))


def ridge(w, name, points, width, d, out):
    """A bar with a raised spine along a line of (s, h) points."""
    for p, q in zip(points, points[1:]):
        p, q = np.array(p, float), np.array(q, float)
        n = np.array([p[1] - q[1], q[0] - p[0]]) * width / 2 / np.linalg.norm(q - p)
        a, b, c, e = w.map([p - n, q - n, p + n, q + n], d)
        x, y = w.map([p, q], d + out)
        v = np.array([[a, b, y], [a, y, x], [x, y, e], [x, e, c]])
        m.add(name, v[:, ::-1] if w.flip else v)


def hoop(w, name, c, h, r, width, d, out, n=12):
    t = np.arange(n + 1) * 2 * np.pi / n
    ridge(w, name, list(zip(c + r * np.cos(t), h + r * np.sin(t))), width, d, out)


def pane(w, shape, d, frame=.07, wood="sash"):
    """A flat frame with the glass just in front. It costs far less than a ring."""
    w.relief(wood, shape, d, d, "none")
    w.relief("glass", shape.buffer(-frame, join_style="mitre"), d, d + .03, "none")


def comb(s0, s1, h0, h1, d, pitch=.25):
    """Dentils as one toothed strip."""
    n = round((s1 - s0) / pitch)
    p = (s1 - s0) / n
    teeth = [box(s0 + (k + .22) * p, h0, s0 + (k + .78) * p, h1) for k in range(n)]
    f.relief("stone", s.union_all(teeth), d, d, "none")
    f.box("stone", s0, s1, h1 - .005, h1, 0, d, (1, 2, 3, 4, 5))


def slim(w, name, c, h0, h1, r, d):
    """A small shaft with a base and a leafy capital, for mullions."""
    w.box(name, c - 1.5 * r, c + 1.5 * r, h0, h0 + 1.6 * r, 0, d + 1.4 * r, (0, 4))
    w.lathe(name, c, d, [(1.1 * r, h0 + 1.6 * r), (.95 * r, h1 - 3 * r), (1.2 * r, h1 - 2.3 * r), (1.7 * r, h1 - .5 * r)], 4, half=True)
    w.box(name, c - 1.7 * r, c + 1.7 * r, h1 - .5 * r, h1, 0, d + 1.7 * r, (1, 4))


def low_arch(c, half, h0, spring, rise, steps=10):
    t = np.linspace(0, np.pi, steps + 1)
    return s.Polygon([(c - half, h0), (c + half, h0), *zip(c + half * np.cos(t), spring + rise * np.sin(t))])


def shaft(w, name, c, h0, h1, r, d, order="tuscan", sides=6):
    """A half round column against a wall."""
    head = {"tuscan": 1.1, "ionic": 1.1, "corinthian": 2.0}[order] * r
    w.box(name, c - 1.3 * r, c + 1.3 * r, h0, h0 + .7 * r, 0, d + 1.3 * r, (0, 4))
    w.lathe(name, c, d, [(1.25 * r, h0 + .75 * r), (r, h0 + 1.2 * r), (.88 * r, h1 - head)], sides, half=True)
    if order == "corinthian":
        w.lathe(name, c, d, [(.88 * r, h1 - head), (1.15 * r, h1 - .6 * head), (1.5 * r, h1 - .15 * head)], 6, half=True)
    elif order == "tuscan":
        w.lathe(name, c, d, [(.88 * r, h1 - head), (1.0 * r, h1 - .6 * head), (1.2 * r, h1 - .3 * head)], sides, half=True)
    else:
        w.lathe(name, c, d, [(.88 * r, h1 - head), (1.05 * r, h1 - .3 * head)], sides, half=True)
        for q in (-1, 1):
            blob(w, name, c + q * 1.1 * r, h1 - .5 * head, .45 * r, .45 * r, d + .3 * r, .9 * r, 45, 4)
    w.box(name, c - 1.35 * r, c + 1.35 * r, h1 - .18 * head, h1, 0, d + 1.35 * r, (1, 4))


def putto(c, h, q, d, k=1.0):
    """A winged child facing the middle. q is 1 on the left of the panel and -1 on the right."""
    for x, y, a, b, out, tilt in ((.03, .33, .1, .11, .13, 0), (0, .08, .12, .2, .12, -8), (-.07, -.2, .065, .17, .1, -14), (.08, -.2, .06, .17, .08, 10)):
        blob(f, "stone", c + q * x * k, h + y * k, a * k, b * k, d, 1.35 * out, q * tilt)
    ridge(f, "stone", [(c - q * .06 * k, h + .16 * k), (c - q * .27 * k, h + .34 * k)], .17 * k, d, .06)


# The body and roofs, from LiDAR: q is metres back from the front, h the roof height.
def block(name, s0, s1, q0, q1, y0, y1, top="slate", cut=None):
    ring = s.Polygon([f.a + f.along * a - f.out * q for a, q in ((s0, q0), (s1, q0), (s1, q1), (s0, q1))]).intersection(foot)
    for p in s.get_parts(ring.difference(cut) if cut else ring):
        m.prism(name, list(p.exterior.coords)[:-1], y0, y1, top)


JOIN = W + .02
court = s.Polygon([f.a + f.along * a - f.out * q for a, q in ((.68, -1), (4.02, -1), (4.02, 5), (2.7, 5), (2.7, 13), (.68, 13))])
block("stone", -3, JOIN, .7, 9.3, DEEP, 4.9, cut=court)
block("stone", -3, JOIN, .7, 9.3, 4.9, 22.3)
f.box("stone", .6, 4.1, 4.9, 5, -8.9, -.7, (1, 2, 3, 4, 5))
for s0, s1, q0, q1, y in ((-3, 5, 9.3, 19, 20.6), (5, JOIN, 9.3, 14.5, 28), (5, JOIN, 14.5, 19, 24), (-3, JOIN, 19, 24.5, 22.6), (-3, JOIN, 24.5, 40, 14)):
    block("stone", s0, s1, q0, q1, DEEP, y)
for q0, q1, y in ((.7, 2.2, 22.3), (2.2, 13, 23.1), (13, 24.5, 20.3), (24.5, 40, 8)):
    block("brick", JOIN, 40, q0, q1, DEEP, y)
f.sweep("slate", [(-.85, 22.35), (-5.6, 25), (-9.3, 28)], .1, W)

# 66 to 67. Bays between pairs of columns, with a single column at each end.
piers = ((0, .68), (4.02, 5.18), (8.47, 9.63), (12.92, 14.08), (17.18, W))
bays = [(a[1] + b[0]) / 2 for a, b in zip(piers, piers[1:])]
gaps = [(a[1], b[0]) for a, b in zip(piers, piers[1:])]
posts = [(a + b) / 2 + q for a, b in piers for q in ((-.31, .31) if b - a > 1 else (0,))]
for q0, q1 in ((0, .3), (W - .3, W)):  # The ends of the wall.
    f.box("stone", q0, q1, DEEP, 22.3, -.75, 0, (0, 1, 2, 4))


def cornice(s0, s1, h0, h1, depth, d0, ends=True):
    t = h1 - h0
    f.sweep("stone", [(d0 + a * depth, h0 + b * t) for a, b in ((0, 0), (.22, .12), (.22, .32), (.45, .5), (.9, .62), (.9, .82), (1, 1), (0, 1.02))], s0, s1, ends)


def entablature(h0, h1, h2, h3):
    """Architrave, frieze and cornice, which break forward over the columns."""
    f.box("stone", 0, W, h0, h1, -.4, .1, (1, 3, 4, 5))
    f.box("stone", 0, W, h1 - .12, h1, .1, .16, (3, 4, 5))
    f.box("stone", 0, W, h1, h2, -.1, .04, (0, 1, 3, 4, 5))
    for a, b in gaps:
        comb(a, b, h2 - .12, h2, .13)
        cornice(a - .1, b + .1, h2, h3, .4, .04, False)
    for a, b in piers:
        a, b = max(a, .02), min(b, W - .02)
        f.box("stone", a, b, h0, h2, 0, .42, (1, 4))
        f.box("stone", a - .04, b + .04, h1 - .13, h1, .3, .48, (1, 4))
        comb(a, b, h2 - .12, h2, .5)
        cornice(a - .02, b + .02, h2, h2 + .5 * (h3 - h2), .22, .4)
        f.box("stone", a - .22, b + .22, h2 + .5 * (h3 - h2), h3 + .02, 0, .8, (4,))


def backing(h0, h1):
    """A strip behind each pair of columns, so that no gap shows between them."""
    for a, b in piers:
        if b - a > 1:
            f.box("stone", a + .27, b - .27, h0, h1, 0, .17, (0, 1, 3, 4, 5))


def storey(h0, h1, sill, top, transom, soft=False):
    """The wall of one floor. Each bay has three lights, wider in the middle, cut by a stone transom."""
    backing(h0, h1)
    lights = [[box(c + a, sill, c + b, top) for a, b in ((-1.27, -.66), (-.43, .43), (.66, 1.27))] for c in bays]
    f.relief("stone", box(0, h0, W, h1).difference(s.union_all(sum(lights, []))), 0, 0, "none")
    for c, group in zip(bays, lights):
        for p in group:
            f.reveal("stone", p, -.22)
            f.relief("sash", p, -.21, -.21, "none")
            for part in (box(c - 2, 0, c + 2, transom - .05), box(c - 2, transom + .05, c + 2, 99)):
                f.relief("glass", p.intersection(part).buffer(-.085, join_style="mitre"), 0, -.18, "none")
            if soft:  # Rounded top corners.
                x0, _, x1, _ = p.bounds
                f.relief("stone", s.union_all([s.Polygon([(x, top), (x, top - .24), (x + q, top)]) for x, q in ((x0, .2), (x1, -.2))]), 0, -.1, "none")
        frame = box(c - 1.27, sill, c + 1.27, top)
        f.surround("stone", frame, .26, 0, .08, sill=False)
        ridge(f, "stone", [(c - 1.5, sill), (c - 1.5, top + .23), (c + 1.5, top + .23), (c + 1.5, sill)], .1, .08, .08)
        f.box("stone", c - 1.27, c + 1.27, transom - .07, transom + .07, -.21, .07, (3, 4, 5))


# Ground floor. The west bay is the open passage to Sun Court.
shops = [low_arch(c, 1.6, 1.5, 9, 0).intersection(box(0, 1.5, W, 5.15)) for c in bays[1:]]
shops[1] = box(bays[2] - 1.6, .5, bays[2] + 1.6, 5.15)
vents = [box(c + q * .74 - .66, .12, c + q * .74 + .66, 1.12) for c in (bays[1], bays[3]) for q in (-1, 1)]
passage = box(.68, DEEP, 4.02, 4.9)
step = box(bays[2] - 1.6, DEEP, bays[2] + 1.6, .5)
f.relief("stone", box(0, DEEP, W, 5.2).difference(s.union_all([*shops, *vents, passage, step])), 0, 0, "none")
f.reveal("stone", passage, -.75)
for a, b in ((.6, .68), (4.02, 4.1)):
    f.box("stone", a, b, 0, 4.9, 0, .06)
f.box("stone", .68, 4.02, 4.78, 4.95, -.1, .1)
for c, shop in zip(bays[1:], shops):
    f.reveal("stone", shop, -.4)
    y0, mid = shop.bounds[1], low_arch(c, .8, 0, 3.92, .55, 8)
    f.relief("glass", box(c - 1.6, y0, c + 1.6, 3.9).union(mid.intersection(box(0, y0, W, 9))), -.36, -.36, "none")
    f.relief("slate", box(c - 1.6, 3.9, c + 1.6, 5.15).difference(mid), -.35, -.35, "none")
    bars = [box(c - 1.6, y0, c - 1.52, 5.15), box(c + 1.52, y0, c + 1.6, 5.15), box(c - 1.6, 5.07, c + 1.6, 5.15), box(c - 1.6, y0, c + 1.6, y0 + .08),
            box(c - 1.6, 3.86, c - .8, 3.94), box(c + .8, 3.86, c + 1.6, 3.94), box(c - .86, y0, c - .78, 5.15), box(c + .78, y0, c + .86, 5.15),
            low_arch(c, .86, 3.86, 3.92, .62, 8).difference(low_arch(c, .78, 0, 3.92, .54, 8))]
    f.relief("stone", s.union_all(bars), -.35, -.28, "none")
c = bays[2]
for k in range(3):  # Steps up to the shop door.
    f.box("stone", c - 1.6, c + 1.6, DEEP, .5 - .16 * k, -.36, -.1 + .17 * k, (0, 4))
f.box("iron", c - .02, c + .02, .5, 3.9, -.35, -.3, (0, 1, 4))
for c in (bays[1], bays[3]):
    f.box("stone", c - 1.7, c + 1.7, 1.28, 1.5, 0, .2, (4,))
    f.box("stone", c - 1.65, c + 1.65, 1.16, 1.28, 0, .1, (4,))
    f.box("stone", c - .08, c + .08, 0, 1.16, 0, .08, (4,))
for v in vents:  # Scrolled iron grilles over the basement windows.
    x0, y0, x1, y1 = v.bounds
    f.reveal("stone", v, -.3)
    f.relief("iron", v, -.3, -.3, "none")
    f.box("slate", x0, x1, y1 - .2, y1 - .17, -.1, -.07, (4,)); f.box("slate", x0, x1, y0 + .03, y0 + .07, -.1, -.07, (4,))
    parts = []
    for k in range(3):
        o = s.Point(x0 + (k + .5) * (x1 - x0) / 3, y0 + .42)
        parts += [o.buffer(.215, quad_segs=2).difference(o.buffer(.185, quad_segs=2)), o.buffer(.09, quad_segs=1)]
        parts += [box(o.x + q * .22 - .012, y0, o.x + q * .22 + .012, y1) for q in (-1, 1)]
    f.relief("slate", s.union_all(parts), -.08, -.08, "none")
for a, b in piers[1:]:  # Pedestals with raised panels.
    a, b = a - .03, min(b + .03, W)
    f.box("stone", a, b, DEEP, .3, 0, .56, (0, 4))
    f.box("stone", a + .04, b - .04, .3, 1.28, 0, .48, (0, 4))
    ridge(f, "stone", [(a + .12, .4), (a + .12, 1.18), (b - .12, 1.18), (b - .12, .4), (a + .12, .4)], .06, .48, .03)
    f.box("stone", a - .02, b, 1.28, 1.5, 0, .58, (4,))
f.box("stone", 0, .68, DEEP, 1.28, 0, .2, (0, 4))
f.box("stone", 0, .66, 1.28, 5.2, 0, .14, (0, 4))
for c in posts[1:]:
    shaft(f, "stone", c, 1.5, 5.2, .235, .24, "tuscan", 7)
backing(1.5, 5.2)
entablature(5.2, 5.62, 6.5, 6.95)
for c, (a, b) in zip(bays, gaps):  # Portraits held by cherubs, with garlands.
    hoop(f, "stone", c, 6.05, .37, .1, .04, .09, 11)
    blob(f, "stone", c + .02, 6.13, .13, .17, .04, .13, 15, 6)
    blob(f, "stone", c, 5.86, .22, .11, .04, .1, 0, 5)
    for q in (1, -1):
        putto(c - q * .62, 6.05, q, .04, 1.0)
        for k in range(5):
            x = k / 4
            blob(f, "stone", c - q * (.88 + .58 * x), 6.2 - .27 * (1 - (2 * x - 1) ** 2), .1 + .03 * (k == 2), .1, .04, .15, 20 * k)

# First floor, with ionic columns and turned mullions.
storey(6.95, 9.95, 7.12, 9.5, 8.72)
for c in posts:
    shaft(f, "stone", c, 6.97, 9.95, .195, .22, "ionic")
for c in bays:
    for q in (-.54, .54):
        f.box("stone", c + q - .1, c + q + .1, 7.0, 9.62, 0, .07, (0, 1, 4))
        f.lathe("stone", c + q, .07, [(.1, 7.0), (.06, 7.45), (.07, 8.2), (.13, 8.45), (.12, 8.8), (.06, 9.0), (.1, 9.3), (.05, 9.45), (.12, 9.6), (0, 9.86)], 3, half=True)
entablature(9.95, 10.22, 10.98, 11.42)
for c in bays:  # Shields held by cherubs, with ribboned baskets.
    hoop(f, "stone", c, 10.6, .3, .09, .04, .09, 9)
    f.relief("stone", s.Polygon([(c - .17, 10.78), (c - .17, 10.6), (c, 10.4), (c + .17, 10.6), (c + .17, 10.78)]), .04, .12)
    for q in (1, -1):
        putto(c - q * .56, 10.6, q, .04, .85)
        for y, a, b in ((10.5, .15, .11), (10.68, .1, .07), (10.83, .19, .06)):
            blob(f, "stone", c - q * 1.1, y, a, b, .04, .12, 45 * q, 4)
        for x in (.8, 1.4):
            ridge(f, "stone", [(c - q * (1.1 + .6 * (x - 1.1)), 10.84), (c - q * x, 10.62)], .07, .04, .06)

# Second floor, with leafy capitals and carved lower drums.
storey(11.42, 14.2, 11.6, 13.8, 12.95)
for c in posts:
    shaft(f, "stone", c, 11.44, 14.2, .19, .19, "corinthian")
    f.lathe("stone", c, .19, [(.2, 11.7), (.23, 12.34), (.18, 12.42)], 5, half=True)
    for q in (-.09, .09):
        ridge(f, "stone", [(c - q, 11.78), (c + q, 12.28)], .07, .37, .04)
for c in bays:
    for q in (-.54, .54):
        slim(f, "stone", c + q, 11.5, 13.98, .1, .06)
        for h in (11.75, 11.95, 12.15):  # The twist on the lower part.
            ridge(f, "stone", [(c + q - .09, h), (c + q + .09, h + .14)], .06, .15, .03)
entablature(14.2, 14.42, 15.0, 15.38)
for a, b in gaps:  # Diamonds between crossed bars.
    c, h = (a + b) / 2, 14.7
    for x in (-.68, .68):
        ridge(f, "stone", [(c + x - .2, h), (c + x, h - .16), (c + x + .2, h), (c + x, h + .16), (c + x - .2, h)], .06, .04, .05)
        for q in (-1, 1):
            for y in (-1, 1):
                ridge(f, "stone", [(c + x + q * .13, h + y * .08), (c + x + q * .42, h + y * .22)], .06, .04, .05)
        studs(f, "stone", c + x - .11, c + x + .11, h - .09, h + .09, 1, 1, .04, .06, .5)
    for q in (-1, 1):
        ridge(f, "stone", [(c + q * 1.5, h - .2), (c + q * 1.22, h), (c + q * 1.5, h + .2)], .06, .04, .05)

# Third floor, with panelled pilasters.
storey(15.38, 18.1, 15.55, 17.55, 16.68, True)
for c in posts:
    f.box("stone", c - .23, c + .23, 15.4, 15.62, 0, .36, (4,))
    f.box("stone", c - .17, c + .17, 15.62, 17.78, 0, .26, (0, 1, 4))
    ridge(f, "stone", [(c - .13, 15.68), (c - .13, 17.72), (c + .13, 17.72), (c + .13, 15.68)], .07, .26, .03)
    studs(f, "stone", c - .1, c + .1, 16.5, 16.9, 1, 1, .26, .06, .5)
    f.lathe("stone", c, .14, [(.17, 17.76), (.24, 17.88), (.19, 17.93), (.3, 18.05)], 4, half=True)
    f.box("stone", c - .26, c + .26, 18.03, 18.12, 0, .42, (4,))
for c in bays:
    for q in (-.54, .54):
        slim(f, "stone", c + q, 15.45, 17.98, .1, .06)

# The great cornice: a hollow frieze, then shell-headed brackets.
f.sweep("stone", [(.3, 18.1), (.34, 18.1), (.34, 18.28), (.4, 18.32), (.4, 18.42), (.24, 18.5), (.25, 18.7), (.32, 18.85), (.42, 18.92), (.42, 19.0)], 0, W)
f.box("stone", 0, W, 18.1, 19.3, -.3, .3, (1, 4))
n = 34
for k in range(n):
    c = (k + .5) * W / n
    f.box("stone", c - .12, c + .12, 19.03, 19.4, .3, .52, (1, 4))
    studs(f, "stone", c - .12, c + .12, 19.08, 19.34, 1, 1, .52, .07, .5)
arches = box(0, 19.05, W, 19.45).difference(s.union_all([s.Point(k * W / n, 19.2).buffer(.13, quad_segs=2).union(box(k * W / n - .13, 19, k * W / n + .13, 19.2)) for k in range(n + 1)]))
f.relief("stone", arches.intersection(box(0, 19.2, W, 19.45)), .3, .56, "none")
f.sweep("stone", [(.3, 19.4), (.58, 19.4), (.58, 19.47), (.7, 19.56), (.7, 19.66), (-.3, 19.7)], -.05, W)

# Plain attic, set back, with pairs of windows and flat dormers.
attic = [box(c + q * .54 - .45, 20.05, c + q * .54 + .45, 21.6) for c in bays for q in (-1, 1)]
f.relief("stone", box(.05, 19.6, W, 22.0).difference(s.union_all(attic)), -.6, -.02)
for w in attic:
    f.reveal("stone", w, -.3, -.02)
    pane(f, w, -.28, .08)
    f.box("sash", w.bounds[0], w.bounds[2], 20.8, 20.86, -.26, -.22, (0, 1, 3, 4, 5))
edges = [.05, *[c + q * 1.3 for c in bays for q in (-1, 1)], W]
for a, b in zip(edges[::2], edges[1::2]):
    f.relief("stone", box(a + .12, 19.9, b - .02, 21.92), -.02, .02)
f.sweep("stone", [(-.02, 21.95), (.08, 22.02), (.22, 22.1), (.22, 22.24), (.14, 22.28), (.14, 22.42), (-.9, 22.42)], -.02, W)
for c, half, n in zip(bays, (1.2, .85, .85, 1.2), (2, 1, 1, 2)):
    c += .2 if c < 9 else 0
    f.box("slate", c - half, c + half, 22.4, 23.8, -4, -.5, (0, 4))
    f.box("slate", c - half - .16, c + half + .16, 23.8, 24.04, -4.6, -.32, (4,))
    f.relief("sash", box(c - half, 22.4, c + half, 23.8), -.5, -.46)
    for k in range(n):
        x = c - half + .14 + k * (2 * half - .14) / n
        f.relief("glass", box(x, 22.72, x + (2 * half - .14) / n - .14, 23.64), -.45, -.45, "none")
for c in (posts[2] - .1, posts[6] - .1):  # Flagpoles.
    m.beam("sash", f.at(c, 13.1, .35), f.at(c - .2, 18.6, 3.0), .08, .08, f.normal)
    blob(f, "brick:gold", c - .2, 18.65, .09, .09, 2.95, .12)
f.box("iron", W - .1, W, 0, 21.9, .02, .12, (4,))  # Drainpipe in the joint.

# 65: pink granite at street level, then brick arches.
wins, half = (1.29, 2.89, 4.49), .6
cuts = [box(c - half, 1.5, c + half, 4.85) for c in (wins[0], wins[2])] + [box(wins[1] - half, DEEP, wins[1] + half, 4.85)]
g.relief("stone:pink", box(0, DEEP, V, 6.0).difference(s.union_all(cuts)), 0, .2, "none")
for x in (0, V):
    g.box("stone:pink", max(x - .3, 0), x or .3, DEEP, 6, -.4, .2, (0, 1, 2, 4))
for c, w in zip((wins[0], wins[2], wins[1]), cuts):
    g.reveal("stone:pink", w, -.55, .2)
for c in (wins[0], wins[2]):
    w = box(c - half, 1.5, c + half, 4.85)
    g.window(w, -.2, 2, 1, .07, .09, wood="slate")
    g.box("slate", c - half, c + half, 3.98, 4.12, -.2, -.1, (4,))
    g.box("brick", c - half - .03, c + half + .03, 1.38, 1.5, -.1, .26, (4,))
c = wins[1]
g.relief("glass", box(c - half, .45, c + half, 4.85), -.52, -.52, "none")
g.box("slate", c - half, c + half, 3.85, 4.1, -.52, -.36, (4,))
for q in (-1, 1):
    x = c + q * half / 2
    leaf = box(x - half / 2, .45, x + half / 2, 3.85)
    g.relief("slate", leaf.difference(s.union_all([box(x - .19, y0, x + .19, y1) for y0, y1 in ((1.6, 2.3), (2.38, 3.05), (3.13, 3.72))])), -.5, -.45, "holes")
    g.relief("slate", box(x - .18, .85, x + .18, 1.42), -.45, -.42)
    g.box("brick:gold", x - .27, x + .27, .47, .68, -.45, -.43, (4,))
    g.box("brick:gold", c + q * .05 - .025, c + q * .05 + .025, 1.5, 2.0, -.45, -.41, (4,))
for k in range(3):
    g.box("stone:pink", c - half, c + half, DEEP, .45 - .15 * k, -.55, -.25 + .2 * k, (0, 4))
for q in (-1, 1):  # Caps of the two granite piers.
    g.box("stone:pink", c + q * .8 - .23, c + q * .8 + .23, 4.62, 4.85, 0, .25, (4,))
frieze = box(.69, 4.97, V - .69, 5.32)
g.relief("stone:pink", frieze.buffer(.04, join_style="mitre").difference(frieze), .2, .23)
studs(g, "stone:pink", .69, V - .69, 4.97, 5.32, 13, 1, .2, .02, .46)
g.sweep("stone", [(.2, 5.98), (.24, 5.98), (.24, 6.12), (.2, 6.14)], 0, V)
g.sweep("brick", [(.0, 6.12), (.24, 6.12), (.3, 6.2), (.34, 6.22), (.34, 6.3), (.05, 6.4)], 0, V)

side, top = V - .02, 22.35
for x in (0, V):
    g.box("brick", max(x - .3, 0), x or .3, 6, 22.3, -.45, 0, (0, 1, 2, 4))


def arcade(h0, h1, sill, spring, centres, half, ring, stilt, n=8):
    """A brick wall with round arches whose rings run together."""
    crown = spring + stilt + half
    holes = [g.opening(c, half, sill, crown, True, n) for c in centres]
    g.relief("brick", box(0, h0, V, h1).difference(s.union_all(holes)), 0, 0, "none")
    for p in holes:
        g.reveal("brick", p, -.32)
    rings = s.union_all([g.opening(c, half + ring, spring, crown + ring, True, n) for c in centres])
    g.relief("brick", rings.difference(s.union_all(holes)), 0, .06, "none")
    for part in s.get_parts(rings) if half > .5 else ():  # A thin moulding round the outside.
        top = [p for p in part.exterior.coords if p[1] > spring + .15]
        ridge(g, "stone:pink", top, .07, .05, .05)
    for c, p in zip(centres, holes):
        pane(g, p, -.28)
        if half > .5:
            g.box("sash", c - half, c + half, spring + .02, spring + .12, -.28, -.18, (1, 3, 4, 5))
            g.box("sash", c - .04, c + .04, sill, spring + .02, -.28, -.2, (0, 1, 4))


def roundels(centres, h):
    for c in centres:
        g.relief("iron", s.Point(c, h).buffer(.12, quad_segs=2), .03, .03, "none")
        blob(g, "sash", c, h, .055, .08, .03, .03, 20)


between = [(a + b) / 2 for a, b in zip(wins, wins[1:])]
for h0, h1, sill, spring in ((6.3, 10.3, 6.5, 8.4), (10.7, 14.45, 11.0, 12.5), (14.9, 17.6, 15.2, 16.4)):
    arcade(h0, h1, sill, spring, wins, half, .24, .15)
    for a, b in ((0, wins[0] - half), (wins[0] + half, wins[1] - half), (wins[1] + half, wins[2] - half), (wins[2] + half, V)):
        g.box("brick", a, b, spring - .1, spring + .1, 0, .12, (4,))
        g.box("brick", a, b, h0, sill + .06, 0, .09, (0, 4))
    roundels(between, spring + 1.02)
for c in between:  # Paired shafts on the third floor.
    for q in (-.1, .1):
        slim(g, "stone:pink", c + q, 15.2, 16.38, .07, .07)
for h0, h1 in ((10.3, 10.7), (14.45, 14.9)):  # Yellow terracotta bands under each sill.
    g.box("brick:gold", 0, V, h0, h1, 0, .06, (0, 1, 4))
    n, h = 14, (h0 + h1) / 2
    for k in range(n):
        x = (k + .5) * V / n
        studs(g, "brick:gold", x - .19, x + .19, h - .17, h + .17, 1, 1, .063, .06, .5)
    for c in (.69, 2.09, 3.69, 5.09):
        blob(g, "stone:pink", c, h, .13, .15, .06, .1)
    g.sweep("brick", [(.06, h1), (.12, h1), (.24, h1 + .1), (.24, h1 + .16), (0, h1 + .22)], 0, V)
g.box("brick", 0, V, 17.6, 18.55, -.1, .04, (0, 1, 4))
studs(g, "brick", 0, V, 17.62, 18.1, 16, 2, .04, .05, .48)
g.sweep("brick", [(.04, 18.12), (.08, 18.14), (.08, 18.2), (.04, 18.22)], 0, V)
studs(g, "stone:pink", .1, V - .1, 18.25, 18.5, 18, 1, .04, .04, .4)
g.sweep("brick", [(.04, 18.5), (.1, 18.5), (.24, 18.62), (.24, 18.7), (0, 18.78)], 0, V)
six = [.78 + k * (V - 1.56) / 5 for k in range(6)]
arcade(18.55, 21.6, 18.82, 20.05, six, .29, .12, .05, 6)
for c in [six[0] - .42] + [x + .42 for x in six]:
    slim(g, "stone:pink", c, 18.78, 20.08, .075, .07)
roundels([(a + b) / 2 for a, b in zip(six, six[1:])], 20.82)
studs(g, "brick", .1, V - .1, 20.95, 21.6, 15, 2, 0, .045, .48)
g.box("brick", 0, V, 21.6, 22.2, -.3, .06, (4,))
g.row("stone:pink", 0, V, .34, .15, 21.68, 22.08, .06, .34)
g.sweep("brick", [(.06, 22.05), (.36, 22.05), (.42, 22.15), (.46, 22.2), (.46, 22.32), (-.5, 22.36)], 0, V)

# The roof of 65: slate, brick stacks at the sides and a wide grey dormer with a pediment.
g.sweep("slate", [(-.35, 22.3), (-2, 23.12)], 0, V)
for x0, x1, h in ((-.12, .28, 24.1), (V - .3, V, 23.7)):
    g.box("brick", x0, x1, 21.9, h - .16, -2.4, 0, (0, 4))
    g.box("stone:pink", x0 - .05, x1 + .05, h - .16, h, -2.45, .06)
c = V / 2
g.box("slate", c - 1.75, c + 1.75, 22.3, 23.75, -3.4, -.1, (0, 4))
g.relief("slate", box(c - 1.75, 22.3, c + 1.75, 23.75), -.1, -.05)
for k in (-1, 0, 1):
    pane(g, box(c + k * 1.13 - .48, 22.55, c + k * 1.13 + .48, 23.62), -.04, .06, "slate")
    g.box("slate", c + k * 1.13 - .025, c + k * 1.13 + .025, 22.55, 23.62, -.01, .02, (0, 1, 4))
g.pediment("slate", c - 1.95, c + 1.95, 23.85, .85, -.2, .2)
m.add("slate", [[g.at(a, 23.85, .15), g.at(c, 24.7, .15), g.at(c, 24.7, -3.6)][::q] for a, q in ((c - 1.95, 1), (c + 1.95, -1))])
m.add("slate", [[g.at(a, 23.85, .15), g.at(c, 24.7, -3.6), g.at(a, 23.85, -3.6)][::q] for a, q in ((c - 1.95, 1), (c + 1.95, -1))])
g.lathe("slate", c, 0, [(.1, 24.65), (.05, 24.8), (.12, 24.95), (.03, 25.1), (0, 25.25)], 6)

m.save(Path(__file__).with_suffix(".glb"))
