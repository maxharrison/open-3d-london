from block import *
from strokes_h3 import sign
Block.sign = sign
B, D, IN = "brick", "stucco:dark", "stucco:in"
H = 12.5
h = Block("53", BASE | {B: (0x907a52, 0, .9), "brick:dark": (0x7a6038, 0, .9), D: (0x202226, 0, .6), IN: (0xe4ddcc, 0, .8), "green": (0x2f5230, 0, .9),
                        "red": (0xb0302a, 0, .6), "wood": (0x5a4030, 0, .7), "lamp": (0xffe0a0, 0, .4)}, [(138, 425, 748, 150)], H)
head = 3.2
h.body(B, head, inner=IN, floor="wood")
f, X, Y, W = h.f, h.X, h.Y, h.W
ups = [w for y0, y1 in ((455, 540), (318, 382), (196, 258)) for w in h.wins([(198, 250), (317, 368)], y0, y1)]
floor = Y(556)
h.face(B, floor, H, ups)
for w in ups:
    h.win(w, B, 2, 3 if w.bounds[1] < 5 else 2, -.15, "stone")
    x0, y0, x1, y1 = w.bounds
    f.relief("brick:dark", s.Polygon([(x0, y1), (x1, y1), (x1 + .15, y1 + .33), (x0 - .15, y1 + .33)]), .012, .012, "none")
    f.box("iron", x0, x1, y0, y0 + .22, -.02, .12)
    f.box("green", x0 + .04, x1 - .04, y0 + .22, y0 + .36, -.02, .11, (0, 4))
door = s.box(X(161), .05, X(211), Y(621))
shopdoor = s.box(X(273), .05, X(317), Y(621))
win = s.box(X(324), Y(706), X(412), Y(621))
h.face(D, DEEP, floor, [door, shopdoor, win], .02)
h.door(door, D, D, .4, -.22, False, "sash")
f.surround("sash", door, .1, .02, .07, False)
h.door(shopdoor, D, D, 0, -.5, True, D)
h.shopwin(win, D, 1, D)
f.box("stone", 0, W, floor - .04, floor + .1, 0, .08)
f.box(D, X(282), X(405), Y(607), Y(578), .02, .07)
h.sign("FITZROVIA BARBERS", X(286), X(402), Y(600), Y(586) + .03, .07, "sash", .19)
h.sign("BARBER SHOP", X(327), X(378), Y(694), Y(684), -.1, "sash", .18)
f.box("iron", X(241), X(258), Y(630), Y(596), 0, .13)
for k in range(4):
    y = Y(626) + k * .15
    f.relief("red" if k % 2 == 0 else "sash", s.Polygon([(X(243), y), (X(256), y + .08), (X(256), y + .2), (X(243), y + .12)]), .14, .14, "none")
h.goods(X(270), W - .3, (1.4, 1.9), ("sash", "wood", "red"), 7)
for a in (340, 385):
    c = X(a)
    f.box("iron", c - .28, c + .28, .45, .6, -1.35, -.85)
    f.box("iron", c - .28, c + .28, .6, 1.25, -1.35, -1.23)
    f.box("sash", c - .05, c + .05, .04, .45, -1.15, -1.05)
    f.box("glass", c - .3, c + .3, 1.35, 2.3, -2.42, -2.4)
h.lights(X(280), X(410), 2.6, -1.0, 3)
h.parapet(B, H)
f.box("iron", 0, W, H + .5, H + .54, -.2, -.16)
for a in np.linspace(.1, W - .1, 6):
    f.box("iron", a - .015, a + .015, H, H + .5, -.2, -.17, (0, 1))
h.chimneys(B, H)
h.save()
