from util_h4 import *

B, D, W_, N = "brick", "brick:dark", "wood", "sash:navy"
h = start("80", {B: (0xb3a278, 0, .9), D: (0x85765a, 0, .9), W_: (0x4a261a, 0, .6), N: (0x1e2c55, 0, .8), "sash:board": (0x1c2a26, 0, .6),
                 "gold": (0xd8bc6c, .2, .4), "green": (0x4c6a2c, 0, .9), "green:light": (0xd8b428, 0, .9), 
                 "stucco:in": (0xa87c50, 0, .85)}, (55, 550, 850, 145), 14.7)
h.keep = (N, "brick", "lamp", "wood")
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(612)
h.body(B, head, inner="stucco:in", floor="wood")
cols = ((140, 195), (270, 327), (406, 463))
first = [arched(h, a, b, 417, 550, 12).simplify(.03) for a, b in cols]
top = [arched(h, a, b, 222, 308, 10) for a, b in (cols[0], cols[2])]
blind = arched(h, 270, 329, 220, 308, 10)
ret = arched(h, 58, 72, 417, 550, 6), arched(h, 58, 72, 228, 308, 6)
h.face(B, head, H, first + top + [blind, *ret])
for w in first + top:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 2, 1, -.16, None)
    f.box("sash", x0, x1, (y0 + y1) / 2 - .04, (y0 + y1) / 2 + .04, -.16, -.11)
    sill(h, w, "stone")
    ring(h, D, w, .14, .025)
for w in (blind, *ret):
    f.reveal(D, w, -.08, 0)
    f.relief(B, w, -.08, -.08, "none")
    ring(h, D, w, .1, .03) if w is blind else None
    sill(h, w, "stone")
f.cornice(D, 0, W, Y(335), Y(312), .18, ends=False)
f.box(D, 0, W, Y(190), Y(183), 0, .05)
f.cornice(D, 0, W, Y(175), Y(148), .25, ends=False)
h.parapet(D, H, "slate")
for a, b in ((145, 210), (265, 335), (395, 470)):
    f.box("slate", X(a), X(b), H - .2, H + .6, -1.5, -.8)
    f.box("sash", X(a) + .1, X(b) - .1, H + .1, H + .5, -.8, -.77)
f.box("iron", X(497), X(528), Y(224), Y(200), 0, .02)
for a in (91, 225, 367, 488):
    f.box("iron", X(a), X(a + 10), Y(566), Y(553), 0, .1)
f.relief(N, s.Point(X(435), Y(576)).buffer(.23, quad_segs=3), .01, .04)
# Pub front in dark wood.
door = arched(h, 284, 349, 660, 850, 30).intersection(s.box(0, .05, W, 9))
w1 = s.box(X(72), .8, X(250), Y(712))
w2 = s.box(X(385), .8, X(535), Y(712))
h.face(W_, DEEP, head, [door, w1, w2])
h.door(door, W_, W_, .55, -.3, True, W_)
x0, y0, x1, y1 = door.bounds
f.box(W_, (x0 + x1) / 2 - .035, (x0 + x1) / 2 + .035, y0, y1 - .6, -.3, -.24)
ring(h, W_, door, .16, .09)
for w in (w1, w2):
    h.shopwin(w, W_, 3, W_)
    a, _, b, _ = w.bounds
    f.box(W_, a, b, .15, .65, 0, .04, (0,))
for a in (55, 255, 362, 533):
    f.box(W_, X(a), X(a + 20), 0, Y(640), 0, .1, (0, 4))
f.box("sash:board", 0, W, Y(640), Y(615), 0, .09)
f.cornice(W_, 0, W, Y(615), Y(600), .15, ends=False)
h.sign("JOHN SNOW", X(225), X(405), Y(639), Y(614), .095, "gold", .2)
for a, b in ((57, 258), (372, 549)):
    h.awning(N, X(a), X(b), Y(642), Y(692), .85, .24)
for a in (258, 367):
    f.box("green", X(a - 12), X(a + 12), Y(710), Y(690), .1, .14)
    0 and foliage(h, X(a - 14), X(a + 14), Y(697), 2, .18, ("green", "green:light"), .15)
    f.box("iron", X(a - 2), X(a + 2), Y(690), Y(655), .1, .14)
# Lantern and the hanging sign.
f.beam("iron", (X(312), Y(520)), (X(312), Y(550)), .04, .04, .35)
f.beam("iron", (X(312), Y(520)), (X(319), Y(510)), .04, .04, .1)
f.lathe("lamp", X(312), .35, [(.13, Y(600)), (.23, Y(568))], 4)
f.lathe("iron", X(312), .35, [(.27, Y(568)), (.05, Y(548))], 4)
f.box("sash:board", X(524), X(529), Y(548), Y(428), .15, .85)
f.box("gold", X(523), X(530), Y(430), Y(424), .12, .88)
f.box("gold", X(523), X(530), Y(554), Y(548), .12, .88)
f.box("iron", X(524), X(529), Y(420), Y(415), 0, .9)
f.box("iron", X(548), X(554), head, Y(170), 0, .11)
h.counter(1.2, 5.5, "wood", "wood")
h.goods(1.0, 6.0, (1.6,), ("sash", "gold", "wood"), 5)
h.lights(.8, 6.5, 2.4, -.8, 2)
h.save()
