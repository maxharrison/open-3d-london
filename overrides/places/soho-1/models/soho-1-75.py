from block import *
B, S, IN = "brick", "stone", "stucco:in"
h = Block("75", BASE | {B: (0xa25a44, 0, .9), "sash:frame": (0x5a3440, 0, .6), "sash:hoarding": (0x33393b, 0, .7), "stone:bay": (0xcfccc0, 0, .8),
                        IN: (0xd8d0c0, 0, .9)}, [(88, 866, 949, 149)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
F, K, T = "sash:frame", "sash:hoarding", "stone:bay"
head = Y(745)
h.body(B, head, inner=IN)
# Left half: three bays of floors under a gable. Right half: the stone bay.
top = h.wins([(160, 215), (309, 374)], 130, 226)
second = h.wins([(158, 214), (311, 374)], 350, 478)
first = h.wins([(160, 216), (312, 374)], 568, 712)
gr = [s.box(X(a), Y(918), X(b), Y(792)) for a, b in ((156, 216), (313, 378))]
loggia = s.box(X(563), Y(228), X(757), Y(124))
mid = X(442)
h.face(B, Y(732), H, top + second + first, 0, 0, mid)
h.face(B, DEEP, Y(732), gr, 0, 0, mid)
h.face(B, Y(732), H, [loggia], 0, mid, W)
h.face(B, DEEP, Y(732), [], 0, mid, W)
for w in top + second + first:
    h.win(w, B, 2, 1, -.18, None, F, False)
    f.relief(S, w.buffer(.14, join_style="mitre").difference(w), 0, .05)
for w in second:
    x0, y0, x1, _ = w.bounds
    f.box(S, x0, x1, y0 + .45, y0 + .55, -.18, .05)
for w in first:
    x0, y0, x1, _ = w.bounds
    f.railing("iron", x0 - .08, x1 + .08, y0, y0 + 1.15, .1)
for w in gr:
    f.reveal(B, w, -.18, 0)
    f.relief("sash", w, -.18, -.18, "none")
    f.relief(S, w.buffer(.16, join_style="mitre").difference(w), 0, .05)
for py in (290, 730):
    h.band(S, py, .16, .08, 0, mid)
h.band(S, 300, .2, .08, mid, W)
# Gable on the left.
f.relief(B, s.Polygon([(0, H), (mid, H), (mid - .5, H + 1.6), (mid / 2, Y(0) if False else H + 3.0), (.5, H + 1.6)]), -.4, 0)
# Loggia at the top of the stone bay.
f.reveal(S, loggia, -.9, 0)
f.relief("glass", loggia, -.9, -.9, "none")
f.relief(S, loggia.buffer(.28, join_style="mitre").difference(loggia), 0, .06)
# The canted bay: faces at d=.15.
x0, x1, a, b = X(535), X(800), X(604), X(776)
def bay(name, h0, h1):
    f.m.hexa(name, [f.at(a - .1, h0, .15), f.at(b + .05, h0, .15), f.at(x1, h0, 0), f.at(x0, h0, 0),
                    f.at(a - .1, h1, .15), f.at(b + .05, h1, .15), f.at(x1, h1, 0), f.at(x0, h1, 0)])
for p0, p1 in ((700, 640), (525, 425), (290, 210)):
    bay(T, Y(p0), Y(p1))
for p0, p1 in ((640, 525), (425, 290)):
    bay(T, Y(p0), Y(p1))
    for q0, q1 in ((a, b),):
        f.relief(F, s.box(q0, Y(p0) + .06, q1, Y(p1) - .06), .155, .155, "none")
        for k in range(3):
            w = (q1 - q0) / 3
            f.relief("glass", s.box(q0 + k * w + .06, Y(p0) + .12, q0 + (k + 1) * w - .06, Y(p1) - .12), .16, .16, "none")
    left = [f.at(x0 + .12, Y(p0) + .12, .04), f.at(a - .22, Y(p0) + .12, .138), f.at(a - .22, Y(p1) - .12, .138), f.at(x0 + .12, Y(p1) - .12, .04)]
    t = [[left[0], left[1], left[2]], [left[0], left[2], left[3]]]
    n = f.normal
    h.m.add("glass", [q if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), n) > 0 else q[::-1] for q in t])
f.box(F, a, b, Y(405), Y(401), .15, .17)
for q0, q1, hh, d in ((a, b, Y(695), .2), (a, b, Y(206), .18)):
    f.railing("iron", q0, q1, hh, hh + 1.1, d)
f.railing("iron", x0, a - .2, Y(700), Y(700) + 1.0, .14)
# Hoarding over the ground floor on the right, without posters.
f.box(K, X(505), X(862), 0, Y(752), 0, .12, (4,))
f.box("iron", X(480), X(866), Y(762), Y(708), 0, .15)
f.box("iron", X(686), X(746), .05, 2.3, .12, .14)
for a_, b_ in ((562, 634), (794, 868)):
    f.box("sash", X(a_), X(b_), Y(887), Y(842), .12, .135)
for px in (442,):
    f.box("iron", X(px) - .07, X(px) + .07, 0, H, 0, .12, (4,))
for a_ in (90, 190, 255, 345):
    f.railing("iron", X(a_), X(a_) + .9, 0, 1.0, .1) if a_ in (90, 255) else None
for xx in (X(420), X(492)):
    f.box(S, xx - .18, xx + .18, 0, 1.4, .0, .15)
h.save()
