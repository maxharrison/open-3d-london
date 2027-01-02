from mod_r3 import *

B, C = "brick", "stone"
h = Mod("76", LAMP | GREEN | {B: (0x74483e, 0, .9), C: (0xc4b6aa, 0, .85), "iron": (0x25272b, .3, .5), "gold": (0xf0dc78, 0, .5), "in": (0xd8c9a8, 0, .9)})
h.keep = ("gold", "in")
f = h.use("a")
W = h.W
X = lambda p: (p - 6.5) * W / (26.5 - 6.5)
m, E = X(12.7), 18.6
L = [(X(7.85), X(8.6)), (X(9.4), X(10.2)), (X(11.05), X(11.8))]
R = [(X(a), X(b)) for a, b in ((13.75, 14.5), (15.4, 16.2), (17.1, 17.9), (19.4, 20.25), (21.0, 21.85), (22.95, 23.75), (24.6, 25.4))]
rows = [(4.75, 7.05), (8.3, 10.3), (11.6, 13.5), (14.9, 16.4)]
up = h.wins(L, rows + [(17.5, 18.7)])
main = h.wins(R, rows)
sh = [(.5, 7.4, 4, None), (8.1, 11.6, 3, (9.2, 10.8)), (12.0, 16.0, 3, (14.0, 15.6)), (16.5, 21.0, 3, (19.2, 20.8)), (21.4, 24.4, 2, None)]
sh = [h.shop("a", a, b, 2.45 if 11.8 < a < 20 else 3.1, "iron", cols=c, door=d, count=n, goods=("gold", "green:light", "sash"), floor="iron") for (a, b, c, d), n in zip(sh, (8, 4, 5, 5, 4))]
h.wall(B, 0, m, DEEP, 20, up + sh[:1])
h.wall(B, m, W, DEEP, E, main + sh[1:])
for w in up + main:
    a, y0, b, y1 = w.bounds
    h.pane(w, C, 2, 1, sash="iron", sill=None, edge=.05)
    f.relief(C, s.box(a - .26, y0 - .2, b + .26, y1 + .3).difference(w), .05, .05, "none")
    if y0 < 9:
        for p in (a - .36, b + .26):
            h.quad(C, p, p + .1, y0 - .2, y0 + .6, .05)
f.box(C, 0, W, 14.35, 14.65, 0, .06)
f.box(C, 0, W, 4.3, 4.6, 0, .1)
f.box("iron", m, W, E - .25, E, 0, .3)
for a, b in ((X(13.8), X(18)), (X(19.3), X(21.8)), (X(22.5), X(25))):
    f.box("slate", a, b, E - .3, E + .6, -2, -.6)
h.quad("iron", m - .08, m + .08, 4.6, E, .04)
# The slanted gable over the left corner.
h.quad(C, .3, m - .2, 19.3, 19.55, .05)
f.m.hexa(B, [f.at(0, 20, 0), f.at(m, 20, 0), f.at(m, 20, -8), f.at(2.1, 20, -8), f.at(0, 22.6, 0), f.at(m, 20.5, 0), f.at(m, 20.5, -8), f.at(2.1, 22.6, -8)], (0, 1))
f.m.hexa(C, [f.at(-.05, 22.35, .06), f.at(m, 20.25, .06), f.at(m, 20.25, -.3), f.at(-.05, 22.35, -.3), f.at(-.05, 22.65, .06), f.at(m, 20.55, .06), f.at(m, 20.55, -.3), f.at(-.05, 22.65, -.3)], (0,))
f.m.hexa("slate", [f.at(0, 22.6, -.3), f.at(m, 20.5, -.3), f.at(m, 20.5, -8), f.at(2.1, 22.6, -8), f.at(0, 22.66, -.3), f.at(m, 20.56, -.3), f.at(m, 20.56, -8), f.at(2.1, 22.66, -8)], (0,))
h.quad("iron", 0, W, 3.1, 3.5, .03)
for a, b in ((12.3, 15.8), (16.8, 20.3)):
    f.box("iron", a, b, 2.45, 3.25, 0, .1)
    h.sign("JOE & THE JUICE", a + .15, b - .15, 2.66, 3.06, .105, "gold", .15)
h.quad("green", 0, W, 3.5, 4.2, .05)
h.greens(0, W, 3.35, 4.5)
z = h.zone
h.finish([(z("a", m, 60, 11, 60), 22.9, B, "slate"), (z("a", -9, m, -1, 12), 20, B, "slate"), (z("a", -9, 60, 11, 60), 20, B, "slate"), (None, E, B, "slate")])
