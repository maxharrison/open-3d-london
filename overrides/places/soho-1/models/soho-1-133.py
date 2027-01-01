from more_r3 import *

B, C, D = "brick", "stucco", "sash:black"
H = 13.1
K.keep = ("lamp", "gold", "roof:copper", "brick")
h = K("133", BASE | {B: (0x8a4836, 0, .9), C: (0xddd6ca, 0, .85), D: (0x20242a, 0, .5), "gold": (0xcfa048, .2, .4), "lamp": (0xffca80, 0, .4),
                     "roof:copper": (0x7fa08c, 0, .7), "wood": (0x5c3d28, 0, .7)}, [(120, 1090, 850, 205), (112, 765, 850, 225)], H)
head, top = 3.95, 5.5
h.body(B, head, floor="wood")
h.prism("slate", h.plan.buffer(-1.5, join_style="mitre").intersection(h.slab(0, 9.5)), H - .35, 14.3)
# Moor Street: the pub, and a plainer house on the right.
f, X, Y, W = h.f, h.X, h.Y, h.W
m = X(808)
pub = [h.rect(430, 459, 296, 394), h.rect(490, 536, 296, 394), h.rect(636, 726, 300, 394), h.rect(642, 744, 477, 584)]
side = h.wins([(837, 905), (956, 1036)], 490, 586) + h.wins([(836, 915), (962, 1043)], 314, 416)
h.face(B, top, H, pub, 0, 0, m)
h.face(B, top, Y(235), side, 0, m, W)
for w in pub:
    f.reveal(C, w, -.16, 0)
    h.pane(w, 2, 2, d=-.16)
    h.frame(C, w, .13, .06)
h.glaze(side[:2], B, 4, 2, None)
h.glaze(side[2:], B, 4, 2)
f.box(C, m, W, Y(240), Y(230), -.45, .1)
f.relief(C, s.box(0, Y(455), X(790), Y(398)), 0, .05, "none")
for py, out in ((460, .12), (395, .14)):
    f.cornice(C, 0, X(795), Y(py) - .08, Y(py) + .08, out, ends=False)
for a, b in ((120, 240), (325, 422), (544, 627), (734, 800)):
    h.stripes(C, [(X(a), X(b))], [Y(312), Y(338)], .2)
f.cornice(C, 0, X(800), Y(266), Y(234), .3, ends=False)
f.box("stone", 0, X(800), H, H + .07, -.5, .05)
f.box(B, X(790), X(806), top, H + 1.6, -.9, .1)
f.box("stone", X(788), X(808), H + 1.6, H + 1.7, -.95, .14)
# The chimney breast with the white plaque.
f.box(B, X(242), X(324), top, H, 0, .12, (0, 4))
for a, b in ((248, 268), (298, 318)):
    f.box(B, X(a), X(b), Y(390), 16.9, -.1, .2, (4,))
f.box(B, X(242), X(324), H, 16.9, -1.1, .1)
f.box("stone", X(238), X(328), 16.9, 17.1, -1.15, .25)
h.stripes(C, [(X(242), X(324))], [Y(312), Y(338), Y(250)], .2, .21)
f.box(B, X(575), X(628), H - .3, 16.9, -1.6, -.5)
f.box("stone", X(572), X(631), 16.9, 17.1, -1.65, -.45)
f.relief(C, h.rect(242, 322, 470, 574), 0, .2)
f.gable(C, X(242), X(322), Y(470), .35, 0, .2, True)
f.relief("stone", s.Point(X(282), Y(530)).buffer(.55, quad_segs=3), .22, .22, "none")


def orn(a, b, y, out):
    """The carved panel above a bay."""
    c = (a + b) / 2
    h.f.box(C, a + .25, b - .25, y, y + .55, 0, out, (0, 4))
    h.f.gable(C, a + .25, b - .25, y + .55, .25, 0, out)
    for k in (0,):
        h.f.bump(C, c + k, y + .32, .26, out, .07, 3)


h.bay(C, X(440), X(557), .5, .2, top, Y(462), [(Y(580), Y(474))], 2, 2)
h.bayslab(C, X(440), X(557), .5, .2, Y(466), Y(456), .07)
orn(X(440), X(557), Y(456), .16)
for p in (514, 682):
    h.attic(X(p), .7, H - .3, H + 1.05, -2.5, -.8, C)
# Romilly Street.
f, X, Y, W = h.use(1).f, h.X, h.Y, h.W
two = [(326, 385), (410, 474)]
ups = h.wins(two, 480, 592) + h.wins(two, 312, 412)
h.face(B, top, H, ups)
for w in ups:
    f.reveal(C, w, -.16, 0)
    h.pane(w, 2, 2, d=-.16)
    h.frame(C, w, .13, .06)
f.relief(C, h.rect(312, 487, 421, 470), 0, .06)
f.cornice(C, 0, W, Y(470) - .08, Y(470) + .08, .12, ends=False)
f.cornice(C, 0, W, Y(262), Y(238), .3, ends=False)
h.stripes(C, [(X(a), X(b)) for a, b in ((112, 158), (272, 318), (482, 532), (662, 700))], [Y(330), Y(357)], .2)
for a, b in ((160, 272), (536, 660)):
    x0, x1 = X(a), X(b)
    h.bay(C, x0, x1, .5, .2, top, Y(462), [(Y(590), Y(472))], 2, 2)
    h.bayslab(C, x0, x1, .5, .2, Y(464), Y(456), .07)
    orn(x0, x1, Y(456), .16)
    h.bayslab(C, x0, x1, .5, .32, Y(420), Y(406), .05)
    h.bay(C, x0, x1, .5, .32, Y(406), Y(262), [(Y(404), Y(296))], 2, 2)
