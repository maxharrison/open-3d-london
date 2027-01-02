from big_r1 import *

B, C, Y_, G, K = "brick", "stone", "sash:yellow", "sash:grey", "iron"
h = Big("150", BASE | {B: (0x6e3329, 0, .9), C: (0xd9d0c4, 0, .8), Y_: (0xe0b321, 0, .6), G: (0x4c5157, 0, .6), "wood": (0xa88458, 0, .7),
                       "sash:board": (0xc9ccd2, 0, .6)},
        {"a": ("150a", "150a", 105, 665), "b": ("150b", "150b", 125, 415)})
T, HD = 12.6, 4.15
h.mass([(None, T - .1, B, "slate")], [("a", .6, 10.7, 3.6, "in", "wood"), ("b", .6, 5.6, 3.6, "in", "wood")])


def rich(c, half):
    """The stone frames of one bay: a mask under a curved hood, and a swag under a broken one."""
    lo, hi = s.box(c - half, 4.55, c + half, 6.6), s.box(c - half, 8.25, c + half, 10.0)
    for w, low in ((lo, True), (hi, False)):
        x0, y0, x1, y1 = w.bounds
        e = .42
        top = y1 + .75
        outer = s.Polygon([(x0 - e, y0), (x1 + e, y0), (x1 + e, y0 + .5), (x1 + e - .17, y0 + .7), (x1 + e - .17, y1 - .1), (x1 + e, y1 + .05), (x1 + e, top),
                           (c + half * .5, top + .3), (c - half * .5, top + .3), (x0 - e, top), (x0 - e, y1 + .05), (x0 - e + .17, y1 - .1), (x0 - e + .17, y0 + .7), (x0 - e, y0 + .5)])
        f.relief(C, outer.difference(w), 0, .07)
        f.relief(C, h.segment(x0 - e - .08, x1 + e + .08, top, .4, .2, 4), .07, .2)
        f.relief(C, w.buffer(.1, join_style="mitre").difference(w), .07, .11)
        if low:
            f.bump(C, c, y1 + .38, .26, .07, .14, 6)
            f.bump(C, c, y1 + .62, .18, .07, .1, 4)
        else:
            f.garland(C, c - .2, c + .2, y1 + .45, 0, .07, .15, 2)
            f.box(C, x0 - .3, x1 + .3, y0 - .16, y0, 0, .15, (4,))
            for q in (-.35, .35):
                f.box(C, c + q - .09, c + q + .09, y0 - .32, y0 - .16, 0, .12, (4,))
        h.pane(w, C, 2, 2, -.16, sill=None, split=.55)
    return [lo, hi]


def pier(c, w=.23):
    for k in range(4):
        f.box(C, c - w - (.03 if k % 2 else 0), c + w + (.03 if k % 2 else 0), 4.3 + k * .8, 4.95 + k * .8, 0, .14 if k % 2 else .08, (4,))
    f.box(C, c - w - .06, c + w + .06, 7.5, 8.1, 0, .15, (4,))
    f.box(C, c - w + .03, c + w - .03, 8.1, 10.8, 0, .1, (0, 1, 4))
    f.box(C, c - w - .05, c + w + .05, 10.7, 11.1, 0, .15, (4,))
    f.box(C, c - w - .02, c + w + .02, 11.1, 11.9, 0, .15, (0, 4))


for n, cs, ps in (("a", (193, 320, 448, 577), (122, 257, 387, 516, 648)), ("b", (206, 331), (142, 265, 396))):
    f = h.use(n)
    X, W = h.X, h.W
    holes = []
    for c in cs:
        holes += rich(X(c), .55)
    h.face(B, HD, T, holes)
    for p in ps:
        pier(min(max(X(p), .24), W - .24))
    for y, t, o in ((7.65, .12, .09), (8.0, .1, .11), (11.1, .2, .06)):
        f.box(C, 0, W, y, y + t, 0, o, (4,))
    f.cornice(C, 0, W, 11.7, T, .38, ends=True)
    f.box(C, 0, W, HD - .05, HD + .15, 0, .25, (4,))
