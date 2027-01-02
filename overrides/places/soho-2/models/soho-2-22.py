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


B, S, D, I, R = "brick", "stone", "wood:tile", "stucco:in", "brick:red"
h = Block("22", BASE | {B: (0x5f5148, 0, .9), S: (0x9b968a, 0, .8), D: (0x54291f, 0, .4), I: (0xc79a5c, 0, .8), R: (0x94493a, 0, .9),
                        "green": (0x6a8556, 0, .9), "iron:copper": (0x86b5a0, 0, .7), "lamp": (0xffc060, 0, .4)},
          [(130, 560, 750, 205), (160, 487, 750, 205)], 10.0)
H, head, V = h.H, 2.85, "iron:copper"
extra(h, (529505.36, 181085.17), (529504.88, 181083.83), (529504.92, 181082.78))
h.keep = (I, "stone")
h.body(B, head, inner=I, floor="wood" if "wood" in h.m.materials else D, cap=-.3)
row = lambda xs, a, b: [s.box(h.X(p), a, h.X(q), b) for p, q in xs]


def arched(w):
    x0, y0, x1, y1 = w.bounds
    c = (x0 + x1) / 2
    return s.Polygon([(x0, y0), (x1, y0), (x1, y1 - .12), (c, y1), (x0, y1 - .12)])