# The tall gable in the middle, dormers and the corner tower.
gw = h.wins([(352, 381), (402, 431)], 172, 224)
a, b = X(322), X(476)
c = (a + b) / 2
shape = s.Polygon([(a, H), (b, H), (c + 1.0, H + 1.5), (c + .85, H + 2.6), (c - .85, H + 2.6), (c - 1.0, H + 1.5)])
gw = [s.affinity.translate(w, 0, .1) for w in gw]
f.relief(B, shape.difference(s.union_all(gw)), -.9, 0)
f.relief(C, shape.difference(shape.buffer(-.16, join_style="mitre")).difference(s.box(a, H - 1, b, H + .15)), 0, .06)
for w in gw:
    f.reveal(C, w, -.16, 0)
    h.pane(w, 1, 2, d=-.16)
    h.frame(C, w, .12, .06)
f.box(C, c - 1.05, c + 1.05, H + 1.55, H + 1.7, -.1, .1, (4,))
f.box(C, c - .95, c + .95, H + 2.55, H + 2.72, -.95, .1)
for k in (-.5, .5):
    f.gable(C, c + k - .42, c + k + .42, H + 2.72, .75, -.9, .03)
f.box("slate", a + .4, b - .4, H - .3, H + 1.5, -3, -.9, (0,))
f.box("stone", 0, W, H, H + .07, -.5, .05)
for p in (222, 578):
    h.attic(X(p), .7, H - .3, H + 1.0, -2.5, -.8, C)
for p in (300, 488):
    f.lathe(C, X(p), -.1, [(.17, H), (.02, H + 1.1)], 4)
o = h.j["origin"]
p, q = ((u - o[0], v - o[1]) for u, v in h.j["open"][1])
g = Front(h.m, *inset(p, q, h.mid, .0), inside=h.mid)
L = g.length
g.lathe(C, L / 2, -1.9, [(1.75, H - .4), (1.75, 14.7), (1.95, 14.8), (1.95, 14.95)], 6)
g.lathe("roof:copper", L / 2, -1.9, [(1.95, 14.95), (1.55, 15.6), (.8, 16.15), (.06, 16.5)], 6)
g.cornice(C, 0, L, 12.1, 12.7, .3)
g.box(D, 0, L, 0, top, 0, .03, (4,))
g.box(D, 0, L, top - .2, top, 0, .1, (4,))
# The black pub front. The shop rooms hold the bar.
for i in (0, 1):
    f, X, Y, W = h.use(i).f, h.X, h.Y, h.W
    if i == 0:
        shop = [h.rect(a, b, 695, c) for a, b, c in ((192, 236, 770), (326, 410, 776), (478, 536, 781), (602, 724, 785))]
        doors = [h.rect(816, 909, 722, 845), h.rect(976, 1058, 715, 845)]
        piers, lamps, words = (122, 262, 436, 566, 745, 812, 958, 1072), (265, 435, 573, 800, 935), (340, 597)
    else:
        shop = [h.rect(a, b, 715, 800) for a, b in ((166, 262), (276, 390), (446, 556), (572, 660))]
        doors = [h.rect(397, 438, 715, 845)]
        piers, lamps, words = (122, 268, 672, 758), (100, 408, 613), (270, 541)
    h.face(D, DEEP, top, shop + doors)
    for k, w in enumerate(shop):
        f.reveal(D, w, -.16, 0)
        h.pane(w, 2, 1, D, -.16, "glass" if (i, k) == (0, 0) else "clear")
    for k, d in enumerate(doors):
        h.leaf(d, D, "wood" if i or k else D, bool(i or k))
    for p in piers:
        f.box(D, max(X(p) - .17, 0), min(X(p) + .17, W), 0, head + .2, 0, .1, (0, 1, 4))
    f.box(D, 0, W, head + .2, top - .25, 0, .1, (4,))
    f.cornice(D, 0, W, top - .28, top + .05, .24, ends=False)
    f.box("gold", 0, W, head + .22, head + .27, .1, .115, (1, 4))
    h.sign("THE SPICE OF LIFE", X(words[0]), X(words[1]), head + .45, head + .95, .1, "gold", .15)
    for p in lamps:
        if X(p) > .2:
            f.box("lamp", X(p) - .09, X(p) + .09, 3.5, 3.9, .1, .24, (0, 1, 4))
    if i == 0:
        h.goods(2, W - 6, (1.6,), ("gold", "lamp", "wood"), 7)
    h.lights(1.2, W - 1.2, 2.8, -1.0, 2)
h.slope(D, h.X(118), h.X(400), head - .55, head - 1.0, .9, .1)
h.slope(D, h.X(430), h.X(668), head - .55, head - 1.0, .9, .1)
h.use(0)
h.sign("BASEMENT BAR", h.X(805), h.X(925), head + .5, head + .82, .1, "gold", .18)
h.save()
