from block import *

C, IN, D = "stone", "stucco:in", "sash:dark"
h = Block("101", BASE | {C: (0xd3cbbb, 0, .85), "stone:trim": (0xbfb6a4, 0, .85), IN: (0xece6d8, 0, .8), D: (0x1c1c1e, 0, .5), "sash:pink": (0xa8275c, 0, .6),
                         "wood": (0x9a7b52, 0, .7), "red": (0xb03830, 0, .6), "sash:blue": (0x2f6ea8, 0, .6), "lamp": (0xffe2a0, 0, .4)},
          [(161, 364, 849, 325)], 14.8)
f, X, Y, W = h.f, h.X, h.Y, h.W
H = h.H
T = "stone:trim"
h.body(C, Y(730), inner=IN, floor="wood")
rows = ((648, 698), (551, 604), (453, 501))
ws = [h.rect(204, 308, a, b) for a, b in rows]
door = s.box(X(189), .15, X(220), Y(749))
win = s.box(X(227), Y(840), X(282), Y(755))
d2 = s.box(X(285), .1, X(323), Y(755))
h.face(C, DEEP, H, ws + [door, win, d2])
for w in ws:
    x0, y0, x1, y1 = w.bounds
    f.reveal(C, w, -.18, 0)
    f.relief("glass", w, -.18, -.18, "none")
    for k in range(9):
        a = x0 + (x1 - x0) * k / 8
        f.box("sash", a - .03, a + .03, y0, y1, -.18, -.14 if k % 2 else -.1, (0, 1, 4))
    for y in (y0, y0 + (y1 - y0) * .55, y1 - .07):
        f.box("sash", x0, x1, y, y + .07, -.18, -.11, (4,))
    f.box(T, x0 - .15, x1 + .15, y0 - .16, y0, -.02, .12)
    f.box(T, x0 - .15, x1 + .15, y1 + .04, y1 + .2, 0, .1)
for y0, y1 in ((625, 642), (525, 545)):
    f.box(C, X(202), X(312), Y(y1), Y(y0), 0, .05)
for a, b in ((165, 196), (322, 362)):
    f.box(C, X(a), X(b), Y(700), Y(375), 0, .07)
    f.box(T, X(a), X(b), Y(390), Y(375), .07, .13)
for a in (183, 338):
    f.bump(T, X(a), Y(497), .2, .07, .1, 5)
    f.bump(T, X(a), Y(515), .12, .07, .08, 5)
f.box(T, X(196), X(322), Y(440), Y(425), 0, .12)
f.cornice(C, 0, W, Y(405), Y(385), .16, ends=False)
f.row(T, 0, W, .36, .14, Y(372), Y(355), 0, .22)
f.cornice(T, 0, W, Y(355), H - .05, .42, ends=False)
h.parapet(C, H)
h.chimneys(C, H)
f.box(D, 0, W, Y(742), Y(712), 0, .1)
f.box(D, 0, W, Y(713), Y(705), 0, .14)
House.sign(h, "MORE THAN NEWS", X(208), X(345), Y(733), Y(721), .11, "sash", .15)
f.box("lamp", X(228), X(325), Y(752), Y(744), 0, .07)
h.door(door, C, "sash:pink", .65, -.2)
h.win(win, C, 1, 1, -.12, None, D, False, "clear")
h.door(d2, C, D, .35, -.25, True, D)
for a, b in ((167, 184), (330, 360)):
    f.box(C, X(a), X(b), 0, Y(742), 0, .08)
    f.bump(T, (X(a) + X(b)) / 2, Y(772), .14, .08, .07, 5)
h.goods(1.0, 4.4, (.9, 1.4, 1.9), ("red", "sash:blue", "sash", "wood"), 8, size=.24)
h.counter(1.2, 2.4, d=-1.4)
h.lights(1.0, W - .6, Y(730) - .15)
h.save()
