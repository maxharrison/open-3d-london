from mine_h1 import *

B, D, T = "brick", "sash:dark", "sash:pipe"
h = Block("03", MATS | {B: (0x66573f, 0, .9), D: (0x1d2023, 0, .6), "red": (0xb72f35, 0, .7), T: (0x86b4c8, 0, .6)},
          [(135, 428, 899, 212)], 14.0)
f, X, Y, W = view(h)
H, head = 14.0, 3.1
h.body(B, head, inner=IN, floor="wood")
ups = [h.rect(a, b, t, u) for t, u, cols in ((280, 352, ((193, 245), (305, 358))), (404, 490, ((196, 246), (305, 357))), (576, 668, ((195, 245), (306, 358))))
       for a, b in cols]
h.face(B, head, H, ups)
for w in ups:
    h.win(w, B, 2, 2, -.14, "stone")
    x0, _, x1, y1 = w.bounds
    f.relief("sash", s.Polygon([(x0 - .07, y1), (x1 + .07, y1), (x1 + .16, y1 + .28), (x0 - .16, y1 + .28)]), 0, .05)
h.parapet(B, H)
# The roof storey, set back.
f.box("slate", .05, W - .05, H - .35, 15.3, -4.0, -1.2, (0,))
door = s.box(X(160), .4, X(198), 2.75)
win = s.box(X(216), 1.0, X(380), 2.65)
side = s.box(X(392), .2, X(420), 2.75)
h.face(D, DEEP, head, [door, win, side])
h.door(door, D, D, .35, -.25, True, "iron")
h.door(side, D, D, .35, -.4, True, "iron")
h.shopwin(win, D, 3, D)
for k in range(2):
    f.box("stone", X(150), X(208), -.1, .2 * (k + 1), -.2, .15 - .08 * k)
f.box(D, 0, X(270), 3.1, 4.1, 0, .08, (4,))
h.sign("TRUFFLE", .15, X(270), 3.68, 3.93, .085, "lamp", .2)
h.sign("BURGER", .15, X(270), 3.33, 3.57, .085, "sash", .2)
f.box(D, X(270), W, 3.1, 4.1, 0, .08, (4,))
f.box("lamp", .1, W - .1, 4.12, 4.17, 0, .09, (4,))
f.box("stone", 0, W, 4.3, 4.42, 0, .1, (4,))
h.awning("red", X(213), X(385), 3.0, 2.45, .6, .14, "sash", 11)
f.beam("iron", (W - .05, 3.9), (W - .05, 4.6), .05, .05, .12)
f.box(T, W - .1, W - .02, 4.5, H, .02, .1)
inside(h, X(225), W - .4, 2, True, False)
h.save()
