from q_h2 import *
P, F, K = "stone:cream", "stone:joint", "iron:black"
h = blk("38", [(232, 510, 798, 45)], {P: (0xcdc6ac, 0, .8), F: (0xaea68c, 0, .8), K: (0x25272a, .2, .6), "stucco": (0xdcdcd8, 0, .8), "lamp:orange": (0xe8a030, 0, .5)}, 13.5)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(548)
h.body(P, head, inner="stucco:in", floor="wood")
wins = [(px(h, a, b, c, d), n) for c, d, n in ((132, 215, 1), (285, 374, 1), (455, 538, 4)) for a, b in ((271, 321), (355, 405), (442, 493))]
h.face(P, head, H, [w for w, _ in wins])
for w, n in wins:
    h.win(w, P, n, 4 if n == 4 else 2, -.16, None)
    x0, y0, x1, y1 = w.bounds
    f.box(F, x0, x1, y0 - .14, y0, -.03, .05)
for a, b in ((232, 262), (328, 347), (413, 434), (501, 510)):
    board(h, P, a, b, 110, 545, .07)
for y in (244, 408):
    for a in (372,):
        board(h, F, a, a + 16, y, y + 13, .03)
for y in (262, 430):
    for a, b in ((271, 321), (355, 405), (442, 493)):
        board(h, F, a, b, y, y + 4, .02)
for a in (262, 343, 430, 497):
    board(h, K, a, a + 3, 405, 470, .09, .07)
board(h, F, 232, 510, 78, 90, .1)
h.parapet(P, H, F)
win, d14 = px(h, 266, 435, 640, 793), door_box(h, 450, 505, 668)
sign = px(h, 450, 505, 640, 662)
h.face(K, DEEP, head, [win, d14, sign])
h.shopwin(win, "stucco", 1, "wood")
for a in (352, 385):
    board(h, "wood", a, a + 3, 643, 790, -.13, -.17)
h.door(d14, "stucco", "wood", 0, -.9, True, "wood")
f.relief("lamp:orange", sign, -.03, -.03, "none")
f.reveal(K, sign, -.03, 0)
word(h, "14A", 463, 493, 644, 658, -.03, K, .18)
board(h, K, 232, 510, 545, 560, .13)
board(h, "stucco", 240, 266, 610, 798, .06)
board(h, "stucco", 435, 449, 610, 798, .06)
board(h, "stucco", 505, 510, 610, 798, .06)
board(h, "stucco", 240, 510, 605, 638, .11)
word(h, "14", 256, 282, 611, 632, .11, K, .22)
board(h, "wood", 241, 255, 690, 740, .1, .06)
interior(h, X(266), X(435), 2, ("sash", "wood", "iron"))
f.lathe("lamp", X(318), -.6, [(.02, 2.5), (.28, 2.35), (.02, 2.2)], 8)
h.save()
