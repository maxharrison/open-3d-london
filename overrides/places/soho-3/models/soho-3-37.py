from t37_h3 import *

B, D, R = "brick", "sash:dark", "red"
h = House("37", BASE | {B: (0x675344, 0, .9), "stucco": (0xe3e0d8, 0, .85), D: (0x17181a, .1, .5), R: (0xb03a34, 0, .6),
                        "wood": (0x8a6a45, 0, .7), "gold": (0xc8a868, .3, .4), "lamp": (0xffc060, 0, .4)}, (110, 470, 895, 150, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(150), Y(675)
h.shell(B, head, H)
upper(h, B, head, H, (213, 357), ((580, 678), (420, 506), (278, 346)))
flat = s.box(X(140), .05, X(190), 2.6)
win = s.box(X(198), .65, X(362), 2.75)
door = s.box(X(382), .05, X(432), 2.6)
h.face(D, DEEP, head, [flat, win, door])
h.door(flat, D, D, .75, -.25, False, D)
h.door(door, D, R, .75, -.25, False, D)
h.shopwin(win, D, 2, D)
f.relief("sash", s.box(X(396), 1.2, X(420), 1.7), -.23, -.23, "none")
x0, _, x1, _ = win.bounds
f.box(R, x0 + .02, x0 + .14, .7, 2.3, -.15, -.13, (4,))
f.box(R, x1 - .14, x1 - .02, .7, 2.3, -.15, -.13, (4,))
f.relief(D, s.box(x0, .1, x1, .5), .012, .012, "none")
for a, b in ((112, 136), (193, 197), (365, 378), (436, 465)):
    f.box(D, X(a), X(b), 0, Y(730), 0, .07)
f.box(D, 0, W, Y(730), Y(700), 0, .1)
f.box("stucco", 0, W, head, head + .12, 0, .18)
f.box("stucco", 0, W, Y(700), head, 0, .12)
h.sign("ROMANYS", X(225), X(345), Y(727), Y(702), .11, R, .19)
corbels(h, head)
h.goods(1.2, 5.2, (1.4,), ("wood", "gold", "sash"), 1, -2.35, .5)
h.chimneys(B, H)
h.save()
