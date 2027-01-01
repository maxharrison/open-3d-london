from block import *

C, G, IN, D = "stucco", "stucco:red", "stucco:in", "sash:dark"
h = Block("33", BASE | {C: (0x4b403b, 0, .9), G: (0x7e2226, 0, .8), IN: (0xcdb594, 0, .8), D: (0x221c1c, 0, .6)}, [(118, 508, 800, 135)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(578)
h.body(C, head, inner=IN)
top = h.wins([(165, 220), (285, 340), (408, 462)], 233, 318)
first = [h.rect(163, 218, 424, 532), h.rect(406, 462, 420, 530)]
arch = f.opening(X(311), (X(338) - X(284)) / 2, Y(532), Y(393), True, 5)
door = s.box(X(155), .03, X(208), Y(632))
win = h.rect(282, 345, 605, 700)
holes = top + first + [arch, door, win]
h.face(C, head, H, holes)
h.face(G, DEEP, head, [door, win], .02)
h.glaze(top, C, 3, 4, C)
h.glaze(first, C, 3, 4, C)
h.win(arch, C, 3, 4, -.14, C)
for w in top:
    f.box(D, w.bounds[0] - .04, w.bounds[2] + .04, w.bounds[3], w.bounds[3] + .16, 0, .015, (4,))
h.win(win, G, 3, 2, -.16, G, D)
h.door(door, G, D, .35, -.3, False, D)
for a, b in ((122, 152), (210, 238)):
    f.box(G, X(a), X(b), 0, Y(625), .02, .09, (0, 4))
f.box(G, X(122), X(240), Y(625), Y(602), .02, .13, (4,))
f.box(G, 0, W, head - .06, head + .06, 0, .09, (4,))
f.box(C, 0, W, Y(542), Y(536), 0, .04, (4,))
f.box("stone", 0, W, Y(198), Y(188), 0, .07, (4,))
f.cornice("stone", 0, W, Y(188), Y(170), .14, ends=False)
h.parapet(C, H, D)
f.box("iron", X(122), X(129), head, Y(200), 0, .09)
f.box("stone", X(428), X(442), Y(345), Y(322), 0, .06)
f.box("stone", X(174), X(190), Y(565), Y(552), 0, .06)
h.chimneys(C, H)
h.save()
