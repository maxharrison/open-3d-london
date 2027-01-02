from block import *

B, C, G, IN = "brick", "stone", "sash:green", "stucco:in"
h = Block("146", BASE | {B: (0x704036, 0, .9), "brick:dark": (0x4e2c28, 0, .9), IN: (0xe0b070, 0, .8), G: (0x1f5844, 0, .6),
                         "sash:black": (0x17181a, 0, .5), "wood": (0x7a5434, 0, .7)}, [(246, 668, 798, 102)])
D, K = "brick:dark", "sash:black"
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(600)
def face(name, h0, h1, holes):  # reveals come with each window, so only the outer edges are added
    r = s.box(0, h0, h.W, h1)
    h.f.relief(name, r.difference(s.union_all(holes)), 0, 0, "none")
    h.f.relief(name, r, -.45, 0, "all", False)


h.face = face
h.body(B, head, inner=IN, floor="wood")
cols = [(295, 342), (385, 432), (478, 530), (578, 631)]
low = h.wins(cols, 473, 556)
mid = h.wins(cols, 318, 402)
top = h.wins(cols, 180, 258)
h.face(B, head, H, low + mid + top)
h.glaze(low + mid, B, 3, 2, d=-.12, sill=C)
h.glaze(top, B, 3, 2, d=-.12, sill=None)
for w in low:
    x0, _, x1, y1 = w.bounds
    f.box(D, x0 - .1, x1 + .1, y1 + .22, y1 + .34, 0, .09, (4,))
    f.gable(D, x0 - .08, x1 + .08, y1 + .34, .3, 0, .08)
for w in mid + top:
    h.lintel(D, w, .18, .03, .05)
h.band(D, 575, .16, .06)
h.band(D, 282, .22, .12)
f.box(C, 0, W, Y(148), Y(132), 0, .1, (4,))
f.row(C, 0, W, .7, .25, Y(132), Y(122), 0, .18)
f.cornice(C, 0, W, Y(122), Y(104), .3, ends=False)
h.parapet(B, H, "slate")
for k, py in enumerate(range(160, 570, 27)):
    if not 255 < py < 300:
        f.box(D, 0, X(270 if k % 2 else 262), Y(py + 20), Y(py), 0, .03, (4,))
door = s.box(X(275), .06, X(303), Y(668))
win = h.rect(308, 520, 668, 765)
flat = s.box(X(556), .06, X(616), Y(665))
h.face(K, DEEP, head, [door, win])
f.box(C, X(525), W, 0, Y(592), 0, .05, (4,))
h.door(door, K, "wood", .35, -.22, True, K)
h.shopwin(win, K, 4, K)
f.box(K, X(556), X(616), 0, Y(665), .05, .06, (4,))
for a, b in ((562, 583), (589, 610)):
    f.box("iron", X(a), X(b), .2, Y(680), .06, .075, (4,))
f.box(C, X(548), X(556), 0, Y(660), .05, .11, (4,))
f.box(C, X(616), X(624), 0, Y(660), .05, .11, (4,))
f.box(C, X(540), X(635), Y(628), Y(620), .05, .14, (4,))
h.sign("NO 101", X(555), X(617), Y(650), Y(635), .06, K, .17)
h.awning(G, X(274), X(548), Y(630), Y(665), .75, .2)
f.box(G, X(262), X(268), Y(625), Y(600), 0, .14)
f.box("sash", X(249), X(284), Y(575), Y(553), 0, .03)
h.counter(1.4, 4.6, "stone", "wood", -1.6)
h.goods(1.2, 5.0, (1.4, 1.9), ("sash", "wood", G), 5)
h.cafe(3.0, -.7)
h.chimneys(B, H)
h.save()
