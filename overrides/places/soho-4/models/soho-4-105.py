from mod_r3 import *

B, C = "brick", "stone"
G1, G2, G3 = "sash", "blue", "slate"
h = Mod("105", LAMP | GREEN | {B: (0x5e4c44, 0, .9), C: (0xb4b2b0, 0, .85), "iron": (0x1f2224, .3, .5), G2: (0x7d9aa6, 0, .7), G3: (0x5b666d, .1, .7), "red": (0xd0302a, 0, .5)})
h.keep = ("green:light", "in", "red", G2, G3)
f = h.use("a")
W = h.W
X = lambda p: p - 1.75
H = 13.4
bays = [(X(a), X(b)) for a, b in ((2.7, 5.0), (6.2, 8.6), (9.7, 12.3), (13.35, 16.0), (17.0, 19.3))]
up = h.wins(bays, ((5.7, 7.9), (9.2, 11.7)))
k1, k2, top = X(5.75), X(12.85), 5.0
s1 = h.shop("a", .25, X(4.9), 3.75, G1, C, 2, (.55, 2.1), trans=.5, riser=.25, count=4, goods=("iron", "red", "blue"))
s2 = h.shop("a", X(5.95), X(12.3), 3.9, G2, "iron", 4, (X(8.1), X(10.1)), trans=.0, riser=.2, count=7, goods=("sash", "blue", "green:light"))
s3 = h.shop("a", X(13.5), X(19.9), 3.9, "red", "iron", 4, (X(15.3), X(17.9)), riser=.2, count=7, goods=("sash", "red", "slate"))
h.wall(B, 0, W, top, H - 1.6, up)
h.wall(G1, 0, k1, DEEP, top, [s1])
h.wall(G2, k1, k2, DEEP, top, [s2])
h.wall(G3, k2, W, DEEP, top, [s3])
for w in up:
    a, y0, b, y1 = w.bounds
    h.pane(w, "sash", 3, 2, split=.7, sill=None, bar=.07, edge=.09, d=-.2)
for a, b in bays:
    f.relief(C, s.box(a - .1, 7.9, b + .1, 9.2).difference(s.box(a + .25, 8.15, b - .25, 8.9)), .05, .05, "none")
    f.relief("iron", s.box(a + .25, 8.15, b - .25, 8.9), .01, .01, "none")
    h.quad(C, a + .3, b - .3, 8.2, 8.85, .02)
    f.box("sash", a - .1, b + .1, 9.1, 9.22, 0, .12)
h.wall(C, 0, W, H - 1.6, H, [], .06)
for a, b in bays:
    f.box(C, a - .1, b + .1, H - .95, H - .85, .06, .1)
for q in (X(5.6), X(9.15), X(12.85), X(16.5), X(20.2)):
    f.bump(C, q, H - 1.1, .3, .06, .12, 4)
    f.box(C, q - .5, q + .5, H - 1.75, H - 1.55, 0, .14)
f.box(C, 0, W, H - .5, H - .3, -.1, .3)
f.box(C, 0, W, H - .3, H, -.45, .5)
at = h.sub("a", 2)
h.f = at
for a, b in bays:
    h.pane(s.box(a, 14.0, b, 15.3), B, 3, 1, flush=True, sill=None)
at.box(C, 0, W, 15.5, 15.8, -.2, .15)
h.f = f
f.box("sash", 0, k1, 3.95, 4.05, 0, .08)
f.relief("red", s.box(X(13.3), 0, X(20.1), 4.1).difference(s3), .04, .04, "none")
f.box(G3, k2, W, 4.75, 5.05, 0, .13)
h.quad(G1, X(7.5), X(12), 4.15, 4.7, .03) if 0 else None
h.sign("MISSOMA", X(7.6), X(11.2), 4.2, 4.6, .02, "iron", .18)
f.box("iron", X(15.0), X(18.0), 3.2, 3.8, -.14, -.04)
h.sign("G-SHOCK", X(15.3), X(17.7), 3.33, 3.68, -.035, "red", .2)
h.quad("green", 0, W, 5.1, 5.9, .05)
h.greens(0, W, 4.95, 6.3)
z = h.zone
h.finish([(z("a", -9, 60, 2, 9), 15.7, B, "slate"), (z("a", -9, 60, -1, 2), H - .1, B, "slate"), (None, 9.9, B, "slate")])
