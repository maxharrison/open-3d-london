from block import *
from strokes_h3 import sign
Block.sign = sign
B, P, IN = "brick", "stucco", "stucco:in"
H = 12.6
h = Block("51", BASE | {B: (0x66563f, 0, .9), "brick:light": (0x8f7a50, 0, .9), P: (0xe4e4e0, 0, .85), IN: (0xcfc4ac, 0, .8), "sash:navy": (0x1a2450, 0, .5),
                        "sash:blue": (0x2c4ea0, 0, .5)}, [(126, 412, 748, 150)], H)
head = 3.4
h.body(B, head, inner=IN)
f, X, Y, W = h.f, h.X, h.Y, h.W
ups = [w for y0, y1 in ((455, 548), (316, 388), (192, 263)) for w in h.wins([(178, 232), (298, 352)], y0, y1)]
floor = Y(550)
h.face(B, floor, H, ups)
for w in ups:
    h.win(w, B, 1, 2, -.14, "stone")
    f.surround("sash", w, .05, 0, .02, False)
    x0, _, x1, y1 = w.bounds
    f.relief("brick:light", s.Polygon([(x0 - .05, y1 + .05), (x1 + .05, y1 + .05), (x1 + .2, y1 + .33), (x0 - .2, y1 + .33)]), .012, .012, "none")
door = s.box(X(146), .05, X(189), Y(640))
aw = s.Polygon([(X(255), Y(706)), (X(332), Y(706)), *[(X(x), Y(y)) for x, y in ((332, 618), (322, 609), (308, 604), (294, 602), (279, 604), (265, 609), (255, 618))]])
h.face(P, DEEP, floor, [door, aw], .02)
h.door(door, P, "sash:navy", 0, -.2, False, "sash:navy")
h.win(aw, P, 1, 2, -.16, "stone", "sash", False)
for k in range(9):
    y = Y(700) + k * .2
    f.box("iron", X(257), X(330), y, y + .03, -.155, -.14)
f.surround(P, aw, .09, .02, .06, False)
f.box("iron", X(131), X(215), 2.38, 2.86, 0, .07)
h.sign("PRIVATE EYE", X(135), X(211), 2.48, 2.76, .07, "sash", .15)
f.box(P, 0, W, floor - .06, floor + .06, 0, .08)
f.relief("sash:blue", s.Point(X(264), Y(501)).buffer(.3, quad_segs=4), .01, .04)
for k in range(4):
    f.box("sash", X(264) - .18 + .02 * (k % 2), X(264) + .18 - .02 * (k % 2), Y(501) + .1 - k * .07, Y(501) + .13 - k * .07, .04, .045)
for a, py in ((222, 587), (376, 605), (399, 607)):
    f.box("sash", X(a), X(a + 10), Y(py + 10), Y(py), .02, .12)
f.box("iron", X(193), X(200), 1.0, 1.4, .02, .05)
f.box("iron", X(220), X(236), .6, .75, .02, .04)
f.box("iron", X(406), X(411), .1, H - .5, .02, .08)
h.parapet(B, H, "stone")
f.box("stone", 0, W, H - .18, H, 0, .06)
h.chimneys(B, H)
h.save()
