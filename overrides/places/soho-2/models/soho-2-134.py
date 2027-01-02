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


import block
block.DEEP = D = -3
B, P, G, K = "brick", "stucco", "sash:green", "iron"
h = Block("134", BASE | {B: (0x9f8a68, 0, .9), P: (0xdcdcd8, 0, .8), G: (0x6a9482, 0, .6), "iron:shutter": (0x4b4d4f, .2, .6), "stone": (0xa9a59a, 0, .8),
                         "sash:orange": (0xb8502a, 0, .6), "stucco:grey": (0x8d8e8c, 0, .8), "brick:dark": (0x8a5a3c, 0, .9)},
          [(6, 26, 0, 7.8), (12, 36.64, 0, 8.6)], 8.7)
reg, low = setup(h)
core = h.plan.difference(h.strips(.42))
rear = reg(-60, 60, -1, 9.5, 1)
pod, bx = 3.4, 1.14
# Richmond Buildings: white garages below, wings of brick round a court above.
f, X, W = h.f, h.X, h.W
a1, a2, a3 = X(8.05), X(9.5), X(19.5)
h.prism(B, core.difference(reg(-60, 60, -1, 2.6, 1)), D, pod, "stone")
up = core.difference(rear)
h.prism(B, up.intersection(reg(-9, a1, 0, 7)), pod, 9.1, "slate")
h.prism(B, up.intersection(reg(a1, a2, 0, 5)), pod, 7.8, "stone")
h.prism(B, up.intersection(reg(a3, 60, 0, 7)), pod, 7.8, "stone")
h.prism(B, up.intersection(reg(a1, a3, 5, 14)), pod, 7.8, "stone")
h.prism(B, up.intersection(reg(-9, a1, 7, 22)), pod, 10.9, "slate")
h.prism(B, up.intersection(reg(a3, 60, 7, 22)), pod, 10.9, "slate")
h.prism(B, up.intersection(reg(a1, a3, 14, 22)), pod, 10.9, "slate")
h.prism(B, up.intersection(reg(-60, 60, 22, 40)), pod, 6.3, "slate")
R = lambda a, b, y0, y1: s.box(h.X(a), y0, h.X(b), y1)
gar = [R(7, 8.25, 0, 2.5), R(8.8, 10.3, 0, 2.5), R(19.4, 21.4, 0, 2.5), R(22.6, 24.4, 0, 2.5)]
gate = [R(10.7, 11.35, 0, 2.6), R(16.4, 17.2, 0, 2.6)]
leaf = R(17.8, 18.6, 0, 2.4)
c, r = X(13.75), 1.8
arch = s.Polygon([(c + r * np.cos(t), .45 + r * np.sin(t)) for t in np.linspace(0, np.pi, 11)])
h.face(P, D, pod, [*gar, *gate, leaf, arch])
for w in gar:
    shutter(h, w, P, "iron:shutter", K, -.3, .4)
for w in gate:
    shutter(h, w, P, K, None, -.3)
    rail(f, "iron:shutter", w.bounds[0], w.bounds[2], 0, 2.6, -.2, .1)
h.door(leaf, P, "stucco:grey", .25, frame=P)
f.reveal(P, arch, -.15, 0)
f.relief("stucco:grey", arch, -.15, -.15, "none")
ring = s.Polygon([(c + (r + .25) * np.cos(t), .45 + (r + .25) * np.sin(t)) for t in np.linspace(0, np.pi, 11)]).difference(arch)
f.relief(P, ring, 0, .06)
f.box(P, X(11.5), X(16.3), 0, .4, 0, .07)
f.box(P, 0, W, pod - .25, pod, 0, .13)
for a, b in ((6.1, 6.95), (8.3, 8.75), (17.25, 17.75), (18.7, 19.3), (21.5, 22.5)):
    f.box(P, X(a), X(b), 0, 2.6, 0, .05)
    for y in (.85, 1.7):
        f.box("stucco:grey", X(a), X(b), y, y + .03, .05, .055, (0, 1, 3, 4, 5))
wl = [R(6.5, 7.2, 4.0, 5.2), R(6.5, 7.2, 6.0, 7.0), R(6.5, 7.2, 7.75, 8.6)]
wm = [R(8.2, 9.0, 4.2, 5.3), R(8.2, 9.0, 6.0, 7.0)]
wr = [R(20.9, 22, 4.2, 5.3), R(23.4, 25.2, 3.5, 5.3), R(20.9, 22, 6.2, 7.4), R(23.4, 25.2, 6.2, 7.4)]
h.face(B, pod, 9.1, wl, s1=a1)
h.face(B, pod, 7.8, wm, s0=a1, s1=a2)
h.face(B, pod, 7.8, wr, s0=a3)
for w in wl + wm + wr:
    h.win(w, B, 2, 1, sill="stone", wood=G)
    x0, _, x1, y1 = w.bounds
    f.relief("brick:dark", s.box(x0 - .08, y1, x1 + .08, y1 + .2), .01, .01, "none")
f.box("slate", -.1, a1 + .4, 9.1, 9.25, -6, .5)
for x0, x1 in ((a1, a2), (a3, W)):
    f.box("stone", x0, x1, 7.8, 7.92, -.5, .06)
    rail(f, K, x0, x1, 7.9, 8.7, -.3, .35)
