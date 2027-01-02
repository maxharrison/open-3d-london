from shared_h5 import *
B, P, R_ = "brick", "stucco:pink", "brick:red"
h = Block("95", BASE | {B: (0x977b4c, 0, .9), R_: (0x8e4a36, 0, .9), P: (0x9c5866, 0, .6), "in": (0xb89090, 0, .9),
                        "wood:black": (0x24211f, 0, .6), "wood": (0x6a4838, 0, .7)}, [(190, 565, 799, 185), (163, 428, 799, 185)])
H = h.H
h.body(B, h.use(0).Y(666) + .05, inner="in")
Y0 = h.Y
rows = [(Y0(b), Y0(a), rise) for a, b, rise in ((277, 336, .18), (396, 466, .18), (524, 604, .36))]
for i, cols in ((0, ((264, 303), (361, 401), (459, 497))), (1, ((212, 235), (276, 299), (339, 365)))):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    sh = Y0(610)
    wins = []
    for lo, hi, rise in rows:
        for a, b in cols:
            c, half = (X(a) + X(b)) / 2, (X(b) - X(a)) / 2
            t = np.linspace(0, 1, 4)
            wins.append(s.Polygon([(c - half, lo), (c + half, lo), *[(c + half - 2 * half * q, hi - rise * (2 * q - 1) ** 2) for q in t]]))
    h.face(B, sh, H, wins)
    for n, w in enumerate(wins):
        x0, y0, x1, y1 = w.bounds
        h.win(w, B, 1, 2, -.14, None, "wood:black")
        top = [(x0 + (x1 - x0) * q, y1 - rows[n // 3][2] * (2 * q - 1) ** 2) for q in np.linspace(0, 1, 4)]
        f.relief(R_, s.Polygon(top + [(x + (x - (x0 + x1) / 2) * .2, y + .27) for x, y in top[::-1]]), .02, .02, "none")
        if n < 6:
            f.box("stone", x0 - .1, x1 + .1, y0 - .14, y0, -.05, .1, (0, 4))
        else:
            c = (x0 + x1) / 2
            f.relief("stone", s.Polygon([(c - .09, y1 - .02), (c + .09, y1 - .02), (c + .15, y1 + .45), (c - .15, y1 + .45)]), 0, .06)
    # The red cornice.
    f.box(R_, 0, W, H - 1.0, H - .86, 0, .05, (4,))
    f.row(R_, 0, W, .7, .3, H - .72, H - .54, 0, .08)
    f.box(R_, 0, W, H - .54, H - .3, 0, .12, (4,))
    f.box(R_, 0, W, H - .3, H - .06, 0, .2, (4,))
    f.box(R_, 0, W, H - .86, H - .72, 0, .03, (4,))
    h.parapet(R_, H, "slate")
    for a in np.linspace(.1, W - .1, 3):
        f.box("iron", a - .02, a + .02, H, H + .45, -.4, -.36, (0,))
    f.box("iron", .1, W - .1, H + .43, H + .47, -.4, -.36)
    g = lambda a, b, n=1: (s.box(X(a), Y0(755), X(b), Y0(672)), n)
    if i == 0:
        doors = [(s.box(X(308), .06, X(343), Y0(682)), P, .0, True), (s.box(X(344), .06, X(379), Y0(682)), P, .0, True)]
        glass = [g(218, 292, 1), (s.box(X(309), Y0(680), X(378), Y0(668)), 2), g(396, 470, 1), g(486, 534, 1)]
        piers = ((192, 214), (294, 307), (381, 394), (472, 484), (538, 560))
    else:
        doors = [(s.box(X(300), .06, X(332), Y0(672)), P, .4, True)]
        glass = [g(215, 265, 2), g(352, 405, 2)]
        piers = ((165, 205), (270, 294), (338, 348), (410, 428))
    shopfront(h, P, sh, glass, doors, P, (Y0(665), sh), P)
    if i == 0:
        for a, b in ((311, 340), (347, 376)):
            f.relief("glass", s.box(X(a), 1.0, X(b), Y0(690)), -.19, -.19, "none")
            f.box(P, (X(a) + X(b)) / 2 - .02, (X(a) + X(b)) / 2 + .02, 1.0, Y0(690), -.19, -.175, (0, 1, 3, 4, 5))
            for y in (1.4, 1.8):
                f.box(P, X(a), X(b), y, y + .04, -.19, -.175, (0, 1, 3, 4, 5))
    for a, b in piers:
        pier(h, P, X(a), X(b), Y0(665))
    if i == 0:
        h.sign("BENEFIT", X(280), X(420), Y0(658), Y0(622), .1, "sash", .17)
h.use(0)
h.goods(1.5, 7.5, (1.2,), ("wood", "sash", "stucco:pink"), 6)
h.table(2.5, -1.2)
h.lights(1.2, 7.8, 2.45, -.8, 3, "sash")
h.save()
