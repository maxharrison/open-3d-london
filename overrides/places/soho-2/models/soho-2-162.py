from mine_h8 import *

B, P, W_, Db = "brick", "stucco:stone", "wood", "brick:dark"
h = Block("162", BASE | WARM | {B: (0x766048, 0, .9), Db: (0x4c3e32, 0, .9), P: (0x99977f, 0, .8), W_: (0x4a2c20, 0, .6), "in": (0x8a6a48, 0, .9)},
          [(40, 1580, 805, 140)], 13.3)
H, f, X, Y, W = h.H, h.f, h.X, h.Y, h.W
head = 3.9
h.body(B, head, floor="wood")
cols = [(c - 53, c + 53) for c in (140, 310, 478, 636, 832, 1006, 1170, 1327, 1490)]


def seg(a, b, y0, y1, rise=.22):
    x0, x1 = X(a), X(b)
    return s.Polygon([(x0, y0), (x1, y0), (x1, y1 - rise), (x0 + (x1 - x0) * .75, y1 - rise * .25), ((x0 + x1) / 2, y1),
                      (x0 + (x1 - x0) * .25, y1 - rise * .25), (x0, y1 - rise)])


low = [seg(a, b, 5.5, 7.8) for a, b in cols]
top = [s.box(X(a), 9.5, X(b), 11.5) for a, b in cols]
h.face(B, 4.8, H, low + top)
for w in low + top:
    h.win(w, B, 4, 2, -.16, "stone")
for w in top:
    h.lintel(Db, w, .24, .02, .06)
for w in low:
    f.relief(Db, w.buffer(.24, join_style="mitre").difference(w).intersection(s.box(0, w.bounds[3] - .24, W, 99)), .012, .012, "none")
shop = [(48, 300), (392, 655), (756, 1030), (1096, 1362), (1450, 1545)]
holes = [s.box(max(.1, X(a)), .05 if i != 3 else .8, min(W - .1, X(b)), 3.5) for i, (a, b) in enumerate(shop)]
h.face(P, DEEP, 4.8, holes, .04)
for i, w in enumerate(holes):
    if i == 2:
        x0, y0, x1, y1 = w.bounds
        a, b = x0 + (x1 - x0) * .27, x0 + (x1 - x0) * .73
        h.shopwin(s.box(x0, y0, a, y1), P, 2, W_)
        h.door(s.box(a, y0, b, y1), P, W_, .7, -.2, True, W_)
        h.shopwin(s.box(b, y0, x1, y1), P, 2, W_)
    else:
        h.shopwin(w, P, 2 if i == 4 else 4, "iron" if i == 4 else W_, 2)
x0, _, x1, _ = holes[3].bounds
f.box(P, x0, x1, 0, .8, -.16, .04)
f.box("iron", x0, x1, 3.0, 3.5, -.12, -.06)
for a, b in ((40, 48), (305, 388), (660, 750), (1036, 1090), (1368, 1444), (1550, 1580)):
    x0, x1 = max(0, X(a)), min(W, X(b))
    f.box(P, x0, x1, 0, 3.8, .04, .12, (0, 4))
    f.box(P, max(0, x0 - .06), min(W, x1 + .06), 0, .4, .04, .15, (0, 4))
f.box(P, 0, W, 3.75, 3.88, .04, .13)
f.box("stone", 0, W, 4.75, 4.88, 0, .12)
for c in (520, 893):
    h.sign("HG", X(c - 20), X(c + 20), 4.1, 4.5, .06, "lamp", .17)
f.box("iron", X(1406), X(1414), 2.9, 3.6, .12, .7) if False else f.box("iron", X(1385), X(1430), 2.8, 3.5, .12, .15)
h.sign("HG", X(1392), X(1423), 3.0, 3.35, .16, "sash", .17)
for a in (715, 1452):
    f.box("iron", X(a), X(a + 7), 4.9, H, 0, .12)
    f.box("iron", X(a - 8), X(a + 15), H - .5, H - .15, 0, .14)
for x in (13.5,):
    h.cafe(x, -1.0)
h.lights(1, W - 1, 2.8, -1.2, 9)
roof_edge(h, B, H, Db)
h.chimneys(B, H)
h.save()
