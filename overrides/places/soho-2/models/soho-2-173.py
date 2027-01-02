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


def rail(f, name, s0, s1, h0, h1, d, pitch=.14):
    """A railing of flat bars."""
    for h in (h0 + .08, h1 - .05):
        f.box(name, s0, s1, h, h + .05, d - .02, d + .02, (0, 3, 5))
    n = max(2, round((s1 - s0) / pitch / 1.6))
    for k in range(n):
        c = s0 + (k + .5) * (s1 - s0) / n
        f.relief(name, s.box(c - .014, h0, c + .014, h1), d, d, "none")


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


B, P, K = "brick", "sash:dark", "iron"
h = Block("173", BASE | {B: (0x6f5346, 0, .9), "brick:right": (0x5f483d, 0, .9), "brick:arch": (0x84503f, 0, .9), P: (0x3a3731, 0, .6), "stucco:in": (0xb98a5a, 0, .8),
                         "gold": (0xd0a050, .2, .5), "wood": (0x7a4c2c, 0, .7), },
          [(1.9, 12.7, .6, 13.5)], 11.8)
h.keep = ("gold", "stucco:in", "brick:arch")
reg, low = setup(h)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
m, hr = X(6.85), 9.2
head = Y(3.85)
h.slab = None
low(B, head, "stucco:in", "wood")
core = h.plan.difference(h.strips(.42))
h.prism(B, core.intersection(reg(-9, m, -1, 9)), head, H - .3, "slate")
h.prism("brick:right", core.intersection(reg(m, 60, -1, 9)), head, hr - .3, "slate")
h.prism(B, core.intersection(reg(-60, 60, 9, 13)), head, 4.9, "slate")
h.prism(B, core.intersection(reg(-60, 60, 13, 60)), head, 10.5, "slate")
wl = [seg(X(a), X(a + 1.03), Y(y0), Y(y1), .1, 3) for y0, y1 in ((4.5, 6.5), (7.75, 9.45), (10.4, 12.1)) for a in (2.8, 5.03)]
wr = [s.box(X(a), Y(y0), X(a + 1.05), Y(y1)) for y0, y1 in ((4.35, 6.25), (7.55, 9.3)) for a in (7.98, 10.42)]
h.face(B, head, H, wl, s1=m)
h.face("brick:right", head, hr, wr, s0=m)
for w in wl + wr:
    x0, y0, x1, y1 = w.bounds
    wall = B if w in wl else "brick:right"
    f.relief("brick:arch", s.Polygon([(x0 - .03, y1 - .1), (x1 + .03, y1 - .1), (x1 + .16, y1 + .2), (x0 - .16, y1 + .2)]).difference(w), .01, .01, "none")
    h.win(w, wall, 3, 4, -.1, "sash")
    f.relief("sash", w.difference(w.buffer(-.1, join_style="mitre")), -.06, -.06, "none")
for y in (6.95, 9.9):
    f.box("brick:right", 0, m, Y(y) - .06, Y(y) + .04, 0, .05)
f.box("brick:right", m - .03, m + .03, head, hr, 0, .01, (0, 1, 4))
for s0, s1, y, c in ((0, m, H, B), (m, W, hr, "brick:right")):
    f.box("sash", s0, s1, y, y + .07, -.5, .05)
    rail(f, K, s0, s1, y + .05, y + .7, -.35, .7)
f.relief("slate", s.Point(X(2.35), Y(5.6)).buffer(.24, quad_segs=3), 0, .03)
c = X(9.45)
f.box("slate", c - .85, c + .85, hr - .3, hr + .75, -3.5, -1.2, (0,))
for k in (-.55, 0, .55):
    f.relief("glass", s.box(c + k - .24, hr + .1, c + k + .24, hr + .62), -1.18, -1.18, "none")
f.relief("sash", s.box(c - .85, hr, c + .85, hr + .72).difference(s.union_all([s.box(c + k - .24, hr + .1, c + k + .24, hr + .62) for k in (-.55, 0, .55)])), -1.2, -1.15, "none")
h.chimneys("brick:right", H)
# One dark pub front under both houses.
R = lambda a, b, y0, y1: s.box(X(a), Y(y0), X(b), Y(y1))
win = [R(2.35, 4.2, 1.25, 2.95), R(8.9, 10.3, 1.35, 2.9), R(10.6, 12.05, 1.35, 2.9)]
door, flat, two = R(4.55, 5.3, .6, 3.0), R(5.7, 6.5, .6, 3.05), R(7.05, 8.35, .6, 3.05)
h.face(P, DEEP, head, [*win, door, flat, two])
for w in win:
    h.win(w, P, 4, 3, -.12, P, P, glass="clear")
    x0, y0, x1, _ = w.bounds
    p = s.box(x0, .18, x1, y0 - .2)
    f.relief(P, p.difference(p.buffer(-.05, join_style="mitre")), 0, .03)
h.door(door, P, P, .3, -.35, True, P, "gold")
h.door(flat, P, P, .3, -.1, False, P, "gold")
x0, y0, x1, y1 = two.bounds
c = (x0 + x1) / 2
h.door(s.box(x0, y0, c, y1), P, P, .3, -.1, False, P, "gold")
h.door(s.box(c, y0, x1, y1), P, P, .3, -.1, False, P, "gold")
for a in (1.9, 4.28, 5.38, 6.58, 8.45, 12.2):
    f.box(P, X(a), X(a + .2), 0, Y(3.12), 0, .07, (0, 4))
    f.box(P, X(a) - .0, X(a + .22), Y(3.0), Y(3.15), .07, .11, (4,))
f.box(P, 0, W, Y(3.15), Y(3.75), -.05, .06)
f.cornice(P, 0, W, Y(3.72), Y(3.95), .14)
h.sign("PHO", X(4.1), X(5.6), Y(3.27), Y(3.62), .065, "gold", .2)
for p in (3.6, 5.1, 9.7, 11.3):
    h.lamp(p, 3.98)
    f.bump("gold", X(p), Y(3.86), .07, .15, .05, 4)
for a, b, n in ((2.4, 4.2, 1), (8.6, 12, 2)):
    for k in range(n):
        h.cafe(X(a) + (k + .5) * (X(b) - X(a)) / n, -1.0)
    h.lights(X(a), X(b), 2.1, -1.1, 2 * n, "gold")
h.goods(.6, W - .6, (1.5,), ("gold", "wood", "sash"), 9)
h.save()
