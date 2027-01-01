from block_high2 import *

C, IN = "stucco", "stucco:in"
D = "sash:dark"
h = Block("45", BASE | {C: (0xdcd7c6, 0, .85), IN: (0x9a7650, 0, .8), D: (0x16181e, 0, .5), "wood": (0x6e4428, 0, .7),
                        "gold": (0xd2b468, .3, .4), "red": (0xb84028, 0, .6), "lamp": (0xffc860, 0, .4)},
          [(92, 778, 945, 20), (55, 482, 945, 105)])
H = h.H
head = h.use(0).Y(772)
h.body(C, head, inner=IN, floor="wood")
for i in (0, 1):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    ped, arched = [], []
    if i == 0:
        arched = (h.wins([(155, 228), (281, 356)], 140, 190) + h.wins([(156, 229), (282, 355)], 271, 334)
                  + h.wins([(159, 234), (286, 361)], 432, 518) + h.wins([(161, 235), (289, 365)], 605, 695))
        plain = (h.wins([(495, 553), (637, 697)], 208, 280) + h.wins([(497, 555), (641, 700)], 375, 470)
                 + h.wins([(500, 559), (647, 705)], 567, 686))
        shop = [s.box(X(150), .45, X(378), Y(842)), s.box(X(392), .05, X(455), Y(800)), s.box(X(462), .45, X(765), Y(842))]
    else:
        xs = [(35 + 20, 95), (139, 206), (250, 320), (370, 420)]
        arched = (h.wins(xs[:3], 220, 272) + h.wins(xs, 343, 405) + h.wins([(55, 96), (142, 208), (255, 323), (372, 421)], 487, 567)
                  + h.wins([(55, 97), (145, 208), (258, 325), (374, 423)], 643, 718))
        plain = []
        shop = [s.box(X(62), .45, X(140), Y(845)), s.box(X(160), .45, X(305), Y(845)), s.box(X(340), .45, X(425), Y(845))]
    def curve(w):
        x0, y0, x1, y1 = w.bounds
        t = np.linspace(0, np.pi, 4)
        return s.Polygon([(x0, y0), (x1, y0), *zip((x0 + x1) / 2 + (x1 - x0) / 2 * np.cos(t), y1 - .2 + .2 * np.sin(t))])
    arches = [curve(w) for w in arched]
    niche = [curve(s.box(X(375), Y(262), X(415), Y(192)))] if i else []
    HL = Y(124) if i == 0 else H
    split = X(425) if i == 0 else W
    h.face(C, DEEP, min(HL, H), arches + plain + shop + niche)
    if i == 0:
        h.face(C, HL, H, [w for w in arches if w.bounds[1] > HL], s1=split)
    for w in arches:
        x0, y0, x1, y1 = w.bounds
        h.win(w, C, 2, 1, -.15, None)
    for y0 in sorted({round(w.bounds[1], 1) for w in arches}):
        f.box(C, .2, split - .2, y0 - .1, y0 - .02, 0, .08, (4,))
    for w in plain:
        h.win(w, C, 2, 1, -.15, C)
        h.lintel(C, w, .18, .04, .08)
    for w in niche:
        f.reveal(C, w, -.12, 0)
        f.relief(C, w, -.12, -.12, "none")
    # Blocks of the cornices between the arched windows.
    if i == 0:
        for w in h.wins([(149, 234), (276, 361)], 578, 588) + h.wins([(147, 235), (275, 367)], 395, 406):
            x0, y0, x1, y1 = w.bounds
            f.box(C, x0, x1, y1, y1 + .07, 0, .1, (4,))
            f.box(C, x0, x1, y0, y1, 0, .05, (4,))
        for a, b in ((159, 229), (283, 355)):
            f.box(C, X(a), X(b), Y(236), Y(219), 0, .06)
            f.box(C, X(a), X(b), Y(245), Y(236), 0, .04, (4,))
        for a, b in ((478, 586), (624, 736)):
            f.cornice(C, X(a), X(b), Y(534), Y(520), .14)
            for q in (a + 4, b - 12):
                f.box(C, X(q), X(q + 8), Y(560), Y(534), 0, .1)
        f.box(C, 0, split, H - .1, H + .05, -.5, .08)
        f.cornice(C, 0, split, Y(98), Y(78), .15, ends=False)
        f.box(C, split, W, HL - .06, HL + .06, -.5, .08)
        h.band(C, 375, .08, .04, 0, split)
    else:
        for a, b in xs:
            f.box(C, X(a), X(b), Y(318), Y(298), 0, .05)
            f.box(C, X(a) - .05, X(b) + .05, Y(465), Y(452), 0, .07)
            f.box(C, X(a), X(b), Y(618), Y(607), 0, .05, (4,))
            f.box(C, X(a) - .05, X(b) + .05, Y(607), Y(601), 0, .09)
        h.parapet(C, H)
        f.cornice(C, 0, W, Y(168), Y(148), .15, ends=False)
    for py in (598, 435) if i else (570, 390):
        h.band(C, py, .07, .03)
    # The dark shopfront with its deep fascia and black awnings.
    low = Y(792)
    h.face(D, 0, head, shop, .02)
    f.box(D, 0, W, low, Y(706 if i == 0 else 722), 0, .1)
    f.cornice(D, 0, W, Y(706 if i == 0 else 722), Y(692 if i == 0 else 712), .15, ends=False)
    word = "FRITES ATELIER"
    a, b, y = (297, 577, 736) if i == 0 else (140, 372, 756)
    h.sign(word, X(a), X(b), Y(y + 11), Y(y - 11), .102, "gold", .15)
    for q in ((374, 433, 492) if i == 0 else (196, 247, 296)):
        f.box("gold", X(q) - .09, X(q) + .09, Y(714 if i == 0 else 736) - .12, Y(714 if i == 0 else 736) + .06, .1, .2, (4,))
    for a, b in (((146, 380), (462, 782)) if i == 0 else ((55, 142), (152, 305), (337, 422))):
        x0, x1 = max(X(a), 0), min(X(b), W - .02)
        h.awning(D, x0, x1, Y(775), Y(826), .9, .22)
    for w in shop:
        x0, y0, x1, y1 = w.bounds
        if y0 < .2:
            h.door(w, D, D, .4, -.3, True, D)
        else:
            h.shopwin(w, D, max(2, int((x1 - x0) / .8)), D)
            f.box(D, x0 + .1, x1 - .1, .1, .35, .02, .06, (4,))
            if x1 - x0 > 2.4:
                h.cafe((x0 + x1) / 2, -.8, "wood")
            for k in range(int((x1 - x0) / 1.4)):
                c = x0 + .7 + k * 1.4
                f.box("lamp", c - .18, c + .18, 1.5, 1.95, -.3, -.27)
    f.box("sash", *((X(96), X(148)) if i == 0 else (X(438), X(480))), *((Y(694), Y(668)) if i == 0 else (Y(710), Y(686))), 0, .03)
h.use(0)
h.counter(1.0, 4.5, "gold", D)
h.goods(1.0, 5.0, (1.5,), ("gold", "red", "sash", "wood"), 6)
h.lights(.8, 10.0, 2.4, -.9, 1)
h.save()
