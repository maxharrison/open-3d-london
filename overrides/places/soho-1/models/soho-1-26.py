from mine_h1 import *

B, D, N, F = "brick", "sash:dark", "sash:blue", "sash:frame"
h = Block("26", MATS | {B: (0x77736a, 0, .9), D: (0x1d1a1b, 0, .6), N: (0x1e3566, 0, .6), F: (0x474b50, .2, .5),
                        "red": (0xe03a38, 0, .5), "red:dark": (0x6e2228, 0, .7), "wood:warm": (0xb07a38, 0, .6)},
          [(142, 482, 825, 135)], 14.3)
h.keep = ("red:dark",)
f, X, Y, W = view(h)
H, head = 14.3, 3.1
h.body(B, head, inner=IN, floor="wood")
ups = [h.rect(a, b, t, u) for a, b, t, u in ((189, 432, 217, 305), (192, 431, 374, 461), (196, 427, 534, 612))]
h.face(B, head, H, ups)
for w in ups:
    h.win(w, B, 3, 1, -.14, F, F)
    x0, y0, x1, y1 = w.bounds
    f.box(F, x0, x1, y0 + .45, y0 + .53, -.14, -.1, (4,))
h.parapet(B, H)
f.box("sash", 0, .07, 4.5, H, 0, .03)
f.box("sash", W - .07, W, 4.5, H, 0, .03)
door = s.box(X(170), .05, X(218), 2.75)
enter = s.box(X(223), .05, X(275), 2.75)
win = s.box(X(283), .6, X(452), 2.75)
h.face(N, DEEP, head, [door, enter, win])
h.door(door, N, N, .45, -.12, True, D)
h.door(enter, N, "wood", .4, -.9, True, D)
h.shopwin(win, N, 3, D)
h.sign("63", X(180), X(215), 2.45, 2.7, .012, "stone", .2)
f.box(D, X(148), X(472), 3.6, Y(615), 0, .07)
f.box("wood:warm", X(152), X(468), 3.65, 3.69, .07, .085, (4,))
f.box("wood:warm", X(152), X(468), Y(621), Y(621) + .04, .07, .085, (4,))
h.sign("TONKOTSU", X(232), X(388), 3.76, 4.14, .085, "red", .2)
h.awning("red:dark", 0, W, 3.6, 3.33, .6, .02)
f.box(D, 0, W, 3.05, 3.31, .56, .6)
h.sign("TONKOTSU", .1, 1.5, 3.08, 3.29, .603, "sash", .2)
h.sign("RAMEN BAR", W - 1.7, W - .1, 3.08, 3.29, .603, "sash", .2)
f.box(D, W - .12, W - .02, 4.2, 5.1, 0, .15)
inside(h, X(285), X(450), 2, True)
for c in h.j["chimneys"]:
    f.box(B, W - .45, W, H - .35, c["top"], -7.1, -6.5, (0,))
h.save()
