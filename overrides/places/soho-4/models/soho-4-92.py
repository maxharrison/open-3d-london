from shared_h5 import *
B, P = "brick", "stucco:cream"
h = Block("92", BASE | {B: (0x6c4e40, 0, .9), P: (0xd8cfb4, 0, .75), "sash": (0xeeece6, 0, .6), "in": (0xe8dcc0, 0, .85),
                        "green": (0x46663a, 0, .8), "wood": (0x8a6238, 0, .7), "brick:red": (0x84503e, 0, .9)}, [(160, 535, 797, 215)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
sh = Y(590)
h.body(B, Y(650) + .05, inner="in")
cols = ((230, 281), (321, 372), (416, 469))
wins = [R(h, a, b, y0, y1) for y0, y1 in ((250, 332), (371, 456), (506, 585)) for a, b in cols]
h.face(B, sh, H, wins)
for i, w in enumerate(wins):
    h.win(w, B, 1, 2, -.12)
    x0, y0, x1, y1 = w.bounds
    f.relief("sash", w.difference(w.buffer(-.15, join_style="mitre")), -.1, -.1, "none")
    f.relief("sash", s.Polygon([(x0 - .1, y1), (x1 + .1, y1), (x1 + .18, y1 + .24), (x0 - .18, y1 + .24)]), .04, .04, "none")
    if i in (1, 4):
        f.box(B, x0 + .15, x1 - .15, y0 + .12, y1 - (.55 if i == 1 else .25), -.08, -.04, (4,))
h.parapet(B, H)
for a in np.linspace(.1, W - .1, 6):
    f.box("iron", a - .025, a + .025, H, H + 1.0, -.4, -.35, (0,))
for y in (H + .55, H + .97):
    f.box("iron", .1, W - .1, y, y + .05, -.4, -.35)
g = lambda a, b, n=1: (R(h, a, b, 658, 762), n)
doors = [(s.box(X(252), .08, X(312), Y(662)), P, .45, True)]
shopfront(h, P, sh - .14, [g(212, 238), g(315, 328), g(358, 420), g(448, 511)], doors, P, (Y(650), sh - .14), P)
for a, b in ((165, 185), (196, 213), (330, 348), (426, 444), (516, 535)):
    pier(h, P, X(a), X(b), Y(650))
h.sign("BLOOBLOOM", X(215), X(375), Y(645), Y(616), .1, "iron", .2)
f.box("iron", X(528), X(535), Y(615), Y(590), .1, .26)
for a, b in ((196, 276), (305, 385), (413, 486)):
    plants(h, X(a), X(b), Y(590), 3, True, .33)
for a, b in ((358, 420), (448, 511), (196, 240)):
    h.goods(X(a), X(b), (1.0, 1.5), ("wood", "iron", "wood"), 3, -2.35, .1)
h.table(4.2, -1.1)
h.lights(.5, W - .5, 2.45, -.8, 4, "sash")
f.beam("iron", (X(527), 0), (X(527), H - .5), .1, .1, .06)
h.chimneys(B, H)
h.save()
