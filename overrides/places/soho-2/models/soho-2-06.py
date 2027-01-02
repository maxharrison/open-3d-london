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


B, D, I, P = "brick", "sash:dark", "stucco:in", "stucco:dark"
h = Block("06", BASE | {B: (0x937a58, 0, .9), D: (0x2b2d30, 0, .6), I: (0x8f7a62, 0, .8), P: (0x47474a, 0, .85), "brick:red": (0x98543a, 0, .9),
                        "gold": (0xd2b46c, .2, .5), "wood": (0xb08a58, 0, .7), "lamp": (0xffc060, 0, .4)},
          [(82, 742, 900, 120), (143, 395, 800, 135)], 15.7)
H, LOW, head = h.H, 13.3, 3.3
h.j["roofs"] = [{"from_front": 0, "to": 11.1, "height": H}, {"from_front": 11.1, "to": 17, "height": LOW - .3}]
h.keep = (I, "brick:red")
h.body(B, head, inner=I, floor="stone")
row = lambda xs, a, b: [s.box(h.X(p), a, h.X(q), b) for p, q in xs]

h.use(0)
f, X, W = h.f, h.X, h.W
cols = [(123, 173), (208, 260), (298, 352), (430, 488), (527, 585), (626, 688)]
first, second, third = row(cols, 4.4, 7.1), row(cols, 8.75, 10.75), row(cols, 12.35, 14.1)
shop = row([(95, 150), (157, 212), (272, 318), (324, 372), (410, 462), (526, 580), (586, 640), (646, 690)], .12, 2.9)
doors = row([(218, 266), (470, 520)], .05, 2.9)
h.face(B, 3.0, H, first + second + third)
h.face(D, DEEP, 3.0, shop + doors)
for w in first + second + third:
    h.win(w, D, 3, 4, -.1, D, D)
for w in second + third:
    x0, _, x1, y1 = w.bounds
    f.relief("brick:red", s.Polygon([(x0 - .02, y1), (x1 + .02, y1), (x1 + .16, y1 + .33), (x0 - .16, y1 + .33)]), .015, .015, "none")
for a, b in ((92, 372), (407, 718)):
    f.box(D, X(a), X(b), 7.15, 7.5, 0, .08, (4,))
    f.cornice(D, X(a), X(b), 7.5, 7.75, .22)
h.parapet(B, H, "stone")
f.box(D, 0, W, 3.0, 4.1, 0, .1)
f.box(D, 0, W, 4.1, 4.22, 0, .2)
for a, b in ((86, 384), (396, 738)):
    h.awning(D, X(a), X(b), 3.62, 2.62, 1.6, .34)
h.sign("MIMI'S", X(168), X(282), 3.68, 4.05, .1, "gold")
h.sign("HENSON'S BAR", X(212), X(372), 2.34, 2.56, 1.6, "gold")
h.sign("MIMI'S HOTEL SOHO", X(404), X(610), 2.34, 2.56, 1.6, "gold")
for p in (86, 384, 455, 672):
    f.box("iron", X(p) - .09, X(p) + .09, 4.3, 4.6, 0, .14)
for w in shop:
    h.shopwin(w, D, 1, D)
for w in doors:
    h.door(w, D, D, .5, glazed=True, frame=D)
for c in (1.6, 9.3):
    h.cafe(c, -.9)
h.counter(3.0, 8.0, "wood", D)
h.goods(1.5, 9.3, (1.5, 2.0), ("gold", "stone", "wood"), 9)
h.lights(1, 10, 2.5, -.8, 4)
f.box("iron", W - .16, W - .06, .1, H - .8, 0, .12)

h.use(1)
f, X, W = h.f, h.X, h.W
first = row([(170, 221), (291, 343)], 4.15, 5.6)
second = row([(174, 225), (295, 349)], 7.15, 8.7)
third = row([(178, 230), (298, 352)], 10.45, 11.95)
shop = row([(155, 208), (300, 340), (345, 384)], .12, 2.8)
doors = row([(218, 253), (255, 290)], .05, 2.8)
h.face(P, 3.0, LOW, first + second + third)
h.face(D, DEEP, 3.0, shop + doors)
for w in first + second + third:
    h.win(w, D, 3, 4, -.16, D, D)
for y in (6.1, 9.4):
    f.box(D, 0, W, y, y + .05, 0, .02, (4,))
h.parapet(P, LOW, "stone")
f.box(D, 0, W, 3.0, 3.78, 0, .1)
f.box(D, 0, W, 3.78, 3.88, 0, .18)
h.awning(D, .04, W - .04, 3.3, 2.5, 1.4, .25)
h.sign("MIMI'S", X(205), X(307), 3.38, 3.72, .1, "gold")
for w in shop:
    h.shopwin(w, D, 1, D, 2)
for w in doors:
    h.door(w, D, D, .5, glazed=True, frame="gold", knob="gold")
h.counter(1.3, 3.9, "wood", D)
h.lights(.6, W - .6, 2.4, -.6, 3)
h.cafe(1.0, -.9)
h.save()
