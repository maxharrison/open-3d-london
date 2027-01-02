from util_h3 import *

B, L, D, R = "brick", "brick:light", "sash:dark", "red"
h = House("39", BASE | {B: (0x62483a, 0, .9), L: (0x98815a, 0, .9), D: (0x1a1c1f, .1, .5), R: (0x571f1c, 0, .6),
                        "green": (0x27402c, 0, .7), "wood": (0x8a6a45, 0, .7), "gold": (0xb89350, .2, .5), "lamp": (0xffc060, 0, .4)}, (130, 458, 748, 97, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head, split = Y(97), Y(548), Y(400)
h.shell(B, head, H)
rows = [(435, 542), (276, 362), (137, 214)]
wins = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in ((171, 223), (270, 321), (369, 419))]
h.face(B, head, split, wins[:3])
h.face(L, split, H, wins[3:])
for i, w in enumerate(wins):
    h.win(w, "sash", 1, 2, -.16, "stone")
    h.lintel(B if i < 3 else L, w, .26, .02, .1)
f.box("stone", 0, W, H, H + .08, -.3, .05)
# Shop: red panelled side, canted window and the dark way in on the right.
side = s.box(X(158), .15, X(220), 2.75)
win = s.box(X(236), .55, X(392), 2.75)
door = s.box(X(396), .05, X(440), 2.75)
h.face(D, DEEP, head, [side, win, door])
h.door(side, D, R, 0, -.3, False, R)
x0, _, x1, _ = side.bounds
f.box("green", x0 + .2, x1 - .2, 1.0, 1.85, -.3, -.27)
for yy in (.95, 1.88):
    f.box("gold", x0 + .17, x1 - .17, yy, yy + .03, -.3, -.26)
h.door(door, D, D, .4, -.45, True, D)
f.reveal(D, win, -.16, 0)
bow(f, D, X(236), X(392), .55, 2.75, .13, -.15, .22, 5, 3)
for k in range(3):
    f.box("stone", X(262 + k * 40), X(276 + k * 40), .18, .3, .13 if k < 3 else 0, .15)
for a, b in ((135, 156), (223, 232), (442, 456)):
    f.box(D, X(a), X(b), 0, 3.0, 0, .08)
f.box(D, 0, W, 3.0, head - .15, 0, .1)
f.box(D, 0, W, head - .15, head, 0, .2)
for a in (250, 328):
    f.box("sash", X(a), X(a + 22), 2.95, 3.0, .04, .16)
for a in (265, 310, 355):
    f.box("sash", X(a), X(a + 6), 1.0, 2.0, -1.0, -.95)
    f.box("wood" if a != 310 else "iron", X(a) - .15, X(a + 6) + .15, 1.1, 1.9, -1.02, -1.0)
h.goods(1.3, 4.9, (.9, 1.6), ("wood", "sash", "iron", "gold"), 6)
h.lights(1.2, 4.9, 2.5, -.8, 3)
h.chimneys(L, H)
h.save()
