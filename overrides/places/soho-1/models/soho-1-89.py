from mine_h4 import *

B, IN, K, T = "brick", "stucco:in", "sash:black", "brick:dark"
h = Block("89", BASE | {B: (0x9a4830, 0, .9), T: (0x66342a, 0, .9), IN: (0xd8c4a0, 0, .8), K: (0x34373a, 0, .6), "wood": (0x6e4428, 0, .7),
                        "green": (0x3f6b35, 0, .8), "lamp": (0xffd080, 0, .4)},
          [(142, 413, 975, 285)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(800)
h.body(B, head, inner=IN, floor="wood")
top = [seg(h, a, b, 320, 377, .1) for a, b in ((196, 235), (258, 297), (319, 359))]
two = [(195, 241), (312, 357)]
a3 = [seg(h, a, b, 434, 501, .1) for a, b in two]
a2 = rects(h, two, 564, 634)
a1 = [seg(h, a, b, 699, 774, .1) for a, b in two]
h.face(B, head, H, top + a3 + a2 + a1)
for w in top + a3 + a2 + a1:
    lite(h, w, B, up=True)
    x0, _, x1, y1 = w.bounds
    flat(h, T, x0 - .04, x1 + .04, y1, y1 + .14, .015)
for y0, y1, d in ((385, 370, .15), (397, 385, .09)):
    f.box(T, X(170), X(390), Y(y0), Y(y1), 0, d, (4,))
for a in (172, 251, 290, 372):
    f.box(T, X(a), X(a + 14), Y(434), Y(397), 0, .08, (4,))
    f.box(T, X(a - 3), X(a + 17), Y(372), Y(366), 0, .15, (4,))
for py in (554, 710):
    h.band(T, py - 7, .08, .06)
    k, x = 0, .05
    while x < W - .25:
        f.relief(T, s.Polygon([(x, Y(py + 7)), (x + .32, Y(py + 7)), (x + .16, Y(py - 3))]), .012, .012, "none")
        x += .36
for a, b in ((183, 253), (300, 370)):
    f.relief(T, s.LineString([(X(a), Y(700)), (X(a), Y(688)), (X((a + b) / 2), Y(681)), (X(b), Y(688)), (X(b), Y(700))]).buffer(.05, cap_style="flat"), 0, .04)
for w in a1:
    x0, y0, x1, _ = w.bounds
    f.box("green", x0, x1, y0, y0 + .18, 0, .09, (0, 4))
h.parapet(B, H, T)
f.box("sash", X(272), X(282), Y(750), Y(736), 0, .06)
d1 = s.box(X(163), .05, X(205), Y(855))
d2 = s.box(X(222), .05, X(255), Y(855))
win = s.box(X(262), .75, X(393), Y(855))
h.face(K, DEEP, head, [d1, d2, win])
h.door(d1, K, "iron", .4, -.3, False, K, "sash")
h.door(d2, K, K, .35, -.5, True, K, "sash")
h.shopwin(win, K, 3, K)
f.box("sash", X(260), X(395), .05, .73, 0, .04, (4,))
f.box(K, 0, W, Y(848), Y(806), 0, .1, (4,))
f.box(K, 0, W, Y(806), head, 0, .13, (4,))
word(h, "10 GREEK STREET", X(272), X(410), Y(845), Y(826), .11)
h.sign("10", X(176), X(192), Y(875), Y(862), -.24)
for c in ():
    h.cafe(c, -.8)
for c in (X(295), X(367)):
    f.box("iron", c - .25, c + .25, .7, .74, .08, .14)
    f.box("iron", c - .02, c + .02, 0, .7, .09, .12, (0, 1))
shop(h, (1.8, 5.0), ("wood", "sash", "green"))
h.chimneys(B, H)
h.save()
