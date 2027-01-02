from mod_r3 import *

C, T = "stone", "tile"
h = Mod("78", LAMP | {C: (0xc3b8aa, 0, .85), T: (0x4a5a70, 0, .6), "iron": (0x25272b, .3, .5), "red": (0xb8502e, 0, .6), "blue": (0x3f5f9a, 0, .6),
                      "green:light": (0x4a6138, 0, .9), "wood": (0xb08a50, 0, .7)})
h.keep = ("red", "green:light", "lamp")
f = h.use("a")
W, H = h.W, 17.8
X = lambda p: (p - .9) * W / 42.6
bays = [(X(a), X(b)) for a, b in ((1.7, 5.0), (5.9, 9.8), (12.1, 16.7), (18.0, 22.9), (30.6, 37.2), (38.8, 43.1))]
bal = (X(24.1), X(29.2))
rows = ((5.5, 8.7), (9.5, 12.7), (13.5, 16.7))
up = h.wins(bays, rows)
deep = h.wins([bal], rows)
ent = s.box(X(24.3), 0, X(29.1), 4.6)
sh = [(X(2.6), X(5.1), None), (X(6.8), X(10), None), (X(13), X(16.8), None), (X(18), X(23.4), (X(21), X(22.8))), (X(29.3), X(33.6), None), (X(34.6), X(37.3), None), (X(39), X(43.2), (X(40.2), X(41.9)))]
inn = ("wood", "wood", "wood", "iron", "in", "in", "in")
sh = [h.shop("a", a, b, 4.4, C, cols=2, door=d, inner=i, riser=.55, count=n, goods=("red", "sash", "iron", "wood")) for (a, b, d), i, n in zip(sh, inn, (4, 4, 5, 6, 7, 4, 6))]
h.wall(C, 0, W, DEEP, H, up + deep + [ent] + sh)
# Deep frames: the glass fills the right part, and a dark fin hangs below the head.
for w in up:
    a, y0, b, y1 = w.bounds
    h.cheeks(C, w, -.38)
    e = a + (b - a) * (.24 if a < 25 else .12)
    h.quad(C, a, e, y0, y1, -.37)
    h.quad("iron", e, b, y0, y1, -.37)
    m = (e + b) / 2
    for p, q in ((e + .06, m - .03), (m + .03, b - .06)):
        h.quad("glass", p, q, y0 + .08, y1 - .45, -.34)
    f.box("iron", a, b + .0, y1 - .42, y1 - .3, -.37, .32, (4,))
    f.box("iron", a, b, y0 - .06, y0, -.1, .04, (0, 3, 4, 5))
a, b = bal
for w in deep:
    _, y0, _, y1 = w.bounds
    h.dark(w, "iron", "iron", d=-.39)
    for k in range(3):
        h.quad("glass", a + .15 + k * (b - a - .2) / 3, a + .05 + (k + 1) * (b - a - .2) / 3, y0 + .1, y1 - .6, -.36)
    f.box(T, a, b, y0 - .45, y0, -.3, .12 if y0 < 6.5 else .55, (4,))
    o = .1 if y0 < 6.5 else .5
    h.quad("clear", a, b, y0, y0 + 1.1, o)
    f.box("iron", a, b, y0 + 1.1, y0 + 1.15, o - .04, o, (0, 3, 4, 5))
    if y0 > 9:
        for p, q in ((a + .2, a + 1.6), (b - 2.1, b - .2)):
            x = np.linspace(p, q, 7)
            top = [(c, y0 + .8 + .55 * ((k * 5 + 2) % 7) / 7) for k, c in enumerate(x)]
            f.relief("green:light", s.Polygon([(p, y0 + .1), *top, (q, y0 + .1)]), o - .2, o - .2, "none")
for (p, _), (_, q) in ((sh[0].bounds[::2],) * 2, (sh[1].bounds[::2],) * 2, (sh[2].bounds[::2],) * 2, (sh[3].bounds[::2],) * 2, (sh[4].bounds[::2], sh[5].bounds[::2]), (sh[6].bounds[::2],) * 2):
    f.box(T, p - .2, q + .1, 4.4, 4.95, 0, .06)
for w in sh[:3]:
    h.quad("wood", w.bounds[0] + .1, w.bounds[2] - .1, 3.2, 4.3, -.3)
h.dark(ent, "iron", d=-.36)
h.quad("lamp", X(25), X(25.1), .1, 3.9, -.32), h.quad("glass", X(25.3), X(27.6), .1, 2.9, -.33), h.quad("glass", X(25.3), X(27.6), 3.05, 3.9, -.33)
h.quad("sash", X(26.45), X(26.5), .7, 1.9, -.3)
f.box("iron", X(23.9), X(29.8), 4.75, 5.45, 0, .14)
h.sign("57", X(24.0), X(24.9), 4.85, 5.35, .145, "sash", .15)
h.quad("iron", X(10.95), X(11.15), 0, H, .05)
# The board of the shop at the right, to be read from both sides.
x = X(37.9)
f.box("iron", x - .09, x + .09, 6.05, 6.7, 0, 1.5)
for k in (-1, 1):
    p = lambda d: f.a + f.along * (x + k * .09) + f.out * d
    a, b = (p(0), p(1.5)) if k < 0 else (p(1.5), p(0))
    g = Front(h.m, a, b, inside=f.a + f.along * x + f.out * .7)
    old, h.f = h.f, g
    h.sign("END.", .15, 1.35, 6.19, 6.56, .005, "sash", .2)
    h.f = old
f.box(C, 0, W, H, H + .06, -.5, .04)
z = h.zone
h.finish([(z("a", -9, 60, 2, 14.5), 34.3, C, "slate"), (None, 14.0, C, "slate"), ][:1] + [(z("a", -9, 60, -1, 2), H - .1, C, "slate"), (None, 14.0, C, "slate")])
