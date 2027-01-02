from util_h4 import *

B, G, IN = "brick", "sash:shop", "stucco:in"
h = start("57", {B: (0x574338, 0, .9), "brick:dark": (0x3c2b25, 0, .9), G: (0x1c2a24, 0, .6), IN: (0xc9a878, 0, .8),
                 "wood": (0x9a6a3a, 0, .7), "gold": (0xd0b478, .2, .4), "red": (0x8c2c28, 0, .6), "green": (0x3f6030, 0, .9), "green:light": (0x587c38, 0, .9)}, (147, 385, 662, 117), 11.4)
h.keep = ('green', 'brick:dark')
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(528)
h.body(B, head, inner=IN, floor="wood")
ups = [w for a, b in ((430, 500), (310, 390), (207, 272)) for w in (px(h, 204, 245, a, b), px(h, 296, 340, a, b))]
flat = s.box(X(154), .05, X(192), Y(562))
shop = s.box(X(197), .35, X(332), Y(562))
door = s.box(X(337), .05, X(372), Y(562))
h.face(B, DEEP, H, ups + [flat, shop, door])
for w in ups:
    x0, y0, x1, y1 = w.bounds
    ring(h, "sash", w, .07, .015)
    h.win(w, B, 2, 4, -.16, None)
    f.box("sash", x0, x1, (y0 + y1) / 2 - .035, (y0 + y1) / 2 + .035, -.16, -.11)
    sill(h, w, "stone")
    f.box("brick:dark", x0 - .1, x1 + .1, y1 + .08, y1 + .28, 0, .02, (4,))
f.box("brick:dark", 0, W, Y(150), Y(140), 0, .07, (4,))
f.row("brick:dark", 0, W, .22, .1, Y(140), Y(133), 0, .08)
f.box("brick:dark", 0, W, Y(133), H, 0, .12, (4,))
h.parapet(B, H, "slate")
h.chimneys(B, H)
f.box("iron", X(149), X(155), head, Y(258), 0, .11)
f.box("iron", X(145), X(159), Y(268), Y(258), 0, .13)
f.box(G, 0, W, head, Y(500), -.2, .06)
f.box(G, 0, W, Y(505), Y(498), 0, .14)
h.sign("KILN", X(218), X(266), Y(557), Y(537), .068, "gold", .18)
h.face(G, 0, head, [flat, shop, door], .02)
h.door(flat, G, "iron", .4)
h.door(door, G, "wood", .35, -.25, True, "wood")
h.shopwin(shop, G, 5, "wood")
x0, y0, x1, y1 = shop.bounds
f.box("wood", x0, x1, y1 - .45, y1 - .38, -.16, -.12)
f.box("wood", x0, x1, .05, .35, .02, .05, (0,))
for a in (192, 374):
    f.box("wood", X(a), X(a + 6), 0, head, .02, .08, (0, 4))
for a in (235, 290, 345):
    h.lamp(a, 525)
f.box("wood", X(205), X(330), .04, 1.0, -1.7, -1.25, (0,))
h.goods(X(205), W - .2, (1.6, 2.0), ("sash", "gold", "green"), 6)
h.lights(1.0, W - .5, 2.35, -.9, 4)
for a, b in ((160, 225), (240, 300), (312, 372)):
    f.box("iron", X(a), X(b), Y(515), Y(508), 0, .14, (0, 4))
    foliage(h, X(a), X(b), Y(503), 3, .06)
h.save()
