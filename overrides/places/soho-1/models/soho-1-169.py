from u_h9 import *
h = make("169", {"brick": (0x6e5c42, 0, .9), "brick:red": (0x8c4a36, 0, .9), "sash:dark": (0x1a2028, 0, .5), "gold": (0xc8a868, .3, .4)}, (167, 409, 800, 283))
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
B, R, D = "brick", "brick:red", "sash:dark"
head = Y(665)
h.body(B, head, inner=IN, floor="wood")
rows = [h.wins([(222, 260), (310, 349)], 356, 406), h.wins([(221, 259), (308, 347)], 464, 526), h.wins([(220, 256), (304, 344)], 582, 655)]
wins = [w for r in rows for w in r]
h.face(B, head, H, wins)
sashes(h, B, wins, 3, 4, "iron")
for w in wins:
    x0, y0, x1, y1 = w.bounds
    f.box(R, x0 - .1, x1 + .1, y1, y1 + .3, 0, .025, (4,))
for py in (335, 447, 565):
    f.box(R, 0, W, Y(py) - .07, Y(py) + .07, 0, .012, (4,))
h.parapet(B, H)
f.box("iron", X(355), X(378), Y(652), Y(631), 0, .04)
side = px(h, 180, 215, .05, 2.55)
w1 = px(h, 222, 300, .7, 2.5)
w2 = px(h, 306, 340, .7, 2.5)
door = px(h, 348, 392, .05, 2.5)
lights = [arch(h, a, b, 698, 716, .2) for a, b in ((180, 215), (222, 260), (264, 300), (306, 340), (348, 392))]
h.face(D, DEEP, head, [side, w1, w2, door] + lights)
for w in lights:
    h.win(w, D, 2, 1, -.12, None, D, False, "glass")
h.door(side, D, D, 0, -.2, False, D)
h.door(door, D, "iron", 0, -.35, True, D)
h.shopwin(w1, D, 3, D); h.shopwin(w2, D, 1, D)
f.box(D, 0, W, Y(694), Y(667), 0, .08)
h.sign("BAR TERMINI", X(230), X(330), Y(690), Y(672), .085, "sash", .13)
for a in (168, 398):
    f.box("stone", X(a), X(a + 10), Y(690), Y(655), .05, .14)
for a in (183, 228, 312, 353):
    f.box(D, X(a), X(a + 30), .15, .6, -.02, .03, (4,))
h.counter(1.4, 4.4, "stone", "wood")
h.goods(1.2, 4.6, (1.5, 1.95), ("sash", "gold", "wood", "brick:red"), 7)
h.cafe(1.8, -.8); h.cafe(3.5, -1.0)
h.lights(.8, 4.8, 2.3, -.9, 3)
h.chimneys(B, H)
h.save()
