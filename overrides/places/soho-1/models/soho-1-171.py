from u_h9 import *
h = make("171", {"brick": (0x7e443c, 0, .9), "sash:dark": (0x2b2f34, 0, .5), "gold": (0xb89860, .3, .4), "green": (0x3a6a38, 0, .7)}, (220, 460, 800, 293))
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
B, D = "brick", "sash:dark"
head = Y(648)
h.body(B, head, inner=IN, floor="wood")
tops = [arch(h, 262, 277, 348, 408, .17), arch(h, 300, 360, 351, 404, .14), arch(h, 386, 401, 338, 401, .17)]
wins = h.wins([(267, 305), (359, 402)], 458, 527) + h.wins([(268, 305), (359, 401)], 573, 637)
h.face(B, head, H, tops + wins)
sashes(h, B, [tops[0], tops[2]], 1, 2, "stone")
sashes(h, B, [tops[1]], 3, 2, "stone")
sashes(h, B, wins, 1, 2, "stone")
for w in wins + tops:
    x0, y0, x1, y1 = w.bounds
    f.box(B, x0 - .08, x1 + .08, y1 + .02, y1 + .2, 0, .03, (4,))
h.parapet(B, H)
for a in (270, 365):
    f.box("slate", X(a), X(a + 35), H, H + .6, -1.6, -.8, (0,))
    f.box("glass", X(a + 4), X(a + 31), H + .12, H + .48, -.8, -.78)
f.box("iron", X(222), X(227), Y(640), Y(340), 0, .11)
small = px(h, 227, 243, 1.1, 2.3)
door = px(h, 261, 288, .05, 2.5)
win = px(h, 298, 398, .9, 2.5)
side = arch(h, 415, 450, 648, 755, .35)
side = s.box(side.bounds[0], .05, side.bounds[2], side.bounds[3] - .1).intersection(side.union(s.box(0, 0, W, 1)))
h.face(D, DEEP, head, [small, door, win, side])
h.win(small, D, 1, 2, -.12, None, D, False, "glass")
h.door(door, D, D, .4, -.3, True, D)
h.door(side, D, "iron", .5, -.25, False, D)
h.shopwin(win, D, 5, D)
f.box("wood", X(298), X(398), 1.55, 1.62, -.16, -.12)
f.box(D, 0, W, Y(674), Y(650), 0, .08)
h.sign("Z CAFE", X(240), X(295), Y(672), Y(654), .085, "sash", .13)
for a in (228, 408):
    f.box("iron", X(a) - .1, X(a) + .25, Y(660), Y(651), 0, .14)
    for k in range(3):
        f.bump("green", X(a) - .02 + k * .14, Y(650), .12, .08, .07, 5)
h.counter(1.6, 4.6, "wood", D)
h.goods(1.4, 4.8, (1.5, 1.95), ("sash", "gold", "green", "wood"), 8)
h.cafe(1.9, -.8); h.cafe(3.6, -1.0); h.cafe(5.0, -.8)
h.lights(1, 5.2, 2.4, -.9, 3)
h.chimneys(B, H)
h.save()
