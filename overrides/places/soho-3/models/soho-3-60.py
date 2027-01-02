from block import *

B, R, D, C = "brick", "brick:dark", "sash:dark", "stone:dark"
h = Block("60", BASE | {B: (0x8c4c36, 0, .9), R: (0x6a3325, 0, .9), D: (0x17181a, 0, .6), C: (0x44393a, 0, .85),
                        "red": (0xa82c24, 0, .6), "lamp": (0xffe0a0, 0, .4), "in": (0x7a3038, 0, .8), "wood": (0x6a4026, 0, .7)},
          [(50, 560, 862, 170), (0, 392, 862, 148)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 3.6
h.body(B, head)
ups = [h.wins([(125, 237), (364, 484)], a, b) for a, b in ((481, 598), (289, 390))]
h.face(B, head, H, sum(ups, []))
for k, row in enumerate(ups):
    for q in row:
        h.win(q, B, 3, 2, -.17, C)
        x0, y0, x1, y1 = q.bounds
        f.box(R, x0 - .14, x1 + .14, y1, y1 + .25, 0, .04, (4,))
        if k == 0:
            for a, b in ((x0 - .4, (x0 + x1) / 2 - .1), ((x0 + x1) / 2 + .1, x1 + .4)):
                f.box(R, a, b, y1 + .55, y1 + .72, 0, .08, (4,))
        f.box(R, (x0 + x1) / 2 - .11, (x0 + x1) / 2 + .11, y1 + .25, y1 + .75, 0, .07, (4,))
f.box("sash", X(511), X(538), Y(597), Y(570), 0, .03)
f.cornice(C, 0, W, Y(232), Y(170), .34, ends=False)
h.parapet(B, H, C)
win = s.box(X(135), 1.0, X(280), 2.4)
d1 = s.box(X(285), .04, X(385), 2.4)
d2 = s.box(X(432), .04, X(490), 2.55)
h.face(D, DEEP, head, [win, d1, d2])
h.shopwin(win, D, 2, D)
h.door(d1, D, D, 0, -.14, False, D)
h.door(d2, D, D, 0, -.2, False, D)
f.box(D, 0, X(405), 2.75, 3.65, 0, .11)
f.box(D, 0, W, 3.9, 4.2, 0, .13)
for a in (405, 492):
    f.box(D, X(a), X(a + 22), 0, 3.9, 0, .09)
    f.box(D, X(a) - .05, X(a + 22) + .05, 3.6, 3.9, .09, .14)
for a in (100, 170, 260):
    h.lamp(a, 670, D)
f.box("red", X(372), X(390), Y(678), Y(657), .02, .12)
f.box("lamp", X(455), X(470), 2.85, 3.0, .03, .12)
f.box("sash", X(467), X(482), 1.9, 2.15, -.2, -.16)
for a in (295, 318, 336):
    f.box(D, X(a), X(a) + .2, Y(628), Y(602), 0, .1)
for k in range(5):
    f.box("iron", X(510) + k * .2, X(510) + k * .2 + .04, 0, 1.0, .08, .12)
f.box("iron", X(505), W, 1.0, 1.06, .07, .13)
h.table(X(200), -1.2)
h.use(1)
h.face(B, DEEP, H, [])
h.parapet(B, H, C)
h.use(0)
h.save()
