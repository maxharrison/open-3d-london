from mine_h4 import *

B, IN, K, G = "brick", "stucco:in", "sash:black", "sash:grey"
h = Block("86", BASE | {B: (0x7e4737, 0, .9), "brick:red": (0x8f4a37, 0, .9), IN: (0xc89868, 0, .8), K: (0x1d1e20, 0, .5), G: (0x8d9290, 0, .6),
                        "wood": (0x7a5434, 0, .7), "lamp": (0xffc060, 0, .4), "green": (0x3f6b45, 0, .7)},
          [(155, 485, 890, 215)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(736)
h.body(B, head, inner=IN, floor="wood")
xs = [(193, 252), (294, 352), (394, 454)]
top = rects(h, xs, 309, 383)
mid = [seg(h, a, b, 452, 538) for a, b in xs]
low = [seg(h, a, b, 607, 728, .22) for a, b in xs]
h.face(B, head, H, top + mid + low)
for w in top + mid + low:
    h.win(w, B, 2, 2, -.1, "stone", G)
    trim(f, G, w, .07)
    x0, y0, x1, y1 = w.bounds
    f.box("brick:red", x0 - .1, x1 + .1, y1 + .08, y1 + .26, 0, .02, (4,))
for w in top + mid:
    x0, y0, x1, _ = w.bounds
    f.box("brick:red", x0 - .06, x1 + .06, y0 - .42, y0 - .3, 0, .04, (4,))
for w in low:
    x0, y0, x1, _ = w.bounds
    a, b, y1 = x0 - .14, x1 + .14, y0 + 1.0
    for y in (y0, y1):
        f.box("iron", a, b, y - .025, y + .025, .09, .13)
    for k in range(4):
        c = a + k * (b - a) / 3
        f.box("iron", c - .012, c + .012, y0, y1, .1, .12, (0, 1))
    line(f, "iron", (a, y0), (b, y1), .03, .11)
    line(f, "iron", (a, y1), (b, y0), .03, .11)
f.box("sash", 0, W, Y(272), Y(250), 0, .07, (4,))
f.cornice("stone", 0, W, Y(248), H, .25, ends=False)
h.parapet(B, H, "slate")
win = s.box(X(165), .4, X(243), Y(750))
opening = s.box(X(248), .05, X(372), Y(766))
door = s.box(X(404), .05, X(450), Y(768))
h.face(K, DEEP, head, [win, opening, door])
h.shopwin(win, K, 2, "sash")
h.shopwin(opening, K, 3, K)
h.door(door, K, K, .5, -.4, True, K, "sash")
f.box(K, 0, W, Y(742), head, 0, .08, (4,))
h.awning("slate", X(245), X(380), Y(745), Y(768), .7, .1)
for k in range(1, 3):
    f.box("iron", X(392), W, k * .4, k * .4 + .03, 0, .02, (4,))
h.counter(2.2, 4.0, "wood", K)
shop(h, (.4, 4.2), ("wood", "sash", "green"))
for c in (1.6,):
    h.cafe(c, -.9)
f.box("sash", X(166), X(180), Y(720), Y(698), 0, .07)
h.chimneys(B, H)
h.save()
