from block import *
B, P, IN = "brick", "stucco:blue", "stucco:in"
h = Block("59", BASE | {B: (0x594c40, 0, .9), "brick:red": (0x8a4a38, 0, .9), P: (0x38485c, 0, .7), IN: (0xc9b89c, 0, .8),
                        "wood": (0x6e4428, 0, .7), "red": (0xc4552f, 0, .6)}, [(161, 381, 749, 97)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(590)
h.body(B, head, inner=IN, floor="wood")
top = h.wins([(202, 241), (304, 345)], 170, 219)
mid = h.wins([(197, 246), (298, 348)], 286, 366)
low = h.wins([(197, 244), (297, 346)], 430, 522)
h.face(B, head, H, top + mid + low)
h.glaze(top, B, 2, 1, "sash")
h.glaze(mid, B, 2, 2, "sash")
h.glaze(low, B, 3, 4, "sash")
for w in mid + low:
    h.lintel("brick:red", w, .26, .025, .08)
for w in mid:
    x0, y0, x1, _ = w.bounds
    f.box("iron", x0, x1, y0 - .45, y0 - .1, 0, .015, (4,))
h.parapet(B, H)
f.box("iron", X(170), X(380), H + .25, H + .3, -.3, -.25)
win = s.box(X(183), Y(682), X(260), Y(605))
d1 = s.box(X(267), .05, X(302), Y(622))
d2 = s.box(X(318), .05, X(366), Y(616))
h.face(P, DEEP, head, [win, d1, d2], .02)
h.shopwin(win, P, 2, "sash:dark" if False else P)
h.door(d1, P, P, 0, -.18, True, P)
h.door(d2, P, P, .28, -.16, False, P)
f.box(P, 0, W, head, Y(558), 0, .09)
House.sign(h, "GROOVY", X(225), X(277), Y(584), Y(569), .09, "red", .18)
f.cornice(P, 0, W, Y(559), Y(548), .13, ends=False)
f.box("sash", X(166), X(383), Y(598), Y(590), .05, .15)
for px in (210, 246, 283, 319):
    h.lamp(px, 565)
f.box("sash", X(181), X(189), Y(682), Y(605), .02, .06)
f.lathe("red", X(184), .08, [(.08, Y(527)), (.08, Y(508))], 6)
h.cafe(X(220), -.9)
h.goods(.5, W - .5, (1.4, 1.9), ("sash", "wood", "red"), 6)
h.lights(.4, W - .4, 2.4, -.8, 3, "stone")
h.chimneys(B, H)
h.save()
