from block import *

B, R, K = "brick", "brick:red", "stucco:black"
h = Block("35", BASE | {B: (0x584634, 0, .9), R: (0x8a4a32, 0, .9), K: (0x17191b, 0, .5), "sash:black": (0x202224, 0, .5),
                        "stone": (0xc9c5b9, 0, .8), "wood": (0x7a5434, 0, .7), "in": (0xb7a488, 0, .8), "lamp": (0xffd08a, 0, .4),
                        "gold": (0xc9b070, .3, .4)}, [(136, 416, 750, 102)], 12.2)
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = h.H, Y(562)
h.body(B, head, inner="in", floor="wood")
wins = h.wins([(192, 246), (301, 357)], 446, 552) + h.wins([(193, 247), (304, 360)], 287, 381) + h.wins([(195, 248), (308, 361)], 153, 222)
h.face(B, head, H, wins)
h.glaze(wins, B, 4, 4, sill="stone", wood="sash:black")
for i, w in enumerate(wins):
    f.surround("sash", w, .06, -.03, .012, False)
    x0, h0, x1, h1 = w.bounds
    f.box("sash:black", x0, x1, (h0 + h1) / 2 - .04, (h0 + h1) / 2 + .04, -.14, -.09)
    if i < 4:
        f.relief(R, s.Polygon([(x0 - .08, h1 + .07), (x1 + .08, h1 + .07), (x1 + .24, h1 + .38), (x0 - .24, h1 + .38)]), 0, .02)
    else:
        f.box(B, x0 - .1, x1 + .1, h1 + .07, h1 + .25, 0, .02)
f.box("stone", 0, W, H, H + .07, -.35, .05)
f.box("stone", X(410), X(420), Y(565), Y(140), .02, .1)
f.box("stone", X(408), X(424), Y(152), Y(133), .02, .13)
# The black shop front: a door on each side of the window.
d1 = s.box(X(161), .04, X(191), Y(640))
l1 = s.box(X(161), Y(634), X(191), Y(605))
sw = s.box(X(206), Y(722), X(338), Y(616))
d2 = s.box(X(352), .04, X(389), Y(640))
l2 = s.box(X(352), Y(634), X(389), Y(610))
h.face(K, DEEP, head, [d1, l1, sw, d2, l2])
h.door(d1, K, K, frame=K)
h.door(d2, K, K, glazed=True, frame=K)
h.win(l1, K, 2, 1, -.18, None, K, False)
h.win(l2, K, 2, 1, -.18, None, K, False)
h.shopwin(sw, K, 2, K)
f.box(K, 0, W, Y(597), Y(572), 0, .07)
f.cornice(K, 0, W, Y(575), head, .15, ends=False)
House.sign(h, "LE LABO", X(222), X(322), Y(660) - .12, Y(660) + .12, -.14, "gold", .14)
for a, b in ((140, 156), (194, 203), (340, 350), (394, 408)):
    f.box(K, X(a), X(b), 0, Y(597), 0, .07)
    f.box(K, X(a) - .03, X(b) + .03, 0, .3, 0, .1)
    f.box(K, X(a), X(b), Y(597), Y(575), .07, .12)
for a, b in ((207, 270), (274, 337)):
    p = s.box(X(a), .15, X(b), Y(730))
    f.relief(K, p.difference(p.buffer(-.04, join_style="mitre")), 0, .03)
f.box(K, X(204), X(340), Y(724), Y(720), -.05, .08)
h.goods(1.2, 4.2, (1.2, 1.7, 2.2), ("wood", "sash", "gold"), 9)
h.counter(1.5, 3.8, "stone", "wood")
for c in (1.6, 3.6):
    f.box("sash", c - .08, c + .08, 1.07, 1.35, -1.7, -1.55)
h.lights(1.0, 4.4, head - .4, -1.0, 4)
h.chimneys(B, H)
h.save()
