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


C, T, I, A = "stucco", "sash:dark", "stucco:in", "iron:awning"
h = Block("01", BASE | {C: (0xe6e2d8, 0, .85), T: (0x2c414a, 0, .5), I: (0xc9a272, 0, .8), A: (0x3b3b3e, 0, .8), "wood": (0x6a4228, 0, .7),
                        "gold": (0xcfb070, .2, .5), "green": (0x41592f, 0, .9), "red": (0xa03a44, 0, .9), "lamp": (0xffc060, 0, .4)},
          [(65, 750, 650, 0), (248, 618, 750, 205)], 10.4)
H, head = h.H, 3.0
h.keep = (I, "in", "red")
extra(h, (529681.28, 181084.56), (529683.08, 181084.07))
h.body(C, head, inner=I, floor="wood", cap=-.3)
h.prism("slate", h.plan.difference(h.strips(1.1)), H - .35, 11.3)
h.prism("slate", h.plan.difference(h.strips(1.9)), 11.3, 12.5)
for i in (0, 1, 2):
    h.use(i)
    f, X, W = h.f, h.X, h.W
    row = lambda xs, a, b: [s.box(X(p), a, X(q), b) for p, q in xs]
    low, door, top, blind = [], [], [], []
    if i == 0:
        low = row([(138, 177), (307, 346), (632, 678)], 4.1, 6.2)
        blind = row([(460, 505)], 4.1, 6.2)
        top = row([(143, 183), (307, 352), (467, 512), (642, 692)], 7.5, 8.75)
        shop = row([(107, 200), (280, 330), (338, 386), (435, 484), (492, 541), (592, 612), (680, 700)], 1.15, 2.72)
        c = (X(618) + X(672)) / 2
        door = [f.opening(c, (X(672) - X(618)) / 2, .05, 2.75, True, 6)]
        awn = [(70, 128), (182, 395), (410, 600)]
        words = [("BAR", 122, 156)]
    elif i == 1:
        low = row([(296, 332), (384, 421), (531, 564)], 4.1, 6.2)
        top = row([(296, 332), (382, 421), (528, 560)], 7.5, 8.75)
        shop = row([(266, 334), (406, 468), (500, 546), (556, 608)], 1.0, 2.72)
        door = row([(344, 396)], .05, 2.72)
        awn = [(248, 486), (492, 618)]
        words = [("RESTAURANT", 290, 428), ("BAR", 544, 574)]
    else:
        shop, awn, words = [], [], []
    h.face(C, 3.0, H, low + top + blind)
    h.face(T, DEEP, 3.0, shop + door)
    for w in low + top:
        h.win(w, C, 1, 2, -.16, C if w in top else None)
        f.relief("in", w.buffer(.17, join_style="mitre").difference(w), .02, .02, "none")
    for w in blind:
        x0, y0, x1, y1 = w.bounds
        f.reveal(C, w, -.12)
        f.relief(C, w, -.12, -.12, "none")
        f.relief("glass", s.box(x0 + .05, y0, x1 - .05, y0 + .95), -.11, -.11, "none")
        f.box("sash", x0 + .05, x1 - .05, y0 + .9, y0 + .98, -.12, -.06)
        f.relief("in", w.buffer(.17, join_style="mitre").difference(w), .02, .02, "none")
    for w in low + blind:
        x0, _, x1, _ = w.bounds
        f.box(T, x0 - .2, x1 + .2, 3.95, 4.15, 0, .2)
        blooms(f, x0 - .3, x1 + .3, 4.3, 3, .14, .3)
    f.box(T, 0, W, 2.98, 3.75, 0, .1)
    f.cornice(T, 0, W, 3.75, 3.95, .2, ends=False)
    f.box(C, 0, W, 7.1, 7.25, 0, .09, (4,))
    f.cornice(C, -.1, W + .1, 9.15, 9.65, .3, ends=False)
    f.box(C, -.05, W + .05, H, H + .07, -.55, .05)
    for a, b in awn:
        h.awning(A, max(X(a), .02), min(X(b), W - .02), 3.03, 2.62, .95, .16)
    for word, a, b in words:
        h.sign(word, X(a), X(b), 3.24, 3.56, .1, "gold")
    for w in shop:
        x0, y0, x1, y1 = w.bounds
        h.shopwin(w, T, 1, T)
    for w in door:
        if i == 0:
            x0, y0, x1, y1 = w.bounds
            f.reveal(T, w, -.2)
            f.relief("glass", w.intersection(s.box(x0, 2.18, x1, 3)), -.2, -.2, "none")
            h.door(s.box(x0, y0, x1, 2.18), T, T, glazed=True, frame=T)
        else:
            h.door(w, T, T, .5, glazed=True, frame=T)
    for p in {0: (218, 393, 570), 1: (481,), 2: ()}[i]:
        c = X(p)
        f.box("iron", c - .03, c + .03, 2.4, 2.47, 0, .2)
        f.lathe("lamp", c, .2, [(.06, 2.05), (.13, 2.35), (.03, 2.5)], 4)
    for p in {0: (222, 390, 563), 1: (264, 350, 478), 2: ()}[i]:
        f.box("iron", X(p) - .13, X(p) + .13, 4.15, 4.3, 0, .14)
    if i < 2:
        # The hanging sign, above the height where things may stand out.
        c = X(215 if i == 0 else 348)
        f.box("iron", c - .02, c + .02, 7.5, 7.56, 0, 1.15)
        f.box("iron", c - .03, c + .03, 6.15, 7.35, .2, 1.1, ())
        for q in (-.035, .035):
            f.box("gold", c + min(q, 0), c + max(q, 0), 6.55, 7.2, .32, .98, ())
        h.cafe(W * .35, -.9)
        h.lights(1.0, W - 1.0, 2.45, -.9, 3)
        h.goods(1.3, W - 1.3, (1.3, 1.75), ("gold", "green", "wood", "red"), 8)
h.use(1)
f, X = h.f, h.X
f.dormer("slate", X(361), .62, 10.5, 11.9, -2.4, -.75, "slate", "flat", cols=2, rows=1)
f.box("slate", X(432), X(470), 11.2, 12.9, -2.6, -2.0, (0,))
h.save()
