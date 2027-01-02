from mod_r3 import *

P, B, C = "stucco", "brick", "stone"
h = Mod("102", LAMP | GREEN | {P: (0xd3d6d6, 0, .8), B: (0x7d685a, 0, .9), C: (0x9a948a, 0, .85), "iron": (0x25292f, .3, .5), "navy": (0x22304a, 0, .6),
                               "red": (0xc22a26, 0, .5), "in": (0xe6cf9c, 0, .9)})
h.keep = ("red", "navy", "in")
f = h.use("a")
W = h.W
X = lambda p: p - 3.1
m, H, HB = X(20.1), 15.7, 14.8
wh = [(X(a), X(b)) for a, b in ((3.4, 5.5), (5.9, 8.15), (8.5, 10.75), (11.1, 13.35), (13.7, 15.95), (16.4, 19.35))]
up = h.wins(wh, ((5.0, 7.0), (8.5, 10.5), (11.9, 13.9)))
br = h.wins(((X(20.8), X(22.4)), (X(23.9), X(26.2)), (X(27.7), X(30.1))), ((5.0, 7.1), (8.4, 10.6), (11.8, 13.7)))
G = dict(goods=("sash", "green:light", C, "iron"), floor=C)
s1 = h.shop("a", X(3.5), X(5.4), 3.1, C, "sash", 1, riser=.4, count=4, **G)
s2 = h.shop("a", X(6.1), X(10.5), 3.1, C, "iron", 4, (X(8.5), X(10.4)), count=5, **G)
s3 = h.shop("a", X(11.5), X(15.8), 3.1, C, "sash", 2, riser=.5, count=7, **G)
s4 = h.shop("a", X(16.4), X(19.3), 3.1, C, "sash", 1, riser=.45, count=5, **G)
G["inner"] = "sash"
s5 = h.shop("a", X(20.6), X(22.3), 3.1, "navy", "iron", 1, riser=.25, count=3, **G)
s6 = h.shop("a", X(23.3), X(25.5), 3.1, "navy", "iron", 2, (X(23.9), X(25.1)), count=3, **G)
s7 = h.shop("a", X(26.4), X(30.3), 3.1, "navy", "iron", 2, riser=.25, count=6, **G)
h.wall(P, 0, m, 4.75, H, up)
h.wall(C, 0, m, DEEP, 4.75, [s1, s2, s3, s4])
h.wall(B, m, W, 4.6, HB, br)
h.wall("navy", m, W, DEEP, 4.6, [s5, s6, s7])
for w in up:
    a, y0, b, y1 = w.bounds
    h.cheeks(P, w, -.38)
    h.quad("iron", a, b, y0, y1, -.37)
    n = 3 if b - a > 2.5 else 2
    for k in range(n):
        p = a + .1 + k * (b - a - .15) / n
        h.quad("glass", p, p + (b - a - .15) / n - .06, y0 + .08, y1 - .5, -.34)
        h.quad("glass", p, p + (b - a - .15) / n - .06, y1 - .44, y1 - .06, -.34)
    f.box("iron", a, b, y0 - .07, y0, -.05, .05, (0, 3, 4, 5))
for w in br:
    a, y0, b, y1 = w.bounds
    top = y0 > 11
    h.pane(w, B, 2 if a < 20 else 3, 2, sash="iron", sill=None if a > 20 else "sash", d=-.2)
    if a > 20 and y0 > 8:
        f.box("sash", a, b, y0 - 1.25, y0, 0, .03)
a, b = X(23.9), X(26.2)
f.relief("sash", s.box(a - .05, 11.8, b + .05, 14.0).difference(s.box(a, 11.8, b, 13.7)), .03, .03, "none")
f.box("iron", 0, m, 4.7, 4.82, 0, .1)
f.box("iron", 0, m, H, H + .1, -.5, .06)
f.box(B, m, W, HB, HB + .1, -.5, .05)
f.box(P, m - .7, m, H, H + 1.0, -2.2, -.3, (0,))
f.box("sash", X(10.6), X(11.4), 0, .9, 0, .05), f.box("sash", X(15.85), X(16.35), 0, .9, 0, .05)
f.box("iron", X(7.3), X(9.1), 3.65, 4.05, 0, .1)
x = X(25.6)
f.box("red", x - .85, x + .85, 3.45, 4.1, 0, .12)
h.sign("LEVI'S", x - .7, x + .7, 3.6, 3.95, .125, "sash", .2)
h.greens(m, W, 4.35, 5.35)
z = h.zone
h.finish([(z("a", -9, m, -1, 9), H - .2, P, "slate"), (z("a", m, 60, -1, 9), HB - .2, B, "slate"), (None, 8.4, B, "slate")])
