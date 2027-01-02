from h9_h9 import *
B, T, K = "brick", "brick:dark", "sash:black"
h, head = start("195", {B: (0x756039, 0, .9), T: (0x50382a, 0, .9), K: (0x1b1c1f, 0, .5)}, (85, 855, 932, 252), B, 752, 15.4)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
xs = [(147, 192), (239, 286), (378, 428), (472, 524), (620, 671), (721, 774)]
ups = wins(h, xs, 345, 422) + wins(h, xs, 475, 558) + wins(h, xs, 620, 722)
h.face(B, Y(745), H, ups)
for w in ups:
    h.win(w, B, 1, 2, -.12, None, "sash")
sills(h, ups)
for w in ups:
    f.box(T, w.bounds[0] - .1, w.bounds[2] + .1, w.bounds[3], w.bounds[3] + .2, 0, .02, (0, 1, 3, 4, 5))
f.cornice(T, 0, W, Y(275), H, .2, ends=False)
h.parapet(B, H)
for a, b in xs:
    f.box("slate", X(a), X(b), H - .35, 16.5, -1.6, -.6, (0,))
    f.relief("glass", s.box(X(a) + .1, H + .2, X(b) - .1, 16.35), -.59, -.59, "none")
shutter, gate = R(h, 112, 170, 790, 925), R(h, 185, 318, 800, 925)
d1, w1 = R(h, 372, 412, 820, 925), R(h, 445, 575, 800, 893)
d2, w2 = R(h, 606, 655, 800, 925), R(h, 668, 820, 800, 893)
holes = [shutter, gate, d1, w1, d2, w2]
h.face(K, DEEP, Y(745), holes)
h.door(shutter, K, "iron", 0, -.25, frame=K)
h.door(gate, K, K, 0, -.35, frame=K)
h.door(d1, K, K, .5, -.2, frame=K)
h.door(d2, K, K, .35, -.25, True, K)
h.shopwin(w1, K, 2, K)
h.shopwin(w2, K, 3, K)
f.box(K, 0, W, Y(782), Y(750), 0, .08)
f.cornice(K, 0, W, Y(750), Y(741), .14, ends=False)
for a in (85, 325, 585, 835):
    f.box(K, X(a), X(a + 20), 0, Y(750), 0, .09, (0, 4))
    f.box(K, X(a), X(a + 20), Y(750), Y(730), .04, .14)
for a, b in ((180, 320), (445, 575), (665, 820)):
    f.box("iron", X(a), X(b), Y(800), Y(790), 0, .13)
h.lights(X(370), X(825), head - .2, n=2)
h.save()
