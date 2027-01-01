from mine_h1 import *

S, Yl, D, F = "stucco", "stucco:yellow", "sash:dark", "sash:frame"
h = Block("16", MATS | {S: (0xbdbbb2, 0, .85), Yl: (0xe8be12, 0, .6), D: (0x2a2c2f, 0, .6), F: (0x474d52, .2, .5), "red": (0xb86a6a, 0, .6)},
          [(197, 562, 752, 305)], 13.5)
f, X, Y, W = view(h)
H, head = 13.5, 3.2
h.body(S, head, inner=IN, floor="wood")
top = h.rect(232, 525, 346, 415)
big = h.rect(228, 519, 450, 610)
h.face(S, head, H, [top, big])
h.win(top, S, 7, 1, -.15, None, F)
h.win(big, S, 7, 1, -.25, None, F)
x0, y0, x1, y1 = big.bounds
f.box(F, x0, x1, Y(551), Y(509), -.25, -.2, (4,))
f.box(F, x0, x1, Y(556), Y(551), -.25, -.17, (4,))
f.relief(S, big.buffer(.14, join_style="mitre").difference(big), 0, .08)
for a in range(236, 520, 41):
    f.box(F, X(a), X(a + 36), Y(335), Y(322), 0, .03, (4,))
h.parapet(S, H)
for a in (442, 478, 508, 540):
    f.beam("iron", (X(a), H), (X(a + 8), H + .8), .07, .07, -.5)
f.beam("iron", (X(450), H + .8), (X(548), H + .8), .07, .07, -.5)
pink = s.box(X(235), .03, X(262), 2.5)
win = s.box(X(309), .95, X(420), 2.45)
door = s.box(X(467), .03, X(501), 2.45)
h.face(Yl, DEEP, 3.25, [pink, win, door], s0=X(272))
h.face(D, DEEP, 3.25, [pink], s1=X(272))
h.door(pink, D, "red", 0, -.35, True, D)
h.shopwin(win, Yl, 3, D)
h.door(door, Yl, "wood", .3, -.5, True, D)
f.box("stone", X(272), X(309), 0, .95, 0, .02, (4,))
f.box("stone", X(420), X(467), 0, .95, 0, .02, (4,))
board(h, "L'ETO", X(272), X(553), 2.65, 3.3, Yl, D, d=.12, size=.36)
f.box(D, X(197), X(272), 2.65, 3.3, 0, .06)
h.sign("L'ETO", X(340), X(390), 1.9, 2.15, -.13, "sash", .18)
f.box("wood", X(312), X(418), .95, 1.25, -.5, -.25)
for k in range(8):
    f.bump("lamp", X(318 + k * 13), 1.33, .12, -.35, .08, 5)
inside(h, X(280), X(465), 2, True)
h.save()
