from block import *
P, N = "stucco", "sash:navy"
h = Block("106", BASE | {P: (0x8dbbdc, 0, .88), "stucco:cream": (0xd9d6c8, 0, .85), N: (0x17244e, 0, .7), "sash:stripe": (0x5a78a8, 0, .7),
                         "gold": (0xc8a868, .3, .4), "wood": (0x8a5a38, 0, .7), "red": (0xc8888c, 0, .6), "lamp": (0xffc060, 0, .4)},
          [(170, 537, 750, 190)])
C = "stucco:cream"
h.keep = ("sash:stripe",)
H = h.H; head = h.Y(560)
h.body(P, head, floor="wood")
f, X, Y, W = h.f, h.X, h.Y, h.W
x4 = [(218, 247), (300, 330), (385, 415), (470, 500)]
rows = [h.wins(x4, 490, 548), h.wins([(213, 243), (297, 327), (381, 412), (467, 498)], 376, 436),
        h.wins([(208, 238), (293, 323), (378, 408), (465, 494)], 267, 318)]
shop = [s.box(X(236), .5, X(320), Y(640)), s.box(X(385), .5, X(535), Y(640))]
doors = [s.box(X(192), .05, X(228), Y(645)), s.box(X(338), .05, X(372), Y(645))]
ws = [w for r in rows for w in r]
h.face(P, head, H, ws)
h.face(N, DEEP, head, shop + doors)
for i, r in enumerate(rows):
    for w in r:
        h.win(w, P, 2, 2, -.13, None)
        f.relief(C, w.buffer(.14, join_style="mitre").difference(w), .035, .035, "none")
        if i == 0:
            x0, y0, x1, y1 = w.bounds
            f.box(C, x0 - .25, x1 + .25, y1 + .2, y1 + .3, 0, .1, (4,))
            f.relief(C, s.Polygon([(x0 - .25, y1 + .3), (x1 + .25, y1 + .3), ((x0 + x1) / 2, y1 + .65)]), .07, .07, "none")
h.band(C, 323, .13, .07)
f.cornice(C, 0, W, Y(228), Y(192), .15, ends=False)
h.parapet(P, H, C)
f.box(N, 0, W / 2 - .05, Y(592), head, 0, .1)
f.box(N, W / 2, W, Y(592), head + .08, 0, .12)
for a, b in ((176, 371), (379, 535)):
    x0, x1 = X(a) + .03, X(b) - .03
    h.awning(N, x0, x1, Y(592), Y(614), .8, .42, "sash:stripe", 8)
    h.sign("MAISON BERTAUX", x0 + .3, x1 - .3, Y(614) - .31, Y(614) - .08, .815, "sash", .15)
for w in shop:
    h.shopwin(w, N, 3, N)
    x0, y0, x1, y1 = w.bounds
    f.box(N, x0, x1, 0, y0, -.12, .02)
f.reveal(N, doors[0], -.2, 0); f.relief(N, doors[0], -.2, -.2, "none")
h.door(doors[1], N, N, .4, glazed=True, frame=N, knob="gold")
for a, b in ((240, 318), (390, 528)):
    h.counter(X(a), X(b), "stone", N)
    h.goods(X(a), X(b), (1.6,), ("sash", "gold"), 5)
for a, t in ((W - .45, 14.1), (W - .45, 14.6)):
    d = 3.5 if t < 14.5 else 9.5
    f.box(P, a, W, H - .35, t, -d - .7, -d, (0,))
h.save()
