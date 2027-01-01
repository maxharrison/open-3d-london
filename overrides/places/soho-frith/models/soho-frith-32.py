from common_low1 import *

C, G, IN = "stucco", "stucco:green", "stucco:in"
h = House("32", BASE | {C: (0xece6d6, 0, .85), G: (0xa9cba4, 0, .6), IN: (0xf0eadb, 0, .8), "sash:dark": (0x44474a, 0, .6),
                        "wood": (0x8a6a48, 0, .7), "red": (0xa84430, 0, .7), }, (138, 443, 850, 130, None))
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.j["fronts"][0]["height"]
D = "sash:dark"
head = Y(638)
h.shell(C, head, H, inner=IN, floor="wood")
wins, blind = [], []
for (l, m_, r), y0, y1 in (((178, 274, 377), 232, 308), ((175, 273, 376), 386, 464), ((172, 270, 372), 545, 621)):
    for a in (l, m_):
        w = h.rect(a, a + 51, y0, y1)
        wins.append(w)
        h.win(w, C, 2, 2, sill="stone", wood=D)
        x0, h0, x1, h1 = w.bounds
        f.box("stone", x0 - .04, x1 + .04, h1, h1 + .07, 0, .03)
    b = h.rect(r, r + 51, y0, y1)
    blind.append(b)
    f.reveal(C, b, -.07, 0)
    f.relief(C, b, -.07, -.07, "none")
    x0, h0, x1, h1 = b.bounds
    f.box("stone", x0 - .04, x1 + .04, h1, h1 + .07, 0, .03)
    f.box("stone", x0 - .07, x1 + .07, h0 - .1, h0, -.05, .09)
h.face(C, head, H, wins + blind)
h.parapet(C, H, C)
# Lamps, alarm and the aerial.
for a in (151, 351):
    f.box("iron", X(a) - .05, X(a) + .05, Y(625), Y(610), 0, .14)
f.bump("sash", X(434), Y(602), .15, 0, .12)
f.box("iron", .7, .73, H, H + 2.4, -1.0, -.97)
for k in range(3):
    f.box("iron", .45, .98, H + 1.7 + k * .25, H + 1.72 + k * .25, -1.0, -.97)
# The board.
bh = Y(665)
f.box("iron", 0, W, bh, head, -.25, .06)
f.box(G, .06, W - .06, bh + .05, head - .05, .06, .075)
h.sign("LINA STORES", X(215), X(355), bh + .13, head - .12, .077, "iron", .14)
for a in (147, 425):
    h.sign("51", X(a - 8), X(a + 8), bh + .15, head - .14, .077, "iron")
# The shop: green door, window and side panel.
door = s.box(X(155), .08, X(208), Y(741))
panel = s.box(X(209), .08, X(229), 2.2)
shop = s.box(X(232), .55, X(392), Y(741))
h.face(C, DEEP, bh, [door, panel, shop])
h.door(door, C, G, 0, frame=G)
f.reveal(G, panel, -.12, 0)
f.relief(G, panel, -.12, -.12, "none")
f.box("iron", X(214), X(224), 1.2, 1.45, -.12, -.09)
h.win(shop, C, 3, 1, -.14, None, D, False, "clear")
x0, _, x1, _ = shop.bounds
f.box(G, x0, x1, .05, .55, -.14, .02)
for k in range(4):
    a = x0 + k * (x1 - x0) / 4
    q = s.box(a + .06, .12, a + (x1 - x0) / 4 - .06, .47)
    f.relief(G, q.difference(q.buffer(-.04, join_style="mitre")), .02, .045)
p = h.rect(398, 428, 744, 766)
f.relief("stone", p, 0, .03)
h.awning("stone", X(138), X(441), Y(667), Y(728), 1.2, .22, "stucco", 18)
# Inside: a delicatessen with shelves, counter and hanging goods.
h.goods(.4, 4.7, (1.4, 2.1), ("red", "sash", "stucco:green", "wood"), 8)
f.box(G, 1.8, 4.6, .04, .95, -1.3, -.8, (0,))
f.box("stone", 1.75, 4.65, .95, 1.02, -1.35, -.75)
for k in range(4):
    f.bump("wood", 2.2 + k * .6, 1.08, .13, -1.05, .1)
for k in range(4):
    x = 2.1 + k * .6
    f.lathe("red", x, -1.0, [(0, 2.05), (.07, 2.15), (.06, 2.5), (0, 2.6)], 6)
h.chimneys(C, H)
h.save()
