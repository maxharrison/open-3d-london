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


B, S, D, I, P = "brick", "stone:brown", "sash:dark", "stucco:in", "wood:red"
h = Block("42", BASE | {B: (0x5e5242, 0, .9), S: (0x7d6358, 0, .8), D: (0x2b1b18, 0, .4), I: (0xe6d9bd, 0, .8), P: (0x7a3a22, 0, .5),
                        "red": (0xb0483a, 0, .6), "blue": (0x3f7892, 0, .6), "lamp": (0xffd080, 0, .4), "wood": (0x6a4228, 0, .7)},
          [(310, 620, 550, 150), (98, 458, 712, 163)], 12.0)
H, head, G = h.H, 3.2, .12
extra(h, (529526.9, 181097.18), (529526.59, 181096.2))
h.keep = (I,)
h.body(B, head, inner=I, floor=P, cap=-.3)
row = lambda xs, a, b: [s.box(h.X(p), a, h.X(q), b) for p, q in xs]


def dress(f, x0, x1, y0, y1, pediment=False):
    """Brownstone strips, brackets and a hood round a window."""
    for a, b in ((x0 - .22, x0 - .03), (x1 + .03, x1 + .22)):
        f.box(S, a, b, y0, y1 + .1, 0, .09, (0, 1, 4))
        f.box(S, a, b, y1 - .35, y1 + .12, .09, .2, (1, 4))
    f.cornice(S, x0 - .36, x1 + .36, y1 + .1, y1 + .42, .28)
    if pediment:
        f.pediment(S, x0 - .36, x1 + .36, y1 + .42, .5, 0, .22)


for i in (0, 1, 2):
    h.use(i)
    f, X, W = h.f, h.X, h.W
    if i == 0:
        first, second = [[(345, 380)], [(415, 455)], [(520, 560)]], [[(345, 375)], [(420, 453)], [(515, 547)]]
        shop, door = row([(336, 386), (404, 480), (540, 590)], 1.0, 3.05), row([(497, 530)], G, 3.05)
        piers = [(312, 330), (388, 402), (482, 495), (592, 606)]
        words = [("RECORDS", 326, 372, .2), ("SOUNDS OF THE UNIVERSE", 384, 515, .28), ("RECORDS", 536, 582, .2)]
    elif i == 1:
        first = second = [[(145, 189)], [(236, 266), (281, 309)], [(357, 396)]]
        shop, door = row([(228, 318), (337, 426)], 1.0, 3.05), row([(140, 200)], G, 3.05)
        piers = [(99, 120), (210, 226), (320, 335), (430, 447)]
        words = [("RECORDS", 120, 172, .2), ("SOUNDS OF THE UNIVERSE", 186, 362, .28), ("RECORDS", 378, 430, .2)]
    else:
        first = second = [[(.27, W - .27)]]
        shop, door, piers, words = [], [s.box(.12, G, W - .12, 3.05)], [], [("RECORDS", .05, W - .05, .2)]
    lows, highs = [row(g, 4.35, 6.5) for g in first], [row(g, 8.1, 10.15) for g in second]
    blind = [lows[0][0], lows[1][0]] if i == 0 else []
    h.face(B, 3.2, H, [w for g in lows + highs for w in g])
    h.face(D, DEEP, 3.2, shop + door)
    for g in lows + highs:
        for w in g:
            if w in blind:
                f.reveal(B, w, -.12)
                f.relief(B, w, -.12, -.12, "none")
                continue
            pane(h, w, S, 1, 2, -.18, D)
        x0, y0, y1, x1 = g[0].bounds[0], g[0].bounds[1], g[0].bounds[3], g[-1].bounds[2]
        if i == 2:
            f.box(S, 0, W, y1 + .1, y1 + .4, 0, .2)
            for a in (0, W - .16):
                f.box(S, a, a + .16, y0, y1 + .1, 0, .08, (0, 1, 4))
        else:
            dress(f, x0, x1, y0, y1, i == 1 and len(g) == 2 and y0 < 5)
        if len(g) == 2:
            f.box(S, g[0].bounds[2] + .03, g[1].bounds[0] - .03, y0, y1, 0, .08, (0, 1, 4))
    f.box(S, 0, W, 4.05, 4.3, 0, .1, (4,))
    f.box(S, 0, W, 7.72, 7.98, 0, .12, (4,))
    f.cornice(S, -.15, W + .15, 11.25, H, .42, ends=i != 2)
    f.box("slate", 0, W, H - .02, H + .05, -.6, .3)
    f.box(D, 0, W, 3.2, 3.85, 0, .12)
    f.cornice(D, 0, W, 3.85, 4.05, .26, ends=False)
    for word, a, b, t in words:
        h.sign(word, X(a), X(b), 3.52 - t / 2, 3.52 + t / 2, .12, "sash", .16)
    for a, b in piers:
        x0, x1 = max(X(a), 0), min(X(b), W)
        f.box(D, x0, x1, .05, 3.2, 0, .1, (0, 1, 4))
        f.box(P, x0 + .07, x1 - .07, 1.1, 2.6, .1, .12, (4,))
        f.box(P, max(x0 - .03, 0), min(x1 + .03, W), 2.85, 3.2, .1, .2, (4,))
    for w in shop:
        x0, _, x1, _ = w.bounds
        h.shopwin(w, D, 1, D)
        f.box(P, x0 + .1, x1 - .1, .5, .85, 0, .03, (4,))
        # Records stand in rows behind the glass.
        n = max(3, int((x1 - x0) / .36))
        for r in range(2):
            f.box(D, x0, x1, 1.05 + r * .38, 1.08 + r * .38, -.5 - r * .15, -.2, (0, 3, 4, 5))
            for k in range(n):
                c = x0 + (k + .5) * (x1 - x0) / n
                f.relief(("red", "blue", "sash", "lamp")[(k * 3 + r) % 4], s.box(c - .14, 1.08 + r * .38, c + .14, 1.38 + r * .38), -.3 - r * .15, -.3 - r * .15, "none")
    for w in door:
        h.door(w, D, P, .6, glazed=i != 1, frame=D)
        if i == 1:
            c = w.centroid.x
            f.box(D, c - .03, c + .03, G, 2.45, -.2, -.14, (0, 1, 4))
for i in (0, 1):
    h.use(i)
    h.goods(1.1, h.W - 1.1, (1.5, 2.1), ("red", "blue", "sash", "lamp"), 7, size=.26)
    h.lights(1, h.W - 1, 2.8, -1.0, 2)
h.use(0)
c = h.X(395)
h.f.box(B, c - .55, c + .55, H - .35, 13.5, -1.5, -.8, (0,))
h.f.box(S, c - .65, c + .65, 13.5, 13.7, -1.6, -.7)
h.save()