for i in range(4):
    h.use(i)
    f, X, W = h.f, h.X, h.W
    first, second, third, shop, doors, body = [], [], [], [], [], s.box(0, 2.8, W, H)
    if i == 0:
        first, second = row([(187, 226), (269, 313)], 4.3, 6.15), row([(184, 227), (270, 317)], 7.5, 9.0)
        shop = row([(208, 241), (272, 312), (318, 356), (393, 440), (446, 520)], .95, 2.7)
        doors = row([(165, 204)], .05, 2.7)
    elif i == 1:
        Y = lambda p: H + (205 - p) * .0184
        curve = [(172, 210), (195, 190), (213, 135), (233, 80), (262, 32), (300, 8), (335, 5), (367, 28), (397, 78), (425, 128), (450, 165), (474, 180)]
        gable = s.Polygon([(X(172), H - .1), *((X(a), Y(b)) for a, b in curve), (X(474), H - .1)])
        first = row([(203, 241), (263, 301), (326, 367), (390, 433)], 4.3, 6.35)
        second = row([(207, 244), (267, 306), (330, 370), (393, 437)], 7.45, 9.2)
        third = row([(269, 310), (332, 374)], 10.75, 12.35)
        shop = row([(188, 236), (244, 294), (328, 361), (366, 396)], .95, 2.7)
        doors = row([(402, 456)], .05, 2.7)
        body = body.union(gable)
    elif i > 1:
        shop = [s.box(.25, .95, W - .25, 2.7)] if i == 2 else []
    wins = [arched(w) for w in first + second + third]
    f.relief(B, body.difference(s.union_all(wins or [s.Point(0, 0)])), 0, 0, "none")
    f.relief(B, body, -.45, 0, "all", False)
    h.face(D, DEEP, 2.8, shop + doors)
    for k, w in enumerate(wins):
        x0, y0, x1, y1 = w.bounds
        c = (x0 + x1) / 2
        pane(h, w, "sash", 2 if k % 3 else 3, 4, -.08)
        f.box("sash", x0 - .1, x1 + .1, y0 - .1, y0, 0, .1, (4,))
        f.relief("sash", w.buffer(.07, join_style="mitre").difference(w), .03, .03, "none")
        f.relief(R, s.Polygon([(x0 - .1, y1 - .04), (c, y1 + .08), (x1 + .1, y1 - .04), (x1 + .18, y1 + .17), (c, y1 + .3), (x0 - .18, y1 + .17)]), .015, .015, "none")
        f.box("sash", c - .09, c + .09, y1 + .02, y1 + .42, 0, .08, (0, 1, 4))
    # The fascia, and the plants that hang over it.
    f.box(D, 0, W, 2.8, 2.9, 0, .14)
    f.box(I, 0, W, 2.9, 3.42, 0, .1)
    f.box("green", 0, W, 3.42, 4.0, 0, .2)
    n = max(1, int(W / .9))
    blooms(f, 0, W, 3.86, n, .12, .45, ("green",))
    if i < 2:
        h.sign("THE BLUE POSTS", W * .16, W * .84, 2.98, 3.34, .1, "iron")
    for w in shop:
        h.shopwin(w, D, 1, D)
    for w in doors:
        h.door(w, D, D, .55, glazed=True, frame=D)
    if i == 0:
        a, b = X(340), X(446)
        niche = f.opening(X(392), X(421) - X(392), 4.15, 6.75, True, 8)
        f.relief(B, s.box(a, 4.0, b, 11.1).difference(niche), 0, .1)
        f.relief(R, niche.buffer(.16, join_style="mitre").difference(niche).intersection(s.box(a, 4.0, b, 9)), .11, .11, "none")
        f.box("sash", X(392) - .13, X(392) + .13, 6.7, 7.2, .1, .2, (4,))
        for p, q in ((a, a + .2), (X(505), X(535))):
            f.relief(R, s.box(p, 4.0, q, H), .115, .115, "none")
        c = (a + b) / 2
        f.relief(R, s.Polygon([(c, 8.9), (c + .33, 9.3), (c, 9.7), (c - .33, 9.3)]), .115, .115, "none")
        f.box(B, a, b, H - .2, 11.1, -1.2, 0, (0,))
        f.cornice(B, a - .05, b + .05, 11.0, 11.3, .25, .1)
        for p, q, t in ((a + .1, c - .05, 12.9), (c + .05, b - .1, 13.3)):
            f.box(B, p, q, 11.25, t, -1.0, -.1, (0, 1))
            f.box(S, p - .04, q + .04, t, t + .1, -1.04, -.06)
        for p, q in ((0, a), (b, W)):
            f.cornice(B, p, q, 9.65, 10.0, .3)
            f.row("sash", p, q, .6, .25, 9.55, 9.68, 0, .1)
        for p in (207, 292):
            f.box("sash", X(p) - .46, X(p) + .46, 9.95, 11.35, -2.2, -.35, (0, 4))
            f.relief("glass", s.box(X(p) - .32, 10.1, X(p) + .32, 11.2), -.34, -.34, "none")
            for v in (s.box(X(p) - .025, 10.1, X(p) + .025, 11.2), s.box(X(p) - .32, 10.6, X(p) + .32, 10.66)):
                f.relief("sash", v, -.33, -.33, "none")
    elif i == 1:
        f.relief(S, gable.difference(gable.buffer(-.17)).difference(s.box(-1, 0, 9, H + .12)), .12, .12, "none")
        f.relief(V, gable.buffer(-.12), -6.3, -.4, "all")
        for p, q in ((257, 7.0), (385, 7.0)):
            f.relief(R, s.Polygon([(X(p), q - .25), (X(p) + .2, q), (X(p), q + .25), (X(p) - .2, q)]), .015, .015, "none")
        f.box(B, W - .3, W, H, 12.6, -6, -.02, (0,))
        f.box("iron", W - .14, W - .05, 4, H, 0, .1)
    else:
        f.cornice(B, -.1, W + .1, 9.65, 10.0, .3, ends=False)
        a, b = (W - .34, W) if i == 2 else (0, .34)
        f.box(S, a, b, 4.0, 10.0, 0, .08)
        for k in range(1, 7):
            f.relief("iron", s.box(a, 3.9 + k * .9, b, 3.95 + k * .9), .085, .085, "none")
# The copper roof over the corner.
h.prism(V, h.plan.difference(h.strips(.5)).intersection(s.Point(*(h.sides[2][0].b)).buffer(2.6)), H - .35, 11.1)
for i, L in ((0, 7.8), (1, 7.0)):
    h.use(i)
    h.cafe(L * .4, -.9, D)
    h.lights(1, L - 1, 2.35, -.8, 3)
    h.goods(1.3, L - 1.3, (1.3, 1.8), (I, "green", D), 7) if "wood" in h.m.materials else None
h.save()
