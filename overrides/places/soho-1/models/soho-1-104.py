from more_r3 import *

C, E, D = "stucco", "stucco:cream", "sash:black"
h = K("104", BASE | {C: (0xe9e8e6, 0, .85), E: (0xe4e1d4, 0, .85), D: (0x1f2124, 0, .5), "red": (0xa83430, 0, .8), "green": (0x4c6b38, 0, .8),
                     "lamp": (0xffb450, 0, .4), "wood": (0x5e3d28, 0, .7)}, [(45, 1037, 800, -25)], 13.2)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head, m = Y(620), X(672)
h.parts(head, [(0, m, H, C, "slate"), (m, W, H, E, "slate")], floor="wood")
h.use(0)
four, two = [(133, 184), (259, 311), (397, 453), (522, 579)], [(746, 806), (896, 951)]
a1, a2, a3 = (h.wins(four, p, q) for p, q in ((447, 555), (258, 351), (85, 164)))
b1, b2 = (h.wins(two, p, q) for p, q in ((467, 573), (265, 358)))
b3 = [h.arch(X(p), X(q), Y(170), Y(95), .14, 4) for p, q in ((757, 817), (905, 960))]
h.face(C, head, H, a1 + a2 + a3, 0, 0, m)
h.face(E, head, H, b1 + b2 + b3, 0, m, W)
h.glaze(a1 + a2 + a3, C, 3, 3, C, d=-.22)
h.glaze(b1 + b2 + b3, E, 3, 3, E, d=-.22)
for w in a1:
    x0, y0, x1, y1 = w.bounds
    h.frame(C, w, .16)
    f.box(C, x0 - .25, x1 + .25, y1 + .16, y1 + .28, 0, .13, (4,))
for w in b1 + b2:
    h.frame(C, w, .17)
for w in b1:
    f.box(C, w.bounds[0] - .24, w.bounds[2] + .24, w.bounds[3] + .17, w.bounds[3] + .27, 0, .13, (4,))
# Bands across both houses.
for py, high, out in ((377, .16, .12), (400, .1, .07), (205, .12, .1), (612, .12, .1)):
    h.band(C, py, high, out, 0, m)
for py, high, out in ((410, .14, .1), (432, .1, .07), (192, .18, .08), (630, .12, .1)):
    h.band(C, py, high, out, m, W)
f.cornice(C, 0, W, H - .32, H - .02, .25, ends=False)
h.parapet(C, H, C)
h.sign("KETTNER'S", X(95), X(215), Y(26), Y(5), .0, "iron", .17)
h.sign("EST. 1867", X(225), X(345), Y(26), Y(5), .0, "iron", .17)
for p in (661, 679):
    f.box("iron", X(p) - .06, X(p) + .06, .1, H - .4, 0, .11, (0, 4))
f.box("iron", X(527), X(665), Y(402), Y(394), .05, .12, (4,))
h.stacks(C, H)
# Ground floor: restaurant windows with flower boxes, and two doors.
low = [h.rect(a, b, 645, 738) for a, b in ((125, 190), (234, 303), (391, 465), (499, 569))]
lowb = [h.rect(a, b, 664, 738) for a, b in ((778, 822), (860, 901))]
d1, d2 = h.rect(686, 750, 655, 797), h.rect(940, 993, 663, 797)
h.face(C, DEEP, head, low, 0, 0, m)
h.face(E, DEEP, head, lowb + [d1, d2], 0, m, W)
for w in low + lowb:
    h.win(w, C, 2, 2, -.16, C, "sash", True, "clear")
    x0, y0, x1, y1 = w.bounds
    h.frame(C, w, .14)
    f.box(D, x0, x1, y0, y0 + .16, 0, .13, (4,))
    n = 3 if x1 - x0 > .9 else 2
    for k in range(n):
        c = x0 + (k + .5) * (x1 - x0) / n
        f.bump("green" if k % 2 else "red", c, y0 + .2, .22, .04, .2, 4)
f.box(C, X(118), X(575), Y(632), Y(625), 0, .12, (4,))
h.door(d1, E, D, .5, -.25, frame="sash")
f.relief(D, s.affinity.scale(s.Point(X(718), Y(667)).buffer(.17, quad_segs=3), 1.4, .9), -.17, -.17, "none")
h.door(d2, E, D, .4, -.25, frame=D)
f.box("iron", X(678), X(768), Y(650), Y(646), 0, .27)
for p in (331, 608):
    f.box("iron", X(p) - .17, X(p) + .17, Y(712), Y(682), 0, .05, (4,))
    f.box("lamp", X(p) - .1, X(p) + .1, Y(706), Y(688), .05, .18, (4,))
f.box("iron", X(624), X(650), Y(727), Y(687), 0, .05, (4,))
f.relief("sash", h.rect(628, 646, 691, 723), .055, .055, "none")
for p in (268, 534):
    h.cafe(X(p), -1.0)
h.lights(X(120), X(580), 2.3, -1.1, 6)
h.lights(X(770), X(910), 2.3, -1.1, 2)
h.save()
