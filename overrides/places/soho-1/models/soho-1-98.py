from block import *
P, K = "stucco:grey", "iron:black"
h = Block("98", BASE | {P: (0x74767a, 0, .85), "stucco": (0xdcd9cf, 0, .85), K: (0x1b1d1c, .2, .6), "green": (0x3c8c34, 0, .6),
                        "gold": (0xd0902c, 0, .6), "red": (0xa83028, 0, .6), "sash:blue": (0x3476b0, 0, .6), "wood": (0x8c6a48, 0, .7)},
          [(160, 422, 950, 305)])
H = h.H; head = h.Y(736)
h.body(P, head)
f, X, Y, W = h.f, h.X, h.Y, h.W
x2 = [(214, 259), (312, 355)]
rows = [h.wins(x2, 645, 726), h.wins([(213, 257), (310, 354)], 512, 597), h.wins([(210, 255), (309, 355)], 402, 455)]
shop = [s.box(X(177), .35, X(231), Y(808)), s.box(X(303), .35, X(360), Y(808))]
door = s.box(X(243), .05, X(290), Y(808))
side = s.box(X(366), .05, X(398), Y(775))
ws = [w for r in rows for w in r]
h.face(P, head, H, ws)
h.face(K, DEEP, head, shop + [door, side])
for i, r in enumerate(rows):
    for w in r:
        h.win(w, P, 3 if i else 2, 4 if i < 2 else 2, -.13, "sash")
        x0, y0, x1, y1 = w.bounds
        if i == 1:
            f.railing(K, x0 - .1, x1 + .1, y0 - .05, y0 + .75, .11)
f.beam(K, (X(279), Y(585)), (X(281), Y(508)), .05, .05, .04)
for a in (270, 301):
    f.beam(K, (X(280), Y(518)), (X(a), Y(543)), .04, .04, .04)
f.box("stucco", 0, W, Y(362), Y(340), 0, .04, (4,))
f.cornice("stucco", 0, W, Y(340), Y(306), .15, ends=False)
h.parapet(P, H, "stucco")
f.railing("iron", .1, W - .1, H + .07, H + .9, -.5, .5)
f.box(K, 0, W, Y(742), Y(730), 0, .14)
for k, x in enumerate((215, 243, 318, 340, 365)):
    h.pots(X(x - 10), X(x + 10), Y(730), 1, .05, "green", "wood")
f.box("green", 0, W, Y(768), Y(744), 0, .1)
for a, b, n in ((178, 202, "red"), (203, 231, "gold"), (242, 257, "green"), (258, 275, "gold"), (277, 293, "red"), (303, 329, "sash:blue"), (331, 359, "green")):
    f.box(n, X(a), X(b), Y(806), Y(776), 0, .05, (4,))
for w in shop:
    h.shopwin(w, K, 3, K)
    x0, y0, x1, y1 = w.bounds
    f.box(K, x0, x1, 0, y0, -.1, .02)
h.door(door, K, K, .4, glazed=True, frame="stone")
h.door(side, K, "wood", 0, frame=K)
for a, b in ((177, 231), (303, 360)):
    h.goods(X(a), X(b), (.6, 1.1, 1.6, 2.1), ("red", "gold", "green", "sash:blue", "sash"), 5, -2.3)
    f.box("wood", X(a) + .1, X(b) - .1, .04, .75, -.8, -.4, (0,))
h.lights(X(180), X(360), 2.5, -.8, 3, "sash")
h.save()
