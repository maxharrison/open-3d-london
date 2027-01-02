from block import *
B, A = "brick", "stucco:tan"
h = Block("77", BASE | {"wood": (0x6a4c33, 0, .7), "lamp": (0xffc060, 0, .4), B: (0x37383a, 0, .85), A: (0xbd9c5c, 0, .8), "iron:front": (0x141516, .1, .5), "stone:gold": (0xd8b766, 0, .5), "stucco:dark": (0x2b2c2e, 0, .8)},
          [(82, 380, 799, 50)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
D, G, K = "iron:front", "stone:gold", "stucco:dark"
head = Y(548)
h.body(B, head)
def seg(a, b, top, bot, rise=.14):
    t = np.linspace(0, 1, 5)
    x0, x1 = X(a), X(b)
    return s.Polygon([(x0, Y(bot)), (x1, Y(bot)), *[(x1 + (x0 - x1) * q, Y(top) - rise + rise * (1 - (2 * q - 1) ** 2)) for q in t]])
bays = [(113, 163), (188, 270), (296, 347)]
ups = [seg(a, b, 118, 188) for a, b in bays] + [seg(a, b, 264, 356) for a, b in bays]
low = h.wins([(110, 156), (182, 262), (288, 336)], 465, 530)
shop = s.box(X(100), .6, X(270), Y(645))
door = s.box(X(285), .05, X(345), Y(645))
h.face(B, DEEP, H, ups + low + [shop, door])
for i, w in enumerate(ups + low):
    h.win(w, B, 4 if i % 3 == 1 else 2, 3, -.16, None, "sash", False)
    x0, y0, x1, y1 = w.bounds
    if i % 3 == 1:
        f.box("sash", (x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05, y0, y1 - .1, -.16, -.1, (0, 1, 4))
    f.box(K, x0 - .06, x1 + .06, y0 - .1, y0, 0, .08, (4,))
    if i < 6:
        f.box(K, x0, x1, y0 - .55, y0 - .14, 0, .03)
for py in (232, 405):
    h.band(K, py, .14, .08)
h.parapet(B, H, K)
f.box(B, X(178), X(300), H, H + .22, -.3, .04)
f.box(B, X(210), X(258), H + .22, H + .38, -.3, .04)
f.box(D, X(95), X(104), Y(545), Y(70), 0, .1)
f.box(D, X(357), X(366), Y(240), Y(90), 0, .1)
f.box(D, 0, W, Y(608), Y(545), 0, .06)
h.sign("LIVE", X(190), X(262), Y(594), Y(556), .065, G, .12)
h.awning(A, 0, X(355), Y(606), Y(636), .75, .28)
h.shopwin(shop, B, 4, D)
h.door(door, B, D, 0, -.5, True, D)
f.box(D, X(82), X(280), 0, 1.2, .02, .12)
for a in (135, 205):
    h.cafe(X(a), -.8)
h.goods(X(110), X(260), (1.6,), (A, "sash", "stone"), 6)
h.lights(X(100), X(260), 2.2, -.7, 3)
h.save()
