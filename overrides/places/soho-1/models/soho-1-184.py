from u_h9 import *
h = make("184", {"stucco": (0x2c6266, 0, .8), "stucco:white": (0xdedcd4, 0, .8), "sash:dark": (0x14302c, 0, .5), "gold": (0xd0c090, .3, .4)},
         (143, 488, 850, 163), 14.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
C, T, D = "stucco", "stucco:white", "sash:dark"
head = Y(640)
h.body(C, head, inner=IN, floor="wood")
top = h.wins([(181, 237), (291, 347), (398, 453)], 270, 364)
mid = h.wins([(188, 233), (293, 338), (399, 443)], 465, 562)
h.face(C, head, Y(215), top + mid)
sashes(h, C, top, 1, 2, None)
sashes(h, C, mid, 1, 2, None)
for w in top + mid:
    x0, y0, x1, y1 = w.bounds
    f.surround(T, w, .14, 0, .05, False)
    f.box(T, x0 - .18, x1 + .18, y0 - .12, y0, 0, .1, (4,))
for i, w in enumerate(mid):
    x0, y0, x1, y1 = w.bounds
    f.box(T, x0 - .24, x1 + .24, y1 + .3, y1 + .42, 0, .14, (4,))
    a, b, y = x0 - .24, x1 + .24, y1 + .42
    pts = [(a, y), (b, y)] + ([((a + b) / 2, y + .5)] if i != 1 else [(b - .25, y + .3), ((a + b) / 2, y + .48), (a + .25, y + .3)])
    f.relief(T, s.Polygon(pts), .04, .1)
    for c in (x0 - .16, x1 + .06):
        f.box(T, c, c + .1, y1 - .15, y1 + .3, 0, .11, (4,))
f.box(C, 0, W, Y(215), H - .6, -.4, 0)
f.cornice(C, 0, W, Y(243), Y(213), .25, ends=False)
f.box(T, 0, W, Y(213), Y(208), 0, .27)
f.box(T, 0, W, Y(198), Y(192), -.25, .06)
f.box(T, 0, W, H - .1, H, -.28, .06)
for a, b in ((143, 160), (248, 266), (356, 376), (464, 488)):
    f.box(C, X(a), X(b), Y(192), H - .1, -.25, .03)
for a, b in ((160, 248), (266, 356), (376, 464)):
    for k in range(6):
        x = X(a) + (k + .5) * (X(b) - X(a)) / 6
        strip(h, T, x - .05, x + .05, Y(192), H - .1, -.05)
f.cornice(C, 0, W, Y(590), Y(570), .15, ends=False)
for a in (143, 470):
    f.box(D, X(a), X(a + 18), Y(580), Y(560), 0, .14)
d1 = arch(h, 175, 230, 646, 810, .25)
d2 = arch(h, 393, 450, 646, 810, .25)
win = arch(h, 244, 381, 646, 768, .2)
h.face(D, DEEP, head, [d1, d2, win])
h.door(d1, D, D, .8, -.25, True, D)
h.door(d2, D, D, .8, -.25, True, D)
h.win(win, D, 6, 3, -.16, None, T, False, "clear")
f.box(D, 0, W, Y(625), Y(592), 0, .08)
f.relief("gold", letters.text("LONDON ART EXCHANGE", X(182), X(455), Y(619), Y(601), .13).simplify(.028), .1, .1, "none")
f.box(T, X(168), X(470), Y(637), Y(626), 0, .13)
for a in (232, 382):
    f.box(T, X(a), X(a + 10), 0, Y(640), 0, .05)
rail(f, X(238), X(444), .05, Y(755), .1)
h.cafe(5.0, -1.0)
for a, b in ((2.2, 2.8), (3.1, 3.9), (4.2, 4.7)):
    f.box("wood", a, b, 1.2, 2.1, -2.44, -2.4)
    f.box("sash", a + .08, b - .08, 1.28, 2.02, -2.4, -2.39)
h.lights(1, 5.5, 2.8, -.9, 2)
h.chimneys("stone", H)
h.save()
