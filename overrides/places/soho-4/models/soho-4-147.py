from extra_r6 import *

B, P = "brick", "stone"
h = Big("147", BASE | {B: (0x9c5039, 0, .9), P: (0xcfc6b2, 0, .8), "wood": (0x4a3226, 0, .7)}, [(108, 665, 888, .02), (0, 366, 888, .02)], 20.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, 20.0
h.mass(B, 4, [(-1, 9, H - .3), (9, 60, 13.9)], room=False)
h.prism("slate", h.slab(5.5, 9).intersection(h.plan.buffer(-.6)), H - .4, 22.6)
base = Y(835)
wide, small = ((178, 328), (372, 522)), (575, 622)
def arched(a, b, y0, y1, spring):
    return ell((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, Y(y0), Y(spring), Y(y1), 6)
rows = [[h.rect(a, b, 697, 800) for a, b in wide], [h.rect(a, b, 518, 632) for a, b in (*wide, small)],
        [arched(a, b, 468, 355, 385) for a, b in (*wide, small)], [h.rect(a, b, 180, 297) for a, b in (*wide, small)],
        [h.rect(a, b, 25, 108) for a, b in ((195, 300), (390, 495), small)], [h.rect(a, b, -84, -12) for a, b in ((208, 290), (402, 484), small)]]
flat = [w for r in rows for w in r]
cellar = [h.rect(a, b, 862, 886) for a, b in ((185, 328), (378, 520))]
door = s.box(X(563), 0, X(628), Y(712))
h.face(B, base, H, flat + [door], s0=.12)
h.face(P, DEEP, base, cellar + [door], s0=.12)
h.flat(P, s.box(X(560), Y(712), X(634), Y(690)), .02)
for w in cellar:
    h.mwin(w, P, (.33, .67), (), "stone", .2, .03, -.12)
for r, row in enumerate(rows):
    for k, w in enumerate(row):
        n = 2 if k == 2 else 4 if r < 4 else 3
        if r == 5:
            n = 2
        h.mwin(w, P, [q / n for q in range(1, n)], (.7,), P, .11, .08)
        h.quoin(w, n=5, t=.12, long=.1, top=.16)
holes = s.union_all([w.buffer(.12, join_style="mitre") for w in flat] + [s.box(X(543), 0, W, Y(655))])
for y in (804, 692, 645, 513, 474, 345, 304, 178):
    h.flat(P, s.box(0, Y(y) - .11, W, Y(y) + .11).difference(holes), .015)
h.flat(P, s.box(0, Y(178) + .1, W, Y(160)), .015)
f.box(P, 0, X(540), Y(815), Y(804), 0, .09, (4,))
# Curved hoods over the windows above the cornice.
for c in (247, 442):
    f.gable(P, X(c) - .6, X(c) + .6, Y(25) + .15, .5, -.05, .06, True)
# The door with its pediment and steps.
f.reveal(P, door, -.27, 0)
leaf = s.box(X(563), Y(845), X(628), Y(712))
h.door(leaf, P, "wood", .45, -.27, frame="wood")
for k, d in enumerate((.26, .1, -.06)):
    f.box(P, X(556), X(636), 0 if k == 0 else Y(845) * k / 3, Y(845) * (k + 1) / 3, -.27, d, (0, 4))
for a, b in ((546, 562), (630, 662)):
    f.box(P, X(a), X(b), 0, Y(692), 0, .12, (0, 4))
    f.box(P, X(a) - .03, X(b) + .03, 0, .9, .12, .17, (0, 4))
f.box(P, X(543), W, Y(692), Y(680), 0, .16, (4,))
f.cornice(P, X(540), W, Y(680), Y(670), .24)
f.gable(P, X(552), X(655), Y(670), .42, 0, .2)
f.railing("iron", 0, X(542), 0, 1.35, .1, .18)
# The great cornice runs round the corner. Lower James Street has no picture.
for i in (0, 1):
    h.use(i)
    g = h.f
    if i:
        h.face(B, base, H, [], s1=h.W - .12)
        h.face(P, DEEP, base, [], s1=h.W - .12)
    g.cornice(P, -.1 if i == 0 else 0, h.W + (.1 if i else 0), Y(160), Y(112), .5)
    g.box(P, 0, h.W, H, H + .08, -.5, .06)
f = h.use(0).f
for c in (253, 447):
    c = X(c)
    h.pitch(B, "slate", c - 1.5, c + 1.5, H, 2.4, -5.5, .02)
    f.relief(P, s.Polygon([(c - 1.5, H), (c, H + 2.4), (c + 1.5, H), (c + 1.28, H), (c, H + 2.08), (c - 1.28, H)]), 0, .1)
h.pipe(660, Y(645), Y(165), .1)
h.save()
