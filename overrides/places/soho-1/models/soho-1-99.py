from block import *
C, G, K = "stucco", "sash:grey", "iron:black"
h = Block("99", BASE | {C: (0xc9c4b8, 0, .88), G: (0x57585a, 0, .7), K: (0x141517, .2, .6), "sash:blue": (0x1c6cc0, 0, .6),
                        "wood": (0x7a5a3a, 0, .7), "gold": (0xc8a868, .3, .4), "red": (0xb04878, 0, .6), "lamp": (0xffc060, 0, .4)},
          [(107, 404, 850, 228)])
H = h.H; head = h.Y(683)
h.body(C, head, floor="wood")
f, X, Y, W = h.f, h.X, h.Y, h.W
ys = [(622, 667), (513, 561), (401, 450), (287, 338)]
pairs = [h.wins([(146, 192), (220, 265)], a, b) for a, b in ys]
strip = s.box(X(315), Y(650), X(354), Y(315))
shop = s.box(X(137), .35, X(228), Y(716)); door = s.box(X(235), .05, X(264), Y(728))
gate = s.box(X(290), .05, X(383), Y(712))
h.face(C, head, H, [w for r in pairs for w in r] + [strip])
h.face(C, DEEP, head, [shop, door, gate])
h.face(K, 0, Y(684), [gate, s.box(0, 0, X(268), 9), s.box(X(390), 0, W, 9)], .02)
for row, (a, b) in zip(pairs, ys):
    for w in row:
        h.win(w, C, 2, 1, -.15, None, K)
    f.box(G, X(193), X(219), Y(b), Y(a), 0, .03, (4,))
    f.box(K, X(141), X(268), Y(b) - .07, Y(b), 0, .07)
    f.box(K, X(141), X(268), Y(a), Y(a) + .05, 0, .05, (4,))
f.reveal(C, strip, -.12, 0)
f.relief(G, strip, -.1, -.1, "none")
for a, b in ((333, 375), (446, 488), (549, 597)):
    h.win(s.box(X(318), Y(b), X(351), Y(a)), G, 1, 1, -.07, None, K)
for a in (315, 352):
    f.box(K, X(a), X(a + 3), Y(650), Y(315), -.05, .03, (4,))
f.box("stone", 0, W, H, H + .07, -.4, .05)
f.box(C, W - .4, W, H, H + .9, -.5, 0)
f.box("sash:blue", X(134), X(268), Y(713), Y(688), 0, .12)
h.sign("COLOMBIAN COFFEE", X(141), X(261), Y(707), Y(695), .122, "sash", .16)
f.box(G, X(137), X(228), Y(729), Y(716), -.1, .03)
h.shopwin(shop, C, 3, K)
x0, y0, x1, y1 = shop.bounds
f.box("wood", x0, x1, 0, y0, -.12, -.02)
h.door(door, C, K, .35, glazed=True, frame=K, knob="gold")
x0, _, x1, y1 = gate.bounds
f.reveal(K, gate, -.15, 0)
for k in range(4):
    a = x0 + k * (x1 - x0) / 4
    h.door(s.box(a + .01, .05, a + (x1 - x0) / 4 - .01, y1), K, K, 0, -.15, frame=K, knob="stone")
h.counter(X(145), X(220), "stone", "wood")
h.goods(X(140), X(225), (1.5, 1.9), ("sash", "gold", "red", "wood"), 6)
h.cafe(X(165), -.7)
h.lights(X(140), X(225), 2.4, -.8, 3)
f.beam("iron", (W - .3, H + .2), (W - .3, H + 1.6), .05, .05, -.2)
f.lathe("stone", W - .1, -.1, [(.02, H + 1.2), (.45, H + 1.35)], 8)
h.save()
