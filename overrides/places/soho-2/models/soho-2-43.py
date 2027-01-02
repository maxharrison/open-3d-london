from block import *


# Lighter versions of some helpers, because this house has many parts.
def lite_door(h, shape, wall, leaf, light=0.0, d=-.2, glazed=False, frame="sash", knob="iron"):
    f = h.f
    x0, h0, x1, h1 = shape.bounds
    top = h1 - light
    f.reveal(wall, shape, d)
    fan = s.box(x0 + .07, top + .05, x1 - .07, h1 - .07) if light else s.Polygon()
    pane = s.box(x0 + .13, h0 + .4, x1 - .13, top - .12)
    f.relief(leaf, shape.difference(fan).difference(pane), d, d, "none")
    f.relief("glass", fan, d, d, "none")
    f.relief("clear" if glazed else leaf, pane, d, d, "none")
    if not glazed:
        for a, b in ((.15, .75), (.95, top - h0 - .15)):
            f.box(leaf, x0 + .15, x1 - .15, h0 + a, h0 + b, d, d + .04, (4,))


def lite_awning(h, name, x0, x1, top, low, out, drop=.18):
    f = h.f
    f.m.hexa(name, [f.at(x0, top - .04, .02), f.at(x0, low - .04, out), f.at(x1, low - .04, out), f.at(x1, top - .04, .02),
                    f.at(x0, top, .02), f.at(x0, low, out), f.at(x1, low, out), f.at(x1, top, .02)], (5,))
    f.box(name, x0, x1, low - drop, low, out - .025, out, (1, 3, 5))


def lite_cornice(f, name, s0, s1, h0, h1, depth, d0=0, ends=True):
    f.sweep(name, [(d0 + a * depth, h0 + b * (h1 - h0)) for a, b in ((0, 0), (.4, .35), (1, .7), (1, 1), (0, 1))], s0, s1, ends)


def lite_shopwin(h, shape, wall, cols, frame="iron", rows=1):
    if frame != wall or cols * rows > 1:
        return h.win(shape, wall, cols, rows, -.16, None, frame, False, "clear")
    h.f.reveal(wall, shape, -.16)
    h.f.relief("clear", shape, -.16, -.16, "none")


def pane(h, w, wall, cols=2, rows=2, d=-.14, wood="sash", glass="glass"):
    """A window with bars and no frame."""
    f = h.f
    x0, y0, x1, y1 = w.bounds
    f.reveal(wall, w, d)
    f.relief(glass, w, d, d, "none")
    for k in range(1, cols):
        c = x0 + (x1 - x0) * k / cols
        f.relief(wood, s.box(c - .025, y0, c + .025, y1), d + .02, d + .02, "none")
    for k in range(1, rows):
        c = y0 + (y1 - y0) * k / rows
        f.relief(wood, s.box(x0, c - .03, x1, c + .03), d + .02, d + .02, "none")


Block.door, Block.awning, Block.shopwin, Front.cornice = lite_door, lite_awning, lite_shopwin, lite_cornice


def extra(h, *pts):
    """Short walls between two fronts, as sides of their own. Their views are in metres."""
    o = h.j["origin"]
    pts = [(x - o[0], y - o[1]) for x, y in pts]
    for a, b in zip(pts, pts[1:]):
        g = Front(h.m, *inset(a, b, h.mid, .12), inside=h.mid)
        h.sides.append((g, (0, g.length, 0, -h.H)))


def post(h, x, y, name, h0, h1):
    """Fill the small notch on a sharp corner."""
    o = h.j["origin"]
    h.prism(name, h.plan.intersection(s.Point(x - o[0], y - o[1]).buffer(.26, quad_segs=1)), h0, h1)


def blooms(f, x0, x1, y, n, d, r=.24, names=("green", "red")):
    for k in range(n):
        f.bump(names[k % len(names)], x0 + (k + .5) * (x1 - x0) / n, y + .07 * (k * 5 % 3 - 1), r, d, .16, 4)


C, N, V, D, I, W0 = "stucco", "sash:blue", "iron:copper", "sash:dark", "stucco:in", "stucco:white"
h = Block("43", BASE | {C: (0xcfc7b2, 0, .85), N: (0x93a8ba, 0, .6), V: (0x7fac97, 0, .7), D: (0x25262a, 0, .5), I: (0xd8c8a8, 0, .8), W0: (0xe2e3e2, 0, .85),
                        "wood": (0x54382a, 0, .7), "lamp": (0xffc060, 0, .4)},
          [(205, 1790, 1050, 105), (205, 1385, 950, 15), (222, 500, 950, 15)], 18.7)
