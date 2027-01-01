from block import *
B, S, IN = "brick", "stucco", "stucco:in"
h = Block("66", BASE | {B: (0x7b4334, 0, .9), S: (0xdcdad2, 0, .85), "sash:black": (0x17181a, 0, .6), IN: (0xe4dccb, 0, .8),
                        "wood": (0x8a6a48, 0, .7), "gold": (0xc9a868, .3, .4), "green": (0x557a4a, 0, .6)}, [(172, 605, 700, 175)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
K = "sash:black"
head = Y(558)
h.body(B, head, inner=IN, floor="wood")
rows = [h.wins([(232, 268), (310, 346), (405, 440), (496, 531)], a, b) for a, b in ((224, 275), (314, 380), (431, 502))]
rows[1] = h.wins([(231, 269), (308, 347), (403, 443), (495, 535)], 314, 380)
flat = [w for r in rows for w in r]
h.face(B, head, H, flat)
for w in flat:
    h.win(w, B, 1, 2, -.16, "iron")
for w in rows[0]:
    h.lintel("iron", w, .1, .02, .02)
h.parapet(B, H, B)
for a, b in ((384, 425), (468, 425)):
    f.lathe("iron", X(a), .03, [(.12, Y(b)), (.02, Y(b - 8))], 6)
# Left shop in white, right shop in black.
gate = s.box(X(201), .05, X(233), Y(570))
d1 = s.box(X(272), .05, X(314), Y(567))
w1 = s.box(X(318), .65, X(402), Y(567))
d2 = s.box(X(434), .05, X(478), Y(560))
w2 = s.box(X(483), .35, X(583), Y(560))
h.face(S, DEEP, head, [gate, d1, w1], .02) if False else None
h.face(S, DEEP, head, [gate, d1, w1], .02, 0, X(418))
h.face(K, DEEP, head, [d2, w2], .02, X(418), W)
f.reveal("iron", gate, -.15, 0)
f.relief("iron", gate, -.15, -.15, "none")
for k in range(1, 9, 2):
    f.box("slate", X(201), X(233), k * .27, k * .27 + .05, -.15, -.13, (0, 2, 3, 4, 5))
h.door(d1, S, "sash", .35, -.4, True, S)
h.shopwin(w1, S, 2, "sash")
h.door(d2, K, K, .4, -.3, True, K)
h.shopwin(w2, K, 1, K)
f.box(S, X(256), X(404), Y(556), Y(524), 0, .09)
h.sign("XING FU TANG", X(268), X(392), Y(548), Y(533), .09, "iron", .16)
f.cornice(S, X(172), X(416), Y(522), Y(501), .14, ends=False)
for a, b in ((172, 198), (236, 254), (404, 418)):
    f.box(S, X(a), X(b), 0, Y(522), .02, .09, (0, 4))
f.box(K, X(418), W, Y(557), Y(500), 0, .1)
h.sign("ELEMENTS", X(443), X(557), Y(541), Y(518), .1, "gold", .18)
for px in (445, 515, 585):
    h.lamp(px, 502, "gold")
for k in range(3):
    f.box("sash" if k % 2 else "green", X(488 + k * 19), X(503 + k * 19), .36, .36 + .25 + .1 * (k % 3), -.5, -.3, (0, 3, 5))
h.counter(X(350), X(400), "stone", "sash", -1.3)
h.cafe(X(530), -1.2)
h.goods(1.0, 4.6, (1.6,), ("sash", "green", "wood"), 4)
h.goods(5.8, W - .4, (1.5,), ("sash", "green", "wood"), 4)
h.chimneys(B, H)
h.save()
