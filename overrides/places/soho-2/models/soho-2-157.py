from mine_h8 import *

B, D, P = "brick", "stucco:dark", "sash:grey"
h = Block("157", BASE | WARM | {B: (0xcfcabd, 0, .9), D: (0x24262a, 0, .6), P: (0x4a5058, 0, .6), "sash:blue": (0x2c5c9c, 0, .5)},
          [(135, 480, 900, 330)], 14.0)
H, f, X, Y, W = h.H, h.f, h.X, h.Y, h.W
head = 3.9
h.body(B, head, inner="in")
door = R(h, 150, 212, 748, 888)
slats = R(h, 283, 412, 752, 900)
left = [R(h, 176, 244, 352, 388), R(h, 172, 234, 468, 518), R(h, 162, 224, 605, 665)]
bay = [R(h, 297, 424, 350, 428), R(h, 292, 412, 472, 542), R(h, 283, 402, 612, 690)]
h.face(B, head, H, left + bay)
for w in left:
    h.win(w, B, 2, 1, -.14, D, P)
    h.lintel(D, w, .12, .06, .12)
for w in bay:
    h.win(w, B, 3, 1, -.18, None, P)
    x0, y0, x1, y1 = w.bounds
    f.box(P, x0 - .05, x1 + .05, y0 - .85, y0, 0, .04)
    f.box(D, x0 - .15, x1 + .2, y1, y1 + .18, 0, .14)
for a in (283, 420):
    f.box(D, X(a), X(a + 12), head, H - .3, 0, .03, (4,))
h.face(D, DEEP, head, [door, slats], .02)
h.door(door, D, "iron", .5, -.18, False, "iron")
f.reveal(D, slats, -.2, .02)
f.relief("iron", slats, -.2, -.2, "none")
x0, y0, x1, y1 = slats.bounds
for k in range(8):
    c = x0 + (k + .5) * (x1 - x0) / 8
    f.box(D, c - .04, c + .04, 0, y1, -.2, -.08, (0, 1, 4))
f.box(D, 0, W, head - .05, head + .08, 0, .08)
disc = s.Point(X(338), Y(715)).buffer(.28, quad_segs=3)
f.relief("sash:blue", disc, .04, .06)
for a, b in ((240, 268), (390, 330)):
    f.beam("iron", (X(a), Y(600)), (X(a), Y(570)), .04, .04, .15)
    f.beam("iron", (X(a), Y(570)), (X(b if b > a else 355), Y(570)), .04, .04, .15)
f.box("iron", X(137), X(143), head, H, 0, .1)
roof_edge(h, B, H, D)
h.chimneys(B, H)
h.save()