H, head = h.H, 4.4
ff = h.f
h.slab = lambda d0, d1: h.plan.intersection(s.Polygon([ff.a + ff.along * q - ff.out * (d - .12) for q, d in ((-9, d0), (60, d0), (60, d1), (-9, d1))]))
extra(h, (529546.37, 181103.53), (529544.87, 181105.29), (529542.69, 181106.15), (529540.54, 181105.98))
BACK = 11.5
h.j["roofs"] = [{"from_front": 0, "to": 2, "height": H}, {"from_front": 2, "to": 12.9, "height": H - .3}, {"from_front": 12.9, "to": 15, "height": 22.2},
                {"from_front": 15, "to": 19, "height": 16.8}, {"from_front": 19, "to": 24, "height": BACK - .3}]
h.keep = (I, V)
# Duck Lane shows no room, and the rooms at the round corner are open to the others.
plain, bare = Front.box, (h.sides[1][0], *(g for g, _ in h.sides[3:]))
Front.box = lambda g, name, *a: None if g in bare and (name == I or g is bare[0]) else plain(g, name, *a)
h.body(C, head, inner=I, floor="stone")
Front.box = plain
row = lambda xs, a, b: [s.box(h.X(p), a, h.X(q), b) for p, q in xs]
FLOORS, SPANS = ((5.4, 7.7), (8.75, 11.0), (12.15, 14.5), (15.6, 17.8)), ((7.7, 8.75), (11.0, 12.15), (14.5, 15.6))


def bay(f, c0, c1, back=-.36, out=.04, k=.3, span=N):
    """A glass bay with slanted sides, four storeys high, between the piers."""
    at = lambda t, d: tuple(f.a + f.along * t + f.out * d)
    pts = [(c0, back), (c0 + k, out), (c1 - k, out), (c1, back)]
    for n, (p, q) in enumerate(zip(pts, pts[1:])):
        g = Front(h.m, at(*p), at(*q), inside=at((c0 + c1) / 2, -3))
        L = g.length
        g.relief("glass", s.box(0, 5.4, L, 17.8), 0, 0, "none")
        for c in [L * j / 3 for j in range(4)] if n == 1 else []:
            g.relief("sash", s.box(max(c - .03, 0), 5.4, min(c + .03, L), 17.8), .01, .01, "none")
        for a, b in FLOORS if n == 1 else ():
            g.relief("sash", s.box(0, b - .55, L, b - .48), .012, .012, "none")
        for a, b in SPANS:
            g.relief(span, s.box(0, a, L, b), .03, .03, "none")


# Wardour Street.
h.use(0)
f, X, W = h.f, h.X, h.W
groups = [(300, 492, ((308, 392), (412, 490))), (556, 892, ((574, 668), (682, 774), (788, 884))), (944, 1292, ((948, 1042), (1054, 1150), (1164, 1266))),
          (1338, 1692, ((1342, 1430), (1446, 1540), (1558, 1660)))]
upper = [s.box(X(a), 5.4, X(b), 17.8) for a, b, _ in groups]
units = [(282, 480), (548, 886), (938, 1272), (1342, 1690)]
ground = [s.box(X(a), .05, X(b), 4.3) for a, b in units]
h.face(C, DEEP, H, upper + ground)
for (a, b, bays), w in zip(groups, upper):
    f.reveal(C, w, -.42)
    f.box(C, X(a) - .1, X(b) + .1, 5.2, 5.4, -.4, .12)
    for p, q in bays:
        bay(f, X(p), X(q))
for a, b in ((205, 298), (494, 554), (894, 942), (1294, 1336), (1694, 1790)):
    f.box(C, X(a), X(b), 17.9, 19.5, -.6, .1)
for a, b in ((298, 494), (554, 894), (942, 1294), (1336, 1694)):
    f.box("slate", X(a), X(b), H, H + .12, -.5, .25)
