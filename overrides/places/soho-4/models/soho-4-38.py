from block import *

B, C, K, IN = "brick", "stucco", "sash:black", "stucco:in"
h = Block("38", BASE | {B: (0x9c7e4c, 0, .9), C: (0xc9c3b6, 0, .85), K: (0x1b1d1f, .1, .5), IN: (0xd8c09a, 0, .8),
                        "wood": (0x74502f, 0, .7), "lamp": (0xffc868, 0, .4), "brick:red": (0x7f4530, 0, .9)}, [(86, 828, 868, 122)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(675)
h.body(B, head, inner=IN, floor="wood")
g3 = h.wins([(228, 260)], 220, 283)
trip = h.wins([(372, 405), (424, 470), (490, 522), (610, 642), (664, 710), (732, 765)], 218, 281)
s2 = h.wins([(222, 282)], 368, 455)
w2 = h.wins([(365, 544), (606, 781)], 364, 447)
s1 = h.wins([(232, 292)], 534, 636)
w1 = h.wins([(372, 549), (613, 784)], 536, 627)
h.face(B, head, H, g3 + trip + s2 + w2 + s1 + w1)
h.glaze(g3 + trip, B, 1, 2, sill=None)
h.glaze(s2 + s1, B, 2, 3)
for w in w1 + w2:
    h.win(w, B, 3, 2, sill=None)
    f.box("stone", w.bounds[0] - .07, w.bounds[2] + .07, w.bounds[1] - .1, w.bounds[1], -.05, .09, (0, 4))
    x0, y0, x1, y1 = w.bounds
    for k in (1, 2):
        m = x0 + k * (x1 - x0) / 3
        f.box("sash", m - .055, m + .055, y0, y1, -.14, -.09, (0, 1, 4))
    h.hood(C, w) if False else None
    f.box(C, x0 - .12, x1 + .12, y1 + .08, y1 + .32, 0, .07, (4,))
    f.box("slate", x0 - .2, x1 + .2, y1 + .32, y1 + .44, 0, .14, (4,))
h.lintel(C, g3[0], .18, .08, .18)
for a, b in ((358, 536), (596, 780)):
    f.box(C, X(a), X(b), Y(212), Y(198), 0, .09, (4,))
for a in (358, 526, 596, 768):
    f.box(B, X(a), X(a + 10), Y(285), Y(212), 0, .05, (4,))
f.box(C, 0, W, Y(320), Y(305), 0, .05, (4,))
f.cornice(C, 0, W, Y(305), Y(283), .16, ends=False)
f.cornice(C, 0, W, H - .22, H, .14, ends=False)
h.parapet(C, H)
f.box(C, 0, X(137), head, H - .22, 0, .04, (0, 4))
# Roof dormers behind the parapet
for a, b in ((215, 272), (378, 498), (608, 722)):
    f.box("slate", X(a), X(b), H - .35, Y(80), -1.6, -.7, (0,))
    f.box("glass", X(a + 10), X(b - 10), Y(116), Y(98), -.7, -.68, (4,))
    for k in ():
        c = X(a + 10) + k * (X(b - 10) - X(a + 10)) / 2
        f.box("sash", c - .03, c + .03, Y(116), Y(98), -.7, -.65, (0, 4))
# Ground floor
shop1 = s.box(X(226), Y(812), X(466), Y(728))
arch = f.opening((X(515) + X(575)) / 2, (X(575) - X(515)) / 2, .05, Y(711), True, 8)
shop2 = s.box(X(621), Y(806), X(737), Y(712))
side = s.box(X(748), .05, X(790), Y(712))
h.face(C, DEEP, head, [shop1, arch, shop2, side], .01)
for a, b in ((210, 478), (607, 808)):
    frame = s.box(X(a), .05, X(b), Y(692)).difference(s.union_all([shop1, shop2, side]))
    f.relief(K, frame, .05, .05, "none")
    f.cornice(K, X(a) - .05, X(b) + .05, Y(695), Y(678), .14)
h.win(shop1, C, 10, 3, -.16, None, K, False, "clear")
h.win(shop2, C, 6, 3, -.16, None, K, False, "clear")
h.door(side, C, K, .6, -.2, True, K)
f.reveal(C, arch, -.3, 0)
f.relief(K, arch.intersection(s.box(0, 0, W, Y(742))), -.3, -.3, "none")
f.relief("glass", arch.intersection(s.box(0, Y(742), W, 9)), -.28, -.28, "none")
f.relief(C, arch.buffer(.14, quad_segs=3).difference(arch).intersection(s.box(0, Y(745), W, 9)), .01, .06)
for a in ():
    p = s.box(X(522), a, X(568), a + .6)
    f.relief(K, p.difference(p.buffer(-.05, join_style="mitre")), -.3, -.27)
f.box("sash", X(537), X(552), 1.0, 1.07, -.3, -.27, (4,))
f.box(C, X(493), X(598), Y(697), Y(686), 0, .08, (4,))
for a, b in ((98, 508), (598, 808)):
    f.railing("iron", X(a), X(b), .05, Y(798), .1, .42)
for a, n in ((262, 3),):
    for k in range(n):
        c = X(a) + k * 1.0
        f.box("iron", c - .02, c + .02, .04, 1.0, -.7, -.66, (0, 1))
        f.box(("brick:red", "sash", "wood", "sash")[k], c - .18, c + .18, 1.0, 1.65, -.72, -.62, (0,))
h.goods(1.0, 5.4, (1.9,), ("sash", "wood", "brick:red"), 3)
h.lights(1.0, 5.5, head - .3, -1.0, 2)
h.save()
