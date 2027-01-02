from q_h2 import *
P, T, F = "stucco", "stucco:trim", "stucco:dark"
h = blk("36", [(36, 378, 860, 105)], {P: (0x9ea294, 0, .85), T: (0xd6d8d0, 0, .8), F: (0x878c80, 0, .85), "iron:green": (0x343c37, .2, .6), "sash:frost": (0xb8c4c4, 0, .5), "stone:gold": (0xc8a866, .3, .4)}, 14.4)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(605)
h.body(P, head, inner="stucco:in", floor="wood")
xs = ((60, 117), (143, 230), (256, 316))
wins = [px(h, a, b, c, d) for c, d in ((150, 243), (335, 420), (515, 603)) for a, b in xs]
h.face(P, head, H, wins)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    wide = x1 - x0 > 1.3
    h.win(w, P, 3 if wide else 1, 1, -.14, None)
    f.box("sash", x0 + .05, x1 - .05, y1 - .34, y1 - .31, -.14, -.115, (0, 1, 3, 4, 5))
    for c in (x0 + .22, x1 - .22):
        f.box("sash", c - .012, c + .012, y0 + .05, y1 - .05, -.14, -.115, (0, 1, 2, 4))
frame = px(h, 48, 345, 292, 605).difference(px(h, 58, 332, 312, 606))
f.relief(T, frame, 0, .05)
board(h, F, 58, 332, 422, 505, .02)
for k in range(18):
    board(h, P, 61 + k * 15, 69 + k * 15, 426, 501, .06, .02)
board(h, T, 58, 332, 419, 424, .08)
board(h, T, 58, 332, 504, 511, .08)
f.relief(T, s.Polygon([(X(178), Y(285)), (X(197), Y(280)), (X(193), Y(338)), (X(182), Y(338))]), .05, .13)
for a, b in ((118, 142), (231, 255)):
    board(h, F, a, b, 314, 421, .025)
    board(h, F, a, b, 512, 605, .025)
board(h, T, 36, 378, 245, 262, .09)
f.cornice(T, 0, W, H - .4, H, .15, ends=False)
h.parapet(P, H, "slate")
# roof rail
board(h, "iron", 36, 370, 55, 59, -.2, -.25)
for k in range(17):
    board(h, "iron", 40 + k * 20, 43 + k * 20, 59, 105, -.22, -.24)
# ground floor: two doors and a covered window
d1, win, d2 = door_box(h, 52, 108, 722), px(h, 117, 277, 695, 848), door_box(h, 292, 350, 724)
fan1, fan2 = px(h, 52, 108, 692, 716), px(h, 292, 350, 692, 720)
h.face("iron:green", DEEP, head, [d1, win, d2, fan1, fan2])
h.door(d1, "iron:green", "iron:green", 0, -.2, True, "iron:green")
h.door(d2, "iron:green", "iron:green", 0, -.2, True, "iron:green")
h.win(fan1, "iron:green", 1, 1, -.1, None, "iron")
f.reveal("iron:green", fan2, -.05, 0)
f.relief("iron", fan2, -.05, -.05, "none")
word(h, "No 8", 298, 344, 697, 716, -.05, "stone:gold", .14)
h.win(win, "iron:green", 2, 1, -.12, None, "iron:green", True, "sash:frost")
for a, b in ((36, 50), (278, 290), (355, 378)):
    board(h, "iron:green", a, b, 690, 860, .06)
board(h, "iron:green", 36, 378, 605, 618, .12)
board(h, "iron", 364, 374, 770, 800, .1, .06)
h.save()
