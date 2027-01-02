from white_h6 import *

h = start("114", MATS, [(108, 435)], H)
f, X = h.f, h.X
h.body(C, 3.4, inner="stucco:in", floor="wood")
W = lambda *a: W_(h, *a)
shop = W(130, 315, .55, 2.9)
door = W(340, 385, .05, 2.6)
upper(h, [(157, 198), (245, 287), (336, 378)], [shop, door])
h.face(G, 0, 3.95, [shop, door], .03)
h.shopwin(shop, G, 5, G)
h.door(door, G, "iron", .4, -.6, True, G)
f.box(C, X(388), h.W, 0, 3.4, .03, .1, (4,))
f.cornice(G, 0, X(322), 3.7, 3.95, .14, ends=False)
h.awning(A, X(110), X(320), 3.45, 2.75, .8, .25, "sash", 14)
h.sign("SUSSEX", X(118), X(210), 2.54, 2.74, .815, "sash", .13)
f.box("sash", X(325), h.W, 3.45, 3.95, 0, .1, (4,))
h.sign("KINGS DENTAL", X(332), h.W - .1, 3.6, 3.8, .112, "iron", .12)
for x in (157, 260, 367):
    f.bump("lamp", X(x), 4.0, .11, .1)
f.railing("iron", .05, X(135), 0, 1.0, .1)
h.goods(.8, 3.8, (1.4,), ("sash", "wood", A), 5)
for c in (1.5, 3.0):
    h.cafe(c, -.8)
h.lights(.8, 3.8, 2.8, -1.0, 3)
h.save()
