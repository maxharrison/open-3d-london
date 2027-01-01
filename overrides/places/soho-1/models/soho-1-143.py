from more_r3 import *

B, C, D = "brick", "stucco", "sash:black"
h = K("143", BASE | {B: (0x8a4736, 0, .9), C: (0xddd8cc, 0, .85), D: (0x1d1e20, 0, .5), "gold": (0xe0b04c, .2, .4), "green": (0x56743c, 0, .8),
                     "lamp": (0xffc870, 0, .4), "wood": (0x6a3a30, 0, .7)}, [(150, 688, 850, 190)], 13.5)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head, top = Y(662), Y(590)
h.body(B, head)
mid, french = h.rect(376, 430, 283, 360), h.rect(380, 438, 458, 588)
h.face(B, top, H, [mid, french])
h.win(mid, C, 2, 2)
h.win(french, C, 2, 3, sill=None)
f.surround(C, mid, .12, 0, .06, False)
f.surround(C, french, .1, 0, .06, False)
# The arch with red and white blocks over the French window.
c, y = X(408), Y(443)
f.box(C, c - .95, c + .95, y - .16, y, 0, .12, (4,))
f.relief(C, s.Polygon(ell(c, .68, y, .68, 8)), .02, .02, "none")
for p, q, r in ((-.3, .2, .2), (0, .36, .22), (.3, .2, .2)):
    f.bump(D, c + p, y + q, r, .02, .06, 5)
h.ring(C, c, .68, y, .68, .3, .1, 10)
t = np.linspace(np.pi, 0, 12)
for k in range(1, 11, 2):
    f.relief(B, s.Polygon([(c + r * np.cos(q), y + r * np.sin(q)) for r, q in ((.69, t[k]), (.97, t[k]), (.97, t[k + 1]), (.69, t[k + 1]))]), .11, .11, "none")
h.keystone(C, c, y + .7, y + 1.15, .22, .15)
f.cornice(C, c - .95, c + .95, mid.bounds[3] + .25, mid.bounds[3] + .55, .28)
f.gable(C, c - .6, c + .6, mid.bounds[3] + .55, .55, 0, .14)
f.box(C, c - .09, c + .09, mid.bounds[3] + .95, H, 0, .1, (4,))
for a, b in ((326, 345), (456, 474)):
    f.box(C, X(a), X(b), top, H + .1, 0, .1, (0, 4))
    f.box(C, X(a) - .06, X(b) + .06, Y(258), Y(248), 0, .16, (4,))
for p in (155, 486, 672):
    f.box("iron", X(p) - .05, X(p) + .05, top, Y(262), 0, .12, (0, 4))
    f.box("iron", X(p) - .14, X(p) + .14, Y(262), Y(240), 0, .2, (4,))
f.box(C, 0, W, H - .1, H + .06, -.45, .12)
# The same tall bay and twin gable at both ends.
for x0, x1, g0, g1 in ((X(178), X(316), 0, X(338)), (X(503), X(662), X(478), W)):
    D1 = .22
    h.bay(C, x0, x1, .85, D1, top, Y(414), [(Y(586), Y(478)), (Y(470), Y(424))], 2, 1, .17)
    f2 = h.f
    h.bayslab(C, x0, x1, .85, D1, Y(478), Y(470), .03)
    h.bayslab(C, x0, x1, .85, D1, Y(414), Y(400), .12)
    h.bayslab("stone", x0, x1, .85, D1, Y(400), Y(391), .25)
    h.bay(C, x0, x1, .85, D1 + .1, Y(391), Y(222), [(Y(337), Y(254))], 2, 2, .17)
    h.bayslab("stone", x0, x1, .85, D1 + .1, Y(349), Y(341), .07)
    m = (x0 + x1) / 2
    for k in (-.55, .55):
        f.bump(C, m + k, Y(369), .26, D1 + .1, .09, 6)
    f.bump("slate", m, Y(369), .2, D1 + .1, .1, 6)
    for x in (x0 + .85, x1 - .85):
        f.box(C, x - .09, x + .09, top, Y(478), D1 - .05, D1 + .04, (0, 1, 4))
    h.bayslab(C, x0, x1, .85, D1 + .1, Y(222), Y(205), .2)
    h.bayslab("slate", x0 + .3, x1 - .3, .7, D1, Y(205), Y(190), 0)
    # Gables.
    w = (g1 - g0) / 2
    wins = [s.box(g0 + w * (k + .5) - .3, H + .12, g0 + w * (k + .5) + .3, H + 1.2) for k in (0, 1)]
    shape = s.union_all([s.box(g0, H, g1, H + 1.45)] + [s.Polygon([(g0 + w * (k + .5) - .62, H + 1.4), (g0 + w * (k + .5) - .62, H + 2.0), (g0 + w * (k + .5), H + 2.6),
                                                                     (g0 + w * (k + .5) + .62, H + 2.0), (g0 + w * (k + .5) + .62, H + 1.4)]) for k in (0, 1)])
    f.relief(B, shape.difference(s.union_all(wins)), -.45, 0)
    f.relief(C, shape.difference(shape.buffer(-.11, join_style="mitre")).difference(s.box(-1, 0, 99, H + .2)), 0, .07)
    f.box(B, g0 + .05, g1 - .05, H - .3, H + 1.3, -3.2, -.44, (0, 2))
    for v in wins:
        h.win(v, C, 1, 2, -.12, None)
        f.surround(C, v, .1, 0, .06, False)
        e = (v.bounds[0] + v.bounds[2]) / 2
        f.box(C, e - .36, e + .36, H + 1.5, H + 1.95, 0, .08, (4,))
f.dormer(C, c, .8, H - .3, H + .75, -3, -1.0, "slate", "flat", cols=3, rows=1)
f.box(B, X(338), X(362), H - .3, H + 2.0, -1.6, -.9)
# The black board. A van hides most of the front below it, but shows dark openings between the piers, so the windows there are a guess.
wins = [h.rect(a, b, 695, 785) for a, b in ((212, 358), (394, 474), (505, 655))]
h.face(C, DEEP, top, wins)
for win in wins:
    h.win(win, C, 3, 1, -.15, None, D, False, "clear")
    f.box(D, win.bounds[0] - .1, win.bounds[2] + .1, .25, h.Y(788), 0, .05, (4,))
f.box(D, 0, W, head + .05, top - .1, 0, .12, (4,))
f.cornice(D, 0, W, top - .16, top + .05, .26, ends=False)
h.sign("COMPTONS", X(322), X(540), Y(636), Y(606), .12, "gold", .18)
for a, b in ((180, 205), (366, 386), (480, 498), (664, 688)):
    f.box(C, X(a), min(X(b), W), 0, head + .05, 0, .09, (4,))
for k in range(7):
    q = X(314 + k * 35)
    f.lathe("gold", q, .2, [(.1, top + .02), (.03, top + .2)], 4)
for p in (290, 375, 435, 505, 675):
    for k in (-.25, .1):
        f.bump("green", X(p) + k, top + .14, .2, .05, .16, 4)
h.cafe(X(575), -.9)
h.cafe(X(630), -.9)
h.goods(X(500), W - .8, (1.6, 2.1), ("gold", "green", "wood"), 6)
h.lights(X(520), W - .5, 2.5, -1.0, 3)
h.save()
