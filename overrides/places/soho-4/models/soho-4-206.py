from lib_h9 import *

B, G, O = "brick", "stucco:grey", "sash:orange"
h = Block("206", mats({B: (0x74503f, 0, .9), G: (0x36383d, .1, .6), O: (0xc8661e, 0, .6)}), [(215, 1170, 1045, 108)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(905)
h.body(B, head, inner=IN, floor="stone")
rows = [h.wins([(287, 338), (410, 463), (535, 590), (660, 715), (787, 840), (912, 967), (1040, 1095)], 195, 274),
        h.wins([(295, 347), (418, 472), (543, 597), (668, 722), (793, 846), (917, 972), (1044, 1098)], 331, 409),
        h.wins([(302, 355), (425, 480), (550, 605), (673, 727), (798, 852), (922, 977), (1048, 1102)], 464, 543)]
flat = [w for r in rows for w in r]
h.face(B, Y(592), H, flat)
for w in flat:
    pane(f, w, 1, 1, D, .32, d=-.16)
    x0, y0, x1, y1 = w.bounds
    f.box(D, x0 - .04, x1 + .04, y0 - .07, y0, 0, .06, (0, 4))
bands = []
for a, b, n in ((298, 527, 5), (541, 878, 6), (892, 1117, 4)):
    for p, q in ((606, 697), (762, 848)):
        bands.append((h.rect(a, b, p, q), n))
ground = [h.rect(300, 420, 925, 1045), h.rect(556, 785, 912, 1018), h.rect(795, 875, 912, 1045), h.rect(900, 1030, 925, 1045), h.rect(1060, 1150, 916, 1045)]
h.face(G, DEEP, Y(592), [w for w, _ in bands] + ground)
for w, n in bands:
    pane(f, w, n, 1, D, .28, d=-.14)
    x0, y0, x1, y1 = w.bounds
for a, b in ((255, 272), (527, 541), (878, 892), (1117, 1135)):
    f.box(D, X(a), X(b), Y(905), Y(592), 0, .08, (4,))
f.box("stone", 0, W, H - .04, H + .07, -.4, .05)
f.box(D, 0, W, Y(592), Y(580), 0, .07, (4,))
h.sign("MORGAN LOVELL", X(628), X(815), Y(884), Y(854), .01, "sash")
d0, win, d1, gate, ent = ground
h.door(d0, G, D, .4, -.2, True, D)
h.shopwin(win, G, 3, D)
h.door(d1, G, D, .4, -.2, True, D)
f.reveal(G, gate, -.2)
f.relief(D, gate, -.2, -.2, "none")
for k in range(10):
    x = X(905 + k * 12.5)
    f.box("iron", x - .025, x + .025, 0, Y(928), -.2, -.15, (0, 1, 4))
h.door(ent, G, D, .3, -.28, True, D)
for a, b in ((1040, 1062), (1148, 1170)):
    f.box("sash", X(a), min(X(b), W), 0, Y(905), 0, .07)
board(h, None, 1040, 1170, 870, 920, D, d=.1)
h.sign("ASTOR", X(1048), X(1162), Y(893), Y(875), .1, O)
h.sign("OXFORD STREET", X(1045), X(1166), Y(916), Y(898), .1, O)
inside(h, ("sash", "wood", D), X(560), X(780), -1.0, 2)
h.save()
