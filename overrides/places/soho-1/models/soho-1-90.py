from mine_h4 import *

C, IN, K = "stucco", "stucco:in", "sash:black"
h = Block("90", BASE | {C: (0xd9dad8, 0, .85), "stucco:trim": (0xeceae4, 0, .8), IN: (0xb8ac94, 0, .8), K: (0x18191b, 0, .5),
                        "green": (0x1d4232, 0, .6), "wood": (0x7a5434, 0, .7), "sash:blue": (0x2c5c9c, 0, .6)},
          [(143, 448, 970, 300)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
T = "stucco:trim"
head = Y(775)
h.body(C, head, inner=IN, floor="wood")
rows = [rects(h, [(181, 223), (267, 310), (357, 398)], a, b) for a, b in ((380, 448), (511, 585), (666, 768))]
h.face(C, head, H, sum(rows, []))
for k, row in enumerate(rows):
    for w in row:
        h.win(w, C, 3, 4, -.14, T)
        trim(f, T, w, .11)
        x0, _, x1, y1 = w.bounds
        if k == 2:
            f.box(T, x0 - .2, x1 + .2, y1 + .45, y1 + .55, 0, .11, (4,))
            f.box(T, x0 - .14, x1 + .14, y1 + .37, y1 + .45, 0, .06, (4,))
        else:
            f.box(T, x0 - .11, x1 + .11, y1 + .11, y1 + .2, 0, .07, (4,))
f.cornice(T, 0, W, Y(485), Y(460), .2, ends=False)
h.band(T, 455, .07, .08)
h.band(T, 776, .1, .1)
for a in (156, 425):
    f.lathe(T, X(a), .02, [(.1, Y(440)), (.12, Y(432)), (.02, Y(422))], 6)
f.cornice(T, 0, W, Y(330), Y(315), .16, ends=False)
h.parapet(C, H, T)
d1 = s.box(X(171), .15, X(214), Y(830))
win = s.box(X(250), .5, X(330), Y(836))
d2 = s.box(X(366), .05, X(404), Y(830))
h.face(K, DEEP, head, [d1, win, d2])
h.face(T, 0, Y(823), [d1], .03, 0, X(224))
h.door(d1, T, "green", .6, -.3, False, T, "sash")
h.shopwin(win, K, 2, K)
h.door(d2, K, K, .3, -.45, True, K, "sash")
f.box(K, 0, W, Y(823), Y(783), 0, .1, (4,))
for a in (232, 338, 432):
    f.box(K, X(a), X(a + 14), 0, Y(823), 0, .07, (4,))
f.box("sash", X(250), X(329), Y(958), Y(905), -.155, -.12)
for k in range(3):
    f.box("sash:blue", X(260), X(320), Y(918 + k * 13), Y(912 + k * 13), -.12, -.11, (0, 1, 3, 4, 5))
f.box("stone", X(148), X(162), 1.4, 1.65, .03, .07)
f.box("iron", X(426), X(436), 1.1, 1.5, .07, .11)
shop(h, (1.8, 5.4), ("wood", "sash", "stone"))
h.counter(2.6, 4.4, "stone", "wood")
h.chimneys(C, H)
h.save()
