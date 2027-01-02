from block import *

C, K = "stucco", "wood"
h = Block("154", BASE | {C: (0xe0d8c6, 0, .85), K: (0x231f1e, 0, .6), "metal": (0x42474a, .3, .5),
                         "lamp": (0xffd48a, 0, .4), "stucco:shade": (0xb3a890, 0, .85)}, [(170, 458, 899, 118)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(668)
h.body(C, head)
top = h.rect(249, 413, 189, 240)
bays = [h.rect(248, 413, a, b) for a, b in ((332, 408), (448, 545), (578, 668))]
h.face(C, head, H, [top, *bays])
h.win(top, C, 6, 1, -.2, None, "metal", False)
for w in bays:
    h.win(w, C, 3, 1, -.3, None, "metal", False)
    f.box("metal", w.bounds[0], w.bounds[2], w.bounds[3] - .3, w.bounds[3] - .24, -.3, -.26)
def bow(name, x0, x1, y0, y1, out, n=8):
    """A curved balcony front."""
    xs = np.linspace(x0, x1, n + 1)
    ds = .04 + out * (1 - (2 * np.linspace(0, 1, n + 1) - 1) ** 2)
    for a, b, p, q in zip(xs, xs[1:], ds, ds[1:]):
        f.m.hexa(name, [f.at(a, y0, p), f.at(b, y0, q), f.at(b, y0, -.02), f.at(a, y0, -.02),
                        f.at(a, y1, p), f.at(b, y1, q), f.at(b, y1, -.02), f.at(a, y1, -.02)], (4,))
for a, b in ((410, 450), (546, 578)):
    bow("stucco:shade", X(244), X(417), Y(b) - .1, Y(b), .3)
    bow(C, X(244), X(417), Y(b), Y(a), .35)
    bow("stone", X(242), X(419), Y(a), Y(a) + .08, .4)
# The two giant piers with their capitals and lamps.
for a, b in ((196, 243), (418, 455)):
    f.box(C, X(a), X(b), head, Y(318), 0, .12, (4,))
    f.box("stone", X(a) - .05, X(b) + .05, Y(318), Y(298), 0, .18, (4,))
    f.box("metal", (X(a) + X(b)) / 2 - .12, (X(a) + X(b)) / 2 + .12, Y(660), Y(646), .12, .22)
    f.bump("lamp", (X(a) + X(b)) / 2, Y(640), .11, .14, .08, 5)
# The great hood on brackets.
f.box(C, X(170), X(458), Y(298), Y(262), 0, .14, (4,))
f.cornice(C, X(170), X(458), Y(266), Y(233), .5, ends=True)
for a in (182, 228, 422, 448):
    f.box(C, X(a) - .08, X(a) + .08, Y(296), Y(264), .14, .34, (4,))
for a in (204, 428):
    for dx, y0, y1 in ((-18, 278, 270), (10, 278, 270), (-18, 292, 270), (18, 292, 270)):
        f.box("stone", X(a + dx), X(a + dx) + .1, Y(y0), Y(y1), .14, .17)
    f.box("stone", X(a - 18), X(a + 20), Y(274), Y(270), .14, .17)
# Piers of the attic.
for a, b in ((196, 242), (420, 455)):
    f.box(C, X(a), X(b), Y(233), H + .35, -.3, .1)
    f.box("stone", X(a) - .04, X(b) + .04, H + .35, H + .45, -.34, .14)
f.box("metal", X(243), X(418), Y(189), Y(166), -.05, .03)
h.parapet(C, H)
h.chimneys(C, H)
# Ground floor: white surround, number 3 and the dark open front.
w1 = s.box(X(224), Y(845), X(330), Y(722))
door = s.box(X(338), .04, X(384), Y(718))
w2 = s.box(X(392), Y(845), X(434), Y(722))
h.face(C, DEEP, head, [s.box(X(214), DEEP, X(442), Y(700))])
h.face(K, DEEP, Y(700), [w1, door, w2, s.box(0, DEEP, X(214), Y(700)), s.box(X(442), DEEP, W, Y(700))], -.004)
h.win(w1, K, 2, 1, -.16, None, "iron", False, "clear")
h.win(w2, K, 1, 1, -.16, None, "iron", False, "clear")
h.door(door, K, K, .3, -.3, True, "iron")
f.box("stone", 0, W, head - .02, head + .09, 0, .13)
for a in (197, 435):
    House.sign(h, "3", X(a), X(a + 14), Y(706), Y(706) + .36, .03, "iron", .18)
h.awning("iron", X(214), X(442), Y(708), Y(718), .6, .12)
h.goods(1.6, 4.9, (1.5, 2.0), ("lamp", "stone", "metal", "sash"), 8)
h.counter(1.8, 4.6, K, K)
h.cafe(1.7, -.9, K)
h.cafe(4.2, -1.0, K)
h.lights(1.0, 5.4, head - .55, -.9)
h.save()
