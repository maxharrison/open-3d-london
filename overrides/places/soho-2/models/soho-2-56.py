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


B, C, T, D, U, I = "brick", "stucco", "slate", "sash:dark", "wood:blue", "stucco:in"
h = Block("56", BASE | {B: (0x85483a, 0, .9), C: (0xe6e4de, 0, .8), D: (0x22272a, 0, .5), U: (0x243a72, 0, .5), I: (0xd6ad78, 0, .8), "wood": (0x7c5232, 0, .7),
                        "gold": (0xd9b25c, .1, .5), "lamp": (0xffd27a, 0, .4)},
          [(130, 678, 765, 300), (50, 575, 800, 190)], 10.9)
H, head, R = h.H, 3.9, 1.5
h.keep = (I,)
h.body(B, 3.7, inner=I, floor="wood", cap=-.3)
post(h, 529621.77, 181218.77, D, DEEP, 4.95)
h.prism(T, h.plan.difference(h.strips(.9)), H - .35, 11.9)
h.prism(T, h.plan.difference(h.strips(1.7)), 11.9, 13.2)
row = lambda xs, a, b: [s.box(h.X(p), a, h.X(q), b) for p, q in xs]


def gable(f, a, b, w):
    """The bay with its gable, white edges and two white finials."""
    c, top = (a + b) / 2, 13.9
    tri = s.Polygon([(a + .15, H), (b - .15, H), (c, top)])
    f.relief(B, tri.difference(w), -1.8, .1)
    f.relief(C, tri.difference(tri.buffer(-.2, join_style="mitre")).difference(s.box(a, 0, b, H + .1)), .1, .2)
    f.relief(C, s.box(a, 12.45, b, 12.95).intersection(tri).difference(w), .13, .13, "none")
    pane(h, w, C, 1, 2, .02)
    f.relief(C, w.buffer(.12, join_style="mitre").difference(w).intersection(tri), .14, .14, "none")
    for q in (a, b):
        f.lathe(C, q, .12, [(.03, 9.9), (.19, 10.3), (.19, 11.7), (.05, 12.2)], 4)


for i in (0, 1):
    h.use(i)
    f, X, W = h.f, h.X, h.W
    if i == 0:
        cols, g, gw, dorm = [(280, 311), (497, 528), (602, 635)], (326, 463), (378, 411), (298, 505, 607)
        tri, s0, s1 = [(345, 366), (378, 412), (424, 446)], R, W
    else:
        cols, g, gw, dorm = [(290, 331), (360, 405)], (58, 254), (146, 185), (356,)
        tri, s0, s1 = [(97, 118), (143, 182), (204, 229)], 0, W - R
    rows = [(5.2, 6.55), (7.95, 9.35)]
    single = [w for a, b in rows for w in row(cols, a, b)]
    triple = [w for a, b in rows for w in row(tri, a, b)]
    h.face(B, 4.95, H, single + triple, 0, s0, s1)
    a, b = X(g[0]), X(g[1])
    # White stripes, then white blocks at the windows.
    holes = s.union_all(single + triple)
    f.relief(C, s.union_all([s.box(s0, y0, s1, y1) for y0, y1 in ((6.45, 6.95), (7.7, 8.1), (9.25, 9.7))]).difference(holes), .05, .05, "none")
    for y0, y1 in rows:
        f.relief(C, s.box(a + .25, y0, b - .25, y1).difference(holes), .055, .055, "none")
    for w in single:
        x0, y0, x1, y1 = w.bounds
        for q in (x0 - .2, x1):
            f.relief(C, s.box(q, y1 - .45, q + .2, y1), .03, .03, "none")
    for w in single + triple:
        pane(h, w, C, 1, 2)
    for y in (7.6, 10.15):
        f.box(C, s0, s1, y, y + .12, 0, .14, (4,))
    f.box(C, s0, s1, 10.75, 10.9, 0, .16, (4,))
    f.box("stone", s0, s1, H, H + .06, -.55, .08)
    gable(f, a, b, s.box(X(gw[0]), 11.15, X(gw[1]), 12.4))
    for p in dorm:
        x = X(p)
        f.box(C, x - .68, x + .68, 10.9, 12.2, -2, -.5, (0, 1, 4))
        f.box(T, x - .8, x + .8, 12.2, 12.35, -2, -.3, (4,))
        f.relief("glass", s.box(x - .48, 11, x + .48, 12.1), -.49, -.49, "none")
        f.relief(C, s.box(x - .48, 11.5, x + .48, 11.56), -.48, -.48, "none")
    # The shop.
    end = X(578) if i == 0 else W
    f.box(D, 0, end, 3.7, 4.75, 0, .12)
    f.cornice(D, 0, end, 4.75, 5.0, .27, ends=True)
    if i == 0:
        shop, fold = row([(196, 254), (258, 318), (453, 506), (513, 572)], 1.15, 2.85), row([(327, 364), (367, 404), (407, 445)], .08, 2.85)
        over = row([(196, 318), (327, 445), (453, 572)], 3.0, 3.5)
        door = row([(603, 668)], .05, 3.5)[0]
        words = [("PIZZERIA", 332, 428), ("LIVE", 512, 566)]
    else:
        shop, fold = row([(62, 108), (112, 166), (414, 488)], 1.15, 2.85), row([(178, 231), (234, 287), (290, 343), (346, 400)], .08, 2.85)
        over = row([(62, 166), (178, 402), (414, 488)], 3.0, 3.5)
        corner = row([(522, 556)], .08, 2.85)
        words = [("PIZZERIA", 170, 303), ("LIVE", 402, 475)]
    h.face(D, DEEP, 4.95, shop + fold + over + ([] if i == 0 else corner), 0, 0, end)
    for w in shop + over:
        h.shopwin(w, D, 1, D)
    for w in fold + ([] if i == 0 else corner):
        h.door(w, D, D, glazed=True, frame=D)
    for word, p, q in words:
        h.sign(word, X(p), X(q), 4.0, 4.48, .12, "gold", .18)
    if i == 0:
        # The blue doorway of the flats, with its pediment.
        h.face(U, DEEP, 4.95, [door], 0, end, W)
        h.door(door, U, U, .9, frame=U)
        for p, q in ((582, 600), (670, 678)):
            f.box(U, X(p), min(X(q) + .1, W), .05, 4.2, 0, .14, (0, 4))
        f.box(U, end, W, 4.2, 4.85, 0, .16, (4,))
        f.pediment(U, end, W, 5.0, .95, 0, .24)
    else:
        h.awning("gold", X(516), X(562), 3.6, 2.95, .7, .1)
    h.cafe(X(385) if i == 0 else X(290), -.9)
    h.lights(1, end - 1, 2.6, -1.2, 2)
