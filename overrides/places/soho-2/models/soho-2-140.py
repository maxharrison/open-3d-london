from block import *

B, C, IN = "brick", "stucco", "stucco:in"
D, A = "sash:dark", "iron:alu"
h = Block("140", BASE | {B: (0x8a744c, 0, .9), C: (0xdddcd5, 0, .85), IN: (0xbfae90, 0, .8), D: (0x26282b, .2, .5), A: (0x83878a, .4, .5),
                         "wood": (0x8a6c4c, 0, .7), "green": (0x3c6038, 0, .7), "lamp": (0xffd890, 0, .4)},
          [(220, 835, 765, 165)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(560)
h.body(B, head, inner=IN, floor="wood")
r1 = [h.rect(a, b, 215, 298) for a, b in ((300, 373), (405, 478), (513, 588), (625, 700), (738, 813))]
r2 = [h.rect(a, b, 385, 474) for a, b in ((302, 376), (410, 486), (522, 600), (637, 715), (745, 818))]
shop = s.box(X(272), .02, X(790), Y(605))
bands = [s.box(X(272), Y(305), W - .05, Y(190)), s.box(X(262), Y(480), X(835) - .35, Y(375))]
h.face(B, Y(480), H, r1 + r2 + bands)
for b, ws in zip(bands, (r1, r2)):
    f.relief(C, b.difference(s.union_all(ws)), .012, .012, "none")
    x0, y0, x1, _ = b.bounds
    f.box("stone", x0 - .1, x1 + .05, y0 - .1, y0, 0, .08, (4,))
for w in r1 + r2:
    x0, y0, x1, y1 = w.bounds
    h.win(w, C, 2, 1, -.14, None, A)
    f.box(A, (x0 + x1) / 2, x1 - .04, y0 + (y1 - y0) * .6, y0 + (y1 - y0) * .6 + .04, -.14, -.115, (3, 4, 5))
h.face(C, DEEP, Y(480), [shop], .02)
f.box("stone", 0, W, Y(483), Y(475), 0, .07, (4,))
x0, y0, x1, y1 = shop.bounds
f.reveal(C, shop, -.35, .02)
f.box(A, x0, x1, y1, Y(563), .02, .1, (4,))
for k in range(1, 4):
    y = y1 + k * (Y(563) - y1) / 4
    f.box(D, x0, x1, y - .012, y + .012, .1, .11, (1, 3, 4, 5))
# The glazed door at the right, and the open way in beside it.
door = s.box(X(640), .04, X(745), y1)
h.door(door, C, D, .45, -.35, True, A)
f.box(A, X(632), X(640), 0, y1, -.4, -.25, (0, 4))
f.box(A, X(748), x1, 0, y1, -.4, -.3, (0, 4))
f.relief("clear", s.box(X(748), .04, x1, y1), -.34, -.34, "none")
f.box(A, x0, x0 + .12, 0, y1, -.35, -.1, (0, 4))
# The glass screen at the back of the way in.
for a in (300, 360, 420, 480, 540, 600):
    f.box(D, X(a), X(a) + .07, .04, 2.9, -2.43, -2.38, (0, 1, 3, 4, 5))
f.box(D, X(290), X(620), 2.2, 2.28, -2.43, -2.37, (3, 4, 5))
h.lights(1.0, W - 1.0, 2.75, -1.0, 6)
h.lights(2.0, W - 3.0, 2.75, -1.9, 3)
for a in (330, 420, 505, 590):
    f.lathe("iron", X(a), .0, [(.09, 0), (.08, .65), (.02, .72)], 6)
for a, b in ((230, 262), (757, 830)):
    f.box(D, X(a), X(b), 0, .55, 0, .12, (0, 4))
    for k in range(3):
        f.bump("green", X(a) + (k + .5) * (X(b) - X(a)) / 3, .75, .25, .02, .11, 5)
f.box(A, X(778), X(802), Y(700), Y(662), .02, .05)
h.keep = ("stucco:in",)
# Roof edge and two dormers.
f.box(D, 0, W, H - .32, H + .02, -.4, .14)
for a, b in ((343, 458), (537, 665)):
    w = s.box(X(a), H + .25, X(b), H + 1.55)
    f.box("sash", X(a) - .1, X(b) + .1, H - .3, H + 1.65, -2.2, -.75, (0,))
    f.relief("glass", w, -.74, -.74, "none")
    for k in (1, 2):
        c = X(a) + k * (X(b) - X(a)) / 3
        f.box("sash", c - .03, c + .03, H + .25, H + 1.55, -.75, -.72, (0, 1, 4))
    f.box(D, X(a) - .14, X(b) + .14, H + 1.65, H + 1.72, -2.24, -.68)
h.chimneys(B, H)
h.save()
