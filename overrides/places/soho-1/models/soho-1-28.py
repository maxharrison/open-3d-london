from mine_h1 import *

S, D, N = "stucco", "sash:dark", "sash"
h = Block("28", MATS | {S: (0xd5d3cc, 0, .85), "stucco:trim": (0xeceae4, 0, .8), D: (0x17181a, 0, .6), "red": (0xa8242c, 0, .6), "brick:green": (0xaeb39c, 0, .8)},
          [(130, 672, 850, -92), (130, 330, 812, 315)], 14.7)
H, head = 14.7, 3.1
h.keep = ("red",)
f, X, Y, W = view(h)
h.body(S, head, inner=IN, floor="wood")


def front(i, cols, win1, win2, attic, pil, y1, y2, y3, corn, shop):
    f, X, Y, W = view(h, i)
    low = [h.rect(a, b, *y1) for a, b in cols]
    mid = [h.rect(a, b, *y2) for a, b in cols]
    top = [h.rect(a, b, *y3) for a, b in attic]
    h.face(S, 3.9, H, low + mid + top)
    for w in low + mid + top:
        h.win(w, S, 1, 2 if w in top else 3, -.15, None)
        f.box("stucco:trim", w.bounds[0] - .08, w.bounds[2] + .08, w.bounds[1] - .1, w.bounds[1], -.05, .07, (0, 4))
    for w in low:
        x0, _, x1, y = w.bounds
        f.box("stucco:trim", x0 - .15, x1 + .15, y + .3, y + .42, 0, .1, (4,))
        f.gable("stucco:trim", x0 - .18, x1 + .18, y + .42, .35, 0, .12)
    for a in pil:
        f.box("stucco:trim", X(a), X(a + (24 if i else 44) * (1 if i == 0 else .6)), 4.6, Y(corn[0]), 0, .05, (0, 4))
        f.box("stucco:trim", X(a) - .06, X(a) + (.7 if i == 0 else .45), Y(corn[0]) - .5, Y(corn[0]), 0, .11, (4,))
    f.cornice("stucco:trim", 0, W, Y(corn[0]), Y(corn[1]), .15, ends=False)
    f.cornice("stucco:trim", 0, W, H - .45, H, .15, ends=False)
    for k in range(int(W / .55)):
        f.relief("stucco:trim", s.box(k * .55 + .18, H - .75, k * .55 + .38, H - .45), .08, .08, "none")
    f.cornice("stucco:trim", 0, W, 4.15, 4.45, .14, ends=False)


front(0, ((220, 273), (377, 431), (534, 590)), 0, 0, ((217, 265), (379, 429), (544, 594)), (133, 297, 465, 630),
      (432, 556), (234, 338), (33, 92), (175, 95), None)
f, X, Y, W = view(h)
corner = s.box(X(160), .55, X(285), 2.9)
hidden = s.box(X(300), .55, X(520), 2.9)
door = s.box(X(577), .03, X(625), 2.75)
h.face(D, DEEP, 3.9, [corner, door], s1=X(565))
h.face("brick:green", DEEP, 3.9, [door], s0=X(565))
h.shopwin(corner, D, 2, D)
h.door(door, "brick:green", D, .65, -.3, False, D)
board(h, "PROWLER", .1, X(415), 3.2, 4.1, D, size=.55, thick=.18)
f.box(D, X(415), X(545), 3.2, 4.1, 0, .08)
board(h, "RED", X(418), X(465), 3.25, 4.05, "red", d=.1, size=.3)
inside(h, .4, X(285), 0, True)

front(1, ((170, 197), (231, 259)), 0, 0, ((178, 201), (239, 265)), (134, 292),
      (578, 646), (477, 532), (385, 412), (437, 412), None)
f, X, Y, W = view(h, 1)
win = s.box(X(138), .7, X(248), 2.7)
door = s.box(X(258), .03, X(312), 2.75)
h.face(D, DEEP, 3.9, [win, door])
h.shopwin(win, D, 3, D)
h.door(door, D, D, .4, -.35, True, D)
board(h, "PROWLER", .05, W - 1.25, 3.2, 4.05, D, size=.5, thick=.18)
f.box(D, W - 1.25, W, 3.2, 4.05, 0, .08)
board(h, "RED", W - 1.15, W - .15, 3.3, 3.95, "red", d=.1, size=.3)
f.box("sash", W - 1.0, W - .35, 4.75, 5.25, 0, .03)
inside(h, .9, X(248), 0, True)
h.save()
