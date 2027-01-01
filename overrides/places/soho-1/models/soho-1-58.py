from block import *
S, BL, IN = "stucco", "sash:blue", "stucco:in"
h = Block("58", BASE | {S: (0xddd8c8, 0, .85), BL: (0x3f63c4, 0, .6), IN: (0xe8e4da, 0, .8), "wood": (0x8a6a44, 0, .7),
                        "green": (0x2f6b45, 0, .5), "red": (0xa8302a, 0, .5)}, [(172, 555, 899, 250), (212, 385, 899, 392)])
H = h.H
head = h.use(0).Y(748)
h.body(S, head, inner=IN, floor="wood")
for i in (0, 1):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    if i == 0:
        xs = [(225, 262), (308, 348), (392, 434), (478, 518)]
        rows = [h.wins(xs, 342, 408), h.wins([(227, 265), (310, 350), (393, 436), (480, 520)], 466, 544), h.wins([(230, 268), (312, 352), (396, 438), (482, 522)], 594, 678)]
        bands, boardy = (432,), 748
    else:
        xs = [(231, 257), (276, 304), (323, 350)]
        rows = [h.wins(xs, 468, 515), h.wins(xs, 560, 616), h.wins([(233, 256), (276, 301), (322, 347)], 660, 713)]
        bands, boardy = (530,), 755
    flat = [w for r in rows for w in r]
    h.face(S, head, H, flat)
    for w in flat:
        h.win(w, S, 1, 2 - i, sill=None)
    for r in rows:
        f.box("stone", r[0].bounds[0] - .1, r[-1].bounds[2] + .1, r[0].bounds[1] - .1, r[0].bounds[1], 0, .07, (4,))
    for py in bands:
        h.band(S, py, .1, .07)
    f.box(S, 0, W, H - .4, H, 0, .15, (4,))
    h.parapet(S, H)
    bh = Y(691 if i == 0 else 715)
    if i == 0:
        win = s.box(X(200), .25, X(490), Y(775))
        door = s.box(X(508), .05, X(552), Y(755))
        h.face("iron", DEEP, head, [win, door], .02)
        h.shopwin(win, "iron", 3)
        h.door(door, "iron", "iron", .4, -.16, False, "iron")
        f.box(BL, 0, W, head, bh, 0, .1)
        h.sign("DODO SUPERMARKET", X(197), X(415), Y(732), Y(716), .1, "sash", .17)
        for k, c in enumerate(("red", "green")):
            f.box(c, X(435), X(525), Y(704 + 5 * k) - .07, Y(704 + 5 * k), .1, .11, (4,))
        f.box("iron", X(298), X(488), Y(774), Y(755), -.14, -.1)
        h.goods(.6, W - 1.6, (1.0, 1.6), ("green", "red", "wood"), 7)
    else:
        door = s.box(X(215), .05, X(266), Y(775))
        win = s.box(X(272), .25, X(366), Y(760))
        h.face("iron", DEEP, head, [door, win], .02)
        h.door(door, "iron", "sash", 0, -.5, True, "iron")
        h.shopwin(win, "iron", 2)
        f.box(BL, 0, W, head, bh, 0, .1)
        f.box("iron", X(318), X(362), .6, 1.9, -.13, -.1)
        h.sign("DODO", X(315), X(366), Y(741), Y(728), .1, "sash", .19)
        for k, c in enumerate(("red",)):
            f.box(c, X(226), X(276), Y(724 + 5 * k) - .07, Y(724 + 5 * k), .1, .11, (4,))
h.use(0)
h.chimneys(S, H)
h.save()
