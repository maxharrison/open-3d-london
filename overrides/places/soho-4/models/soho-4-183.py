from lib_h9 import *

P = "stucco"
h = Block("183", mats({P: (0xd3cdc0, 0, .85), "brick": (0x8a7a66, 0, .9)}), [(135, 473, 838, 10)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(668)
h.body(P, head, inner=IN, floor="stone")
col = s.box(X(204), Y(662), X(403), Y(72))
left, centre, right = h.rect(170, 221, 675, 838), h.rect(247, 355, 675, 838), h.rect(382, 412, 675, 838)
h.face(P, DEEP, H, [col, left, centre, right])
walls, cap = bay(h, X(204), X(403), 5, -.3, .24)
floors = [(600, 482), (412, 292), (225, 92)]
for w in walls:
    L = w.length
    low = Y(662)
    for a, b in floors:
        w.relief(P, s.box(0, low, L, Y(a)), 0, 0, "none")
        pane(w, s.box(0, Y(a), L, Y(b)), 2 if L > .9 else 1, 1, top=(Y(b) - Y(a)) * .24)
        w.box(D, 0, L, Y(a) - .06, Y(a) + .02, 0, .04, (4,))
        low = Y(b)
    w.relief(P, s.box(0, low, L, Y(72)), 0, 0, "none")
    w.box("stone", 0, L, Y(662), Y(652), 0, .04, (4,))
    for a, b in floors:
        w.box("stone", 0, L, Y(b), Y(b) + .09, 0, .06, (4,))
cap(P, Y(662), False)
cap(P, Y(72), True)
for a, b in ((135, 204), (403, 473)):
    for py in (605, 512, 470, 412, 320, 272, 215, 120, 88):
        f.box("stone", X(a), X(b), Y(py) - .025, Y(py) + .025, 0, .025, (4,))
    f.box(D, X(a), X(b), Y(668), Y(658), 0, .05, (4,))
f.cornice("stone", 0, W, H - .3, H - .05, .14, ends=False)
h.parapet(P, H)
for c in (170, 441):
    f.lathe("iron", X(c), .02, [(.04, Y(648)), (.34, Y(628)), (.36, Y(624))], 8, half=True)
h.door(left, P, D, .45, -.25, True, D)
h.door(right, P, D, .45, -.25, True, D)
x0, y0, x1, y1 = centre.bounds
h.win(centre, P, 4, 1, -.25, None, D, False, "clear")
f.box(D, x0, x1, y1 - .55, y1 - .47, -.25, -.19)
f.box(D, x0, x1, 0, .18, -.25, -.19)
for c in (233, 368):
    f.lathe(P, X(c), -.08, [(.23, 0), (.23, head)], 10)
    f.lathe(D, X(c), -.08, [(.25, 0), (.25, .15)], 10)
for a, b in ((137, 170), (412, 471)):
    f.box(D, X(a), X(b), 0, .25, 0, .04)
h.counter(X(275), X(340), "stone", "wood")
h.lights(X(250), X(350), 2.3, -1.1, 3)
h.cafe(X(262), -1.0)
h.chimneys("brick", H)
h.save()
