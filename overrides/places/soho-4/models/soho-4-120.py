from block import *

B, D, P = "brick", "sash:dark", "stucco:white"
h = Block("120", BASE | {B: (0x4f443d, 0, .92), D: (0x18171a, 0, .5), P: (0xe2e0d8, 0, .8), "sash": (0xe6e4dc, 0, .6),
                         "green": (0x344d26, 0, .9), "lamp": (0xffd890, 0, .4), "sash:blue": (0x7d93a8, 0, .6),
                         "wood": (0x8a6a44, 0, .7), "in": (0xf0dcb0, 0, .85)}, [(303, 613, 650, 140)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(498)
h.body(B, head, floor="wood")
up = h.wins([(356, 405), (470, 525)], 210, 290)
low = h.wins([(356, 405), (470, 525)], 355, 442)
h.face(B, head, H, up + low)
for w in up + low:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 2, 2, -.14, None)
    f.relief(P, w.buffer(.09, join_style="mitre").difference(w).intersection(s.box(0, y0, W, y1)), -.02, .04)
    f.relief(P, s.Polygon([(x0 - .09, y1), (x1 + .09, y1), (x1 + .24, y1 + .36), (x0 - .24, y1 + .36)]), 0, .08)
    f.box(P, x0 - .16, x1 + .16, y0 - .14, y0, -.02, .11, (4,))
h.parapet(B, H, "slate")
f.box(D, 0, W, H + .3, H + .35, -.15, -.1)
for k in range(7):
    a = .15 + k * (W - .3) / 6
    f.box(D, a - .02, a + .02, H + .07, H + .3, -.15, -.11, (0, 1))
top = Y(450)
doorL = s.box(X(318), 0, X(343), Y(520))
w1 = s.box(X(349), .5, X(427), Y(545))
door = s.box(X(434), .2, X(480), Y(545))
w2 = s.box(X(486), .5, X(600), Y(545))
h.face(D, DEEP, top, [doorL, w1, door, w2], .02)
h.door(doorL, D, D, .3, frame=D)
h.door(door, D, D, .35, glazed=True, frame=D, d=-.4)
h.shopwin(w1, D, 2, D)
h.shopwin(w2, D, 3, D)
f.box(P, X(434), X(480), 0, .2, -.4, .06)
h.sign("SUBDUED", X(420), X(505), Y(475), Y(460), .05, "sash", .14)
f.cornice(D, 0, W, top - .1, top + .06, .15, ends=False)
for k in range(13):
    a = .2 + k * (W - .4) / 12
    f.bump("green", a, Y(428) + .13 * ((k * 5) % 3 - 1), .3 + .07 * (k % 3), 0, .14, 6)
h.lamp(345, 505, D) if False else None
f.box(P, X(303), X(322), Y(420), Y(390), 0, .14) if False else None
# Plain dress forms in the lit windows.
for x, top_, n in ((368, "sash", "sash:blue"), (397, "sash", "sash"), (512, "sash", "sash:blue"), (548, "wood", "sash"), (580, "sash", "sash")):
    c = X(x)
    f.box(D, c - .02, c + .02, .04, .6, -.62, -.58, (0, 1))
    f.box(n, c - .12, c + .12, .55, 1.2, -.68, -.52, (0,))
    f.box(top_, c - .17, c + .17, 1.2, 1.68, -.68, -.52)
    f.box("sash", c - .05, c + .05, 1.68, 1.8, -.64, -.56)
for a, b in ((1.0, 2.0), (3.9, 5.4)):
    f.box("sash", a, b, .04, .5, -1.0, -.4, (0,))
h.goods(1.0, 5.4, (1.4, 1.9), ("sash", "sash:blue", "wood"), 9)
h.lights(.9, 5.6, 2.35, -.5, 6)
h.chimneys(B, H)
h.save()
