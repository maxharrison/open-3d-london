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


K, C, G, R, W0 = "brick", "stone", "stone:attic", "red", "stucco:white"
Big.keep = ("in",)
h = Big("21", BASE | {K: (0x5b3a31, 0, .9), C: (0xbdb19c, 0, .8), G: (0xaaa59b, 0, .8), R: (0x7a1a26, 0, .8), W0: (0xd2cdc0, 0, .8),
                      "sash": (0x33383c, .2, .5), "gold": (0xa47a30, .3, .5), "in": (0xd9c6a4, 0, .9), "wood": (0x6a4a34, 0, .8)},
        {"a": ("21a", "21a", 128, 1932), "b": ("21b", "21b", 135, 822), "c": ("21c", "21c", 112, 960)})
Z = h.zone
T, E = 10.2, 35.0           # the left block with its attic ends at T, the house with the gable begins at E
h.mass([(Z("b", -2, 4.4, 3.5, 12), 26.8, "slate", "slate"), (Z("a", -2, T, -1, 20), 21.3, G, "slate"), (Z("a", E, 50, -1, 20), 13, K, "slate"),
        (Z("a", T, E, -1, 1.6), 15, K, "slate"), (None, 20, "slate", "slate")],
       [("a", 1.4, 22.1, 3.0, "in", "wood"), ("a", 22.4, 37.5, 3.0, "in", "wood"), ("b", 3.0, 10.6, 3.0, "in", "wood"), ("c", .6, 9.7, 3.0, "in", "wood")])
FL = ((4.2, 5.75), (6.9, 8.5), (9.8, 11.3), (12.2, 13.7))


def tall(f, a, b, floors, name, bars=2):
    """One opening for the windows of all floors, with the wall between them drawn over it."""
    lo, hi = floors[0][0], floors[-1][1]
    h.cheeks(name, s.box(a, lo, b, hi), -.2)
    f.relief("sash", s.box(a, lo, b, hi), -.2, -.2, "none")
    f.relief("glass", s.box(a + .07, lo + .07, b - .07, hi - .07), -.18, -.18, "none")
    for k in range(1, bars):
        c = a + (b - a) * k / bars
        f.relief("sash", s.box(c - .035, lo, c + .035, hi), -.16, -.16, "none")
    for (_, y0), (y1, _) in zip(floors, floors[1:]):
        f.box(name, a, b, y0, y1, -.2, 0, (1, 3, 4, 5))


def column(f, c, half, w, floors, top, name=C, low=4.1, arch=False):
    """A strip of pale stone with a window on each floor."""
    hole = s.box(c - w, floors[0][0], c + w, floors[-1][1])
    f.relief(name, s.box(c - half, low, c + half, top).difference(hole), 0, 0, "none")
    tall(f, c - w, c + w, floors, name)
    if arch:
        f.box(name, c - .14, c + .14, 5.75, 6.15, 0, .1)
        for q in (-1, 1):
            f.box(name, c + q * (half + .1) - .1, c + q * (half + .1) + .1, 4.1, 5.9, 0, .03)


def walls(f, cols, half, s0, s1, top):
    edge = s0
    for c in cols + [s1 + half]:
        f.relief(K, s.box(edge, 4.1, c - half, top), 0, 0, "none")
        edge = c + half
    f.relief(K, s.box(s0, 4.1, s1, top), -.45, 0, "all", False)


def brick_house(f, s0, s1, pairs, top):
    """Dark windows on two floors with a panel between, and one above."""
    holes = [s.box(a, 4.3, b, 11.4) for a, b in pairs]
    f.relief(K, s.box(s0, 4.1, s1, top).difference(s.union_all(holes)), 0, 0, "none")
    f.relief(K, s.box(s0, 4.1, s1, top), -.45, 0, "all", False)
    for a, b in pairs:
        tall(f, a, b, ((4.3, 8.5), (9.7, 11.4)), K)
        f.relief("sash", s.box(a, 5.85, b, 6.35), -.15, -.15, "none")
        f.relief("sash", s.box(a, 7.0, b, 7.07), -.15, -.15, "none")


def awnings(f, spans):
    for a, b in spans:
        shade(f, R, a + .05, b - .05, 2.95, 2.4, .75, .1)


# Upper James Street
f, X, W = h.use("a"), h.X, h.W
left = [X(q) for q in (250, 368, 473)]
right = [X(640 + 140.7 * i) for i in range(8)]
walls(f, left + right, .72, 0, E, 14.5)
for c in left:
    column(f, c, .72, .5, FL, 14.5, arch=True)
for c in right:
    column(f, c, .72, .5, FL, 14.5)
f.box(K, X(545), X(585), 4.1, 14.5, 0, .12, (0, 1, 4))
attic = [s.box(c - .5, 16.5, c + .5, 20.8) for c in left]
h.face(G, 14.5, 21.5, attic, 0, 0, T)
for c in left:
    tall(f, c - .5, c + .5, ((16.5, 18.0), (19.4, 20.8)), G)
f.box(G, 0, T, 18.5, 18.75, 0, .2)
brick_house(f, E, W, [(X(1752), X(1803)), (X(1825), X(1878))], 13.1)
f.gable(K, E, W, 13.1, 3.3, -5, 0)
f.gable("slate", E - .02, W - .1, 13.15, 3.32, -5, -.05)
c = (E + W) / 2
for n, g, d in (("sash", 1, .02), ("glass", .82, .04)):
    f.relief(n, s.Polygon([(c - .8 * g, 14.45 - .5 * g), (c + .8 * g, 14.45 - .5 * g), (c, 14.45 + .85 * g)]), d, d, "none")
