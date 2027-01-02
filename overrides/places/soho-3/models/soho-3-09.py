from common import *

B, O, D = "brick", "brick:gold", "iron:dark"
h = House("09", BASE | {B: (0x8a7048, 0, .9), O: (0xa8853f, 0, .9), D: (0x303336, .2, .5), "sash:pink": (0xd8b0b4, 0, .6),
                        "red": (0xd0202c, 0, .5), "gold": (0x7a6428, .2, .5), "wood": (0x7a5434, 0, .7)}, (143, 445, 950, 150, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(150), Y(728)
h.shell(B, head, H, floor="wood")
cols = [(186, 220), (248, 315), (345, 379)]
rows = [(590, 702), (424, 512), (280, 355)]
wins = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in cols]
d1, d2, d3, shop = h.rect(150, 196, 815, 948), h.rect(212, 257, 825, 948), h.rect(364, 414, 815, 948), h.rect(266, 350, 815, 935)
top = h.rect(205, 352, 766, 806)
h.face(B, head, H, wins)
h.face("sash", DEEP, head, [d1, d2, d3, shop, top])
for i, w in enumerate(wins):
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 2 if i % 3 == 1 else 1, 2, -.14, "stone")
    f.box(O, x0 - .08, x1 + .08, y1, y1 + .28, 0, .02, (4,))
h.door(d1, "sash", D, .55, -.15, False, D)
h.door(d2, "sash", "sash", 0, -.15, True)
h.door(d3, "sash", "wood", .25, -.2)
h.win(shop, "sash", 1, 1, -.14, None, "sash", False, "clear")
h.win(top, "sash", 3, 1, -.06, None, "sash", False, "sash:pink")
f.box("iron", X(270), X(346), Y(846), Y(818), -.13, -.11)
h.sign("MASSAGE", X(275), X(342), Y(841), Y(823), -.11, "red", .15)
f.box(D, X(143), X(196), Y(760), head, 0, .04)
f.box("gold", X(193), X(360), Y(763), Y(733), 0, .08)
h.sign("ORGANIC HEALTH MASSAGE", X(197), X(356), Y(755), Y(741), .08, "sash", .14)
f.box("red", X(366), X(380), Y(790), Y(760), 0, .13)
f.box("stone", X(420), X(440), 0, head, 0, .06)
for a in (152, 165):
    f.box(D, X(a), X(a) + .09, head, Y(205), 0, .09)
f.box("slate", X(165), X(425), H, H + .85, -1.4, -.8, (0,))
for a, b in ((198, 268), (303, 375)):
    f.box("glass", X(a), X(b), H + .15, H + .7, -.8, -.79, (4,))
    f.box("sash", X(a), X(b), H + .7, H + .76, -.8, -.76)
for a, b in ((0, .35), (W - .35, W)):
    f.box(B, a, b, H, H + 1.4, -1.4, -.1, (0,))
h.goods(1.2, W - .8, (1.6,), ("sash", "sash:pink", "wood"), 5)
h.table(2.8, -1.1)
h.parapet(B, H)
for a, b in (("wood", "gold"),):
    h.m.tris[b] += h.m.tris[a]
    h.m.tris[a] = []
for a, b in (("iron", D),):
    h.m.tris[b] += h.m.tris[a]
    h.m.tris[a] = []
h.save()
