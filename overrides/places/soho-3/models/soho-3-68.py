from block import *

B, R, C, D = "brick", "brick:dark", "stone", "sash:dark"
h = Block("68", BASE | {B: (0x71573c, 0, .9), R: (0x50392a, 0, .9), C: (0x9a958a, 0, .8), D: (0x18222a, 0, .6),
                        "sash:green": (0x2a6a34, 0, .6), "sash:yellow": (0xc8a428, 0, .6)}, [(485, 1995, 672, 180)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 3.1
h.body(B, head)
F1, F2, F3 = (3.85, 5.35), (6.65, 8.2), (9.4, 10.75)
wins = []
def win(px, pw, h0, h1):
    wins.append((X(px - pw / 2), h0, X(px + pw / 2), h1))
for px, pw in ((530, 36), (581, 38), (733, 36), (846, 38), (935, 50), (1012, 52), (1232, 50), (1465, 56), (1560, 58), (1722, 62), (1832, 62)):
    for row in (F1, F2, F3):
        win(px, pw, *row)
for px, pw in ((783, 28), (1312, 42)):
    for row in (F1, F2):
        win(px, pw, row[0] + .15, row[1] - .2)
for px, pw in ((637, 32), (1095, 46)):
    win(px, pw, 2.6, 3.8)
    win(px, pw, 8.3, 9.5)
win(557, 38, 1.0, 2.1)
win(973, 55, .9, 2.15)
# Doors: two arched ones with steps, and the double gate.
arches = []
for px in (732, 1240):
    a, b = X(px - 24), X(px + 24)
    c = (a + b) / 2
    arches.append(f.opening(c, (b - a) / 2, .3, 2.95, True, 6))
gate = s.box(X(787), .04, X(878), 2.65)
h.face(B, DEEP, H, arches + [gate])
for q in arches:
    f.reveal(R, q, -.25, 0)
    f.relief(D, q, -.25, -.25, "none")
    f.relief(R, q.buffer(.28, quad_segs=2).difference(q).intersection(s.box(0, 1.9, W, 9)), 0, .05, "holes")
    x0, _, x1, _ = q.bounds
    for a in (x0 - .45, x1 + .1):
        f.box(R, a, a + .35, 0, .8, 0, .14)
    f.box(C, x0, x1, 0, .3, -.25, .12)
    f.box("sash", (x0 + x1) / 2 - .12, (x0 + x1) / 2 + .12, 3.2, 3.32, 0, .12)
h.door(gate, B, D, 0, -.2, False, D)
f.box(D, (gate.bounds[0] + gate.bounds[2]) / 2 - .03, (gate.bounds[0] + gate.bounds[2]) / 2 + .03, .04, 2.65, -.2, -.17)
f.box("sash", X(763), X(790), 2.75, 3.05, 0, .03)
for x0, y0, x1, y1 in wins:
    q = s.box(x0, y0, x1, y1)
    f.relief("glass", q, .006, .006, "none")
    f.relief("sash", q.buffer(.07, join_style="mitre").difference(q), .022, .022, "none")
    f.relief("sash", s.box(x0, (y0 + y1) / 2 - .03, x1, (y0 + y1) / 2 + .03), .015, .015, "none")
    f.box(R, x0 - .1, x1 + .1, y1 + .07, y1 + .27, 0, .02, (0, 3, 4, 5))
    f.box(C, x0 - .1, x1 + .1, y0 - .16, y0 - .07, 0, .07, (0, 3, 4, 5))
for px in (607, 890, 1060, 1640):
    f.box(D, X(px), X(px) + .12, .3, H - .3, 0, .08, (0, 4))
h.band(R, 190, .2, .08)
h.parapet(B, H, D)
# The two small shops under one long canopy. Their boards cannot be read.
for a, b, col in ((1375, 1512, "sash:green"), (1560, 1727, "sash:yellow")):
    f.box(col, X(a), X(b), 0, 3.0, 0, .08)
    f.relief("glass", s.box(X(a + 38), .95, X(b - 18), 2.35), .09, .09, "none")
    f.relief(D, s.box(X(a + 8), .04, X(a + 32), 2.35), .09, .09, "none")
    f.box(col, X(a), X(b), 2.5, 3.0, .08, .13)
f.relief(D, s.box(X(1760), .1, X(1960), 2.5), .006, .006, "none")
f.box(C, X(1375), W, 3.2, 3.4, 0, .6)
h.save()