h.use(0)
f = h.f
# The round turret on the corner.
c, d = R, -R + .12
f.lathe(B, c, d, [(R, 4.9), (R, 14.0)], 12)
for a, b in ((6.45, 6.95), (7.6, 8.1), (9.25, 9.7), (10.3, 10.5), (10.8, 11.1), (13.0, 13.5)):
    f.lathe(C, c, d, [(R + .07, a), (R + .07, b)], 12)
f.lathe(C, c, d, [(R, 13.5), (R + .1, 13.6), (R + .4, 14.15)], 12)
f.lathe(T, c, d, [(R + .1, 14.1), (R + .48, 14.15), (R + .44, 14.35), (.06, 17.2)], 12)
f.lathe("iron", c, d, [(.05, 17.1), (.02, 17.9)], 4)
at = lambda g, r=R: tuple(f.a + f.along * (c + r * np.cos(np.radians(g))) + f.out * (d + r * np.sin(np.radians(g))))
mid = tuple(f.a + f.along * c + f.out * d)
for centre in (90, 180):
    for lo, sign in ((centre, 1), (centre, -1)):
        p = Front(h.m, at(lo), at(lo + 30 * sign), inside=mid)
        for y0, y1 in ((5.2, 6.75), (7.95, 9.5), (11.3, 13.1)):
            w = s.box(-.03, y0, p.length * .8, y1)
            p.relief(C, w.buffer(.1, join_style="mitre").intersection(s.box(-.03, 0, 9, 99)), .085, .085, "none")
            p.relief("glass", w, .09, .09, "none")
            p.relief(C, s.box(-.03, y0, .05, y1), .1, .1, "none")
            p.relief(C, s.box(0, (y0 + y1) / 2 - .035, p.length * .8, (y0 + y1) / 2 + .035), .1, .1, "none")
# Chimneys.
for p, q in ((350, 3.0), (550, 3.2)):
    x = h.X(p)
    f.box(B, x - .35, x + .35, 11.8, 14.6, -q - .8, -q, (0,))
    f.box("stone", x - .42, x + .42, 14.6, 14.75, -q - .87, -q + .07)
h.save()
