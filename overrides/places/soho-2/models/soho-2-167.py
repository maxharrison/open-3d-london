from block import *


def setup(h):
    """Regions of the plan by metres along a front and behind it, and a ground floor without the upper body."""
    def reg(s0, s1, d0, d1, i=0):
        f = h.sides[i][0]
        q = lambda t, d: f.a + f.along * t - f.out * (d - .12)
        return h.plan.intersection(s.Polygon([q(s0, d0), q(s1, d0), q(s1, d1), q(s0, d1)]))

    def low(wall, head, inner, floor):
        h.slab, h.j["roofs"], H = (lambda a, b: reg(-60, 60, a, b)), [{"from_front": 0, "to": 9, "height": 0}], h.H
        h.H = head + .6
        h.body(wall, head, inner=inner, floor=floor)
        h.H = H
        h.use(0)
    return reg, low


def seg(x0, x1, h0, h1, rise, n=4):
    """An opening with a flat curved head."""
    t = np.linspace(1, -1, n + 1)
    return s.Polygon([(x0, h0), (x1, h0), *[((x0 + x1) / 2 + q * (x1 - x0) / 2, h1 - rise * q * q) for q in t]])


def shutter(h, w, wall, name, line=None, d=-.2, step=.3):
    """A closed roller door."""
    h.f.reveal(wall, w, d, 0)
    h.f.relief(name, w, d, d, "none")
    x0, y0, x1, y1 = w.bounds
    for k in range(1, int((y1 - y0) / step) if line else 0):
        h.f.relief(line, s.box(x0, y0 + k * step, x1, y0 + k * step + .04), d + .01, d + .01, "none")


S, K, D = "stone", "iron", "stone:dark"
h = Block("167", BASE | {S: (0xc9c5bb, 0, .8), "stone:joint": (0xa5a096, 0, .8), D: (0x53534f, 0, .8), "stucco:in": (0xd9b98a, 0, .8), "sash:blue": (0x35505e, .2, .5),
                         "wood": (0x8a5a30, 0, .7), "sash:teal": (0x87a29c, 0, .6), "lamp": (0xffc878, 0, .4), },
          [(2.9, 18, .3, 19.6)], 19.8)
h.keep = ("lamp", "stucco:in")
reg, low = setup(h)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
roofs, head = h.j["roofs"], 4.0
low(S, head, "stucco:in", "wood")
core = h.plan.difference(h.strips(.42))
for k, r in enumerate(roofs):
    a, b = r["from_front"], 60 if r is roofs[-1] else r["to"]
    h.prism(S, core.intersection(reg(-60, 60, a - (k == 0), b)), head, H - .3 if k == 0 else r["height"] if k > 1 else 22.0, "slate")
h.prism("slate", core.intersection(reg(-60, 60, 3.5, 12)), 21.9, 26.4)
R = lambda a, b, y0, y1: s.box(X(a), Y(y0), X(b), Y(y1))
mezz = [R(a, b, 5.2, 7.35) for a, b in ((4.05, 6.3), (6.55, 8.85), (9.1, 11.45), (11.7, 14.1), (14.35, 16.75))]
xs = ((4.6, 6.05), (7.05, 8.5), (9.5, 11.05), (12.1, 13.6), (14.7, 16.2))
ups = [R(a, b, *y) for y in ((8.95, 10.75), (12.05, 14.1), (15.45, 17.55)) for a, b in xs]
shopA, shopB, flat = R(4.75, 9.3, .35, 3.1), R(9.7, 14.45, .35, 3.9), R(15.2, 16.85, .3, 3.05)
h.face(S, head, H, mezz + ups)
h.face(S, DEEP, head, [shopA, shopB, flat])
for w in mezz + ups:
    x0, y0, x1, y1 = w.bounds
    f.reveal(S, w, -.2, 0)
    f.relief("glass", w, -.2, -.2, "none")
    m = y1 - (.45 if w in mezz else .62)
    f.box("sash:blue", x0, x1, m - .03, m + .03, -.2, -.15, (3, 4, 5))
    for k in (.2, .8) if w in mezz else (.26, .74):
        f.box("sash:blue", x0 + k * (x1 - x0) - .025, x0 + k * (x1 - x0) + .025, y0, y1, -.2, -.15, (0, 1, 3, 4, 5))
    if w in ups and y0 > Y(10):
        f.box(S, x0 - .08, x1 + .08, y0 - .2, y0, -.05, .08, (4,))
# The frame round the wide windows, the string above it and the flat piers.
b = s.box(X(3.75), Y(4.95), X(17.05), Y(7.65))
f.relief(S, b.difference(b.buffer(-.12, join_style="mitre")), 0, .06)
f.cornice(S, 0, W, Y(8.35), Y(8.7), .14)
for a, b in ((2.9, 4.2), (6.25, 6.9), (8.7, 9.3), (11.25, 11.9), (13.8, 14.45), (16.5, 18)):
    f.box(S, X(a), X(b), Y(8.7), H + .1, 0, .1, (0, 4))
    if b - a < .8:
        for q in (.3, .7):
            f.relief("stone:joint", s.box(X(a + q * (b - a)) - .015, Y(8.9), X(a + q * (b - a)) + .015, H - .3), .102, .102, "none")
