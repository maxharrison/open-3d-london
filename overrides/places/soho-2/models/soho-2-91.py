import copy

from block import *


def step(h, d):
    """Draw on a plane that stands d metres in front of the wall."""
    g = copy.copy(h.f)
    g.a, g.b = g.a + g.out * d, g.b + g.out * d
    h.f = g
    return g


def flat(f, name, x0, x1, h0, h1, d=.012):
    f.relief(name, s.box(x0, h0, x1, h1), d, d, "none")


def win(self, w, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
    """A light window: a pane on a plate of the colour of the frame, with its bars on top."""
    f = self.f
    x0, h0, x1, h1 = w.bounds
    f.reveal(wall, w, d, 0)
    if glass == "clear":
        f.relief(wood, w.difference(w.buffer(-.06, join_style="mitre")), d, d + .03, "none")
        f.relief(glass, w, d, d, "none")
    else:
        flat(f, wood, x0, x1, h0, h1, d)
        flat(f, glass, x0 + .06, x1 - .06, h0 + .06, h1 - .06, d + .012)
    for k in range(1, cols):
        c = x0 + (x1 - x0) * k / cols
        flat(f, wood, c - .018, c + .018, h0 + .05, h1 - .05, d + .025)
    for k in range(1, rows):
        c = h0 + (h1 - h0) * k / rows
        flat(f, wood, x0 + .05, x1 - .05, c - .018, c + .018, d + .025)
    if sill:
        f.box(sill, x0 - .07, x1 + .07, h0 - .1, h0, -.02, .09, (0, 3, 4, 5))


Block.win = win


def awning(self, name, x0, x1, top, low, out, drop=.18, stripes=None, n=12):
    """An awning without arms: a sloping sheet with its valance and flat stripes."""
    f = self.f
    f.m.hexa(name, [f.at(x0, top - .04, .02), f.at(x0, low - .04, out), f.at(x1, low - .04, out), f.at(x1, top - .04, .02),
                    f.at(x0, top, .02), f.at(x0, low, out), f.at(x1, low, out), f.at(x1, top, .02)])
    f.box(name, x0, x1, low - drop, low, out - .025, out, (1, 3, 5))
    for i in range(1, n if stripes else 0, 2):
        a, b = x0 + i * (x1 - x0) / n, x0 + (i + 1) * (x1 - x0) / n
        p = [f.at(a, top + .006, .02), f.at(a, low + .006, out), f.at(b, low + .006, out), f.at(b, top + .006, .02)]
        f.m.add(stripes, [t if np.cross(t[1] - t[0], t[2] - t[0])[1] > 0 else t[::-1] for t in ([p[0], p[1], p[2]], [p[0], p[2], p[3]])])


Block.awning = awning


T, D = "stucco", "iron"
h = Block("91", BASE | {T: (0x8fb5b3, 0, .85), "stucco:low": (0x3f5c60, 0, .7), "red": (0x97282c, 0, .8), "sash": (0xebe8df, 0, .6), "iron": (0x2c363a, .1, .6),
                        "wood": (0x6a452c, 0, .7), "gold": (0xf0c84a, 0, .5), "blue": (0x2f6fb0, 0, .5), "in": (0xd9a468, 0, .9)},
          [(262, 1290, 755, 180)], 12.7)
H, head = h.H, 3.75
h.keep = ("gold", "blue", "sash")
h.body(T, head, floor="wood")
f, X, Y, W = h.f, h.X, h.Y, h.W
cs = [318, 388, 463, 548, 624, 704, 798, 879, 961, 1061, 1158, 1241]
r3, r2, r1 = ([h.rect(c - 20, c + 20, *y) for c in cs] for y in ((216, 270), (322, 398), (463, 550)))
base = Y(563)
h.face(T, base, H, r3 + r2 + r1)
for w in r3 + r2 + r1:
    h.win(w, T, 2, 2, -.14, None, D)
for w in r3 + r2:
    f.box(T, w.bounds[0] - .1, w.bounds[2] + .1, w.bounds[1] - .12, w.bounds[1], 0, .1, (0, 3, 4, 5))
for w in (r2[1], r2[2], r2[6], r2[7], r2[8]):
    f.box(T, w.bounds[0] - .02, w.bounds[2] + .02, w.bounds[1] - .32, w.bounds[1] - .12, 0, .06, (1, 4))
# Flat piers between the windows of the first floor.
xs = [X(c) for c in cs]
for a, b in zip([-.35, *xs], [*xs, W + .35]):
    m0, m1 = a + .58, b - .58
    if m1 - m0 > .2:
        f.box(T, max(m0, .02), min(m1, W - .02), Y(552), Y(452), 0, .04, (0, 1, 4))
f.cornice(T, 0, W, Y(296), Y(274), .3, ends=False)
f.cornice(T, 0, W, Y(443), Y(428), .18, ends=False)
f.cornice(T, 0, W, H - .25, H, .14, ends=False)
f.box("slate", 0, W, H, H + .07, -.55, .1)
# The shops: one long board and glazed bays.
L = "stucco:low"
f.cornice(L, 0, W, Y(577), base + .02, .25, ends=False)
bays = [(275, 375), (385, 480), (490, 620), (632, 745), (765, 830), (845, 940), (950, 1045), (1065, 1160), (1170, 1275)]
ops = [s.box(X(a), .06 if i in (2, 4, 6) else .55, X(b), 2.95) for i, (a, b) in enumerate(bays)]
h.face(L, DEEP, Y(577), ops, .02)
for i, w in enumerate(ops):
    x0, y0, x1, y1 = w.bounds
    f.reveal(L, w, -.18, .02)
    f.relief("clear", w, -.18, -.18, "none")
    n = 3 if x1 - x0 > 2.5 else 2
    for k in range(n + 1):
        c = x0 + .035 + k * (x1 - x0 - .07) / n
        f.box(D, c - .035, c + .035, y0, y1, -.18, -.12, (0, 1, 4))
    f.box(D, x0, x1, 2.25, 2.31, -.18, -.12, (0, 3, 4, 5))
    if y0 < .1:
        flat(f, D, x0, x1, y0, .5, -.13)
        f.box("gold", (x0 + x1) / 2 + .1, (x0 + x1) / 2 + .14, .95, 1.3, -.13, -.07)
    if i in (5, 7):
        h.cafe((x0 + x1) / 2, -.95)
h.lights(.8, W - .8, 2.55, -1.0, 8, "gold")
h.counter(X(500), X(740), "sash", "wood", -2.1)
h.goods(X(500), X(740), (1.8,), ("gold", "stucco:low", "sash", "wood"), 8)
f.box("iron", X(848), X(960), Y(599), Y(582), .02, .05)
h.sign("RESTAURANT", X(853), X(955), Y(597), Y(597) + .28, .052, "gold", .15)
for k in range(18):
    c = .4 + k * (W - .8) / 17
    flat(f, ("red", "gold", "blue")[k % 3], c - .1, c + .1, Y(580) - .02, Y(580) + .05, .27)
for a, b in ((264, 490), (494, 735), (739, 838)):
    h.awning("red", X(a), X(b), 3.15, 2.55, 1.3, .15)
for a, b, n in ((845, 1052, 20), (1062, 1286, 22)):
    h.awning("sash", X(a), X(b), 3.15, 2.6, 1.3, .22, "iron", n)
    for k in range(1, n, 2):
        e = (X(b) - X(a)) / n
        flat(f, "iron", X(a) + k * e, X(a) + (k + 1) * e, 2.38, 2.6, 1.31)
for c in (.35, 1.25):
    f.box("wood", c - .35, c + .35, .06, .8, .03, .24, (0,))
    f.bump("stucco:low", c, .95, .32, .1, .15, 5)
# The two neon signs, each to be read from both sides. They start at 6 m, over the heads of the lorries.
for at in (.25, W - .45):
    lo = 6.1
    f.box("red", at - .07, at + .07, lo + .3, lo + 2.75, .2, .62)
    f.box("blue", at - .07, at + .07, lo, lo + .28, .1, 1.1)
    for j, (d, t) in enumerate(((.66, 2.3), (.8, 1.9), (.94, 1.5))):
        f.box("gold" if j % 2 == 0 else "sash", at - .05, at + .05, lo + .28, lo + t, d, d + .08)
    f.box("iron", at - .03, at + .03, lo + 2.3, lo + 2.36, 0, .2)
    for side in (-1, 1):
        p, q = (tuple(f.a + f.along * (at + side * .07) + f.out * d) for d in (.2, .62))
        far = tuple(f.a + f.along * (at - side * 5) + f.out * .4)
        h.f = Front(h.m, p, q, inside=far) if side < 0 else Front(h.m, q, p, inside=far)
        right = np.cross([0, 1, 0], h.f.normal)
        if np.dot(h.f.at(1, 0, 0) - h.f.at(0, 0, 0), right) < 0:
            h.f = Front(h.m, tuple(h.f.b), tuple(h.f.a), inside=far)
        for k, c in enumerate("QUOVADIS"):
            mid, half = .21, .1
            h.sign(c, mid - half, mid + half, lo + 2.45 - k * .295, lo + 2.67 - k * .295, .005, "gold", .17)
    h.f = f
h.save()
