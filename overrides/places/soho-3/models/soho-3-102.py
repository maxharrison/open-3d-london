from block import *

C, IN, T = "stone", "stucco:in", "stone:trim"
h = Block("102", BASE | {C: (0xd8cfbb, 0, .85), T: (0xc2b8a2, 0, .85), IN: (0x8a7a68, 0, .8), "wood": (0x522e24, 0, .7), "wood:dark": (0x2b1a16, 0, .6)},
          [(130, 380, 557, 8)], 13.1)
f, X, Y, W = h.f, h.X, h.Y, h.W
H = h.H
h.body(C, Y(420), inner=IN, floor="wood")
garage = s.box(X(165), .05, X(328), Y(450))
ws = [h.rect(a, b, y0, y1) for y0, y1 in ((335, 390), (243, 300)) for a, b in ((169, 190), (220, 262), (298, 315))]
attic = [h.rect(a, b, 105, 150) for a, b in ((168, 192), (270, 300))]
h.face(C, DEEP, H, ws + attic + [garage])
for w in ws + attic:
    h.win(w, C, 2 if w.bounds[2] - w.bounds[0] < .8 else 4, 3, -.2, T)
# Garage doors.
f.reveal(C, garage, -.25, 0)
f.relief("wood", garage, -.25, -.25, "none")
for k in range(1, 8):
    a = X(165) + (X(328) - X(165)) * k / 8
    f.box("wood:dark", a - .02, a + .02, 0, Y(450), -.25, -.21, (0, 1, 4))
for k in range(8):
    a = X(168) + (X(325) - X(168)) * k / 8
    f.relief("glass", s.box(a, Y(503), a + .36, Y(470)), -.24, -.24, "none")
f.box("wood:dark", X(165), X(328), Y(508), Y(503), -.25, -.2)
for a, b in ((132, 165), (330, 376)):
    f.box(C, X(a), X(b), 0, Y(450), 0, .08)
    f.box(T, X(a) - .04, X(b) + .04, Y(458), Y(447), 0, .13)
    f.box(T, X(a), X(b), 0, .3, .08, .12)
    p = s.box(X(a + 8), Y(545), X(b - 8), Y(470))
    f.relief(T, p.difference(p.buffer(-.05, join_style="mitre")), .08, .1)
f.box(C, 0, W, Y(447), Y(412), 0, .06)
f.cornice(T, 0, W, Y(412), Y(394), .22, ends=False)
# Rusticated side piers.
for a, b in ((132, 165), (338, 378)):
    for k in range(13):
        y = Y(390) + k * .53
        f.box(C, X(a), min(X(b), W), y, y + .46, 0, .1, (4,))
# Two columns under the broken arch.
for a in (208, 281):
    f.box(T, X(a - 13), X(a + 13), Y(394), Y(382), 0, .15)
    f.box(C, X(a - 9), X(a + 9), Y(382), Y(215), 0, .14)
    f.box(T, X(a - 2), X(a + 2), Y(378), Y(220), .14, .15)
    f.box(T, X(a - 13), X(a + 13), Y(215), Y(195), 0, .18)
    f.box(T, X(a - 20), X(a + 20), Y(190), Y(168), 0, .25)
# Aprons between the floors.
for a, b in ((167, 192), (218, 265), (296, 318)):
    f.box(T, X(a), X(b), Y(325), Y(305), 0, .05)
    f.box(T, X(a), X(b), Y(232), Y(222), 0, .1)
c, y, rx, ry = (X(192) + X(333)) / 2, Y(168), (X(333) - X(192)) / 2, Y(112) - Y(168)
t = np.linspace(0, np.pi, 13)
outer = [(c + rx * np.cos(q), y + ry * np.sin(q)) for q in t]
inner = [(c + (rx - .3) * np.cos(q), y + (ry - .3) * np.sin(q)) for q in t]
f.relief(C, s.Polygon(outer + inner[::-1]), 0, .3)
f.relief(T, s.Polygon(inner), .02, .02, "none")
f.box(C, X(132), X(378), Y(95), Y(75), 0, .08)
f.row(T, 0, W, .42, .17, Y(62), Y(40), 0, .28)
f.cornice(T, 0, W, Y(40), H - .05, .5, ends=False)
h.parapet(C, H)
h.save()
