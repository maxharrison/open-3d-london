from block import *

C, K, R = "stucco", "wood", "red"
h = Block("153", BASE | {C: (0xd6cdb9, 0, .85), K: (0x26211f, 0, .6), R: (0xd8352a, 0, .5), "metal": (0x3d4348, .3, .5),
                         "green": (0x47683a, 0, .8), "lamp": (0xffd48a, 0, .4)}, [(162, 447, 899, 85)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(676)
h.body(C, head)
cols = [(205, 236), (263, 352), (378, 411)]
rows = [h.wins(cols, a, b) for a, b in ((155, 219), (295, 370), (430, 512))]
big = h.rect(193, 423, 582, 668)
h.face(C, head, H, [w for r in rows for w in r] + [big])
for r in rows:
    for w, n in zip(r, (1, 3, 1)):
        h.win(w, C, n, 1, -.22, None, "metal", False)
        f.box("metal", w.bounds[0], w.bounds[2], w.bounds[3] - .35, w.bounds[3] - .3, -.22, -.18)
    for w in r:
        f.surround(C, w, .08, 0, .04, False)
h.win(big, C, 4, 2, -.25, None, "iron", False)
f.surround("iron", big, .08, 0, .03, False)
# Cornice between the two top floors, with brackets.
f.cornice(C, 0, W, Y(262), Y(222), .35, ends=False)
for a in (180, 250, 365, 428):
    f.box(C, X(a) - .09, X(a) + .09, Y(285), Y(258), 0, .18, (4,))
# Sill bands with carved panels.
for y in (374, 515):
    f.box("stone", X(190), X(428), Y(y + 10), Y(y), 0, .12, (4,))
for a, b in cols:
    f.box(C, X(a), X(b), Y(402), Y(386), 0, .05, (4,))
    for q in (a + 3, b - 3):
        f.box(C, X(q) - .06, X(q) + .06, Y(412), Y(386), 0, .09, (4,))
# Top cornice and parapet.
f.box(C, 0, W, Y(108), Y(98), 0, .1, (4,))
f.cornice(C, 0, W, Y(137), Y(115), .22, ends=False)
h.parapet(C, H)
h.chimneys(C, H)
f.cornice(C, 0, W, Y(545), Y(525), .18, ends=False)
for a, b in ((165, 190), (427, 447)):
    f.box(C, X(a), X(b), head, Y(545), 0, .09, (4,))
    f.box("stone", X(a) - .03, X(b) + .03, Y(560), Y(545), 0, .14, (4,))
    f.bump("lamp", (X(a) + X(b)) / 2, Y(566), .1, .1, .08, 5)
# The dark bar front.
w1 = s.box(X(196), Y(840), X(322), Y(716))
door = s.box(X(332), .04, X(378), Y(712))
w2 = s.box(X(386), Y(840), X(424), Y(716))
h.face(K, DEEP, head, [w1, door, w2])
h.win(w1, K, 3, 1, -.16, None, "iron", False, "clear")
h.win(w2, K, 1, 1, -.16, None, "iron", False, "clear")
h.door(door, K, K, .35, -.3, True, "iron")
for a, b in ((165, 190), (427, 447)):
    f.box("stone", X(a), X(b), 0, head, 0, .08, (4,))
f.box("iron", X(190), X(427), Y(697), head, 0, .12)
h.awning("iron", X(192), X(426), Y(697), Y(708), .5, .14)
House.sign(h, "TWO FLOORS", X(205), X(300), Y(749) - .05, Y(749) + .27, -.13, R, .15)
h.goods(1.4, 4.2, (1.5, 2.0), (R, "lamp", "stone", "green"), 7)
h.counter(1.6, 3.9, K, K)
h.cafe(1.2, -.9, K)
h.cafe(3.4, -1.0, K)
h.lights(.8, 4.6, head - .5)
h.pots(.1, 1.0, 0, 1, .02) if False else None
h.save()
