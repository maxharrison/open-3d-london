from u_h9 import *
h = make("166", {"stucco": (0xd8cbb2, 0, .9), "sash:dark": (0x17181a, 0, .5), "red": (0x8c2c3c, 0, .6), "pink": (0xc050a0, 0, .5)}, (167, 396, 800, 318))
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
C, D = "stucco", "sash:dark"
head = Y(694)
h.body(C, head, inner=IN, floor="wood")
cols = ((221, 254), (303, 338))
wins = [arch(h, a, b, t, u, .12) for t, u in ((366, 427), (472, 541), (585, 654)) for a, b in cols]
h.face(C, head, H, wins)
sashes(h, C, wins, 2, 4, "stone")
for w in wins:
    x0, y0, x1, y1 = w.bounds
    f.box(C, x0 - .06, x1 + .06, y1, y1 + .14, 0, .04, (4,))
h.parapet(C, H)
flat = px(h, 174, 196, .05, 2.7)
win = px(h, 228, 325, .75, 2.75)
door = px(h, 334, 388, .05, 2.75)
h.face(D, DEEP, Y(668), [flat, win, door])
h.face(C, Y(668), head, [])
h.door(flat, D, "iron", .45)
h.door(door, D, "iron", .45, -.35, True, D)
h.shopwin(win, D, 4, D)
f.box(D, 0, W, Y(694), Y(670), 0, .08)
h.sign("MAKI & RAMEN", X(205), X(355), Y(692), Y(673), .085, "sash", .17)
for k in range(4):
    x = X(238 + k * 27)
    f.bump("pink", x, Y(712), .2, -.2, .05, 6)
f.box("red", X(228), X(325), .06, .75, -.17, -.12)
f.box("sash", X(372), X(383), 1.4, 2.0, .01, .03)
for a in (215, 345):
    f.box("lamp", X(a), X(a) + .15, Y(705), Y(699), 0, .1)
h.counter(1.6, 4.0, "wood", D)
h.goods(1.2, 4.2, (1.5, 2.0), ("sash", "red", "wood", "green" if "green" in h.m.materials else "pink"), 7)
h.cafe(1.6, -.8); h.cafe(3.2, -1.0)
h.lights(.8, 4.6, 2.5, -.9, 3)
h.chimneys(C, H)
h.save()
