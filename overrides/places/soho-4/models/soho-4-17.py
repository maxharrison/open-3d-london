from big_r4 import *


def flat(f, x0, x1, h0, h1, d, cols=1, rows=1, frame="sash", glass="glass", edge=.07, bar=.05):
    """A window on a plane at depth d, without a hole."""
    f.relief(frame, s.box(x0, h0, x1, h1), d, d, "none")
    w, t = (x1 - x0 - 2 * edge + bar) / cols, (h1 - h0 - 2 * edge + bar) / rows
    for i in range(cols):
        for k in range(rows):
            a, b = x0 + edge + i * w, h0 + edge + k * t
            f.relief(glass, s.box(a, b, a + w - bar, b + t - bar), d + .02, d + .02, "none")


def shade(f, name, x0, x1, top, low, out, drop=.2):
    """An awning of few triangles."""
    f.m.hexa(name, [f.at(x0, top - .05, 0), f.at(x1, top - .05, 0), f.at(x1, low - .05, out), f.at(x0, low - .05, out),
                    f.at(x0, top, 0), f.at(x1, top, 0), f.at(x1, low, out), f.at(x0, low, out)], (2,))
    if drop:
        f.box(name, x0, x1, low - drop, low, out - .03, out, (0, 1, 3, 5))


def shop(h, shape, wall, cols, rows=1, frame="iron", d=-.16):
    h.win(shape, wall, cols, rows, d, None, frame, False, "clear")


K, C, G, D = "brick", "stucco:cream", "stone", "stucco:dark"
h = Big("17", BASE | {K: (0x806a46, 0, .9), C: (0xc9bda4, 0, .85), G: (0xb0a58d, 0, .8), D: (0x232426, 0, .6), "wood": (0x2e2a28, 0, .7)},
        {"a": ("17a", "17a", 243, 1348), "b": ("17b", "17b", 118, 1165)})
za = lambda a, b: h.zone("a", -40, 60, a, b)
zb = lambda a, b: h.zone("b", -40, 60, a, b)
h.mass([(zb(3.5, 14), 30.8, "slate", "slate"), (zb(0, 3.5), 25, C, "slate"), (zb(14, 19), 23.8, K, "slate"), (za(3, 10), 17, K, "slate"),
        (za(.95, 3), 12.5, K, "slate"), (za(-1, .95), 10.8, K, "slate"), (None, 12.7, K, "slate")])

# Beak Street
f, X = h.use("a"), h.X
ups = [h.R(322 + 77.5 * i, 381 + 77.5 * i, a, a + 1.95) for a in (4.65, 8.0) for i in range(13)]
low = [h.R(473, 672, 1.35, 3.05), h.R(933, 1138, 1.3, 3.1), h.R(1180, 1317, 1.3, 3.1)]
door, gate = h.R(262, 450, 0, 3.0), h.R(697, 905, 0, 2.95)
h.face(K, 3.45, 11, ups)
h.face(D, DEEP, 3.45, low + [door, gate])
for w in ups:
    h.pane(w, K, 1, 2, -.2, sill=None)
for w, n in zip(low, (3, 3, 2)):
    h.pane(w, D, n, 2, -.1, sill=None)
    x0, _, x1, _ = w.bounds
    f.box("iron", x0, x1, .2, .95, 0, .05)
for w, n in ((door, 4), (gate, 6)):
    h.cheeks(D, w, -.38)
    f.relief("wood", w, -.38, -.38, "none")
    x0, _, x1, h1 = w.bounds
    for k in range(1, n):
        c = x0 + (x1 - x0) * k / n
        f.relief("iron", s.box(c - .015, 0, c + .015, h1 - .4), -.36, -.36, "none")
    f.relief("iron", s.box(x0, h1 - .42, x1, h1 - .36), -.35, -.35, "none")
f.relief("glass", h.R(339, 409, 2.35, 2.9), -.34, -.34, "none")
f.box("iron", 0, h.W, 10.93, 11.05, -.45, .06)
f.box("sash", X(914), X(960), 3.65, 4.1, 0, .03)
f.box("iron", X(684), X(688), 3.45, 10.9, 0, .06)