red = [(X(a), X(b)) for a, b in ((202, 358), (383, 550), (600, 832), (863, 1102))]
shops = [(X(a), X(b)) for a, b in ((1152, 1420), (1444, 1667), (1718, 1882))]
holes = [s.box(a, .3, b, 2.95) for a, b in red + shops]
h.face(W0, DEEP, 4.1, holes)
f.cornice(W0, 0, W, 3.8, 4.15, .14, ends=False)
for q, n in zip(holes, (2, 2, 2, 2, 3, 3, 2)):
    shop(h, q, W0, n)
    a, _, b, _ = q.bounds
    f.relief("iron", s.box(a, .3, b, .9 if n == 2 and a < 22 else .42), -.1, -.1, "none")
    f.relief("iron", s.box(a, 2.55, b, 2.95), -.1, -.1, "none")
awnings(f, red)
h.sign("BEBE BOB", X(672), X(790), 3.22, 3.55, .0, "gold", .2)
h.sign("REJINA PYO", X(1208), X(1318), 3.25, 3.52, .0, "gold", .18)
h.sign("GANNI", X(1718), X(1772), 3.22, 3.52, .0, "gold", .18)
for a in (370, 575, 848, 1118):
    f.relief("gold", s.box(X(a) - .06, 2.5, X(a) + .06, 2.75), .05, .05, "none")
for a, b in red:
    f.row("wood", a, b, 2, 1.3, .7, .8, -1.5, -.9)
f.row(R, 23, 29, 1, .6, .6, 1.5, -1.9, -1.7)
f.row("iron", 29.5, 37.2, 1.2, .7, .6, 1.5, -1.6, -1.4)

# Golden Square
f, X, W = h.use("b"), h.X, h.W
bay = X(246)
cs = [X(q) for q in (349, 467, 588, 714)]
walls(f, cs, .78, bay, W, 14.5)
for k, c in enumerate(cs):
    column(f, c, .78, .56, FL, 14.5, arch=True)
    f.railing("iron", c - .56, c + .56, 12.2, 13.0, .03, .36)
h.face(G, 14.5, 21.5, [], 0, bay, W)
door = s.box(X(160), 0, X(226), 3.05)
sides = [s.box(X(164), a, X(219), b) for a, b in (*FL, (15.8, 17.3), (18.9, 20.2))]
a, b = sides[0].bounds[0], sides[0].bounds[2]
h.face(C, DEEP, 22, [s.box(a, 4.2, b, 20.2), door], .0, 0, bay)
tall(f, a, b, [(q.bounds[1], q.bounds[3]) for q in sides], C)
h.leaves(door, C, "wood", 1, -.35, None)
f.box(C, 0, bay, 22, 22.4, -.6, .4)
f.box(C, .1, bay - .1, 3.25, 3.5, 0, .12)
holes = [s.box(X(297), .2, X(506), 2.95), s.box(X(543), .2, X(762), 2.95)]
h.face(W0, DEEP, 4.1, holes, 0, bay, W)
f.cornice(W0, bay, W, 3.8, 4.15, .14, ends=False)
for q in holes:
    shop(h, q, W0, 3)
    a, _, b, _ = q.bounds
    f.relief("iron", s.box(a + (1.3 if a > 6 else 0), .2, b, .9), -.1, -.1, "none")
awnings(f, [(q.bounds[0], q.bounds[2]) for q in holes])
h.sign("BEBE BOB", X(466), X(584), 3.3, 3.63, .0, "gold", .2)
f.row("wood", 3.4, 10, 1.1, .7, .7, .8, -1.5, -.9)
h.ring(C, .8, 14.55, 15.3, s.union_all([Z("a", -2, E, -1.6, .3), Z("b", bay, 16, -1.6, .3)]), "slate", .2, "mitre")

# Beak Street
f, X, W = h.use("c"), h.X, h.W
brick_house(f, 0, W, [(X(a), X(b)) for a, b in ((200, 280), (315, 397), (488, 577), (612, 705))] + [(X(843), X(905))], 13.1)
f.box("iron", 0, W, 13.05, 13.2, -.45, .05)
h.mansard("slate", 1.0, W, 13.1, 15.6, .5, 1.5, 6)
for c in (6.3, 8.6, 10.9):
    h.dorm(K, c - .7, c + .7, 13.1, 14.7, -2.5, -.45, .6, "slate", 1, 1)
holes = [s.box(X(173), .15, X(425), 2.95), s.box(X(466), .15, X(740), 2.95)]
door = s.box(X(845), 0, X(925), 2.9)
h.face(W0, DEEP, 4.1, holes + [door])
f.cornice(W0, 0, W, 3.85, 4.2, .14, ends=False)
shop(h, holes[0], W0, 1)
shop(h, holes[1], W0, 1)
for a, b, lo, hi in ((173, 425, 2.4, 2.95), (173, 425, .15, .45), (466, 740, 2.4, 2.95), (466, 740, .15, .45), (345, 352, .4, 2.4), (412, 425, .4, 2.4),
                     (466, 516, .4, 2.4), (685, 740, .4, 2.4), (604, 614, .4, 2.4)):
    f.relief("iron", s.box(X(a), lo, X(b), hi), -.1, -.1, "none")
h.leaves(door, W0, "iron", 2, -.35, None)
for a, b in ((825, 845), (925, 945)):
    f.box(C, X(a), X(b), 0, 2.9, 0, .1)
f.box(C, X(820), X(950), 2.9, 3.2, 0, .14)
h.sign("GANNI", X(173), X(240), 3.2, 3.55, .0, "gold", .18)
f.row("gold", X(205), X(280), .5, .3, 1.1, 1.3, -1.0, -.8)
f.row("gold", X(205), X(280), .5, .3, 1.7, 1.9, -1.0, -.8)
f.row(R, X(520), X(600), .4, .25, .6, 1.7, -1.1, -.9)
h.save()
