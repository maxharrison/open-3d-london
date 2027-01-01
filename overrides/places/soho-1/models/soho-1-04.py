from mine_h1 import *

B, D, T, S = "brick", "sash:dark", "stucco:blue", "stucco"
h = Block("04", MATS | {B: (0x7a5c36, 0, .9), D: (0x1e1f20, 0, .6), T: (0x9dc6c8, 0, .75), S: (0xcfcabc, 0, .85),
                        "brick:tile": (0xcdbf9f, 0, .6), "green": (0x416b35, 0, .8), "red": (0xb52d38, 0, .6), "lamp": (0xf0b040, 0, .4)},
          [(140, 760, 899, 105), (96, 437, 899, 115)], 15.6)
TL, H, head = "brick:tile", 15.6, 3.2
h.keep = ("red",)
f, X, Y, W = view(h)
h.body(B, head, inner=IN, floor="wood")


def hood(f, w):
    x0, y0, x1, y1 = w.bounds
    m, r = (x0 + x1) / 2, (x1 - x0) / 2 + .2
    f.relief(T, s.Polygon([(m - r, y1 + .04), (m + r, y1 + .04), (m + r, y1 + .36), (m, y1 + .72), (m - r, y1 + .36)]), 0, .08)
    f.box("stone", x0 - .1, x1 + .1, y0 - .13, y0, -.05, .09)


def upper(i, cols, rows):
    f, X, Y, W = view(h, i)
    ups = [h.rect(a, b, t, u) for t, u in rows for a, b in cols]
    h.face(B, 4.35, H - .6, ups)
    for w in ups:
        h.win(w, B, 1, 2, -.16, None)
        hood(f, w)
    h.face(S, head + .6, 4.35, [], .04)
    f.box(D, 0, W, H - .6, H, -.4, .02)
    for k in range(int(W / .7)):
        f.relief("sash", s.box(k * .7 + .28, H - .55, k * .7 + .43, H - .32), .03, .03, "none")
    f.box(D, 0, W, H - .32, H, 0, .14, (4,))


upper(0, ((218, 268), (398, 448), (622, 670)), ((260, 320), (412, 492), (570, 658)))
f, X, Y, W = view(h)
door = s.box(X(178), .03, X(262), 2.7)
bar = s.box(X(268), .03, X(335), 2.75)
win = s.box(X(396), .8, X(515), 2.6)
side = s.box(X(560), .03, X(618), 2.7)
h.face(D, DEEP, head + .6, [door, bar, win, side])
h.door(door, D, "wood", 0, -.3, True, D)
f.reveal(D, bar, -.9, 0)
h.door(side, D, D, .4, -.35, False, D)
h.shopwin(win, D, 2, D)
for a, b in ((158, 176), (522, 556), (622, 660)):
    f.box(TL, X(a), X(b), 0, 3.0, 0, .06, (0, 4))
for a in (366,):
    f.box("green", X(a - 8), X(a + 16), .1, 3.1, -.05, .08)
f.box("green", X(262), X(390), 2.8, 3.35, -.02, .07)
for k, (a, py) in enumerate(((268, 730), (285, 718), (300, 732), (318, 720), (335, 730), (352, 722), (368, 735), (382, 750), (370, 775), (384, 798),
                             (366, 820), (384, 842), (368, 865), (386, 882), (376, 762), (378, 808))):
    x, y = X(a), h.Y(py)
    f.relief(("red", "lamp", "sash", T)[k % 4], s.Polygon([(x - .13, y), (x, y - .13), (x + .13, y), (x, y + .13)]), .085, .085, "none")
f.box(T, .02, .1, 4.4, H - .6, 0, .1, (0, 1, 3, 4))
inside(h, X(400), W - .3, 1, False)

upper(1, ((181, 232), (309, 362)), ((210, 290), (374, 472), (540, 645)))
f, X, Y, W = view(h, 1)
win = s.box(X(146), .75, X(340), 2.55)
side = s.box(X(385), .03, X(428), 2.75)
h.face(TL, DEEP, 3.25, [win, side])
h.face(D, 3.25, head + .6, [])
h.shopwin(win, TL, 3, D)
f.box(D, X(142), X(346), 2.58, 3.05, 0, .05)
f.box(D, X(348), X(385), 0, 3.25, 0, .02, (0, 1, 3, 4, 5))
h.door(side, D, D, .6, -.25, False, D)
# The name stands down the corner.
f.box(D, X(96), X(124), .9, 3.1, 0, .07)
for k, c in enumerate("THIRST"):
    h.sign(c, X(98), X(122), 2.75 - k * .35, 3.02 - k * .35, .072, "sash", .2)
board(h, "THIRST", X(100), X(100) + 1.6, 3.4, 3.8, "red", size=.24, d=.1)
f.box("sash", X(128), X(172), 4.75, 5.15, 0, .03)
f.box(T, W - .14, W - .05, 4.4, H - .6, 0, .1, (0, 1, 3, 4))
inside(h, 1.1, X(340), 0, True)
h.save()
