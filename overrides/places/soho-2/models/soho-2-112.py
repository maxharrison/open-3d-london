from util_h6 import *

B, P, C, D = "brick", "stone:port", "stucco", "sash:black"
h = start("112", {B: (0x6c463c, 0, .9), P: (0xbdb8aa, 0, .85), C: (0xd8d2bd, 0, .85), D: (0x17181a, 0, .7), "wood": (0x8a6a48, 0, .7), "stucco:in": (0xb9a98c, 0, .9)},
          [(195, 1385), (158, 790)], 19.8)
h.keep = (D,)
H, TOP = 19.8, 17.2
h.H = TOP + .3
h.body(B, 4.1, inner="stucco:in")
h.H = H
for i in (0, 1):
    h.use(i)
    f, X = h.f, h.X
    W = lambda *a: W_(h, *a)
    if i == 0:
        xs = [(248, 305), (352, 408), (455, 515), (575, 640), (710, 777), (858, 928), (1008, 1085), (1180, 1268)]
        low = xs
    else:
        xs = [(218, 273), (330, 386), (446, 504), (570, 632), (702, 763)]
        low = [(218, 270), (330, 385), (448, 498)]
    gw = [W(a, b, 1.5, 3.25) for a, b in low]
    h.face(P, DEEP, 4.4, gw)
    h.face(B, 4.4, 12.9, [])
    h.face(C, 12.9, TOP, [])
    for w in gw:
        h.win(w, P, 3, 2, -.16, None, "sash")
    for a, b in xs:
        w = W(a, b, 4.6, 6.2)
        f.box(P, w.bounds[0] - .18, w.bounds[2] + .18, 4.4, 6.42, 0, .03, (4,))
        flat(h, w, 3, 2, d=.04)
        for y0, y1 in ((7.5, 9.2), (10.55, 12.15), (13.65, 15.15)):
            w = W(a, b, y0, y1)
            flat(h, w, 2, 2)
            if y1 < 12.5:
                x = (w.bounds[0] + w.bounds[2]) / 2
                f.relief(P, s.box(x - .09, y1 + .05, x + .09, y1 + .45), .015, .015, "none")
    for y0, y1, d in ((4.3, 4.45, .1), (12.85, 13.05, .08)):
        f.box(P, 0, h.W, y0, y1, 0, d, (4,))
    f.box(C, 0, h.W, 16.25, 16.6, 0, .25)
    f.box(P, 0, h.W, 16.6, TOP, 0, .45)
    if i == 1:
        for a, b in ((325, 392), (440, 510), (562, 633), (680, 750)):
            f.box("sash", X(a), X(b), TOP, 19.35, -1.4, -.5)
            f.relief("glass", s.box(X(a) + .1, TOP + .35, X(b) - .1, 19.2), -.49, -.49, "none")
            f.box("sash", (X(a) + X(b)) / 2 - .03, (X(a) + X(b)) / 2 + .03, TOP + .35, 19.2, -.49, -.47, (4,))
            f.box("slate", X(a) - .08, X(b) + .08, 19.35, 19.5, -1.4, -.45)
        # The black hoarding round the door.
        f.box(D, X(500), h.W - .05, .02, 4.2, 0, .12, (4,))
        f.box("stone", X(633), X(686), .05, 2.25, .12, .14, (4,))
    else:
        f.railing("iron", .1, h.W - .1, 0, 1.15, .1, .4)
h.save()
