from common import *

S, D, G = "stucco", "iron:dark", "sash:grey"
T = "stucco:trim"
h = House("07", BASE | {T: (0xc4baac, 0, .85), S: (0xaea293, 0, .85), D: (0x24262a, .2, .5), G: (0x8e8c84, 0, .7), "sash:blue": (0x274a66, 0, .6),
                        "wood": (0x6a4a30, 0, .7), "lamp": (0xffc870, 0, .4)}, (142, 752, 1045, 135, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(135), Y(835)
h.shell(S, head, H, floor="wood")
cols = [(215, 306), (334, 430), (493, 596), (626, 726)]
rows = [(735, 815), (568, 660), (398, 492)]
wins = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in cols]
attic = [h.rect(a, b, 210, 268) for a, b in cols]
door, entry, w1, w2, right = (h.rect(180, 235, 902, 1038), h.rect(266, 336, 905, 1040), h.rect(350, 448, 885, 1018),
                              h.rect(486, 590, 885, 1018), h.rect(604, 728, 905, 1040))
h.face(S, DEEP, H, wins + attic + [door, entry, w1, w2, right])
for w in wins + attic:
    h.win(w, S, 2, 1, -.2, None, D)
    x0, y0, x1, y1 = w.bounds
    f.box(G, x0, x1, y0 - .07, y0, -.05, .05, (0, 4))
for a, b in ((158, 205), (437, 488), (732, 752)):
    f.box(T, X(a), X(b), Y(820), Y(345), 0, .07, (0, 4))
    f.box(T, X(a) - .05, min(X(b) + .05, W), Y(362), Y(345), .07, .12)
for a, b in ((308, 332), (600, 624)):
    f.box(T, X(a), X(b), Y(820), Y(380), 0, .04, (0, 1, 4))
f.cornice(T, 0, W, Y(345), Y(322), .1, ends=False)
f.cornice(T, 0, W, Y(300), Y(250) - .05, .38, ends=False)
f.cornice(T, 0, W, Y(178), Y(140), .25, ends=False)
for a in (142, 308, 438, 600, 730):
    f.box(S, X(a), X(a + 18), Y(248), Y(195), 0, .05, (4,))
for a, b in ((222, 298), (332, 442), (482, 715)):
    f.box(S, X(a), X(b), H, H + .9, -2.2, -1.2, (0,))
    f.box(D, X(a) + .1, X(b) - .1, H + .2, H + .75, -1.2, -1.19, (4,))
h.door(door, S, "sash:blue", .35)
h.door(entry, S, D, .45, -.35, True, D)
for w in (w1, w2):
    h.win(w, S, 3, 3, -.16, None, "sash:blue", False, "clear")
    f.box(S, w.bounds[0], w.bounds[2], .05, w.bounds[1], -.16, -.08)
h.door(right, S, D, .3, -.5, False, G)
f.box("sash", X(665), X(708), .05, 2.2, -.48, -.45)
f.box(G, 0, W, Y(838), Y(820), 0, .15)
h.sign("ARCHER STREET", X(335), X(615), Y(875), Y(854), .005, D, .13)
f.box(D, X(470), X(480), Y(920), Y(885), 0, .12)
h.table(X(398), -1.0)
h.goods(2.0, 7.5, (1.7,), ("wood", "sash", D), 4)
for c in (2.6, 5.4):
    f.box("sash", c - .1, c + .1, 2.4, 2.5, -1.1, -.9, (3, 4, 5))
h.m.tris[G] += h.m.tris["wood"]
h.m.tris["wood"] = []
h.save()
