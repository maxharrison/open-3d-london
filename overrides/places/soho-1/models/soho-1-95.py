from block import *
B, K = "brick", "iron:black"
h = Block("95", BASE | {B: (0x73523d, 0, .9), K: (0x16171b, .2, .6), "sash:navy": (0x1c2135, 0, .6), "gold": (0xc8a868, .3, .4),
                        "red": (0x9c2c28, 0, .6), "green": (0x2f6a5a, 0, .6), "wood": (0x7a5434, 0, .7), "lamp": (0xffc060, 0, .4)}, [(163, 458, 850, 210)])
H = h.H; head = h.Y(640)
h.body(B, head, inner="in", floor="slate")
f, X, Y, W = h.f, h.X, h.Y, h.W
x3 = [(199, 240), (285, 330), (374, 420)]
rows = [h.wins([(206, 246), (291, 332), (377, 421)], 545, 632), h.wins(x3, 420, 495), h.wins(x3, 300, 370)]
rows[0] = h.wins([(206, 246), (291, 332), (377, 421)], 545, 632)
shop = [s.box(X(185), .45, X(255), Y(700)), s.box(X(265), .15, X(320), Y(690)), s.box(X(328), .45, X(368), Y(690))]
door = s.box(X(378), .2, X(422), Y(690))
ws = [w for r in rows for w in r]
h.face(B, head, H, ws)
h.face("sash:navy", DEEP, head, shop + [door])
for w in ws:
    h.win(w, B, 3, 4, -.1, "stone")
    h.lintel(B, w, .18, .02, .04)
h.parapet(B, H, K)
for a in (250, 340):
    f.box(K, X(a), X(a + 14), Y(250), Y(232), 0, .1)
f.box("stone", X(174), X(180), Y(630), H - .1, 0, .08)
f.lathe("green", X(354), .02, [(.22, Y(587) - .03), (.22, Y(587) + .03)], 4)
f.box("green", X(347), X(361), Y(595), Y(578), 0, .03)
# Black board with the name.
f.box(K, 0, W, Y(668), Y(636), 0, .14)
h.sign("ZEBRANO", X(262), X(342), Y(660), Y(645), .142, "gold", .18)
f.box("sash:navy", 0, W, Y(685), Y(668), 0, .12, (4,))
for a, b in ((165, 185), (255, 265), (320, 328), (368, 378), (422, 455)):
    f.box("sash:navy", X(a), X(b), 0, Y(685), 0, .07, (4,))
for a in (170, 240, 425):
    f.box("gold", X(a), X(a + 10), Y(760), Y(715), .07, .1, (4,))
h.shopwin(shop[0], "sash:navy", 2, "sash:navy")
h.shopwin(shop[2], "sash:navy", 1, "sash:navy")
h.door(shop[1], "sash:navy", K, .55, glazed=True, frame="gold", knob="gold")
h.door(door, "sash:navy", K, .5, glazed=True, frame="sash:navy", knob="gold")
f.box("red", X(378), X(412), Y(700), Y(682), -.1, -.06)
f.box("stone", X(330), X(440), 0, .15, .02, .14)
f.railing(K, X(170), X(255), 0, 1.0, .11)
h.counter(X(190), X(330), "gold", "sash:navy")
h.goods(X(190), X(340), (1.5, 1.9), ("gold", "green", "red"), 7)
h.cafe(X(225), -.8)
h.lights(X(190), X(420), 2.5, -.8, 3, "red")
h.chimneys(B, H)
h.save()
