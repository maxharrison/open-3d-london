from green_h6 import *

h = start("122", MATS, [(-36, 372)], 14.0)
f, X, H = h.f, h.X, h.H
h.body(C, 3.0, inner="stucco:in", floor="wood")
W = lambda *a: W_(h, *a)
ups = [W(a, a + 78, y0, y1) for a in (-24, 156) for y0, y1 in ((4.15, 6.35), (7.75, 9.8), (11.15, 12.95))]
shop, door = W(-20, 220, .7, 2.7), W(250, 325, .05, 2.75)
h.face(C, DEEP, H, ups + [shop, door])
for w in ups:
    h.win(w, C, 2, 2, -.18, "stone")
    f.box("slate", w.bounds[0], w.bounds[2], w.bounds[3] - .28, w.bounds[3], -.18, -.04)
h.face(G, 0, 3.6, [shop, door], .03)
h.shopwin(shop, G, 4, G)
f.box(G, shop.bounds[0], shop.bounds[2], 2.0, 2.07, -.15, -.11)
h.door(door, G, G, .6, -.18, True, G)
f.cornice(G, 0, h.W, 3.55, 3.75, .14, ends=False)
h.sign("PLASTER", X(20), X(140), 3.0, 3.36, .05, "sash", .14)
for a, b in ((-1, 80), (120, 205)):
    f.box(G, X(a), X(b), .1, .55, .03, .06, (4,))
f.box("sash", X(253), X(338), 4.55, 5.05, 0, .025, (4,))
h.sign("GREAT CHAPEL", X(258), X(333), 4.75, 4.94, .04, "iron", .11)
f.box("iron", X(357), X(368), 3.7, H - .2, 0, .09)
h.goods(.6, 4.6, (1.0, 1.7), ("sash", "wood", G), 7)
h.lights(.6, 5.4, 2.5, -1.0, 3)
h.cafe(2.0, -.9)
h.chimneys(C, H)
h.parapet(C, H, C)
h.save()