# Golden Square
f, X, W = h.use("b"), h.X, h.W
B = [[(282, 322), (338, 410), (428, 468)], [(520, 561), (580, 654), (674, 716)], [(768, 812), (830, 910), (929, 976)]]
mid = [h.R(a, b, lo, hi) for lo, hi in ((5.15, 7.3), (9.1, 11.35), (12.85, 15.15), (16.6, 18.9)) for bay in B for a, b in bay]
side = [h.R(a, b, lo, hi) for a, b in ((170, 207), (1067, 1105)) for lo, hi in ((4.25, 5.55), (7.4, 9.3), (11.15, 12.95), (15, 16.75), (18.3, 19.7), (21.6, 22.6))]
arches = [h.arch(c - 92, c + 92, .9 if c == 616 else 1.0, 4.35) for c in (390, 616, 862)]
doors = [h.R(132, 212, .2, 3.15), h.R(1033, 1118, .2, 3.15)]
h.face(C, DEEP, 25.2, mid + side + arches + doors)
for w in mid + side:
    h.pane(w, C, 1, 2, -.16, .1, sill=None)
for w, c in zip(arches, (390, 616, 862)):
    a = c == 616
    h.pane(w, C, 4 if a else 3, 2, -.3, .1, sill=None, split=.16 if a else .5)
    f.relief(C, w.intersection(s.box(0, 3.6, W, 9)), -.24, -.24, "none")
    f.relief(G, w.buffer(.34, join_style="mitre").difference(w).intersection(s.box(0, 2.3, W, 9)), 0, .07, "none")
    f.box(C, X(c) - .22, X(c) + .22, 4.3, 5.0, 0, .2)
    f.bump(G, X(c), 3.95, .28, -.24, .12)
for w in doors:
    h.cheeks(C, w, -.35)
    f.relief(G, w, -.35, -.35, "none")
    x0, _, x1, _ = w.bounds
    f.relief("sash", s.box(x0 + .35, .2, x1 - .3, 2.3), -.33, -.33, "none")
    f.box(C, x0 - .35, x1 + .35, 3.3, 3.55, 0, .14)
    f.gable(C, x0 - .45, x1 + .45, 3.55, .6, 0, .14)
for a, b in ((222, 266), (469, 508), (723, 766), (989, 1036)):
    a, b = X(a), X(b)
    f.box(C, a, b, 9.0, 19.5, 0, .1, (0, 1, 4))
    for k in range(10):
        f.relief(G, s.box(a + .06, 9.3 + k * .9, b - .06, 9.4 + k * .9), .11, .11, "none")
    f.bump(G, (a + b) / 2, 18.7, .5, .1, .2)
for bay in B:
    for y in (12.1, 15.85):
        c = X(sum(bay[1]) / 2)
        f.relief(G, s.Polygon([(c - .45, y), (c, y - .32), (c + .45, y), (c, y + .32)]), .02, .02, "none")
c0, c1 = X(205), X(1055)
f.box(G, c0, c1, 4.9, 5.0, 0, .08)
f.cornice(C, c0 - .1, c1 + .1, 8.0, 8.9, .6)
f.cornice(C, c0 - .5, c1 + .5, 19.9, 21.3, 1.0)
f.cornice(C, c0 - .3, c1 + .3, 23.6, 25.3, 1.1)
f.row(G, c0, c1, .8, .25, 20.15, 20.6, .3, .8)
f.row(G, c0, c1, 1.3, .3, 24.0, 24.5, .35, .9)
f.row(C, c0 + 1, c1 - 1, 2.6, .5, 21.7, 22.4, 0, .25)
for a, b in ((0, c0 - .2), (c1 + .2, W)):
    f.box(C, a, b, 25, 26.3, -1.6, .02, (0,))
    f.box(G, a - .1, b + .1, 26.3, 26.8, -1.7, .35)
    f.box(G, a, b, 5.8, 6.0, 0, .14)
    for y in (7.3, 11.05, 14.9, 18.2):
        f.box(G, a + .6, b - .5, y - .1, y, 0, .12)
for a, b in ((165, 480), (735, 1045)):
    h.f.railing("iron", X(a), X(b), .1, 1.75, .14)
f.box(G, X(505), X(725), 0, .45, 0, .14)
f.box(G, X(520), X(710), .45, .9, 0, .1)
h.save()
