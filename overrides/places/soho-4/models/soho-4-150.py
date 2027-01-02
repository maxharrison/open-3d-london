from block import *

C, T, B, O = "stucco", "stucco:white", "wood:blue", "wood"
h = Block("150", BASE | {C: (0x77766f, 0, .9), T: (0xe6e3da, 0, .8), B: (0x1f4a78, 0, .6), O: (0xc0651f, 0, .6),
                         "green": (0x47703a, 0, .8), "mint": (0x6fae8c, 0, .6), "lamp": (0xffd48a, 0, .4)}, [(133, 430, 699, 145)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(500)
h.body(C, head)
up = h.wins([(171, 207), (249, 298), (334, 378)], 244, 322)
low = h.wins([(171, 208), (249, 299), (333, 379)], 386, 492)
h.face(C, head, H, up + low)
h.glaze(up, C, 2, 2, None, d=-.18)
h.glaze(low, C, 3, 4, None, d=-.18)
for w in up + low:
    x0, y0, x1, y1 = w.bounds
    ring = s.box(x0 - .27, y0 - .02, x1 + .27, y1 + .28).difference(w)
    f.relief(T, ring, 0, .06)
    f.box("stone", x0 - .32, x1 + .32, y0 - .12, y0 - .02, 0, .12, (4,))
    f.box("sash", x0, x1, (y0 + y1) / 2 - .03, (y0 + y1) / 2 + .03, -.18, -.14)
# Cornice and parapet.
f.box(C, 0, W, Y(182), Y(170), 0, .08, (4,))
f.cornice("stone", 0, W, Y(178), Y(154), .3, ends=False)
h.parapet(C, H)
h.chimneys(C, H)
f.box(T, W - .22, W - .06, head, Y(178), 0, .07, (4,))
# Planters under the lower windows.
for a, b in ((152, 218), (240, 300), (327, 392)):
    f.box("iron", X(a), X(b), Y(499), Y(488), .02, .14)
    for k in range(5):
        f.bump("green", X(a) + (k + .5) * (X(b) - X(a)) / 5, Y(483) + .06 * (k % 2), .2, .08, .1, 5)
# The shop: orange door to the flats, blue door and window.
flat = s.box(X(148), .04, X(190), Y(567))
door = s.box(X(202), .04, X(244), Y(567))
win = s.box(X(262), Y(640), X(390), Y(560))
h.face(T, DEEP, Y(545), [flat])
h.face(T, Y(545), head, [])
f.relief(B, s.box(X(194), 0, X(413), Y(545)).difference(s.union_all([door, win])), .012, .012, "none")
h.face(B, DEEP, Y(545), [door, win, flat], -.002)
h.door(flat, T, O, .0, -.2, False, T)
h.door(door, B, B, .0, -.35, True, B)
h.win(win, B, 2, 1, -.15, None, "iron", False, "clear")
f.box(B, X(258), X(394), Y(650), Y(640), 0, .09)
f.box("stone", X(150), X(188), Y(557), Y(549), 0, .06)
h.sign("8A", X(158), X(181), Y(556) + .06, Y(556) + .28, .02, "iron", .17)
f.box("iron", X(194), X(199), Y(620), Y(595), .012, .05)
# Board, its name and the rolled awning.
f.box(T, 0, W, Y(545), head, 0, .08)
f.box("stone", 0, W, head - .02, head + .07, 0, .12)
h.sign("ISLAND POKÉ", X(220), X(350), Y(534), Y(515), .07, "iron", .15)
f.box("sash", 0, W, Y(548), Y(541), .09, .15)
h.goods(2.0, 4.8, (1.5, 2.0), ("sash", O, "green", "mint"), 7)
h.counter(2.4, 4.7, "stone", "mint")
h.cafe(3.0, -.9, "mint")
h.lights(2.0, 4.8, head - .4)
h.save()
