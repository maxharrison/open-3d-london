from mine_h8 import *

B, P, Bl = "brick", "stucco:cream", "sash:blue"
h = Block("166", BASE | WARM | {B: (0x4e443c, 0, .9), P: (0xd9d4c6, 0, .8), Bl: (0x1d3470, 0, .5), "wood": (0x6e4428, 0, .7), "in": (0xe8d4a8, 0, .9)},
          [(35, 625, 690, 165)], 11.2)
H, f, X, Y, W = h.H, h.f, h.X, h.Y, h.W
head = Y(515)
h.body(B, head, floor="wood")
wins = [R(h, a, b, 228, 315) for a, b in ((100, 166), (222, 284), (372, 432), (462, 522), (552, 614))] + \
       [R(h, a, b, 365, 466) for a, b in ((95, 160), (214, 276), (366, 426), (454, 512), (542, 604))]
h.face(B, Y(478), H, wins)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    f.relief(P, w.buffer(.15, join_style="mitre").difference(w.buffer(-.1, join_style="mitre")), 0, .02)
    h.win(w.buffer(-.1, join_style="mitre"), P, 1, 2, -.16, None)
door1 = R(h, 45, 92, 525, 660)
door2 = R(h, 115, 155, 522, 660)
win = R(h, 172, 290, 525, 635)
bay = R(h, 350, 505, 520, 645)
white = R(h, 540, 592, 558, 680)
h.face(P, DEEP, Y(478), [door1, door2, win, bay, white])
h.door(door1, P, "wood", 0, -.2, False, "wood")
h.door(door2, P, Bl, .4, -.25, True, Bl)
h.shopwin(win, P, 3, Bl)
h.shopwin(bay, P, 4, Bl, 1)
h.door(white, P, "sash", .35, -.15)
x0, y0, x1, y1 = bay.bounds
for c in (x0, x0 + (x1 - x0) / 4, (x0 + x1) / 2, x0 + (x1 - x0) * .75, x1):
    f.box(Bl, c - .05, c + .05, y0, y1, -.1, .1)
f.box(Bl, x0 - .06, x1 + .06, y0 - .12, y0, 0, .13)
f.box(Bl, X(40), X(305), Y(515), Y(478), 0, .1)
f.box(Bl, x0 - .12, x1 + .12, y1, y1 + .5, 0, .13)
f.box("iron", X(508), X(625), Y(530), Y(502), 0, .05)
h.sign("HOBSON'S FISH & CHIPS", X(75), X(285), Y(505), Y(488), .11, "sash", .15)
h.sign("HOBSON'S", x0 + .6 + .05, x1 - .6, y1 + .14, y1 + .34, .14, "sash", .15)
for x in (6.2,):
    h.cafe(x, -1.0)
h.lights(1, W - 1, 2.6, -1.0, 5)
roof_edge(h, B, H, "iron")
f.box("iron", .2, W - .2, H + .9, H + .95, -.3, -.25)
for k in range(4):
    a = .2 + k * (W - .45) / 3
    f.box("iron", a, a + .05, H, H + .9, -.3, -.25, (0, 1))
f.box("iron", X(330), X(336), Y(478), Y(190), 0, .1)
for c in h.j["chimneys"]:
    a = 0 if c["side"] == "left" else W - .45
    f.box(B, a, a + .45, H - .35, c["top"], -c["from_front"] - .6, -c["from_front"], (0,))
h.save()
