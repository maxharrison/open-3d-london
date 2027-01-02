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


S, M, B, K, I, C = "stone", "iron:metal", "brick", "sash:dark", "stucco:in", "stucco"
h = Block("41", BASE | {S: (0xbab6a8, 0, .85), M: (0x2d363d, .1, .6), B: (0x74443b, 0, .9), K: (0x17181a, 0, .5), I: (0xd9b06c, 0, .8), C: (0xe3ddcd, 0, .8),
                        "gold": (0x8d6420, .1, .5), "red": (0xd8343c, 0, .5), "lamp": (0xffcf70, 0, .4), "wood": (0x8a6a40, 0, .7)},
          [(165, 965, 1200, 139), (88, 632, 1200, 139)], 21.2)
H, head = h.H, 4.1
h.keep = (I, "lamp", "red")
h.body(S, head, inner=I, floor=S, cap=-.3)
post(h, 529537.15, 181113.22, S, 5.4, H)
post(h, 529537.15, 181113.22, C, DEEP, 5.4)
row = lambda xs, a, b: [s.box(h.X(p), a, h.X(q), b) for p, q in xs]
LEVELS = ((6.15, 8.25), (10.05, 12.15), (14.0, 16.1))


def bay(f, hole):
    """Three storeys of steel windows between two stone piers."""
    x0, y0, x1, y1 = hole.bounds
    d = -.3
    f.reveal(B, hole, d)
    f.relief(M, hole, d, d, "none")
    for a in (x0, x1 - .16):
        f.box(B, a, a + .16, y0, y1, d, -.06, (0, 1, 4))
    a, L = x0 + .16, x1 - x0 - .32
    for q in (.225, .775):
        f.box(M, a + L * q - .08, a + L * q + .08, y0, y1, d, -.1, (0, 1, 4))
    for lo, hi in LEVELS:
        for p, q, n in ((.02, .19, 2), (.26, .74, 2), (.81, .98, 2)):
            f.relief("glass", s.box(a + L * p, lo + .08, a + L * q, hi - .08), d + .01, d + .01, "none")
            for k in range(1, n):
                c = a + L * (p + (q - p) * k / n)
                f.relief(M, s.box(c - .02, lo, c + .02, hi), d + .02, d + .02, "none")
        f.relief(M, s.box(a, hi - .62, a + L, hi - .55), d + .02, d + .02, "none")
    for lo, hi in ((8.25, 10.05), (12.15, 14.0)):
        f.box(M, a, a + L, lo, hi, d, -.16, (3, 4, 5))


for i in (0, 1):
    h.use(i)
    f, X, W = h.f, h.X, h.W
    if i == 0:
        bays = row([(228, 397), (452, 610), (666, 833)], 6.15, 16.1)
        slim = [w for lo, hi in LEVELS for w in row([(893, 925)], lo, hi)]
        attic = row([(242, 303), (335, 397), (505, 568), (672, 735), (760, 822), (888, 922)], 18.5, 19.8)
        piers, end = [(165, 226), (399, 450), (612, 664), (836, 890), (928, 965)], W
    else:
        bays = row([(220, 412)], 6.15, 16.1)
        slim = [w for lo, hi in LEVELS for w in row([(126, 158)], lo, hi)]
        attic = row([(130, 161), (238, 307), (338, 410)], 18.5, 19.95)
        piers, end = [(88, 122), (164, 218), (415, 468)], X(486)
    h.face(S, 5.4, 18.3, bays + slim, 0, 0, end)
    h.face(B, 18.3, 20.05, attic, 0, 0, end)
    h.face(S, 20.05, H, [], 0, 0, end)
    for w in bays:
        bay(f, w)
    for w in slim + attic:
        pane(h, w, S if w in slim else B, 2, 2, -.16, M)
    for a, b in piers:
        x0, x1 = max(X(a), 0), min(X(b), W)
        f.box(S, x0, x1, 6.0, 15.5, 0, .1, (0, 4))
        f.box(S, max(x0 - .05, 0), min(x1 + .05, W), 6.0, 6.45, 0, .16, (0, 4))
        f.box(S, max(x0 - .06, 0), min(x1 + .06, W), 15.5, 16.15, 0, .2, (1, 4))
    e0, e1 = (0, .45) if i == 0 else (.45, 0)
    f.box(S, -e0 * .3, end + e1 * .3, 16.2, 16.7, 0, .12, (4,))
    f.cornice(S, -e0, end + e1, 16.7, 18.25, .28)
    f.box(S, -e0 * .2, end + e1 * .2, 20.05, 20.25, 0, .1)
    f.box(S, 0, end, H, H + .1, -.55, .06)
    f.box(S, 0, end, 5.4, 5.6, 0, .1)
    f.box(M, 0, end, 5.6, 5.9, 0, .25)

