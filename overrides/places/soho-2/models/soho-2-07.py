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


B, S, D, I = "brick", "stone", "sash:dark", "stucco:in"
h = Block("07", BASE | {B: (0xcdb795, 0, .7), S: (0xb9ad97, 0, .8), D: (0x2a2420, 0, .5), I: (0xb98f5c, 0, .8), "wood": (0x6a4228, 0, .7),
                        "gold": (0xd8b04c, .2, .5), "green": (0x3c5230, 0, .9), "red": (0x8e2f48, 0, .9), "lamp": (0xffc060, 0, .4)},
          [(160, 703, 850, 175), (122, 342, 850, 92)], 15.0)
H, head = h.H, 3.45
h.keep = (I,)
h.body(B, head, inner=I, floor="wood", cap=-.3)
post(h, 529725.37, 181107.12, B, 4.42, H)
post(h, 529725.37, 181107.12, D, DEEP, 4.42)
row = lambda xs, a, b: [s.box(h.X(p), a, h.X(q), b) for p, q in xs]


def bay(f, c0, c1):
    """A bay with slanted sides, as far out as the plan lets it stand."""
    k, out = .32, .26
    at = lambda t, d: tuple(f.a + f.along * t + f.out * d)
    ring = lambda e: [at(c0 - e, -.1), at(c0 - e, e), at(c0 + k - e / 2, out + e), at(c1 - k + e / 2, out + e), at(c1 + e, e), at(c1 + e, -.1)]
    pts = [(c0, 0), (c0 + k, out), (c1 - k, out), (c1, 0)]
    for n, (p, q) in enumerate(zip(pts, pts[1:])):
        g = Front(h.m, at(*p), at(*q), inside=at((c0 + c1) / 2, -2))
        L = g.length
        m = .1 if n == 1 else .05
        for y0, y1 in ((5.15, 7.2), (8.85, 10.85)):
            g.relief("glass", s.box(0, y0, L, y1), 0, 0, "none")
            t = y0 + (y1 - y0) * .62
            bars = [(0, y0, m, y1), (L - m, y0, L, y1), (m, t - .06, L - m, t + .06), (m, y0, L - m, y0 + .08), (m, y1 - .08, L - m, y1)]
            if n == 1:
                bars.append((L / 2 - .07, y0, L / 2 + .07, y1))
            for b in bars:
                g.relief(S, s.box(*b), .03, .03, "none")
        g.relief(B, s.box(0, 7.2, L, 8.55), .01, .01, "none")
        g.relief(S, s.box(0, 4.85, L, 5.15), .01, .01, "none")
    h.m.prism(S, ring(.07), 8.55, 8.85)
    h.m.prism(S, ring(.1), 10.85, 11.25)


for i in (0, 1):
    h.use(i)
    f, X, W = h.f, h.X, h.W
    if i == 0:
        trip = row([(197, 283)], 5.2, 6.75) + row([(197, 283)], 8.95, 10.45)
        top = row([(219, 262), (390, 441), (576, 621)], 12.1, 13.45)
        bays = [(X(368), X(468)), (X(536), X(645))]
        shop = row([(172, 218), (224, 270), (328, 378), (430, 484), (520, 562), (568, 610), (624, 686)], .95, 3.0)
        doors = row([(280, 316), (386, 424)], .05, 3.0)
        words = [("DOG AND DUCK", 166, 302), ("HOTEL", 372, 442), ("WINES AND SPIRITS", 512, 694)]
    else:
        trip, top = [], row([(202, 261)], 12.1, 13.45)
        bays = [(X(176), X(298))]
        shop = row([(146, 224)], 1.2, 3.0)
        doors = row([(242, 276), (278, 312)], .05, 3.0)
        words = [("DOG AND DUCK", 142, 300)]
    h.face(B, 4.3, H, trip + top)
    h.face(D, DEEP, 4.3, shop + doors)
    for a, b in ((7.0, 7.35), (10.5, 10.8), (11.9, 12.1), (13.6, 13.85)):
        f.relief(S, s.box(0, a, W, b).difference(s.union_all([w.buffer(.01) for w in trip + top] or [s.Point(0, 0)])), .012, .012, "none")
    for w in trip:
        x0, y0, x1, y1 = w.bounds
        h.win(w, S, 3, 1, -.14, S, S)
        for k in (1, 2):
            c = x0 + k * (x1 - x0) / 3
            f.box(S, c - .07, c + .07, y0, y1, -.14, -.02, (0, 1, 4))
        f.relief(S, w.buffer(.16, join_style="mitre").difference(w), .02, .02, "none")
        f.box(S, x0 - .25, x1 + .25, y1 + .16, y1 + .34, 0, .14)
    for k, w in enumerate(top):
        x0, y0, x1, y1 = w.bounds
        h.win(w, S, 2, 2, -.14, S, S)
        arch = s.Polygon([(x0 - .14, y0), (x1 + .14, y0), (x1 + .14, y1), (x1 - .15, y1 + .22), (x0 + .15, y1 + .22), (x0 - .14, y1)])
        f.relief(S, arch.difference(w), .025, .025, "none")
        if i == 0 and k == 2:
            h.hood(S, w)
    for a, b in bays:
        bay(f, a, b)
    e0, e1 = (0, .4) if i == 0 else (.4, 0)
    f.cornice(S, -e0, W + e1, 14.05, 14.45, .28, ends=False)
    f.box(S, -e0 * .3, W + e1 * .3, 14.45, H, 0, .1)
    f.box("slate", 0, W, H, H + .1, -.55, .16)
    f.box(D, 0, W, 3.5, 4.2, 0, .1)
    f.cornice(D, 0, W, 4.2, 4.42, .25, ends=False)
    for word, a, b in words:
        h.sign(word, X(a), X(b), 3.66, 4.0, .1, "gold")
    n = int(W / .6)
    f.box("green", 0, W, 4.42, 4.75, 0, .2)
    blooms(f, .1, W - .1, 4.72, n, .14, .3, ("red", "green", "red"))
    for a, b in ((162, 314), (322, 490), (512, 700)) if i == 0 else ((124, 316),):
        far = a in (162, 124)
        h.awning(D, max(X(a), .03), min(X(b), W - .03), 3.48, 2.75 if far else 3.25, 1.3 if far else .4, .22)
    for w in shop:
        x0, y0, x1, _ = w.bounds
        h.shopwin(w, D, 1, D)
    for w in doors:
        h.door(w, D, "wood", .6, glazed=True, frame=D)
h.use(0)
f, W = h.f, h.W
h.counter(3.2, 8.2, "wood", "wood")
h.goods(1.5, 9.3, (1.5, 2.05), ("gold", "green", "wood", "red"), 10)
h.cafe(1.6, -.8)
h.lights(1, W - 1, 2.7, -.9, 4)
h.chimneys(B, H)
h.use(1)
f, W = h.f, h.W
# The little slate gable that looks over the parapet.
f.gable("slate", W * .33, W * .72, H + .05, .95, -1.6, -.35)
h.save()