words = ["OWNERS CLUB CAFE", "REPRESENT", "REPRESENT", None]
for k, ((a, b), w, word) in enumerate(zip(units, ground, words)):
    x0, x1 = X(a), X(b)
    f.reveal(C, w, -.3)
    cuts = {0: (.47,), 1: (.33, .66), 2: (.32, .66), 3: (.33, .66)}[k]
    edge = [0, *cuts, 1]
    name = "wood" if k == 3 else D
    # Slats over the glass, and a black box for the blind.
    f.box(name, x0, x1, 3.35, 4.3, -.3, -.2)
    if word:
        f.box(D, x0 - .1, x1 + .1, 4.08, 4.5, 0, .25)
        half = len(word) * .1
        h.sign(word, (x0 + x1) / 2 - half, (x0 + x1) / 2 + half, 4.18, 4.4, .25, "sash")
    for j, (p, q) in enumerate(zip(edge, edge[1:])):
        u0, u1 = x0 + (x1 - x0) * p, x0 + (x1 - x0) * q
        if (k, j) in ((0, 0), (2, 0), (3, 1)):
            c = (u0 + u1) / 2
            f.relief("clear", s.box(u0, .05, u1, 3.35), -.27, -.27, "none")
            f.box(name, c - .04, c + .04, .05, 2.5, -.28, -.2, (0, 1, 4))
            f.box(name, u0, u1, 2.45, 2.55, -.28, -.2, (4,))
        else:
            f.relief("clear", s.box(u0, .45, u1, 3.35), -.27, -.27, "none")
            f.relief(name, s.box(u0, .05, u1, .5), -.27, -.27, "none")
        f.relief(name, s.box(u0 - .05, .05, u0 + .07, 3.35), -.25, -.25, "none")
    f.relief(name, s.box(x1 - .07, .05, x1, 3.35), -.25, -.25, "none")
    h.cafe((x0 + x1) / 2, -1.1) if k == 3 else h.goods(x0, x1, (1.5,), ("sash", N, "wood", D), 3, size=.6)
# The roof: dark slopes with small windows, green copper on top.
f.sweep("slate", [(-.7, 18.4), (-2.3, 21.9)], .6, W - .2)
f.sweep(V, [(-2.3, 21.9), (-4.2, 26), (-12.3, 26), (-12.3, 18.2)], .6, W - .2)
for side, inner in ((.6, 1), (W - .2, -1)):
    pts = [f.at(side, y, d) for d, y in ((-.7, 18.4), (-2.3, 21.9), (-4.2, 26), (-12.3, 26), (-12.3, 18.4))]
    t = [[pts[0], pts[j], pts[j + 1]] for j in range(1, 4)]
    want = np.array([f.along[0], 0, -f.along[1]]) * -inner
    h.m.add(C, [q if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), want) > 0 else q[::-1] for q in t])
for a, b, bays in groups:
    for p, q in bays:
        c = (X(p) + X(q)) / 2
        f.box("sash", c - .45, c + .45, 19.6, 20.8, -2.2, -.95, (0, 4))
        f.relief("glass", s.box(c - .34, 19.76, c + .34, 20.62), -.93, -.93, "none")

# The round corner.
for i in (3, 4, 5):
    h.use(i)
    f, W = h.f, h.W
    w = s.box(.06, .5, W - .06, 3.5)
    h.face(C, DEEP, H, [w])
    h.shopwin(w, D, 1, D, 1)
    f.relief(D, s.box(0, 3.5, W, 4.1), .02, .02, "none")
    f.relief(D, s.box(0, .05, W, .5), .02, .02, "none")
    f.relief("glass", s.box(.03, 5.4, W - .03, 17.8), .02, .02, "none")
    for j in range(4):
        c = .05 + (W - .1) * j / 3
        f.relief("sash", s.box(c - .03, 5.4, c + .03, 17.8), .03, .03, "none")
    for a, b in FLOORS:
        f.relief("sash", s.box(.03, b - .55, W - .03, b - .48), .032, .032, "none")
    for a, b in SPANS:
        f.relief(N, s.box(0, a, W, b), .05, .05, "none")
    f.box(C, 0, W, 5.2, 5.4, 0, .12)
    f.box(C, 0, W, 17.8, H, 0, .1)
    f.box("slate", 0, W, H, H + .1, -.6, .2)

# Broadwick Street.
h.use(2)
f, X, W = h.f, h.X, h.W
w, u = s.box(X(286), 5.4, X(413), 17.8), s.box(X(290), 1.3, X(412), 3.45)
h.face(C, DEEP, H, [w, u])
f.reveal(C, w, -.42)
f.box(C, X(280), X(418), 5.2, 5.4, -.4, .12)
bay(f, X(286) + .03, X(413) - .03, k=1.3, span=C)
h.shopwin(u, C, 5, D, 3)
vent = s.box(X(290), .15, X(412), 1.05)
f.relief(D, vent, .01, .01, "none")
for j in range(5):
    f.relief("iron", s.box(X(290), .25 + j * .17, X(412), .31 + j * .17), .02, .02, "none")