# Broadwick Street: three shops.
h.use(0)
f, X, W = h.f, h.X, h.W
a, b = X(431), X(643)
holes = row([(292, 340), (346, 400)], .5, 3.0), row([(446, 496), (560, 622)], .45, 2.85), row([(678, 842)], .85, 3.55)
doors = row([(216, 282)], .05, 3.0) + row([(500, 556)], .05, 2.85) + row([(858, 896)], .05, 3.3)
for name, p, q, ws in ((K, 0, a, holes[0]), (C, a, b, holes[1]), (C, b, W, holes[2])):
    h.face(name, DEEP, 5.4, ws + [w for w in doors if p < w.centroid.x < q], 0, p, q)
    for w in ws:
        h.shopwin(w, name, 1, K if name == K or ws is holes[1] else "lamp")
for w in doors:
    h.door(w, K, K, .5, glazed=True, frame=K)
f.box(K, 0, a, 4.9, 5.35, 0, .12)
h.sign("AGENT", X(222), X(290), 3.62, 3.92, 0, "red")
h.sign("PROVOCATEUR", X(190), X(340), 3.2, 3.5, 0, "red")
f.box(K, a, b, 2.9, 3.2, 0, .12)
f.box("sash", a + .05, b - .05, 3.3, 4.75, 0, .08)
h.sign("OAKBERRY ACAI", X(446), X(628), 3.75, 4.12, .08, "gold")
f.box("lamp", b + .05, W, 5.18, 5.24, 0, .12)
f.box("sash", b + .05, W, 4.25, 5.18, 0, .1)
h.sign("VENCHI", X(722), X(812), 4.45, 4.95, .1, "gold")
h.awning("sash", X(668), W - .05, 4.2, 3.76, .85, .18)
# Wardour Street: the chocolate shop and the stair of the offices.
h.use(1)
f, X, W = h.f, h.X, h.W
end, G = X(486), .3
win, side = row([(214, 406)], .95, 3.5)[0], row([(104, 152)], G, 3.5)[0]
h.face(C, DEEP, 5.4, [win, side], 0, 0, end)
h.shopwin(win, C, 1, "lamp")
h.door(side, C, "sash", .5, glazed=True, frame="lamp")
f.box("lamp", 0, X(430), 5.18, 5.24, 0, .12)
f.box("sash", 0, X(430), 4.25, 5.18, 0, .1)
h.sign("VENCHI", X(262), X(358), 4.45, 4.95, .1, "gold")
h.awning("sash", X(172), X(418), 4.2, 3.76, .85, .18)
stairs = [w for lo, hi in ((8.1, 10.4), (12.2, 14.25), (16.3, 18.5), (20.7, 22.4)) for w in row([(506, 536), (556, 586)], lo, hi)]
low, door = row([(500, 576)], 4.6, 6.4)[0], row([(488, 578)], G, 3.1)[0]
h.face(S, DEEP, 23.9, stairs + [low, door], 0, end, W)
f.box(B, end, W, 20.8, 23.9, -4, -.4, (0,))
f.box(S, end, W, 23.9, 24.0, -4, .05)
for w in stairs:
    pane(h, w, S, 2, 2, -.16, M)
for lo in (8.1, 12.2, 16.3, 20.7):
    f.box(S, X(498), X(594), lo - .16, lo, 0, .1, (4,))
h.win(low, S, 4, 2, -.18, S, M)
f.surround(S, low, .3, 0, .1, False)
f.box(S, X(474), X(604), 6.72, 6.9, 0, .14, (4,))
c = low.centroid.x
f.box(S, c - .22, c + .22, 6.3, 7.3, 0, .15, (4,))
h.door(door, S, K, .6, glazed=True, frame=K)
f.box(K, X(488), X(582), 3.55, 4.2, 0, .06)
h.sign("JUNGLE", X(494), X(576), 3.7, 4.05, .06, "sash")
# Inside: lit shelves, and a counter in the middle shop.
h.goods(1.0, X(470), (1.5, 2.5), ("gold", "lamp", "red", "sash"), 5, size=.35)
h.use(0)
h.goods(h.X(672), h.W - 1.1, (1.5, 2.5), ("gold", "lamp", "red"), 5, size=.35)
h.counter(h.X(450), h.X(615), "sash", "gold")
h.goods(1.2, h.X(400), (1.6,), ("red", "sash"), 5, size=.35)
h.lights(1, h.W - 1, 3.4, -.8, 3)
h.save()
