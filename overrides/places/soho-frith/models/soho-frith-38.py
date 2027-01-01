from block_high2 import *

B, C, IN = "brick", "stone:trim", "stucco:in"
U, D, G = "sash:blue", "sash:dark", "sash:grey"
h = Block("38", BASE | {B: (0x854635, 0, .9), C: (0xd0b070, 0, .8), IN: (0xe6d4ae, 0, .8), U: (0x2250b0, 0, .5),
                        D: (0x18181a, 0, .5), G: (0x5c6064, 0, .7), "wood": (0x7a5030, 0, .7), "gold": (0xcfae5c, .3, .4),
                        "red": (0xb03828, 0, .6), "lamp": (0xffd080, 0, .4)}, [(152, 808, 930, 185)], H=13.4)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(716)
h.body(B, head, inner=IN, floor="wood", cap=0)
top = h.wins([(224, 281), (320, 378), (460, 509), (523, 572), (643, 690), (706, 753)], 252, 333)
mid = h.wins([(219, 277), (315, 372), (455, 505), (518, 568), (637, 685), (700, 748)], 416, 507)
low = h.wins([(215, 270), (310, 367), (446, 496), (515, 564), (630, 676), (697, 743)], 585, 688)
cs = s.box(X(182), .35, X(397), Y(792))
pz = s.box(X(556), .35, X(792), Y(806))
door = s.box(X(424), .05, X(505), Y(760))
h.face(B, DEEP, H, top + mid + low + [cs, pz, door])
h.glaze(top + mid + low, B, 2, 2, sill=None)
for row in (top, mid, low):
    for w in row:
        x0, y0, x1, y1 = w.bounds
        f.box(C, x0 - .08, x1 + .08, y1, y1 + .3, 0, .04, (4,))
        f.box(B, x0 - .08, x1 + .08, y0 - .12, y0, 0, .08, (4,))
for py, m, o in ((193, C, .14), (215, B, .08), (330, C, .08), (348, C, .05), (382, C, .1), (510, B, .1), (548, C, .09)):
    h.band(m, py, .13, o)
f.box(C, 0, W, Y(210), Y(200), 0, .07, (4,))
for a, b in ((162, 182), (420, 440), (790, 806)):
    f.box(B, X(a), X(b), Y(690), H, 0, .06, (4,))
    for py in (560, 440, 250):
        f.box(B, X(a) - .03, X(b) + .03, Y(py), Y(py - 12), 0, .09, (4,))
# Carved bands over the first floor.
for a in (245, 340, 478, 545, 665, 728):
    f.gable(C, X(a - 28), X(a + 28), Y(546), .16, 0, .07, True)
    pass
h.parapet(B, H)


def gable(x0, x1, y_sh, y_top, windows):
    xa, xb = X(x0), X(x1)
    w = xb - xa
    hs, ht = Y(y_sh), Y(y_top)
    pts = [(xa, H), (xb, H), (xb - .03 * w, H + .35), (xb - .14 * w, H + .55), (xb - .17 * w, hs), (xa + .17 * w, hs),
           (xa + .14 * w, H + .55), (xa + .03 * w, H + .35)]
    ws = h.wins(windows, 103 if x0 < 400 else 112, 165 if x0 < 400 else 172)
    shape = s.Polygon(pts).difference(s.union_all(ws))
    f.relief(B, shape, -.4, -.02)
    for r in ws:
        f.window(r, -.3, 2, 2, .04, .06)
        f.box(C, r.bounds[0] - .08, r.bounds[2] + .08, r.bounds[3], r.bounds[3] + .16, -.02, .04, (4,))
    f.box(C, xa + .15 * w, xb - .15 * w, hs, hs + .14, -.45, .05)
    f.gable(C, xa + .25 * w, xb - .25 * w, hs + .14, ht - hs - .14, -.4, 0, x0 > 400)
    for a in (xa + .17 * w, xb - .17 * w):
        f.box(B, a - .1, a + .1, H, hs + .3, -.42, .04)
        f.box(C, a - .13, a + .13, hs + .3, hs + .4, -.45, .06)


gable(215, 385, 55, 15, [(279, 329)])
gable(445, 805, 70, 35, [(546, 594), (634, 682)])
# Comptons.
f.box(U, X(152), X(410), head, Y(700), -.05, .05)
f.box(U, X(179), X(401), Y(765), Y(716), 0, .1)
h.sign("COMPTONS", X(190), X(345), Y(752), Y(730), .102, "sash", .18)
for k in range(4):
    f.box("sash", X(356), X(396), Y(729 + k * 9), Y(724 + k * 9), .1, .105, (4,))
h.awning(U, X(170), X(402), Y(768), Y(777), .75, .18)
for a, b in ((150, 180), (397, 405)):
    f.box(U, X(a), X(b), 0, head, -.05, .1)
    f.box(U, X(a) - .03, X(b) + .03, Y(720), Y(690), 0, .13)
h.face(U, 0, Y(768), [cs], .02, X(180), X(397))
h.shopwin(cs, U, 3, U)
f.box(U, X(255), X(262), 0, Y(792), -.16, -.1)
f.box(U, X(305), X(312), 0, Y(792), -.16, -.1)
# The grey stone door with its round-headed light and pediment.
h.face(G, 0, Y(714), [door], .03, X(405), X(535))
h.door(door, G, G, .0, -.3, False, G)
f.box(G, (X(424) + X(505)) / 2 - .03, (X(424) + X(505)) / 2 + .03, 0, Y(810), -.3, -.24)
fan = f.opening((X(424) + X(505)) / 2, (X(505) - X(424)) / 2, Y(800), Y(757), True, 10)
f.relief("glass", fan, .035, .04, "none")
f.relief(G, fan.buffer(.13).difference(fan).intersection(s.box(0, Y(800), W, 99)), 0, .09)
for a in (405, 515):
    f.pilaster(G, X(a), X(a + 18), 0, Y(736), .06)
f.box(G, X(398), X(548), Y(716), Y(706), 0, .13)
f.gable(G, X(404), X(545), Y(706), Y(673) - Y(706), -.02, .1)
# Pizzeria.
f.box(D, X(535), X(790), Y(775), Y(722), 0, .09)
h.sign("PIZZERIA", X(580), X(730), Y(760), Y(739), .092, "gold", .19)
f.box("gold", X(668), X(727), Y(771), Y(766), .09, .095, (4,))
h.awning(D, X(555), W - .02, Y(778), Y(803), .9, .2)
h.face(D, 0, Y(778), [pz], .02, X(545), X(790))
for a in (550, 790):
    f.box(D, X(a), X(a + 14), 0, Y(716), 0, .12)
h.shopwin(pz, D, 4, D)
f.box(G, X(505), X(520), Y(878), Y(852), 0, .06)
# Inside.
h.goods(.5, 4.2, (1.2, 1.9), ("red", "sash:blue", "gold", "sash"), 8)
h.counter(1.0, 2.8, "sash", "sash:blue")
for c in (8.4,):
    h.cafe(c, -.8 - .4 * (c > 9) + .3 * (c > 10))
h.counter(8.0, 11.0, "stone", "red")
h.goods(7.6, 11.2, (1.6,), ("gold", "red", "sash", "wood"), 6)
h.lights(7.6, 11.3, 2.35, -.7, 2)
h.chimneys(B, H - .5)
h.save()
