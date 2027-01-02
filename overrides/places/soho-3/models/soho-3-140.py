from block import *

B, K, IN = "brick", "sash:black", "stucco:in"
h = Block("140", BASE | {B: (0x857565, 0, .9), IN: (0xd8ccb4, 0, .8), K: (0x17181a, 0, .5), "gold": (0xb89450, .3, .4),
                         "red": (0xb05048, 0, .6), "sash:blue": (0x40688a, 0, .6), "brick:dark": (0x5c5046, 0, .9)},
          [(163, 563, 745, 110)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(590)
h.body(B, head, inner=IN)
big = h.rect(172, 380, 262, 567)
shop = h.rect(170, 381, 633, 730)
door = s.box(X(467), .06, X(534), Y(603))
h.face(B, DEEP, head, [shop, door])
h.face(B, head, H, [big])
h.win(big, B, 2, 1, -.4, None, K, False)
f.box(K, big.bounds[0], big.bounds[2], big.bounds[3] - .38, big.bounds[3], -.4, -.02, (4,))
# the overhanging top stands higher over the window
f.box(B, 0, X(460), H, Y(22), -.5, .03)
f.box("brick:dark", 0, X(380), Y(262), Y(250), 0, .1, (4,))
f.box("stone", 0, X(460), Y(22), Y(22) + .07, -.52, .06)
h.parapet(B, H)
h.shopwin(shop, K, 4, K)
h.door(door, B, K, 0, -.2)
h.sign("UNDERBELLY", X(473), X(528), Y(648), Y(648) + .19, -.165, "sash", .14)
f.box(K, X(168), X(383), Y(630), Y(604), 0, .08, (4,))
for a, b, m in ((170, 196, "red"), (198, 222, "sash:blue"), (345, 362, "red"), (364, 380, "gold")):
    f.box(m, X(a), X(b), Y(628), Y(606), .08, .09)
h.sign("DERSCHULZE", X(226), X(342), Y(617) - .11, Y(617) + .11, .095, "sash", .15)
f.box("sash", X(163), X(196), Y(601), Y(579), 0, .03)
f.box("sash", X(508), X(522), Y(428), Y(402), 0, .12)
f.box("iron", X(511), X(519), Y(428), Y(418), .12, .14)
f.box("gold", X(543), X(563) - .03, Y(665), Y(642), 0, .02)
# goods on rails inside
f.box("iron", X(185), X(365), 1.65, 1.69, -1.6, -1.56)
for k in range(9):
    x = X(190) + k * (X(360) - X(190)) / 8
    f.box(("sash", "red", "sash:blue", K)[k % 4], x - .09, x + .09, .8, 1.62, -1.68, -1.5, (0,))
h.save()
