from block import *

B, Y_, C, IN, D, T = "brick", "brick:yellow", "stone", "stucco:in", "sash:dark", "stucco:tile"
h = Block("13", BASE | {B: (0x594538, 0, .9), Y_: (0xae9266, 0, .9), C: (0xc2bbab, 0, .85), IN: (0xc8a878, 0, .8), D: (0x17181a, 0, .5),
                        T: (0x222328, .2, .3), "sash:pink": (0xf4b8cc, 0, .4), "lamp": (0xffc060, 0, .4), "red": (0x8c3a30, 0, .6),
                        "blue": (0x2f6f9a, 0, .6)}, [(282, 1740, 880, 60), (147, 995, 880, 90)], H=15.7)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
cut = [0, X(837), X(1140), W]
head = 3.2
h.parts(head, [(cut[0], cut[1], 12.6, B, "slate"), (cut[1], cut[2], 15.7, C, "slate"), (cut[2], W, 15.9, Y_, "slate")], inner=IN)
h.use(0)

def panes(shapes, wall, cols=1, rows=2, wood="sash"):
    for w in shapes:
        x0, y0, x1, y1 = w.bounds
        f.reveal(wall, w, -.14, 0)
        f.relief("glass", w, -.14, -.14, "none")
        for k in range(1, cols):
            a = x0 + (x1 - x0) * k / cols
            f.relief(wood, s.box(a - .03, y0, a + .03, y1), -.12, -.12, "none")
        for k in range(1, rows):
            y = y0 + (y1 - y0) * (.65 if rows == 2 else k / rows)
            f.relief(wood, s.box(x0, y - .03, x1, y + .03), -.115, -.115, "none")

# Dark brown brick.
cols = ((320, 362), (414, 460), (555, 606), (719, 777))
a = h.wins(cols, 335, 395) + h.wins(cols, 455, 520) + h.wins(cols, 585, 650)
shop = [s.box(X(p), q, X(r), Y(750)) for p, r, q in ((292, 515, .5), (540, 640, .03), (712, 838, .03))]
h.face(B, head, 12.6, a, 0, cut[0], cut[1])
h.face(D, DEEP, head, shop, .02, cut[0], cut[1])
panes(a, B)
for w in a:
    f.box(D, w.bounds[0], w.bounds[2], w.bounds[3] - .16, w.bounds[3], -.14, -.06, (4,))
h.shopwin(shop[0], D, 4, D)
for w in shop[1:]:
    h.door(w, D, D, .6, -.5, True, D)
f.box(C, 0, cut[1], 12.6, 12.68, -.4, .04)
# Pale stone.
b = [h.rect(919, 1046, p, q) for p, q in ((100, 142), (245, 285), (395, 503), (548, 635))]
door = s.box(X(870), .03, X(1100), Y(732))
h.face(C, DEEP, H, b + [door], 0, cut[1], cut[2])
panes(b[:2], C, 5, 1)
panes(b[2:], C, 4, 3)
for w in b:
    f.box(C, w.bounds[0] - .05, w.bounds[2] + .05, w.bounds[1] - .08, w.bounds[1], 0, .06, (4,))
h.door(door, C, D, .3, -.25, False, D)
for p, q in ((896, 950), (1010, 1062)):
    f.box("blue", X(p), X(q), .2, Y(745), -.19, -.17, (4,))
f.box(C, X(845), X(1135), head, Y(712), 0, .06)
for p, q, r in ((885, 912, 690), (948, 1018, 655), (1058, 1085, 685)):
    f.box("blue", X(p), X(q), Y(715), Y(r), .06, .08, (4,))
for p in (930, 990, 1052):
    f.beam("iron", (X(p), Y(655)), (X(p), Y(645)), .04, .04, .14)
    f.box("iron", X(p) - .2, X(p) + .2, Y(645), Y(630), .08, .15)
f.box(C, cut[1], cut[2], H, H + .08, -.4, .04)

def yellow(s0, s1, windows, big, tiles_top, shop_top, ground):
    h.face(Y_, Y(tiles_top), H, windows, 0, s0, s1)
    h.face(T, head, Y(tiles_top), big, .02, s0, s1)
    h.face(D if s0 else T, DEEP, head, ground, .02, s0, s1)
    panes(windows, Y_)
    panes(big, T, 4, 1, D)
    f.box(C, s0, s1, H, H + .22, -.4, .04)
    h.awning(D, s0 + .05, s1 - .05, Y(shop_top), Y(shop_top + 45), .9, .15)

cols = ((1170, 1245), (1302, 1385), (1443, 1530), (1598, 1690))
a = h.wins(cols, 75, 152) + h.wins(cols, 200, 300) + h.wins(cols, 360, 460)
big = h.wins([(1173, 1410), (1435, 1720)], 530, 678)
ground = [h.rect(1175, 1390, 750, 862), h.rect(1420, 1720, 750, 862)]
yellow(cut[2], W, a, big, 500, 690, ground)
for w in ground:
    h.shopwin(w, D, 2, D)
# Frith Street: Chotto Matte.
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
cols = ((222, 280), (333, 395), (449, 515), (569, 637), (694, 763), (824, 893))
a = h.wins(cols, 155, 235) + h.wins(cols, 292, 365) + h.wins(cols, 428, 503)
big = h.wins([(180, 405), (428, 668), (692, 960)], 562, 690)
door = s.box(X(318), .03, X(405), Y(757))
open_ = s.box(X(428), .45, X(975), Y(757))
yellow(0, W, a, big, 528, 707, [door, open_])
h.door(door, T, D, .4, -.3, True, D)
h.shopwin(open_, T, 4, D)
for k in range(1, 6):
    y = k * .54
    f.box("iron", X(150), X(312), y, y + .02, .02, .03, (4,))
f.box(D, X(165), X(305), Y(842), Y(776), .02, .07)
h.sign("CHOTTO", X(172), X(298), Y(802), Y(784), .072, "sash:pink", .16)
h.sign("MATTE", X(172), X(298), Y(832), Y(814), .072, "sash:pink", .16)
for k in range(1):
    h.cafe(X(670), -.9 - .35 * (k % 2), "red")
h.lights(X(430), X(970), 2.4, -.9, 3)
h.lamp(550, 475)
h.use(0)
h.counter(1.2, 4.0, C, D)
h.keep = ("sash:pink",)
h.save()
