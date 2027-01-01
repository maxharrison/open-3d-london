from h6_h6 import *
G, U, D = "stone:green", "sash", "sash:blue"
h = start("138", {"stone:green": (0x626c68, 0, .7), "stucco": (0xe4e4e0, 0, .85), D: (0x1d2a6e, 0, .6), "iron": (0x2a2d30, .3, .5),
                  "green": (0x3f7a34, 0, .8), "stone:line": (0x525b58, 0, .8), "brick": (0x5a4636, 0, .9)}, (109, 345, 725, 213), 12.2)
H = h.H
head = body(h, G, 580)
f, X, Y, W = h.f, h.X, h.Y, h.W
bands = [h.rect(147, 308, 261, 320), h.rect(142, 305, 381, 441), h.rect(139, 303, 504, 564)]
h.face(G, head, H, bands)
for w in bands:
    h.win(w, G, 3, 1, -.12, "stone", "sash", False)
    x0, y0, x1, y1 = w.bounds
    f.box("sash", x0, x1, y1 - .4, y1 - .35, -.12, -.09)
x0, y0, x1, y1 = bands[2].bounds
for a in (x0, x1 - (x1 - x0) / 3):
    b = a + (x1 - x0) / 3
    f.m.hexa("glass", [f.at(p, q, d) for q0, q1, d0 in ((y1 - .55, y1 - .52, .13), (y1 - .05, y1 - .02, -.08)) for p, q, d in ((a + .05, q0, d0), (b - .05, q0, d0), (b - .05, q1, d0 - .03), (a + .05, q1, d0 - .03))])
for py in (232, 350, 475):
    h.band("stone:line", py, .04, .012)
for p in (178, 230, 282):
    f.box("stone:line", X(p), X(p) + .03, head, H, 0, .01, (0, 1, 4))
h.parapet(G, H, "stone:line")
w1 = shop(h, 137, 212, 712, 625, D, 2, "iron")
d1 = door(h, 217, 250, 626, D, "iron", glazed=True)
d2 = door(h, 281, 311, 627, D, "stucco", light=.25)
h.face(D, DEEP, head, [w1, d1, d2])
board(h, 104, 342, 579, 622, "stucco")
board(h, 227, 326, 602, 620, D, "", "sash", 0, (231, 322), .11)
for a, b in ((136, 167), (344, 378)):
    f.box(D, X(a), min(X(b), W), Y(617), Y(585), .02, .13)
    h.sign("GREAT", X(a) + .04, min(X(b), W) - .04, Y(599), Y(589), .132, U, .17)
    pass
f.box("sash", X(188), X(209), Y(682), Y(636), -.14, -.12)
f.box("green", X(140), X(210), Y(716), Y(700), -.15, -.1)
cafe(h, 137, 212)
h.counter(X(230), X(300))
h.chimneys("brick", H)
h.save()
