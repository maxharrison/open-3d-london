from util_h4 import *

B, G, IN = "brick", "sash:shop", "stucco:in"
h = start("56", {B: (0x4a3b34, 0, .9), G: (0x1e382c, 0, .6), IN: (0xe8dcc2, 0, .8), "sash:blue": (0x1d2a45, 0, .6),
                 "wood": (0x8a6238, 0, .7), "gold": (0xe0bd55, .2, .4), "red": (0xb0382c, 0, .6), "green": (0x3f6b30, 0, .9), "green:light": (0x5c8438, 0, .9)}, (124, 380, 668, 196), 11.2)
h.keep = ('green', 'gold', 'red')
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(215), Y(553)
h.H = H
h.body(B, head, inner=IN, floor="wood")
ups = [px(h, 186, 318, 432, 508), px(h, 186, 318, 297, 364)]
flat = s.box(X(137), .05, X(187), Y(570))
door = s.box(X(195), .05, X(240), Y(570))
win = s.box(X(250), .45, X(366), Y(565))
h.face(B, DEEP, H, ups + [flat, door, win])
for w in ups:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 1, 1, -.14, None)
    for q in (.22, .78):
        c = x0 + (x1 - x0) * q
        f.box("sash", c - .035, c + .035, y0, y1, -.14, -.09)
    for a, b in ((x0, x0 + (x1 - x0) * .22), (x0 + (x1 - x0) * .78, x1)):
        f.box("sash", a, b, y0 + (y1 - y0) * .62, y0 + (y1 - y0) * .62 + .05, -.14, -.1)
    sill(h, w, "sash")
    f.box(B, x0 - .05, x1 + .05, y1, y1 + .14, 0, .02, (4,))
h.parapet(B, H, "slate")
for a, b in ((140, 196), (236, 298)):
    f.box("slate", X(a), X(b), H - .1, Y(196), -1.6, -.7)
    f.box("sash", X(a) + .1, X(b) - .1, H + .1, Y(196) - .08, -.7, -.67, (4,))
    f.box("glass", X(a) + .18, X(b) - .18, H + .16, Y(196) - .14, -.67, -.66, (4,))
h.chimneys(B, H)
f.box("iron", X(373), X(379), head, H - .1, 0, .11)
f.box("iron", X(369), X(383), H - .35, H - .1, 0, .13)
# Shop front and board.
f.box(G, 0, W, head, Y(508), -.2, .09)
f.cornice(G, 0, W, Y(510), Y(502), .14, ends=False)
h.sign("REFILL", X(190), X(350), Y(534), Y(514), .095, "gold", .19)
h.face(G, 0, head, [flat, door, win], .02)
h.door(flat, G, "sash:blue", .4)
f.reveal(G, door, -.6, 0)
f.relief(G, door.difference(s.box(X(199), .05, X(236), Y(576))), -.18, -.14)
f.box("sash:blue", X(199), X(210), .05, Y(576), -.6, -.18)
h.shopwin(win, G, 3, G)
f.box(G, X(250), X(366), 0, .45, .02, .07, (0,))
for a in (187, 243, 368):
    f.box(G, X(a), X(a + 7), 0, head, .02, .08, (0, 4))
for a in (196, 376):
    h.lamp(a, 500)
stock(h, X(245), W - .15, ("red", "gold", "sash", "sash:blue"), (.9, 1.4, 1.9), 9)
h.counter(X(300), X(360), "sash", G, -1.3)
h.goods(.9, 1.9, (.8, 1.3, 1.8), ("gold", "red", "sash"), 5)
foliage(h, X(137), X(185), Y(505), 3)
foliage(h, X(320), X(378), Y(505), 4)
f.box("sash", X(166), X(182), Y(500), Y(485), 0, .08)
h.save()
