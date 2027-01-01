from h6_h6 import *
B, T, D, O = "brick", "stucco", "sash:dark", "stucco:orange"
h = start("134", {B: (0x84422e, 0, .9), T: (0xd9d2c0, 0, .85), D: (0x1a1b1d, 0, .5), O: (0xb87a2c, 0, .8), "sash:red": (0x8a3030, 0, .6)}, (127, 582, 948, 340), 15.2)
H = h.H
head = body(h, B, 800, cap=0)
f, X, Y, W = h.f, h.X, h.Y, h.W
side = [(171, 199), (478, 513)]
ws = [h.rect(p, q, y0, y1) for y0, y1 in ((517, 577), (626, 686), (733, 788)) for p, q in ((170, 201), (476, 512))]
ws += [h.rect(p, q, y0, y1) for p, q, y0, y1 in ((176, 206, 388, 430), (259, 297, 388, 430), (318, 359, 388, 430), (380, 423, 388, 430), (478, 513, 388, 430))]
bays = [h.rect(254, 410, 735, 787), h.rect(254, 408, 619, 684), f.opening((X(255) + X(412)) / 2, (X(412) - X(255)) / 2, Y(573), Y(490))]
h.face(B, head, H, ws + bays)
for w in ws:
    h.win(w, B, 1, 2, sill="stone")
for w in bays:
    h.win(w, T, 4, 1, -.14, "stone", "sash", False)
for y0, y1 in ((684, 735), (573, 619)):
    f.box(T, X(252), X(413), Y(y1), Y(y0), -.05, .04, (4,))
h.band(T, 797, .3, .12)
for p, q in ((152, 240), (428, 540)):
    h.band(T, 598, .18, .05, X(127), X(240)) if p == 152 else h.band(T, 598, .18, .05, X(428), X(580))
for p in (130, 215, 435, 545):
    f.box(B, X(p), X(p + 30), Y(790), Y(500), 0, .05, (4,))
    f.box(T, X(p - 2), X(p + 32), Y(500), Y(468), 0, .1, (4,))
line_pts = [(127, 468), (235, 468), (333, 446), (431, 468), (582, 468)]
for (p0, q0), (p1, q1) in zip(line_pts, line_pts[1:]):
    f.beam(T, (X(p0) + .02, Y(q0)), (min(X(p1), W - .02), Y(q1)), .26, .2, .05)
f.cornice(T, 0, W, H - .18, H, .14, ends=False)
h.parapet(B, H, T)
# The set back roof storey.
h.prism(B, h.slab(1.5, 11), H - .35, 17.3, "slate")
d76 = door(h, 156, 203, 858, T, D, glazed=True, light=.5)
w1 = shop(h, 236, 318, 935, 862, T, 3, D)
w2 = shop(h, 338, 418, 935, 862, T, 3, D)
d3 = door(h, 456, 522, 860, D, D, glazed=True, light=.35)
h.face(T, DEEP, head, [d76, w1, w2, d3])
h.sign("76", X(166), X(196), Y(838), Y(824), .02, D, .17)
f.box(B, X(152), X(210), Y(856), Y(840), 0, .02, (4,))
for a, b in ((228, 342), (346, 580)):
    h.awning(O, X(a), min(X(b), W - .02), Y(820), Y(856), .6, .1)
store(h, 236, 318, ("sash", "wood", "sash:red"), 5)
store(h, 338, 418, ("sash:red", "sash", "lamp"), 5)
h.chimneys(B, 17.6)
h.save()
