from lib_h9 import *

P, K, A = "stucco", "stucco:black", "sash:gold"
h = Block("218", mats({P: (0xdad8d2, 0, .85), K: (0x202124, 0, .6), A: (0xe8b050, .2, .5), "brick": (0x8a7a66, 0, .9)}), [(190, 500, 955, 95)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(776)
h.body(P, head, inner=IN, floor="stone")
col = s.box(X(232), Y(722), X(422), Y(165))
ent = s.box(X(220), 0, X(440), Y(776))
h.face(P, DEEP, H, [col, ent])
walls, cap = bay(h, X(232), X(422), 4, -.36, .24)
floors = [(690, 576), (497, 384), (300, 205)]
for i, w in enumerate(walls):
    L = w.length
    low = Y(722)
    for a, b in floors:
        w.relief(P, s.box(0, low, L, Y(a)), 0, 0, "none")
        w.relief(P, s.difference(s.box(0, Y(a), L, Y(b)), s.box(.07, Y(a), L - .07, Y(b))), 0, 0, "none")
        pane(w, s.box(.07, Y(a), L - .07, Y(b)), 2, 4, "sash")
        w.box("stone", 0, L, Y(a) - .07, Y(a), 0, .05, (4,))
        low = Y(b)
    w.relief(P, s.box(0, low, L, Y(165)), 0, 0, "none")
cap(P, Y(722), False)
cap(P, Y(165), True)
f.cornice("stone", 0, W, Y(135), Y(92), .42, ends=False)
f.box(P, 0, W, Y(170), Y(135), 0, .06, (4,))
for a in (198, 478):
    f.box("stone", X(a), X(a + 18), Y(190), Y(135), 0, .28)
h.parapet(P, H)
f.balustrade("stone", X(195), X(495), H + .07, H + .85, -.15, .5)
f.gable(P, X(295), X(395), H + .85, .6, -.3, -.02, True)
for a in (192, 483):
    f.box("iron", X(a) - .05, X(a) + .05, 0, Y(280), .02, .12, (0,))
    f.box("iron", X(a) - .13, X(a) + .13, Y(285), Y(245), .0, .14)
    for py in (370, 480, 590, 700):
        f.box("iron", X(a) - .09, X(a) + .09, Y(py) - .03, Y(py) + .03, .02, .13, (4,))
for a in (232, 455):
    f.box("iron", X(a) - .12, X(a) + .12, Y(722), Y(708), .0, .14)
board(h, None, 205, 478, 744, 778, K, d=.14)
h.sign("SANCTUM SOHO HOTEL", X(210), X(472), Y(772), Y(750), .14, A)
f.box("wood", X(205), X(478), Y(744), Y(732), -.1, .14)
for a in (205, 442):
    f.box(P, X(a), X(a + 16), 0, Y(778), 0, .07)
f.reveal(P, ent, -.3)
x0, y0, x1, y1 = ent.bounds
c = (x0 + x1) / 2
# The revolving door in its drum, set in the entrance.
drum = [(x0, -.3), (X(262), -.3), (X(285), -.12), (c, -.04), (X(372), -.12), (X(398), -.3), (x1, -.3)]
for (a, da), (b, db) in zip(drum, drum[1:]):
    p, q = f.at(a, 0, da), f.at(b, 0, db)
    w = Front(h.m, (p[0], -p[2]), (q[0], -q[2]), inside=h.mid)
    pane(w, s.box(0, .06, w.length, y1 - .45), 1, 1, K, glass="clear")
    w.relief(K, s.box(0, y1 - .45, w.length, y1), 0, 0, "none")
for a in (220, 262, 398, 436):
    f.box(K, X(a), X(a) + .08, 0, y1, -.33, -.2)
f.box("lamp", X(478) - .04, X(478) + .17, Y(885), Y(858), 0, .1)
f.box("iron", X(478) - .09, X(478) + .22, Y(892), Y(848), 0, .06)
for a in (225, 425):
    f.box("iron", X(a), X(a) + .3, 0, .4, -.15, .12)
    f.lathe("wood", X(a) + .15, -.02, [(.16, .4), (.12, 1.0), (.03, 1.5)], 6)
h.counter(.8, 2.6, "stone", "wood")
h.lights(.6, W - .6, 2.4, -1.0, 3)
h.cafe(W - 1.4, -1.2)
h.chimneys("brick", H)
h.save()