for a, b in xs:
    for k in range(9):                          # the fluted panel between the first two floors
        c = X(a) + .15 + k * (X(b) - X(a) - .3) / 8
        f.relief("stone:joint", s.box(c - .02, Y(11.0), c + .02, Y(11.55)), .005, .005, "none")
    f.box(S, X(a), X(b), Y(18.2), Y(18.35), 0, .05, (4,))
    f.box(S, X(a), X(b), Y(19), Y(19.2), 0, .06, (4,))
f.box(S, 0, W, H, H + .12, -.5, .12)
f.box(S, 0, X(4.2), H, H + .8, -.9, .1)
# Dormers in two steps.
for c in (6.4, 8.4, 10.35, 12.3, 14.3):
    c = X(c)
    f.box("slate", c - .85, c + .85, H - .2, H + 1.0, -2.2, -.7, (0,))
    f.relief("glass", s.box(c - .7, H + .2, c + .7, H + .85), -.69, -.69, "none")
    f.box("slate", c - .68, c + .68, H + 1.0, H + 2.0, -3.3, -1.1, (0,))
    w = s.box(c - .5, H + 1.15, c + .5, H + 1.85)
    f.relief("glass", w, -1.09, -1.09, "none")
    f.surround("sash:blue", w, .06, -1.1, -1.05, False)
# Names.
h.sign("HAMMER HOUSE", X(6.9), X(12.5), Y(4.2), Y(4.66), .01, D, .2)
h.sign("117", X(15.75), X(16.95), Y(4.2), Y(4.66), .01, D, .2)
f.box(K, X(4.7), X(14.5), Y(3.9), Y(4.05), -.1, .08)
f.box(K, X(4.7), X(9.4), Y(3.1), Y(3.9), -.15, .12)
h.sign("AMATHUS", X(6.0), X(8.0), Y(3.32), Y(3.68), .125, "sash", .17)
for a, b in ((3.95, 4.7), (14.5, 15.15), (16.9, 17.6)):
    f.box(S, X(a), X(b), DEEP, Y(3.95), 0, .08, (0, 4))
    for k in range(1, 9):
        f.relief("stone:joint", s.box(X(a), k * .42, X(b), k * .42 + .03), .082, .082, "none")
f.box(S, 0, W, Y(3.95), Y(4.1), 0, .09)
p = R(15.25, 16.85, 3.3, 3.85)
f.relief("sash:teal", p, .01, .03)
for k in range(3):
    f.relief("stone:joint", s.LineString([(p.bounds[0] + q * .2, p.bounds[1] + .12 + k * .15 + .03 * (q % 2)) for q in range(9)]).buffer(.012, cap_style="flat"), .034, .034, "none")
# Shops: a drinks shop, a second lit shop, and the door of the offices.
f.box(K, X(9.3), X(9.7), DEEP, Y(3.9), -.2, .05, (0, 4))
h.shopwin(shopA, S, 3, K)
h.shopwin(shopB, S, 4, K)
for w, a, b in ((shopA, 7.0, 7.95), (shopB, 12.25, 13.15)):
    x0, _, x1, _ = w.bounds
    f.surround(K, s.box(X(a), .05, X(b), 2.35), .09, -.15, -.08, False)
    for u, v in ((x0, X(a)), (X(b), x1)):
        f.box(K, u, v, .05, .4, -.16, -.1, (0, 4))
    f.box("lamp", X(b) - .2, X(b) - .16, .9, 1.4, -.1, -.05, (4,))
f.box(K, X(9.7), X(14.45), Y(3.1), Y(3.2), -.16, -.1, (4,))
h.goods(X(4.9), X(9.2), (1.0, 1.5, 2.0), ("sash:blue", "wood", "wood", "lamp"), 11, size=.3)
h.counter(X(7.9), X(9), "wood", K)
h.lights(X(5), X(9.2), 2.95, -1.0, 4)
h.lights(X(10), X(14.2), 3.3, -1.0, 4)
h.counter(X(10.2), X(12), "sash", "wood")
h.cafe(X(13.6), -1.2)
x0, y0, x1, y1 = flat.bounds
m = (x0 + x1) / 2
f.reveal(S, flat, -.35, 0)
f.relief(D, flat, -.35, -.35, "none")
for a, b in ((x0 + .1, m - .03), (m + .03, x1 - .1)):
    f.relief("clear", s.box(a + .1, .3, b - .1, 2.4), -.34, -.34, "none")
    f.relief("lamp", s.box(a + .25, 1.0, b - .25, 2.3), -.335, -.335, "none")
f.box(D, x0, x1, 2.5, 2.6, -.35, -.28, (4,))
h.save()
