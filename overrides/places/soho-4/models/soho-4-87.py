from mod_r3 import *

B, P, C = "brick", "brick:white", "stone"
h = Mod("87", LAMP | {B: (0x6e666a, 0, .9), P: (0xcfccc4, 0, .9), C: (0xc4b9a8, 0, .85), "iron": (0x1f2023, .3, .5), "gold": (0xd0a640, .2, .5),
                      "red": (0x8a6a4c, 0, .7), "blue": (0x5f7a72, 0, .7)})
h.keep = ("gold", P, C)
f = h.use("a")
W = h.W
X = lambda p: (p - 5.1) * W / 18.6
a1, a2, a3 = X(9.7), X(15.05), X(21.0)
H1, H2, H3 = 10.6, 14.4, 14.2
white = h.wins([(X(a), X(b)) for a, b in ((5.7, 6.6), (6.95, 7.85), (8.2, 9.15))], ((4.5, 6.3), (7.6, 9.4)))
rows = ((4.6, 6.5), (8.0, 9.9), (11.2, 13.1))
d1 = h.wins([(X(10.5), X(11.8)), (X(12.65), X(14.0))], rows)
d2 = h.wins([(X(15.9), X(17.4)), (X(18.35), X(20.0))], rows)
G = dict(goods=("sash", "red", "blue"), floor="red")
s1 = h.shop("a", X(6.6), X(9.4), 2.7, "iron", cols=2, riser=.3, count=6, **G)
s2 = h.shop("a", X(10.0), X(11.9), 2.7, "iron", cols=3, door=(X(10.4), X(11.5)), count=4, **G)
s3 = h.shop("a", X(12.5), X(14.3), 2.75, C, cols=3, door=(X(12.75), X(14.05)), count=4, **G)
s4 = h.shop("a", X(15.15), X(19.6), 3.45, C, cols=3, riser=.2, trans=.6, count=8, **G)
s5 = h.shop("a", X(21.4), X(22.7), 3.0, P, cols=1, door=(X(21.5), X(22.6)), count=0, **G)
h.wall(P, 0, a1, DEEP, H1, white + [s1])
h.wall(B, a1, a2, DEEP, H2, d1 + [s2, s3])
h.wall(B, a2, a3, DEEP, H2, d2 + [s4])
h.wall(P, a3, W, DEEP, H3, [s5])
for w in white + d1 + d2:
    a, y0, b, y1 = w.bounds
    wall = P if w in white else B
    h.pane(w, wall, 1 if w in white else 2, 1, sash="iron", sill=None, d=-.34)
    f.box("iron", a, b, y1 - .25, y1 - .02, -.33, .03, (1, 4))
    f.box(C, a - .05, b + .05, y0 - .1, y0, 0, .07, (0, 3, 4, 5))
    h.quad("iron", a, b, y0 + .3, y0 + .34, .02)
for a, b, ys in ((X(5.7), a1 - .1, (6.95, 10.0)), (X(10.4), X(20), (10.45,))):
    for y in ys:
        h.quad("iron", a, b, y, y + .09, .01)
h.quad("iron", a2 - .05, a2 + .05, 3.9, H2, .01)
f.box("iron", a1, a3, H2, H2 + .1, -.5, .05)
f.box(C, 0, a1, H1, H1 + .08, -.5, .05)
# Shop fronts.
ring = lambda a, b, top, *w: s.box(a, 0, b, top).difference(s.union_all(w))
f.relief("iron", ring(.05, X(12.05), 3.75, s1, s2), .05, .05, "none")
f.relief(C, ring(X(12.05), a2 - .03, 3.75, s3), .06, .06, "none")
f.relief(C, ring(a2 + .03, a3, 3.75, s4), .06, .06, "none")
f.box(C, 0, a3, 3.75, 3.95, 0, .12)
for k in range(6):
    h.quad("iron", X(19.95), X(20.15), .8 + k * .4, 1.0 + k * .4, .07)
h.sign("ABERCROMBIE", X(10.0), X(11.95), 3.27, 3.5, .055, "sash", .17)
h.sign("& FITCH", X(10.3), X(11.6), 2.93, 3.16, .055, "sash", .17)
h.sign("KOOKAI", X(12.6), X(14.3), 3.05, 3.35, .065, "gold", .17)
# The narrow glass front.
p0, p1 = X(21.5), X(23.35)
for y0, y1 in ((4.1, 7.3), (7.5, 10.8), (11.0, 14.5)):
    f.box("iron", p0 - .1, p1 + .1, y0, y1, 0, .1 if y0 < 6 else .45)
    o = .11 if y0 < 6 else .46
    h.quad("glass", p0 + .02, p1 - .02, y0 + .12, y1 - .1, o)
f.box("iron", p0, p1, 3.1, 4.0, 0, .12)
h.sign("THIRTY SIX", p0 + .05, p1 - .05, 3.42, 3.66, .125, "sash", .17)
z = h.zone
h.finish([(z("a", a1, 60, 4, 60), 17.8, B, "slate"), (z("a", a1, a3, -1, 4), H2, B, "slate"), (z("a", a3, 60, -1, 4), H3, P, "slate"), (z("a", -9, a1, 4, 60), 12.0, B, "slate"), (None, H1, P, "slate")])
