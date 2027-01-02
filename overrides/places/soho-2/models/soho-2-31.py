from q_h2 import *
Y_, T, L = "stucco:yellow", "stucco:grey", "stone:letters"
h = blk("31", [(100, 420, 850, 850 - 14.2 / .0184)], {Y_: (0xc6b67e, 0, .85), T: (0x9ea2a0, 0, .8), L: (0x7c7358, 0, .8), "iron:board": (0x222426, .2, .6), "stone:granite": (0x66686a, 0, .7)}, 14.2)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(632)
h.body(Y_, head, inner="stucco:in", floor="wood")
wins = [px(h, 163, 353, a, b) for a, b in ((117, 205), (298, 402), (485, 598))]
h.face(Y_, head, H, wins)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    h.win(w, Y_, 4, 2, -.14, None, T)
    f.box(L, x0 - .15, x1 + .15, y0 - .12, y0, -.05, .1)
    f.box(Y_, x0 - .1, x1 + .1, y1 + .08, y1 + .2, 0, .06, (4,))
for a, b in ((108, 160), (362, 415)):
    f.box(Y_, X(a), X(b), head, H, 0, .05, (0, 1, 4))
    f.box(Y_, X(a), X(b), H, Y(25), -.35, .05)
    f.box(Y_, X(a) - .06, X(b) + .06, Y(25), Y(8), -.4, .1)
    f.box(Y_, X(a) - .03, X(b) + .03, Y(80), Y(68), .05, .11)
    c = X((a + b) / 2)
    for y in (243, 437):
        f.relief(T, s.Point(c, Y(y)).buffer(.2, quad_segs=3), .05, .08)
    for y in (140, 285, 465):
        f.box(Y_, X(a + 10), X(b - 10), Y(y + 6), Y(y), .05, .09, (4,))
    f.box(T, c - .07, c + .07, Y(122), Y(85), .05, .13)
f.box(Y_, X(160), X(362), H, Y(12), -.35, 0)
f.box(Y_, X(160), X(362), Y(12), Y(0), -.38, .07)
f.box(Y_, X(160), X(362), Y(82), Y(72), 0, .09)
word(h, "THE SILK HOUSE", 180, 340, 241, 266, .02, L, .14)
word(h, "1912", 230, 290, 48, 70, .02, L, .14)
# shop
w1, door, w2 = px(h, 132, 208, 702, 845), door_box(h, 214, 294, 702), px(h, 300, 388, 702, 845)
h.face("iron:board", DEEP, head, [w1, door, w2])
for w in (w1, w2):
    h.shopwin(w, "iron:board", 2 if w is w1 else 1, "wood")
h.door(door, "iron:board", "wood", .25, -.4, True, "wood")
f.box("wood", X(253), X(255), .1, Y(730), -.39, -.35)
f.box("iron:board", 0, W, head - .04, head + .05, 0, .13)
for a, b in ((100, 128), (392, 420)):
    board(h, "stone:granite", a, b, 682, 850, .06)
board(h, "iron", 130, 390, 682, 700, .11)
for k in range(8):
    board(h, "sash", 140 + k * 32, 146 + k * 32, 684, 698, .12, .11)
word(h, "bubble", 122, 218, 646, 672, .01, thick=.24)
word(h, "13", 360, 394, 648, 672, .01, thick=.2)
interior(h, X(132), X(388), 2, ("sash", "wood", "iron"))
for c in (320, 345):
    f.box("iron", X(c) - .1, X(c) + .1, .04, .35, -.55, -.35, (0,))
    f.bump("wood", X(c), .6, .22, -.45, .15, 4)
h.save()
