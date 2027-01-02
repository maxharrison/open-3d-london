from h9_h9 import *
B, K, V = "brick", "sash:black", "sash:plum"
h, head = start("191", {B: (0x75623f, 0, .9), "brick:red": (0x8f4c36, 0, .9), K: (0x1a1b1d, 0, .5), V: (0x4a2338, 0, .6)},
                (137, 382, 580, 163), B, 450)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
top = wins(h, [(184, 217), (262, 299)], 214, 276)
low = wins(h, [(183, 219), (263, 300)], 333, 409)
h.face(B, Y(415), H, top + low)
for w in top + low:
    h.win(w, B, 1, 2, -.14, "stone", "sash")
    f.reveal("sash", w.buffer(-.001, join_style="mitre"), -.1, -.01)
arches(h, "brick:red", top + low, .24)
h.parapet(B, H, K)
d1, d2, win = R(h, 158, 192, 487, 576), R(h, 199, 233, 470, 576), R(h, 241, 372, 467, 545)
h.face(K, DEEP, Y(415), [d1, d2, win])
h.door(d1, K, K, .35, frame=K)
h.door(d2, K, K, .35, -.25, True, K)
h.shopwin(win, K, 1, K)
h.awning(V, X(170), X(378), Y(418), Y(432), .35, .28)
h.sign("SUPERFOOD BAR", X(272), X(374), Y(443), Y(434), .352, "sash", .14) if False else None
f.box(V, X(228), X(378), Y(461), Y(443), 0, .06)
h.sign("SUPERFOOD BAR", X(232), X(374), Y(460), Y(445), .065, "sash", .15)
h.sign("130", X(162), X(188), Y(482), Y(470), .005, "sash", .14)
f.box("wood", X(262), X(376), Y(560), Y(551), .02, .14)
h.counter(X(290), X(370), d=-1.7)
h.goods(X(245), X(375), (1.4, 1.9), ("wood", "sash", "lamp"), 6)
h.cafe(X(265), -.8)
h.lights(.3, W - .3, head - .2)
h.save()
