from block_high2 import *

C, IN = "stucco", "stucco:in"
D = "sash:dark"
h = Block("11", BASE | {C: (0xeeebe0, 0, .85), IN: (0xcfae86, 0, .8), D: (0x1c2220, 0, .5), "sash:grey": (0x6a7674, 0, .6),
                        "wood": (0x6a3a24, 0, .6), "gold": (0xc0a058, .3, .4), "red": (0x8c3028, 0, .6),
                        "green": (0x2c5838, 0, .8), "lamp": (0xffc878, 0, .4)}, [(308, 878, 915, 393)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(770)
HR = Y(440)
split = X(583)
h.body(C, head, inner=IN, floor="wood", cap=0)
top = h.wins([(340, 374), (491, 525)], 433, 498)
mid = h.wins([(338, 373), (415, 450), (492, 527)], 537, 605)
first = h.wins([(338, 372), (415, 449), (492, 527)], 661, 768)
r = [(615, 657), (695, 734), (774, 813)]
rtop = h.wins(r, 490, 536)
rmid = h.wins([(616, 659), (697, 738), (779, 818)], 585, 645)
rfirst = h.wins([(618, 661), (701, 742), (784, 823)], 694, 767)
gl = [s.box(X(388), Y(866), X(563), Y(793))]
doors = [s.box(X(330), .05, X(366), Y(790)), s.box(X(612), .05, X(688), Y(838))]
rw = [s.box(X(692), Y(866), X(853), Y(812)), s.box(X(697), Y(808), X(850), Y(790))]
h.face(C, DEEP, HR, top + mid + first + rtop + rmid + rfirst + gl + doors + rw)
h.face(C, HR, H, top, s1=split)
h.glaze(top + mid, C, 1, 2, wood="sash:grey")
h.glaze(first, C, 2, 3, sill=None, wood="sash:grey")
h.glaze(rtop + rmid + rfirst, C, 2, 2, wood="sash:grey")
for w in rtop + rmid + rfirst:
    x0, _, x1, y1 = w.bounds
    h.lintel(C, w, .12, .04, .06)
for w in top + mid + first:
    h.lintel(C, w, .08, .02, .04)
# Parapets of the two parts, and the dormers.
f.box(C, 0, split, H - .1, H + .05, -.5, .07)
f.box(C, split, W, HR - .08, HR + .05, -.5, .06)
for a in (390, 462):
    f.dormer(C, (X(a) + X(a + 46)) / 2, .38, H - .25, H + .95, -2.0, -.7, "slate", "flat", cols=2, rows=2)
for a in (525, 555):
    f.box("iron", X(a), X(a + 8), Y(414), Y(405), 0, .09)
f.box("iron", X(844), X(850), Y(750), HR - .2, 0, .09)
f.box("iron", X(838), X(856), Y(478), Y(462), 0, .11)
# Juliet balconies with plants.
for a, b in ((325, 378), (403, 455), (483, 536), (617, 668), (700, 754), (785, 840)):
    x0, x1 = X(a), X(b)
    f.box("iron", x0, x1, Y(772), Y(767), 0, .14)
    f.railing("iron", x0, x1, Y(767), Y(720), .12, .25)
    h.pots(x0 + .25, x1 - .25, Y(767), 1, .08)
# The dark shopfront below.
h.face(D, 0, head, gl + doors + rw, .02)
for a, b in ((367, 386), (566, 600), (858, 878)):
    f.box(C, X(a), X(b), 0, Y(792), .02, .08)
f.cornice(D, 0, W, Y(786), Y(770), .13, ends=False)
h.band(D, 812, .1, .08)
for a in (336, 409, 466, 526):
    f.box("sash", X(a), X(a + 16), Y(809), Y(796), .02, .06)
h.shopwin(gl[0], D, 6, D, 2)
h.door(doors[0], D, D, .45, -.25, True, D)
h.door(doors[1], D, "wood", .4, -.25, False, D)
h.shopwin(rw[0], D, 4, D)
h.shopwin(rw[1], D, 8, D)
for k in range(7):
    f.box("sash:grey", X(694), X(851), Y(862 - k * 7), Y(862 - k * 7) + .025, -.15, -.12, (4,))
h.awning("green", X(606), X(716), Y(793), Y(830), .9, .16)
h.lamp(355, 806, "lamp")
# Planter railing in front of the left bar.
f.railing("iron", X(332), X(580), 0, Y(878), .13, .17)
f.box("iron", X(380), X(575), Y(890), Y(878), .02, .13)
h.pots(X(335), X(575), Y(878), 7, .08)
# Inside.
for k, c in enumerate((2.6, 5.0)):
    h.cafe(c, -.9 - .4 * (k % 2))
h.counter(2.0, 5.5, "gold", "wood")
h.goods(1.9, 5.8, (1.55, 2.05), ("gold", "red", "green", "sash"), 7)
h.counter(9.5, 13.5, "wood", "wood")
h.goods(9.5, 13.6, (1.6,), ("gold", "red", "green", "sash"), 8)
h.lights(1.8, 6.4, 2.4, -.8, 5)
h.lights(9.5, 13.8, 2.4, -.8, 4)
h.save()