# Two balconies over the street, held inside the 0.15 m line.
for x0, x1 in ((0, X(7.9)), (X(23.2), W)):
    rail(f, K, x0, x1, pod, pod + 1.0, .11, .2)
# The court behind its railing.
rail(f, K, a2, a3, pod, pod + 1.35, -.25, .24)
for a, b in ((9.5, 10.9), (17.4, 19.5)):
    f.box(B, X(a), X(b), pod, pod + .8, -.3, 0)
back = -4.87
for c in (11.0, 12.4, 15.0, 16.9):
    for y in (4.1, 6.0):
        w = s.box(X(c) - .5, y, X(c) + .5, y + 1.05)
        f.relief("glass", w, back, back, "none")
        f.relief(G, w.difference(w.buffer(-.07, join_style="mitre")), back, back + .04, "none")
        f.box(G, X(c) - .03, X(c) + .03, y, y + 1.05, back, back + .03, (0, 1, 3, 4, 5))
rail(f, K, a2, a3, 7.8, 8.6, back - .2, .4)
# St Anne's Court: homes over a dark open ground floor.
h.use(1)
f, X, W = h.f, h.X, h.W
e, t1, low_ = X(14.3), 10.7, 3.1
h.prism(B, core.intersection(rear).difference(reg(-9, e, -1, 2, 1)), pod, t1, "slate")
f.box(P, 0, W, low_, pod, -2.7, .1)
f.box("stone", 0, W, D, -bx + .04, -2.6, 0, (0,))
for a, b in ((0, .3), (W - .3, W)):
    f.box(B, a, b, -bx, low_, -2.5, 0)
f.box(K, .3, W - .3, -bx, low_, -2.5, -2.44, (0, 1, 3, 4, 5))
for k in range(8):
    x0 = .8 + k * 2.95
    w = s.box(x0, -.2, x0 + 2.5, 2.3)
    f.relief("glass", w, -2.42, -2.42, "none")
    f.box(K, x0 + 1.22, x0 + 1.28, -.2, 2.3, -2.42, -2.38, (0, 1, 3, 4, 5))
for k in range(4):
    f.box("sash:orange", .4, e, -bx + k * .2, -bx + k * .2 + .15, -2.3, -1.2 - k * .25, (0, 4))
f.box("sash:orange", X(17), W - .5, -bx, -bx + .2, -1.3, -.7, (0,))
for y in (-.45, -.1):
    f.box("sash:orange", X(15.3), W - .5, y, y + .05, -.75, -.7)
for k in range(10):
    x0 = X(15.3) + k * (W - .6 - X(15.3)) / 9
    f.box("sash:orange", x0, x0 + .05, -bx, -.1, -.75, -.7, (0, 1))
R = lambda a, b, y0, y1: s.box(h.X(a), y0, h.X(b), y1)
win = [R(15.7, 16.6, 4.4, 5.6), R(15.7, 16.6, 6.9, 8.0), R(18.1, 19.0, 6.9, 8.0), R(22.5, 23.6, 4.4, 5.6), R(22.5, 23.6, 6.9, 8.0),
       R(24.7, 25.9, 6.9, 8.0), R(25.1, 27.9, 4.4, 5.6)]
tall = [R(18.2, 19.3, 3.6, 5.6), R(20.2, 21.4, 6.0, 8.0)]
attic = [R(a, a + 1.25, 9.25, 9.95) for a in (15.6, 18, 20, 22.4, 24.6)]
h.face(B, pod, t1, win + tall + attic, s0=e)
for w in win + tall + attic:
    h.win(w, B, 2, 1, wood=G)
for w in win + tall:
    x0, _, x1, y1 = w.bounds
    f.relief("brick:dark", s.box(x0 - .08, y1, x1 + .08, y1 + .2), .01, .01, "none")
for w in tall:
    x0, y0, x1, y1 = w.bounds
    rail(f, K, x0 - .3, x1 + .3, y0 - .1, y0 + 1.0, .12, .12)
    f.box(P, x0 - .3, x1 + .3, y1 + .2, y1 + .3, 0, .4)
for y in (8.5, 9.0):
    f.box("brick:dark", e, W, y, y + .12, 0, .06)
f.box(P, 0, W + .1, t1, t1 + .1, -2, .7)
f.box("slate", 0, W + .1, t1 + .1, t1 + .3, -2, .75)
q = f.at
f.m.hexa("slate", [q(0, t1 + .3, .7), q(W, t1 + .3, .7), q(W, t1 + .3, -9), q(0, t1 + .3, -9), q(3, 13.9, -4), q(W - 3, 13.9, -4), q(W - 3, 13.9, -5.4), q(3, 13.9, -5.4)])
for y in (5.9, 8.4):
    f.box(P, 0, e, y - .2, y, -1.9, 0)
for y in (pod, 5.9, 8.4):
    rail(f, K, 0, e, y, y + 1, -.05, .14)
    w = s.box(.5, y + .1, 1.9, y + 1.9)
    f.relief("glass", w, -1.87, -1.87, "none")
    f.surround(G, w, .06, -1.88, -1.84, False)
f.beam(K, (e + .6, pod), (e + .6, t1), .1, .1, .06)
h.save()
