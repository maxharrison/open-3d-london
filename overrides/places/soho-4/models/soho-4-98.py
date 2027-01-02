from shared_h5 import *
B, P, R_ = "brick", "stucco:green", "brick:red"
h = Block("98", BASE | {"wood": (0x7a5a38, 0, .7), B: (0x8a7450, 0, .9), R_: (0x8a5040, 0, .9), P: (0x16463a, 0, .5), "in": (0xe0cca8, 0, .85),
                        "green": (0x3c5c30, 0, .8), "stone:gold": (0xc8b690, .3, .4), "sash:dark": (0x17181a, 0, .5)},
          [(40, 590, 801, 22), (139, 488, 804, 128)])
H = h.H
h.body(B, h.use(1).Y(660) + .05, inner="in")
for i in (0, 1):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    if i == 0:
        cols, rows = ((142, 192), (289, 342), (431, 482)), ((132, 211), (303, 383), (468, 571))
        sh, low = Y(592), Y(645)
    else:
        cols, rows = ((198, 243), (290, 336), (382, 428)), ((211, 287), (359, 436), (504, 598))
        sh, low = Y(620), Y(662)
    wins = [R(h, a, b, y0, y1) for y0, y1 in rows for a, b in cols]
    upper(h, B, sh, wins, 2, 2)
    for w in wins:
        flat_arch(h, R_, w, .36)
    h.parapet(B, H)
    f.box("stone", 0, W, H + .07, H + .14, -.5, .07)
    if i == 0:
        g = lambda a, b: (R(h, a, b, 648, 760), 1)
        doors = [(s.box(X(497), .06, X(562), Y(665)), "sash:dark", .35, False)]
        shopfront(h, P, sh, [g(45, 142), g(161, 244), g(265, 350)], doors, P, (low, sh), P)
        f.box("sash:dark", X(455), X(590), 0, low, .0, .03) if False else None
        for a, b in ((35, 43), (146, 157), (249, 261), (356, 374), (466, 494), (566, 590)):
            pier(h, "sash:dark" if a > 400 else P, X(a), X(b), low)
        h.sign("RIXO", X(100), X(290), Y(637), Y(598), .1, "stone:gold", .24)
        for a, b in ((42, 125), (200, 275), (355, 432), (500, 585)):
            plants(h, X(a), X(b), Y(590), 2, True, .32)
        for a, b in ((55, 138), (168, 240), (272, 345)):
            clothes(h, X(a), X(b), ("sash", R_, "stone:gold", P), 4)
    else:
        g = lambda a, b: (R(h, a, b, 668, 768), 1)
        doors = [(s.box(X(271), .06, X(345), Y(668)), P, .4, True)]
        shopfront(h, P, sh, [g(163, 248), g(367, 470)], doors, P, (low, sh), P)
        for a, b in ((140, 158), (254, 267), (349, 362), (474, 488)):
            pier(h, P, X(a), X(b), low)
        h.sign("RIXO", X(220), X(390), Y(660), Y(622), .1, "sash", .24)
        for a, b in ((142, 190), (245, 290), (330, 378), (428, 484)):
            plants(h, X(a), X(b), Y(620), 2, True, .28)
        for a, b in ((167, 245), (372, 465)):
            clothes(h, X(a), X(b), ("sash", R_, "stone:gold"), 5)
        # Two dormers on the roof.
        for a in (231, 318):
            c = X(a)
            f.box(B, c - .5, c + .5, H - .3, H + .8, -1.7, -.8, (0,))
            f.box("slate", c - .6, c + .6, H + .8, H + .92, -1.75, -.72)
            f.box("glass", c - .32, c + .32, H + .15, H + .65, -.8, -.78, (0, 3, 4, 5))
            f.box("sash", c - .02, c + .02, H + .15, H + .65, -.78, -.76, (0, 4))
        f.beam("iron", (X(152), .3), (X(152), H - .4), .09, .09, .06)
h.use(0)
h.goods(1.2, 5.5, (1.9, 2.25), ("sash", "stone:gold", R_), 7)
h.lights(.8, 6.0, 2.45, -.8, 3, "sash")
h.chimneys(B, H)
h.save()
