from mine_h1 import *

S, P, D = "stucco", "slate:panel", "sash:dark"
G = "stucco:shop"
h = Block("15", MATS | {S: (0xaeada6, 0, .85), P: (0x66717a, .2, .6), D: (0x202326, 0, .6), G: (0x55595d, 0, .8), "red": (0xd4604a, 0, .6)},
          [(163, 575, 735, 215)], 12.3)
f, X, Y, W = view(h)
H, head = 12.3, 3.0
h.body(S, head, inner=IN, floor="wood")
cols = ((201, 285), (303, 388), (410, 499))
ups = [h.rect(a, b, t, u) for t, u in ((261, 323), (371, 431), (480, 538)) for a, b in cols]
h.face(S, 3.0, H, ups)
for w in ups:
    h.win(w, S, 2, 1, -.12, None)
    x0, y0, x1, y1 = w.bounds
    f.box("sash", x0, x1, y0 + .35, y0 + .41, -.12, -.08, (4,))
for py in ((325, 352), (431, 459), (540, 554)):
    for a, b in cols:
        y0, y1 = Y(py[1]), Y(py[0])
        f.box(P, X(a), X(b), y0, y1, 0, .02, (4,))
        for k in (2,):
            f.box(P, X(a), X(b), y0 + k * (y1 - y0) / 4 - .015, y0 + k * (y1 - y0) / 4 + .015, .02, .035, (0, 4))
h.parapet(S, H)
b1 = s.box(X(178), .45, X(275), 2.35)
door = s.box(X(292), .03, X(328), 2.5)
b2 = s.box(X(333), .6, X(383), 2.35)
d1, d2 = s.box(X(399), .03, X(433), 2.3), s.box(X(466), .03, X(505), 2.3)
h.face(G, DEEP, 3.0, [b1, door, b2, d1, d2])
h.shopwin(b1, G, 3, D)
h.shopwin(b2, G, 2, D)
h.door(door, G, D, .35, -.3, True, D)
h.door(d1, G, G, 0, -.12, False, D)
h.door(d2, G, G, 0, -.12, False, D)
board(h, "BALANS No.60", 0, X(537), 3.05, Y(556), G, "red", size=.4, thick=.19)
for a, b in ((163, 282), (286, 396)):
    h.awning(D, X(a), X(b), 2.95, 2.5, .55, .2)
for k in range(7):
    f.box("lamp", X(175 + k * 52), X(180 + k * 52), 3.0, 3.06, .08, .12, (4,))
for a in (190, 240, 298):
    h.lamp(a, 535)
inside(h, .3, X(385), 3, True)
h.save()
