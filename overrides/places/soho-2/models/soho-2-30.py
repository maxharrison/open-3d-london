from q_h2 import *
Y_, T = "stucco:yellow", "stucco:grey"
h = blk("30", [(150, 405, 800, 800 - 13.0 / .0184)], {Y_: (0xc6b67e, 0, .85), T: (0x9ea2a0, 0, .8), "iron:board": (0x2e3032, .2, .6), "iron:shut": (0x4a4744, .4, .6)}, 13.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(557)
h.body(Y_, head, inner="stucco:in", floor="wood")
bay = [px(h, 195, 372, a, b) for a, b in ((170, 262), (295, 385), (438, 553))]
h.face(Y_, head, H, bay)
for w in bay:
    x0, y0, x1, y1 = w.bounds
    h.win(w, Y_, 6, 2, -.14, None, T)
    for k in (1, 5):
        c = x0 + (x1 - x0) * k / 6
        f.box(T, c - .05, c + .05, y0, y1, -.14, -.07, (0, 1, 4))
    f.box(T, x0 - .08, x1 + .08, y0 - .1, y0, -.05, .07)
for a, b in ((262, 295), (385, 438)):
    board(h, T, 190, 377, a, b, .03)
    for p, q in ((200, 278), (288, 366)):
        o = px(h, p, q, a + 7, b - 7)
        f.relief(T, o.difference(o.buffer(-.05, join_style="mitre")), .03, .055, "all")
h.parapet(Y_, H, Y_)
f.gable(Y_, X(215), X(340), H, .35, -.4, .03, True)
f.relief(T, s.Point(X(278), H - .05).buffer(.27, quad_segs=3), .03, .08)
# shop: rolled-down shutter under a dark fascia
shut = s.box(X(160), .05, X(375), Y(615))
h.face("iron:board", DEEP, head, [shut], .02)
f.reveal("iron:board", shut, -.1, .02)
f.relief("iron:shut", shut, -.1, -.1, "none")
for k in range(1, 22):
    y = .05 + k * (Y(615) - .05) / 22
    f.box("iron:board", X(160), X(375), y, y + .035, -.1, -.085, (0, 1, 3, 4, 5))
f.box("iron:board", 0, W, head - .03, head + .08, 0, .12)
board(h, "wood", 162, 374, 606, 615, .09)
word(h, "14", 160, 185, 577, 592, .03)
word(h, "14", 355, 385, 572, 588, .03)
# the blank hanging sign
f.box(T, X(206), X(222), Y(372), Y(272), .2, .95)
f.beam("iron", (X(214), Y(410)), (X(214), Y(370)), .06, .06, .3)
f.box("iron", X(211), X(218), Y(413), Y(407), 0, .35)
f.box("lamp:box", X(165), X(176), Y(545), Y(530), 0, .08) if False else f.box("wood", X(165), X(176), Y(545), Y(530), 0, .08)
h.save()
