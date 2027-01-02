from block import *

C, T, K, IN = "stone", "stone:trim", "sash:black", "stucco:in"
h = Block("167", BASE | {C: (0xbdb5a2, 0, .85), T: (0xa8a08e, 0, .85), K: (0x1c1d1f, 0, .5), IN: (0xd8a868, 0, .8),
                         "wood": (0x7a5434, 0, .7), "glass:lit": (0xd8b470, .2, .2)}, [(292, 810, 550, 5)], 16.5)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(390)
def face(name, h0, h1, holes):  # reveals come with each window, so only the outer edges are added
    r = s.box(0, h0, h.W, h1)
    h.f.relief(name, r.difference(s.union_all(holes)), 0, 0, "none")
    h.f.relief(name, r, -.45, 0, "all", False)


h.face = face
h.body(C, head, inner=IN, floor="wood")
cols = [(330, 368), (405, 446), (473, 514), (541, 583), (611, 655), (698, 746)]
low = h.wins(cols, 308, 388)
up = h.wins(cols, 176, 258) + h.wins(cols, 54, 136)
h.face(C, head, H, low + up)
for w in low:
    h.win(w, C, 3, 2, -.22, None, K, False, "glass:lit")
for w in up:
    h.win(w, C, 2, 2, -.22, None, K, False)
for py in (388, 258, 136):
    f.box(T, X(318), X(764), Y(py + 6), Y(py), 0, .08, (4,))
for a, b in ((296, 318), (380, 393), (452, 464), (522, 532), (591, 601), (665, 686), (764, 792)):
    f.box(C, X(a), X(b), Y(378), Y(30), 0, .1, (4,))
f.box(T, 0, W, Y(394), Y(380), 0, .15, (4,))
f.cornice(T, 0, W, Y(20), Y(2), .42, ends=False)
h.parapet(C, H, T)
arches = [s.Polygon([(X(a), .06), (X(b), .06), (X(b), Y(468)), (X(b - 6), Y(450)), (X((a + b) / 2), Y(442)), (X(a + 6), Y(450)), (X(a), Y(468))])
          for a, b in ((336, 380), (691, 746))]
big = [s.box(X(a), .06, X(b), Y(430)) for a, b in ((415, 511), (549, 651))]
h.face(C, DEEP, head, arches + big)
for w in arches:
    f.reveal(C, w, -.25, 0)
    f.relief("glass", w, -.25, -.25, "none")
    x0, y0, x1, y1 = w.bounds
    f.box(K, (x0 + x1) / 2 - .03, (x0 + x1) / 2 + .03, y0, y1, -.25, -.2, (0, 1, 4))
    f.box(K, x0, x1, y1 - .75, y1 - .65, -.25, -.2, (4,))
    f.relief(T, w.buffer(.14).difference(w).intersection(s.box(0, .05, W, 9)), 0, .06)
for w in big:
    h.shopwin(w, C, 3, K)
    x0, _, x1, _ = w.bounds
    f.box(K, x0, x1, 2.9, 3.0, -.16, -.11, (4,))
    for c in (x0 + 1.0, x1 - 1.0):
        f.box("sash", c - .25, c + .25, .04, .5, -1.2, -.7, (0,))
for a, b in ((296, 322), (388, 408), (520, 540), (662, 682), (760, 800)):
    f.box(T, X(a), X(b), 0, Y(428), 0, .07, (4,))
f.box(C, 0, W, Y(426), Y(394), 0, .08, (4,))
h.sign("CINEMA HOUSE", X(420), X(642), Y(418), Y(400), .095, K, .14)
for a, word in ((341, "93"), (713, "95")):
    f.box("sash", X(a), X(a + 22), Y(419), Y(402), .08, .1, (0, 1, 3, 4, 5))
h.lights(3.5, 10.5, 3.2, -1.0, 4, "stone")
h.save()
