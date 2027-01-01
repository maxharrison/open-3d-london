from h6_h6 import *
B, C, G, F = "brick", "stucco", "stone:tile", "sash:green"
h = start("110", {B: (0x8f735a, 0, .9), C: (0xcdbb94, 0, .8), G: (0x223f39, .2, .4), F: (0x1c4a3c, 0, .6),
                  "sash:ochre": (0xc4963c, 0, .6), "wood:cane": (0xb8934a, 0, .7), "brick:pink": (0xa2705c, 0, .9)}, (115, 455, 750, 182), 12.0)
H = h.H
head = body(h, B, 590)
f, X, Y, W = h.f, h.X, h.Y, h.W
arches = [f.opening((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, Y(552), Y(280), True, 8) for a, b in ((161, 225), (261, 325), (359, 419))]
h.face(B, head, H, arches)
for a in arches:
    x0, y0, x1, y1 = a.bounds
    f.reveal(C, a, -.4, 0)
    f.relief(C, a, -.4, -.4, "none")
    lo = s.box(x0 + .1, Y(549), x1 - .1, Y(474))
    up = f.opening((x0 + x1) / 2, (x1 - x0) / 2 - .16, Y(440), Y(305), True, 6)
    for w in (lo, up):
        f.window(w, -.38, 2, 3 if w is lo else 2, .03, .06, "glass", "sash:ochre")
    # The slatted balcony in front of the upper window.
    b0, b1 = Y(430), Y(340)
    f.box(C, x0 + .04, x1 - .04, b0, b1, -.4, -.04, (4,))
    for k in range(6):
        c = x0 + .1 + k * (x1 - x0 - .2) / 5
        f.box("sash", c - .02, c + .02, b0, b1, -.04, .01, (0, 1, 4))
    f.box(C, x0 + .06, x1 - .06, Y(466), b0, -.4, -.12, (4,))
# The flared brick cornice.
f.sweep("brick:pink", [(0, Y(237)), (.04, Y(235)), (.14, Y(200)), (.15, Y(182)), (0, Y(182))], 0, W)
shopw = shop(h, 172, 345, 722, 640, G, 4, F)
d2 = door(h, 352, 415, 640, G, F, glazed=True)
h.face(G, DEEP, head, [shopw, d2])
board(h, 128, 458, 553, 588, G)
for k in range(14):
    c = .2 + k * (W - .4) / 13
    f.box(F, c - .08, c + .08, Y(583), Y(558), .09, .11, (4,))
h.awning(F, X(142), W - .02, Y(592), Y(615), .55, .06)
board(h, 142, 455, 619, 641, F, "THREE SHEETS", "wood:cane", .02, (155, 295), .5)
for x in (1.0, 2.8, 4.6):
    f.box(F, x - .3, x + .3, .7, .74, .06, .14, (0,))
cafe(h, 175, 345)
h.counter(1.2, 3.8)
h.save()
