import letters
from block_high2 import *

B, P, IN = "brick", "stucco:pink", "stucco:in"
D = "sash:dark"
h = Block("37", BASE | {B: (0x975e39, 0, .9), P: (0xd9968c, 0, .7), IN: (0xefe2d0, 0, .8), D: (0x222224, 0, .5),
                        "wood": (0x9a6c42, 0, .7), "red": (0xd0405c, 0, .6), "green": (0x4a7a3a, 0, .7), "lamp": (0xffd070, 0, .4)},
          [(277, 645, 850, 360), (150, 375, 845, 65)])
H = h.H
head = h.use(0).Y(668)
h.body(B, head, inner=IN, floor="wood")
for i in (0, 1):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    if i == 0:
        bays = [(317, 387), (420, 490), (527, 595)]
        rows = [(408, 446), (492, 544), (594, 655)]
        shop = [s.box(X(422), .65, X(498), Y(691)), s.box(X(533), .65, X(605), Y(691))]
        door = [s.box(X(312), .05, X(358), Y(716))]
    else:
        bays = [(208, 338)]
        rows = [(132, 210), (288, 381), (470, 578)]
        bays_by_row = [(208, 338), (204, 334), (198, 328)]
        shop = [s.box(X(192), .7, X(321), Y(636))]
        door = []
    ups = []
    for k, (a, b) in enumerate(rows):
        xs = bays if i == 0 else [bays_by_row[k]]
        ups.append(h.wins(xs, a, b))
    flat = [w for row in ups for w in row]
    h.face(B, DEEP, H, flat + shop + door)
    for k, row in enumerate(ups):
        for w in row:
            x0, y0, x1, y1 = w.bounds
            h.win(w, B, 3, 2, -.16, "stone")
            for q in (1, 2):
                c = x0 + q * (x1 - x0) / 3
                f.box("sash", c - .04, c + .04, y0, y1, -.16, -.06, (0, 1, 4))
            h.lintel("sash", w, .22, .06)
            f.box("sash", x0 - .16, x1 + .16, y1 + .22, y1 + .3, 0, .11, (4,))
            if k == 2:
                c = (x0 + x1) / 2
                half = (x1 - x0) * .3
                arc = abs(x0 - h.X(420)) < .3 or i == 1
                f.gable("sash", c - half, c + half, y1 + .3, .38, 0, .07, arc)
    # Brick pilasters and the top cornice.
    piers = (280, 405, 512, 625) if i == 0 else (145, 342)
    for a in piers:
        x = max(0, min(W - X(150 + 22) + X(150) if False else X(a), W - .4))
        f.box(B, x, x + .38, Y(660 if i == 0 else 590), H - .1, 0, .07, (4,))
        f.box(B, x - .05, x + .43, H - .25, H + .25, -.3, .11)
        f.box("stone", x - .08, x + .46, H + .25, H + .32, -.32, .13)
    f.cornice(B, 0, W, H - .25, H - .02, .15, ends=False)
    h.parapet(B, H)
    # Pink ground floor.
    h.face(P, 0, head, shop + door, .02)
    f.box(P, 0, W, head, Y(660) if i == 0 else Y(590), -.05, .05)
    top = Y(660) if i == 0 else Y(590)
    f.cornice(P, 0, W, top, top + .22, .15, ends=False)
    for a in ((278, 400, 515, 628) if i == 0 else (148, 345)):
        x = max(0, min(X(a), W - .34))
        f.box(P, x, x + .32, 0, top, .02, .09, (0, 4))
        f.box(P, x - .04, x + .36, top - .15, top + .35, 0, .13)
        f.bump(P, x + .16, top + .4, .16, .02, .1)
    for w in shop:
        h.shopwin(w, P, 3 if i == 0 else 2, D, 1)
        x0, y0, x1, y1 = w.bounds
        f.box(D, x0, x1, y1 - .55, y1 - .49, -.16, -.12)
        h.pots(x0 + .1, x1 - .1, y0, 2, -.28)
    for w in door:
        h.door(w, P, D, .45, -.5, True, P)
    if i == 0:
        f.box("sash", X(608), X(634), Y(638), Y(622), 0, .04)
        h.sign("DEAN STREET W1", X(609), X(633), Y(635), Y(626), .042, D, .15)
        h.sign("46", X(285), X(300), Y(748), Y(736), .03, D)
    else:
        f.box("sash", X(142), X(192), Y(560), Y(535), 0, .04)
        h.sign("OLD COMPTON", X(144), X(190), Y(547), Y(538), .042, D, .15)
        h.sign("STREET W1", X(146), X(188), Y(558), Y(549), .042, D, .15)
        for a in (195, 265):
            f.box("iron", X(a), X(a + 55), .38, .45, 0, .14)
            for q in (a + 5, a + 47):
                f.box("iron", X(q), X(q) + .05, 0, .38, .03, .09)
    for w in shop:
        x0, y0, x1, y1 = w.bounds
        h.cafe((x0 + x1) / 2, -.75, "wood")
h.use(0)
h.counter(4.5, 8.0, "wood", "stucco:pink")
h.goods(3.8, 8.6, (1.5, 2.0), ("sash", "red", "green", "wood"), 7)
h.lights(3.5, 9.0, 2.5, -.8, 6)
# The cut corner, which has no photo head on.
g = h.flat_windows((529721.52, 180995.75), (529724.16, 180995.37), B,
                   [(h.Y(655), h.Y(594)), (h.Y(544), h.Y(492)), (h.Y(446), h.Y(408))], .45)
L = g.length
g.box(P, 0, L, -1.5, h.Y(668), -.05, .04, (0,))
g.box(P, 0, L, h.Y(668), h.Y(660) + .22, 0, .12)
g.box(D, .3, L - .3, 2.9, 3.35, .04, .08)
g.relief(B, letters.text("JOE & THE JUICE", .4, L - .4, 2.98, 3.27, .16).simplify(.022), .11, .11, "none") if False else None
shape = letters.text("JOE & THE JUICE", .4, L - .4, 2.98, 3.27, .16)
g.relief("sash", shape.simplify(.022), .08, .09, "none")
g.box("iron", L / 2 - .55, L / 2 + .55, 0, 2.5, .04, .07)
g.box("glass", L / 2 - .45, L / 2 + .45, .4, 2.35, .07, .08, (4,))
g.box("sash", L / 2 - .02, L / 2 + .02, .1, 2.35, .08, .09, (4,))
h.save()