h.ring(C, .3, T - .12, T + .04, h.strips(.5).intersection(h.plan.buffer(2)), None, .5, "mitre")
# The grey door to the flats and the yellow shop.
f = h.use("a")
X, W = h.X, h.W
shop = [h.R(185, 370, .75, 3.0), h.R(407, 498, .75, 2.35)]
doors = [h.R(135, 172, .05, 2.85), h.R(510, 550, .05, 2.3), h.R(582, 632, .05, 2.4)]
g = X(560)
h.face(Y_, DEEP, HD, shop + doors[:2], 0, 0, g)
h.face(G, DEEP, HD, doors[2:], 0, g, W)
for w, n in zip(shop, (2, 1)):
    h.shopwin(w, Y_, n, Y_)
f.box(Y_, *shop[0].bounds[::2], 2.45, 2.55, -.16, -.08)
h.leaves(doors[0], Y_, Y_, 1, low=.6)
h.leaves(doors[1], Y_, Y_, 1, glass=None)
f.relief(C, doors[1].buffer(.03).difference(doors[1]), .02, .02, "none")
h.leaves(doors[2], G, G, 2, glass=None)
f.box("glass", X(582), X(632), 2.5, 2.95, 0, .03, (4,))
f.box("sash:board", 0, X(370), 3.05, 3.7, 0, .12, (4,))
for a, b, y0, y1 in ((404, 550, 3.1, 3.6), (407, 498, 2.42, 2.9)):
    f.box(C, X(a), X(b), y0, y1, 0, .05, (4,))
    for k in range(4):
        y = y0 + .05 + k * (y1 - y0) / 4
        f.box(K, X(a) + .06, X(b) - .06, y, y + .05, .05, .07, (0, 1, 3, 4, 5))
h.cafe(2.4, -.95)
h.cafe(4.9, -1.1)
h.cafe(8.0, -.95)
h.lights(1, 9, 3.2, -1.1, 4, "sash")
h.goods(1.5, 6, (1.5, 2.0), (Y_, "sash", "wood"), 6)
f = h.use("b")
X, W = h.X, h.W
win, door = h.R(158, 335, .75, 3.0), h.R(350, 395, .05, 2.85)
h.face(Y_, DEEP, HD, [win, door])
h.shopwin(win, Y_, 2, Y_)
f.box(Y_, *win.bounds[::2], 2.45, 2.55, -.16, -.08)
h.leaves(door, Y_, Y_, 1, low=.6)
f.box("sash:board", 0, W, 3.05, 3.7, 0, .12, (4,))
h.cafe(1.6, -.95)
# Slate roof with dormers.
for n, ds in (("a", ((250, 345), (378, 480), (508, 612))), ("b", ((170, 275),))):
    f = h.use(n)
    for a, b in ds:
        h.dorm(C, h.X(a), h.X(b), T, 14.1, -2.4, -.55, 0, "slate", 2, 1, True)
roof = h.plan.buffer(-.75, join_style="mitre")
inner = h.plan.buffer(-1.9, join_style="mitre")
p, q = list(s.geometry.polygon.orient(roof).exterior.coords)[:-1], list(s.geometry.polygon.orient(inner).exterior.coords)[:-1]
if len(p) == len(q):
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        c, d = q[(i + 1) % len(q)], q[i]
        v = lambda e, y: (e[0], y, -e[1])
        h.m.add("slate", [[v(a, T - .1), v(b, T - .1), v(c, 14.7)], [v(a, T - .1), v(c, 14.7), v(d, 14.7)]])
h.prism("slate", inner, 14.6, 14.7)
f = h.use("a")
h.flue(B, "a", h.W - 1.0, h.W - .15, 2.6, 5.2, T - .2, 16.6, 2)
h.save()