for a, b in ((222, 284), (415, 500)):
    f.box(C, X(a), X(b), 17.9, 19.7, -.6, .1)
f.box("slate", X(284), X(415), H, H + .12, -.5, .25)

# Duck Lane: the white back. The lane is lower than Wardour Street.
h.use(1)
f, X, W = h.f, h.X, h.W
G = -.84
Y = lambda p: G + (945 - p) * .0207
xs = [(252, 316), (350, 416), (458, 532), (564, 641), (670, 731), (780, 828), (853, 903), (968, 1046)]
wins = row(xs, 5.3, 7.3) + row(xs, 8.6, 10.5)
wide = [s.box(X(262), 1.25, X(420), 3.5), s.box(X(465), 1.25, X(655), 3.5)]
slot = s.box(X(888), G + .05, X(932), 3.85)
doors = row([(790, 857), (972, 1055), (1133, 1217)], G + .1, 1.65)
gap = s.box(X(1273), G, X(1343), 1.6)
split = X(1062)
h.face(W0, DEEP, BACK, [w for w in wide + [slot] + doors if w.centroid.x < split], 0, 0, split)
h.face(W0, DEEP, 13.6, [doors[2], gap], 0, split, W)
q = lambda t, d: f.a + f.along * t + f.out * d
h.prism(W0, h.plan.difference(h.strips(.42)).intersection(s.Polygon([q(split, 1), q(W + 1, 1), q(W + 1, -3.9), q(split, -3.9)])), BACK - .4, 13.3, "slate")
for w in wins:
    # Laid on the wall: this back has sixteen of them.
    x0, y0, x1, y1 = w.bounds
    f.relief("glass", w, .005, .005, "none")
    f.relief("stone", s.box(x0 - .08, y0 - .12, x1 + .08, y0), .03, .03, "none")
    for k in (1, 2, 3):
        c = x0 + (x1 - x0) * k / 4
        f.relief("sash", s.box(c - .02, y0, c + .02, y1), .015, .015, "none")
    for c in (y0 + (y1 - y0) * .62,):
        f.relief("sash", s.box(x0, c - .025, x1, c + .025), .015, .015, "none")
for w in wide:
    x0, y0, x1, y1 = w.bounds
    f.reveal(W0, w, -.2)
    f.relief(D, s.box(x0, 2.5, x1, y1), -.2, -.2, "none")
    f.relief("glass", s.box(x0, y0, x1, 2.5), -.2, -.2, "none")
    for j in range(1, 4):
        c = x0 + j * (x1 - x0) / 4
        f.relief(D, s.box(c - .02, y0, c + .02, 2.5), -.19, -.19, "none")
    f.relief(D, s.box(x0, 1.85, x1, 1.89), -.19, -.19, "none")
    for j in range(4):
        f.relief("iron", s.box(x0, 2.6 + j * .22, x1, 2.68 + j * .22), -.19, -.19, "none")
    f.box(W0, x0 - .1, x1 + .1, y0 - .15, y0, 0, .1, (4,))
    f.relief(D, s.box(x0 + .1, -.35, x1 - .05, .85), .01, .01, "none")
f.reveal(W0, slot, -.2)
f.relief(D, slot, -.2, -.2, "none")
f.relief("glass", s.box(slot.bounds[0] + .05, 1.45, slot.bounds[2] - .05, 2.9), -.19, -.19, "none")
for w in doors:
    x0, y0, x1, y1 = w.bounds
    f.reveal(W0, w, -.15)
    f.relief(D, w, -.15, -.15, "none")
    c = (x0 + x1) / 2
    f.relief("iron", s.box(c - .012, y0, c + .012, y1), -.14, -.14, "none")
    f.relief("stone", s.box(x0, G, x1, G + .1), .01, .01, "none")
f.box(D, X(665), X(738), G, 2.0, 0, .04)
f.box(D, X(642), X(740), 2.0, 2.25, 0, .25)
f.reveal(W0, gap, -.4)
f.relief(D, gap, -.4, -.4, "none")
for a, b in ((3.9, 4.9), (2.55, 3.55), (1.75, 2.3)):
    f.relief(D, s.box(X(1270), a, X(1340), b), .01, .01, "none")
    for j in range(3):
        y = a + (j + .7) * (b - a) / 3.5
        f.relief("iron", s.box(X(1270), y, X(1340), y + .08), .02, .02, "none")
f.box("slate", 0, split, BACK, BACK + .25, -.6, .3)
f.box("slate", split, W, 13.6, 13.85, -.6, .3)
h.save()
