from white_h6 import *

h = start("115", MATS, [(113, 410)], H)
f, X = h.f, h.X
h.body(C, 3.4, inner="stucco:in", floor="wood")
W = lambda *a: W_(h, *a)
shop = W(145, 282, .75, 2.75)
door = W(298, 340, .05, 2.55)
flats = W(350, 392, .05, 2.75)
upper(h, [(163, 200), (248, 288), (338, 378)], [shop, door, flats])
h.face(G, 0, 3.95, [shop, door, flats], .03)
h.shopwin(shop, G, 5, G)
f.box(G, shop.bounds[0], shop.bounds[2], 1.7, 1.76, -.15, -.11)
h.door(door, G, G, .3, -.18, True, G)
h.door(flats, G, G, .35, -.18, False, G)
f.cornice(G, 0, h.W, 3.75, 3.95, .14, ends=False)
for a, b in ((113, 128), (395, 410)):
    f.box(G, X(a), X(b), 0, 3.75, .03, .1, (4,))
h.sign("SUSSEX", X(192), X(320), 3.12, 3.55, .05, "sash:gold", .15)
h.sign("WINE BAR", X(330), X(388), 3.22, 3.42, .05, "sash:gold", .12)
h.awning(A, X(275), X(355), 2.9, 2.6, .5, .15, "sash", 6)
for x in (165, 260, 358):
    f.bump("lamp", X(x), 3.9, .11, .14)
f.railing("iron", .05, X(285), 0, 1.15, .12)
h.goods(.8, 3.2, (.9, 1.45), ("sash", "wood", A), 5)
h.lights(.8, 4.2, 2.8, -1.0, 3)
h.cafe(1.7, -.8)
h.keep = (A,)
h.save()
