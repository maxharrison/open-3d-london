from h9_h9 import *
B, P, K = "brick", "stucco", "sash:black"
h, head = start("190", {B: (0x594638, 0, .9), "brick:red": (0x8a4a38, 0, .9), P: (0xd9c3bc, 0, .8), K: (0x232326, 0, .5),
                        "gold": (0x6e4c30, .2, .5)}, (143, 397, 628, 212), B, 520)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
top = wins(h, [(195, 233), (270, 313)], 264, 328)
low = wins(h, [(193, 235), (272, 317)], 383, 465)
h.face(B, Y(470), H, top + low)
for w in top + low:
    h.win(w, B, 1, 2, -.14, "stone", "sash")
    f.reveal("sash", w.buffer(-.001, join_style="mitre"), -.1, -.01)
arches(h, "brick:red", top + low, .24)
h.parapet(B, H, K)
f.box("iron", X(149), X(154), Y(470), H - .1, 0, .1)
way, win = R(h, 158, 207, 522, 626), R(h, 219, 374, 525, 601)
h.face(P, DEEP, Y(470), [way, win])
h.door(way, P, K, .35, -.4, frame=P)
h.shopwin(win, P, 3, "sash")
f.box(P, X(219), X(374), 0, Y(601), 0, .04, (0, 4))
f.box("sash", X(160), X(398), Y(510), Y(478), 0, .08)
h.sign("COCOMELT", X(218), X(322), Y(503), Y(486), .085, "gold", .19)
f.cornice(P, 0, W, Y(478), Y(470), .14, ends=False)
f.box("gold", X(225), X(368), Y(535), Y(526), -.15, -.12)
h.counter(X(260), X(370), d=-1.6)
h.goods(X(220), X(375), (1.4, 1.9), ("wood", "sash", "gold"), 7)
h.cafe(X(250), -.8)
h.lights(.3, W - .3, head - .2)
h.save()
