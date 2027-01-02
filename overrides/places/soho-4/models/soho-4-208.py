from lib_h9 import *

P, G, A = "stucco", "stucco:grey", "stucco:dark"
h = Block("208", mats({P: (0xd2cec2, 0, .85), G: (0x8d8c88, .1, .6), A: (0x47494f, .2, .6)}), [(170, 675, 1236, 95)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(1062)
h.body(P, head, inner=IN, floor="stone")
attic = h.wins([(202, 260), (279, 333), (364, 400), (419, 456), (486, 542), (563, 620)], 146, 252)
f5 = h.wins([(209, 262), (287, 337), (371, 403), (424, 456), (492, 544), (568, 620)], 315, 424)
f4 = h.wins([(218, 270), (292, 343), (377, 408), (430, 462), (498, 550), (573, 624)], 477, 584)
f3 = h.wins([(227, 348), (384, 467), (503, 628)], 638, 742)
tall = h.wins([(235, 355), (393, 475), (512, 635)], 800, 1052)
doors = h.wins([(258, 362), (408, 478), (528, 633)], 1068, 1236)
h.face(A, Y(268), H, attic)
h.face(P, DEEP, Y(268), f5 + f4 + f3 + tall + doors)
for w in attic:
    pane(f, w, frame="stone", d=-.1)
for w in f5 + f4:
    pane(f, w, frame=D, d=-.28)
for w in f5 + f4 + f3:
    x0, y0, x1, y1 = w.bounds
    f.box("iron", x0, x1, y0 + .42, y0 + .46, -.1, -.07, (4,))
for w in f3:
    pane(f, w, 2, d=-.28)
    x0, y0, x1, y1 = w.bounds
    c = (x0 + x1) / 2
    f.box(P, c - .09, c + .09, y0, y1, -.28, -.16)
for w in tall:
    pane(f, w, 2, d=-.25)
    f.surround(A, w, .07, 0, .05, False)
    x0, _, x1, _ = w.bounds
    f.box(G, x0, x1, Y(958), Y(912), -.25, -.1)
    for low, high in ((1052, 1015), (912, 862)):
        f.railing("iron", x0, x1, Y(low), Y(high), -.04, .18)
for py in (268, 433, 752, 1060):
    f.box("stone", 0, W, Y(py) - .06, Y(py) + .06, 0, .09, (4,))
f.box(A, X(330), X(515), H, H + .6, -1.2, -.4)
h.parapet(A, H, A)
for i, w in enumerate(doors):
    x0, _, x1, y1 = w.bounds
    top = Y(1122)
    f.reveal(P, w, -.22)
    f.relief(G if False else P, s.box(x0, top, x1, y1), -.1, -.1, "none")
    glass = s.box(x0, 0, x1, top)
    if i == 1:
        h.shopwin(glass, P, 2, D)
    else:
        h.door(glass, P, D, 0, -.2, True, D)
for a, b in ((370, 520), (545, 665)):
    f.railing("iron", X(a), X(b), 0, Y(1190), .1, .25)
inside(h, ("wood", "sash", G), .8, W - .8, -1.0, 1)
h.save()
