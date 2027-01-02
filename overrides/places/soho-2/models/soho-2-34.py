from q_h2 import *
B, D, S, P = "brick", "brick:dark", "stone:tile", "stucco:white"
h = blk("34", [(97, 425, 862, 165)], {B: (0x785843, 0, .9), D: (0x5f3f34, 0, .9), S: (0xb5ad9c, 0, .8), P: (0xe6e6e4, 0, .7), "glass:green": (0x4d6a60, .2, .3), "iron:letters": (0x1c1c1e, .2, .6)}, 14.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(655)
h.body(B, head, inner="stucco:in", floor="wood")
wins = [px(h, a, b, c, d) for c, d in ((262, 325), (392, 472), (542, 642)) for a, b in ((162, 218), (296, 354))]
h.face(B, head, H, wins)
for w in wins:
    h.win(w, B, 3, 4, -.14, "stone")
    x0, y0, x1, y1 = w.bounds
    f.relief(D, s.Polygon([(x0 - .03, y1), (x1 + .03, y1), (x1 + .18, y1 + .34), (x0 - .18, y1 + .34)]), .012, .012, "none")
h.parapet(B, H, D)
for a, b in ((97, 125), (170, 235), (285, 355)):
    board(h, D, a, b, 145, 165, -.05, -.4)
for a in (130, 145):
    f.lathe(D, X(a), -.25, [(.11, H), (.08, Y(142))], 5)
f.box("iron", X(407), X(413), Y(645), Y(170), .02, .11, (4,))
f.box("iron", X(401), X(419), Y(180), Y(155), 0, .14)
f.box("sash", X(382), X(400), Y(515), Y(500), 0, .08)
# ground floor
door = door_box(h, 130, 176, 737)
panes = [px(h, a, b, 740, 845) for a, b in ((196, 250), (268, 321), (340, 395))]
vents = [px(h, a, b, 722, 736) for a, b in ((130, 176), (196, 250), (268, 321), (340, 395))]
h.face(S, DEEP, head, [door] + panes + vents)
for v in vents:
    f.reveal(S, v, -.06, 0)
    f.relief("iron", v, -.06, -.06, "none")
    x0, y0, x1, y1 = v.bounds
    f.box(P, x0, x1, (y0 + y1) / 2 - .02, (y0 + y1) / 2 + .02, -.06, -.03, (0, 1, 3, 4, 5))
f.reveal(S, door, -.35, 0)
f.box(P, X(130), X(152), .05, Y(739), -.34, -.28)
for y in (760, 800):
    board(h, "iron", 136, 147, y, y + 28, -.27, -.29)
for w in panes:
    x0, y0, x1, y1 = w.bounds
    h.win(w, S, 1, 1, -.14, None, P, True, "glass:green")
    for k in range(1, 5):
        c = x0 + (x1 - x0) * k / 5
        f.box(P, c - .016, c + .016, y0, y1 - (.15 if k in (1, 4) else 0) - .15, -.05, -.025, (0, 1, 3, 4, 5))
    for t in (.25, .5, .72):
        y = y0 + (y1 - y0) * t
        f.box(P, x0, x1, y - .016, y + .016, -.06, -.035, (3, 4, 5))
for a, b in ((97, 128), (178, 194), (252, 266), (323, 338), (397, 425)):
    board(h, S, a, b, 718, 850, .04)
board(h, "brick:dark", 97, 425, 850, 862, .06)
board(h, P, 97, 425, 664, 714, .07)
board(h, "iron", 97, 425, 654, 664, .12)
word(h, "10", 108, 135, 678, 700, .07, "iron:letters", .22)
word(h, "ISLAMIC CENTRE", 270, 415, 683, 699, .07, "iron:letters", .16)
h.save()
