from block import *

B, S, IN = "brick", "stone", "stucco:in"
T = "brick:trim"
D = "sash:black"
h = Block("93", BASE | {B: (0x8c4a34, 0, .9), T: (0x6a342a, 0, .9), S: (0x8a6a5c, 0, .8), IN: (0xe0c890, 0, .8), D: (0x17181b, 0, .5),
                        "sash:red": (0xb8283c, 0, .5), "sash:pink": (0xd878a8, 0, .6), "lamp": (0x8850d8, 0, .4), "wood": (0x5a3c28, 0, .7)}, [(200, 750, 1010, 260)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(830)
h.body(B, head, inner=IN, floor=D)
cols = [(255, 338), (408, 458), (540, 640)]
rows = [(722, 795), (590, 658), (458, 522), (322, 378)]
ups = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in cols]
h.face(B, head, H, ups)
for i, w in enumerate(ups):
    x0, y0, x1, y1 = w.bounds
    f.reveal(B, w, -.16, 0)
    f.relief("glass", w, -.16, -.16, "none")
    f.relief("sash", w.difference(w.buffer(-.07, join_style="mitre")), -.16, -.13, "none")
    f.box("sash", (x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, y0, y1, -.16, -.13, (0, 1, 4))
    f.box("sash", x0, x1, y1 - .4, y1 - .34, -.15, -.13, (0, 1, 3, 4, 5))
    f.box(T, x0 - .2, x1 + .2, y0 - .22, y0 - .04, 0, .14, (3, 4, 5))
    if i < 9:
        f.box("iron", x0 - .16, x1 + .16, y0 + .36, y0 + .42, .1, .14, (0, 4))
        for k in range(3):
            c = x0 - .14 + k * (x1 - x0 + .28) / 2
            f.box("iron", c - .015, c + .015, y0 - .04, y0 + .36, .12, .13, (0, 1, 2, 3, 4, 5)[:2] + (3, 4, 5))
    if i < 6:
        cx = (x0 + x1) / 2
        hood = s.LineString([(x0 - .2, y1 + .1), (x0 + .1, y1 + .22), (cx, y1 + .3), (x1 - .1, y1 + .22), (x1 + .2, y1 + .1)]).buffer(.08, cap_style="flat", join_style="mitre")
        f.relief(T, hood, .04, .04, "none")
        f.box(T, cx - .11, cx + .11, y1 + .02, y1 + .52, 0, .12)
f.box(T, 0, W, Y(425), Y(392), 0, .15, (4, 3, 5))
f.box(T, 0, W, Y(288), Y(260), 0, .15, (4, 3, 5))
f.box(S, 0, W, H, H + .07, -.4, .05, (0, 3, 5))
for k in range(16):
    y = head + .15 + k * .85
    if y + .5 < H - .4:
        f.box(T, W - .85, W - .05, y, y + .55, 0, .1, (4,))
f.box("iron", W - 1.15, W - 1.03, head, H - .5, 0, .14)
# Black shop fronts.
d1 = s.box(X(232), .05, X(315), Y(890))
d2 = s.box(X(336), .05, X(376), Y(908))
win = s.box(X(398), Y(978), X(620), Y(905))
d3 = s.box(X(652), .05, X(708), Y(905))
h.face(D, DEEP, head, [d1, d2, win, d3])
f.reveal(D, d1, -.3, 0)
f.relief("clear", d1, -.3, -.3, "none")
f.reveal(D, d2, -.9, 0)
f.relief("clear", d2, -.5, -.5, "none")
h.shopwin(win, D, 3, D)
h.door(d3, D, D, .4, -.2, False, D)
f.box(D, 0, W, Y(838), Y(822), 0, .14, (4, 3, 5))
h.sign("BLACKJACK", X(238), X(306), Y(862), Y(846), .03, "sash", .15) if False else None
h.sign("SOCCER ARCHIVE", X(420), X(620), Y(868), Y(846), .03, "sash", .15)
h.sign("24", X(340), X(372), Y(900), Y(872), .03, "sash:red", .18)
h.awning(D, X(228), X(312), Y(866), Y(892), .6, .14)
for a in (398, 470, 545):
    f.box("sash", X(a), X(a + 68), Y(1015), Y(985), .01, .03, (4,))
h.goods(X(400), X(620), (1.4,), ("sash:red", "sash", "sash:pink"), 2)
h.lights(X(330), X(610), head - .3, -1.0, 2, "sash")
for a, d0 in ((0, 7.5), (W - .45, 6.5)):
    f.box(B, a, a + .45, H - .35, H + 1.6, -d0 - .6, -d0, (0,))
h.save()
