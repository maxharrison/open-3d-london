from block import *

B, C, K, IN = "brick", "stone", "sash:black", "stucco:in"
h = Block("54", BASE | {B: (0x5e4c44, 0, .9), C: (0xbcb6a8, 0, .85), K: (0x121314, .1, .45), IN: (0xb07a48, 0, .8),
                        "wood": (0x5a3420, 0, .6), "sash:gold": (0xd0a850, .3, .4), "green": (0x385c30, 0, .8),
                        "green:flower": (0xa83a48, 0, .8), "lamp": (0xffb850, 0, .4)}, [(190, 606, 752, 305)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(558)
h.body(B, head, inner=IN, floor="wood")
cols = [(237, 283), (325, 371), (414, 459), (504, 549)]
top, low = h.wins(cols, 374, 418), h.wins(cols, 476, 537)
h.face(B, head, H, top + low)
for row in (top, low):
    for w in row:
        h.win(w, C, 1, 2, -.18, None, split=False)
        x0, y0, x1, y1 = w.bounds
        f.relief(C, w.buffer(.2, join_style="mitre").difference(w).intersection(s.box(0, y0, W, 99)), .05, .05, "none")
        f.box(C, x0 - .3, x1 + .3, y1 + .2, y1 + .36, 0, .14, (4,))
        f.box(C, x0 - .26, x1 + .26, y0 - .16, y0, -.05, .13, (0, 4))
for w in top:
    x0, y0, x1, y1 = w.bounds
    for c in ():
        f.box(C, c - .07, c + .07, y0 - .42, y0 - .16, 0, .1, (4,))
    pass
f.box(C, 0, W, Y(462), Y(450), 0, .04, (4,))
f.box(C, 0, W, Y(342), Y(330), 0, .06, (4,))
f.box(C, 0, W, Y(330), Y(322), 0, .03, (4,))
f.cornice(C, 0, W, Y(326), H, .32, ends=False)
h.parapet(B, H, C)
f.beam("iron", (.05, head), (.05, Y(340)), .1, .1, .08)
# Flower boxes over the board
f.box(K, 0, W, head, head + .14, 0, .14)
for k in range(8):
    if k % 6 == 5:
        continue
    c = (k + .5) * W / 8
    f.bump("green", c, head + .3 + .08 * (k % 2), .25, .04, .11, 5)
    if k % 4 == 1:
        f.bump("green:flower", c + .15, head + .36, .11, .1, .06, 4)
# The pub front
op = [s.box(X(a), .05 if door else .8, X(b), Y(628)) for a, b, door in ((204, 248, 1), (258, 318, 0), (346, 424, 0), (444, 476, 1), (488, 522, 0), (532, 594, 0))]
h.face(K, DEEP, head, op, .02)
f.box(K, 0, W, Y(586), head, .02, .08, (4,))
h.sign("THE CROWN", X(325), X(478), Y(582), Y(564), .095, "sash:gold", .15)
for a in (238, 528):
    for dy, b in ((0, 46),):
        f.box("sash:gold", X(a + dy), X(a + b), Y(576 - dy), Y(574 - dy), .08, .09, (4,))
for k, w in enumerate(op):
    x0, y0, x1, y1 = w.bounds
    if k in (0, 3):
        h.door(w, K, "wood", .45, -.3, True, K)
    else:
        h.win(w, K, 2, 1, -.16, None, K, False, "clear")
        p = s.box(x0 + .08, .15, x1 - .08, y0 - .12)
        f.relief(K, p, .04, .04, "none")
for a in (198, 253, 336, 434, 481, 527, 598):
    f.box(K, X(a) - .07, min(X(a) + .07, W), 0, Y(586), .02, .11, (0, 4))
for a, b in ((254, 322), (346, 430)):
    h.awning(K, X(a), X(b), Y(593), Y(618), .6, .2)
h.sign("UPSTAIRS", X(266), X(312), Y(618) - .19, Y(618) - .01, .61, "sash", .12)
# Hanging sign, lantern and baskets
f.box("iron", X(400), X(403), Y(428), Y(420), 0, .6)
f.box("sash:gold", X(400), X(403), Y(522), Y(432), .14, .6)
f.box(K, X(399), X(404), Y(516), Y(438), .19, .55)
h.lamp(180, 590)
f.bump("green", X(198), Y(612), .24, .02, .13, 6)
h.counter(2.0, 7.0, "wood", K)
h.goods(1.5, 8.5, (1.6,), ("wood", "sash:gold", "green"), 4)
h.lights(1.2, 9.0, 2.5, -1.0, 2)
h.save()
