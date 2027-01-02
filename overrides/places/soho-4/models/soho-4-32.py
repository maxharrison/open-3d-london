from block import *

B, O = "brick", "stucco:orange"
h = Block("32", BASE | {B: (0x66523f, 0, .9), O: (0xd0771f, 0, .6), "stucco": (0x59625c, 0, .8), "stone": (0xcfccc3, 0, .8),
                        "wood": (0x7a5434, 0, .7), "in": (0xd8c8a8, 0, .8), "lamp": (0xffd890, 0, .4), "green": (0x3f6a40, 0, .8),
                        "black": (0x17191a, 0, .5)}, [(127, 388, 682, 47)], 11.6)
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = h.H, Y(495)
h.body(B, head, inner="in", floor="wood")
wins = h.wins([(177, 224), (278, 326)], 405, 488) + h.wins([(177, 224), (280, 327)], 255, 338) + h.wins([(179, 227), (281, 329)], 138, 204)
h.face(B, head, H, wins)
h.glaze(wins, B, 1, 2)
for i, w in enumerate(wins):
    f.surround("stone", w, .17, 0, .045, False)
    x0, y0, x1, y1 = w.bounds
    for c in (x0 - .1, x1 + .1):
        f.box("stone", c - .05, c + .05, y0 - .3, y0 - .1, 0, .09)
    if i < 2:
        f.box("stone", x0 - .27, x1 + .27, y1 + .28, y1 + .38, 0, .13)
        for c in (x0 - .1, x1 + .1):
            f.box("stone", c - .06, c + .06, y1 + .05, y1 + .28, 0, .1)
f.box("stone", 0, W, H, H + .08, -.35, .05)
f.box("stone", X(122), X(130), Y(500), Y(125), .02, .1)
f.box("slate", 0, W, head, Y(508) + .04, 0, .06)
# The orange shop front.
l = s.box(X(146), Y(624), X(177), Y(570))
lt = s.box(X(146), Y(558), X(177), Y(540))
sw = s.box(X(200), Y(624), X(310), Y(541))
dr = s.box(X(326), Y(676), X(364), Y(572))
dt = s.box(X(326), Y(560), X(364), Y(541))
h.face(O, DEEP, Y(512), [l, lt, sw, dr, dt])
h.shopwin(l, O, 1, O)
h.shopwin(lt, O, 1, O)
h.shopwin(sw, O, 1, O)
h.shopwin(dt, O, 1, O)
h.door(dr, O, O, glazed=True, frame=O)
f.box("black", X(346), X(358), Y(628), Y(603), 0, .04)
f.box("stone", X(322), X(370), 0, Y(676), 0, .14)
f.box(O, X(127), X(385), Y(534), Y(512), 0, .09)
f.box(O, X(127), X(385), Y(512), Y(508), 0, .14)
House.sign(h, "LUSH", X(138), X(205), Y(523) - .13, Y(523) + .13, .095, "black", .17)
for a, b in ((129, 142), (182, 196), (314, 322), (368, 384)):
    f.box(O, X(a), X(b), 0, Y(534), 0, .06)
    f.box(O, X(a) - .02, X(b) + .02, 0, .25, 0, .09)
for a, b in ((146, 178), (199, 311), (326, 363)):
    p = s.box(X(a), .2, X(b), Y(635))
    if a < 320:
        f.relief(O, p.difference(p.buffer(-.05, join_style="mitre")), 0, .04)
h.goods(.4, W - .4, (.9, 1.4, 1.9), ("green", "sash", "wood", "lamp"), 10)
f.box("wood", X(220), X(300), .04, .9, -1.4, -.8)
for k in range(6):
    f.box(("green", "sash")[k % 2], X(228 + 13 * k) - .07, X(228 + 13 * k) + .07, .9, 1.1, -1.2, -1.0)
h.lights(.4, W - .4, head - .4, -1.0, 4)
h.chimneys(B, H)
h.save()
