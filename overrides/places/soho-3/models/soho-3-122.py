from block import *

R, B, C, IN = "brick", "brick:brown", "stone:white", "stucco:in"
h = Block("122", BASE | {R: (0x8a4030, 0, .9), B: (0x7c6044, 0, .9), C: (0xdedbd2, 0, .8), IN: (0x6a5c4c, 0, .8),
                         "brick:dark": (0x5c2c24, 0, .9)}, [(144, 1128, 915, 10)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(640)
h.body(R, head, inner=IN)
cx = (305, 522, 745, 985)


def arch(c, y0, y1, half=35):
    a, b = X(c - half), X(c + half)
    t = Y(y0)
    return s.Polygon([(a, Y(y1)), (b, Y(y1)), (b, t - .14), ((a + b) / 2 + (b - a) / 4, t - .03), ((a + b) / 2, t),
                      ((a + b) / 2 - (b - a) / 4, t - .03), (a, t - .14)])


rows = [(682, 785), (478, 590), (272, 385), (72, 160)]
wins = [[arch(c, a, b) if k < 3 else h.rect(c - 37, c + 37, a, b) for c in cx] for k, (a, b) in enumerate(rows)]
base = [s.Polygon([(X(c - 80), .04), (X(c + 80), .04), (X(c + 80), Y(885)), (X(c), Y(868)), (X(c - 80), Y(885))]) for c in (300, 522, 745, 990)]
h.face(R, DEEP, head, base + wins[0])
h.face(R, head, H, wins[1] + wins[2] + wins[3])
for w in base:
    f.reveal(R, w, -.2, 0)
    f.relief("iron", w, -.2, -.2, "none")
# brown brick panels between the red piers
piers = ((152, 232), (376, 450), (828, 912), (1090, 1128))
for a, b in ((232, 376), (450, 828), (912, 1090)):
    for y0, y1 in ((640, 795), (195, 595)):
        panel = s.box(X(a), Y(y1), X(b), Y(y0)).difference(s.union_all([w.buffer(.24, join_style="mitre") for r in wins for w in r]))
        f.relief(B, panel, .004, .004, "none")
for k, row in enumerate(wins):
    for w in row:
        h.win(w, R, 3, 4 if k < 3 else 2, -.14, None)
        x0, y0, x1, y1 = w.bounds
        # balcony with white iron rail
        f.box(C, x0 - .2, x1 + .2, y0 - .14, y0, 0, .14 if k == 0 else .35, (4,))
        d = .13 if k == 0 else .33
        bars = [s.box(x0 - .18 + i * (x1 - x0 + .36) / 5 - .02, y0, x0 - .18 + i * (x1 - x0 + .36) / 5 + .02, y0 + .62) for i in range(6)]
        bars += [s.box(x0 - .18, y0 + a, x1 + .18, y0 + a + .05) for a in (.22, .6)]
        for bar in bars:
            f.relief(C, bar, d, d, "none")
        if k in (0, 2):
            for c in (x0 - .05, x1 + .05):
                f.box(C, c - .06, c + .06, y0 - .45, y0 - .14, 0, .12, (1, 4))
for a, b in piers:
    for y0, y1 in ((635, 870), (195, 595)):
        f.box(R, X(a), X(b), Y(y1), Y(y0), 0, .07, (4,))
# quoin bands on the outer piers
for a, b in ((152, 232), (1090, 1128)):
    for py in range(230, 580, 48):
        f.box("brick:dark", X(a) - .02, X(b), Y(py + 8), Y(py), .07, .09, (1, 4))
f.box("brick:dark", 0, W, Y(635), Y(595), 0, .14, (4,))
f.box(C, 0, W, Y(825), Y(808), 0, .1, (4,))
f.box(R, 0, W, Y(195), Y(175), 0, .12, (4,))
f.box(C, 0, W, Y(175), Y(158) - .02, 0, .16, (4,))
for a, b in piers:
    f.box(C, X(a) - .08, X(b) + .02, Y(190), Y(170), .1, .2, (4,))
# central pedimented hood
f.box("brick:dark", X(603), X(670), Y(450), Y(372), 0, .18, (4,))
f.gable("brick:dark", X(595), X(678), Y(372), .45, 0, .24)
f.box(C, X(592), X(660), Y(915) + .05, Y(882), 0, .03, (4,))
h.parapet(R, H, C)
h.save()
