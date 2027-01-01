from block_high2 import *

B, O, IN = "brick", "stucco:orange", "stucco:in"
D = "sash:dark"
h = Block("31", BASE | {B: (0x7a4434, 0, .9), O: (0xe8861c, 0, .55), IN: (0xefe6d0, 0, .8), D: (0x1a1c1e, 0, .5),
                        "wood": (0x7a5030, 0, .7), "red": (0xb8342c, 0, .6), "green": (0x2f8a50, 0, .6),
                        "sash:blue": (0x2a6cc0, 0, .6), "lamp": (0xfff0c0, 0, .4)},
          [(128, 530, 835, 190), (152, 320, 848, 125)])
H = h.H
head = h.Y(695)
h.body(B, head, inner=IN, floor="slate")
for i in (0, 1):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    if i == 0:
        up = h.wins([(306, 348), (427, 471)], 262, 319) + h.wins([(304, 347), (426, 469)], 388, 469) + h.wins([(304, 345), (425, 467)], 543, 630)
        shop = [s.box(X(140), .45, X(278), Y(695))]
        flat = s.box(X(303), .05, X(346), Y(705))
        door = s.box(X(408), .05, X(492), Y(700))
        h.face(B, DEEP, H, up + shop + [flat, door])
    else:
        up = h.wins([(214, 255)], 198, 268) + h.wins([(214, 254)], 336, 431) + h.wins([(213, 253)], 511, 608)
        shop = [s.box(X(155), .45, X(204), Y(695)), s.box(X(281), .5, X(320), Y(690))]
        flat = None
        door = s.box(X(210), .05, X(275), Y(718))
        h.face(B, DEEP, H, up + shop + [door])
    h.glaze(up, B, 1, 2)
    for w in up:
        x0, y0, x1, y1 = w.bounds
        f.box(B, x0 - .1, x1 + .1, y1, y1 + .18, 0, .06, (4,))
        f.box("stone", (x0 + x1) / 2 - .06, (x0 + x1) / 2 + .06, y1 + .08, y1 + .24, 0, .08, (4,))
    for py, t, o in ((215, .18, .14), (335, .08, .05), (478, .14, .1), (500, .08, .05), (515, .06, .08)):
        h.band(B if i == 0 else "brick", py if i == 0 else py - 30, t, o)
    f.row(B, 0, W, .5, .22, Y(512 if i == 0 else 484), Y(502 if i == 0 else 474), 0, .07)
    h.parapet(B, H)
    # The orange shop with its bowed hood, as a deep fascia.
    a, b = (X(75) if i == 0 else 0), (X(285) if i == 0 else W)
    a = max(a, 0)
    f.box(O, a, b, head, Y(640), -.05, .1)
    f.cornice(D, a, b, Y(640), Y(632), .15, ends=False)
    f.box(D, a + .1, b - .05, Y(693), Y(673), .1, .13)
    if i == 0:
        h.sign("FOOD & DRINKS", X(140), X(248), Y(690), Y(676), .132, "stucco:orange", .18)
        pass
        for q in (a + .05, X(278), X(284)):
            f.box(O, q, q + .1, 0, head, -.05, .08)
        f.box(O, a, X(284), 0, .45, -.05, .09)
        h.shopwin(shop[0], O, 3, O, 2)
        h.door(flat, B, D, .5, -.25, False, D)
        h.door(door, B, O, .35, -.22, True, O)
        f.box(D, X(406), X(506), Y(699), Y(679), 0, .1)
        f.box("iron", X(284), X(289), .1, Y(232), 0, .09)
        f.box("iron", X(295), X(298), .1, Y(232), 0, .07)
        f.box("iron", X(275), X(405), Y(222), Y(214), 0, .11)
        f.box("sash", X(138), X(204), Y(576), Y(560), 0, .03)
        h.sign("BATEMAN STREET W1", X(140), X(202), Y(573), Y(563), .032, D, .14)
        f.medallion("red", X(513), Y(596), X(513) - X(501), 0, .1)
    else:
        f.box(O, 0, W, 0, .5, -.05, .08, (0,)) if False else None
        for q in (0, X(204), X(275), W - .1):
            f.box(O, q, q + .1, 0, head, -.05, .08)
        f.box(O, 0, X(204), 0, .45, -.05, .09)
        f.box(O, X(281), W, 0, .5, -.05, .09)
        for w in shop:
            h.shopwin(w, O, 2, O, 2)
        h.door(door, O, D, .45, -.5, True, O)
        h.sign("FOOD & DRINKS", X(208), X(310), Y(690), Y(676), .132, "stucco:orange", .18)
    # Posters are left out: plain coloured goods stand in the window.
    for w in shop:
        x0, y0, x1, y1 = w.bounds
        for k, hh in enumerate((.75, 1.25, 1.75)):
            f.box("sash", x0, x1, hh - .03, hh, -.55, -.3)
            n = int((x1 - x0) / .25)
            for j in range(n):
                c = x0 + (j + .5) * (x1 - x0) / n
                f.box(("red", "sash:blue", "green", "lamp", O)[(j + k) % 5], c - .055, c + .055, hh, hh + .18 + .05 * ((j * 3 + k) % 3), -.48, -.36, (0, 3, 4))
h.use(0)
h.goods(1.2, 7.0, (.9, 1.4, 1.9), ("red", "sash:blue", "green", "wood"), 12)
h.counter(3.5, 5.5, "sash", "wood")
h.lights(.8, 7.4, 2.6, -.9, 5)
h.flat_windows((529781.29, 181128.71), (529780.6, 181129.3), B, [(h.Y(630), h.Y(545)), (h.Y(469), h.Y(390)), (h.Y(319), h.Y(262))], .6)
# The roof storey behind the parapet.
f = h.f
f.box("slate", .15, h.W - .15, H - .3, H + .8, -2.2, -.7, (0,))
h.save()
