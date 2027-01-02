from block import *

B, IN, T, R = "brick", "stucco:in", "sash:terra", "brick:red"
h = Block("99", BASE | {B: (0xb3a071, 0, .9), R: (0xa4684f, 0, .9), T: (0xb66a4c, 0, .65), IN: (0xe2cfae, 0, .8), "sash:board": (0xe4e4e2, 0, .6),
                        "sash:blue": (0x2458b0, 0, .5), "lamp": (0xffd58a, 0, .4), "wood": (0x6e4a30, 0, .7), "slate:dark": (0x3f444a, .1, .7)},
          [(123, 408, 745, 228)], 12.9)
f, X, Y, W = h.f, h.X, h.Y, h.W
H, par = h.H, Y(268)
h.body(B, Y(565), inner=IN, floor="wood", cap=2)
ws = [h.rect(a, b, y0, y1) for y0, y1 in ((458, 537), (320, 392)) for a, b in ((160, 213), (276, 330))]
door = s.box(X(126), .05, X(170), Y(633))
win = s.box(X(189), Y(706), X(295), Y(614))
d2 = s.box(X(318), .05, X(353), Y(624))
h.face(B, DEEP, par, ws + [door, win, d2])
for w in ws:
    h.win(w, B, 3 if w.bounds[1] < Y(430) else 2, 4 if w.bounds[1] < Y(430) else 2, -.15, "stone")
    x0, y0, x1, y1 = w.bounds
    f.relief(R, s.Polygon([(x0 - .03, y1), (x1 + .03, y1), (x1 + .2, y1 + .36), (x0 - .2, y1 + .36)]), .015, .015, "none")
f.box("stone", 0, W, par - .04, par + .06, -.3, .06)
# Mansard with two dormers.
f.m.hexa("slate:dark", [f.at(0, par, -.15), f.at(W, par, -.15), f.at(W, par, -1.2), f.at(0, par, -1.2),
                        f.at(0, H, -.75), f.at(W, H, -.75), f.at(W, H, -1.2), f.at(0, H, -1.2)], (0,))
for a, b in ((180, 224), (288, 332)):
    f.box("sash", X(a), X(b), par + .06, Y(234), -.9, -.22)
    f.relief("glass", s.box(X(a + 4), par + .14, X(b - 4), Y(238)), -.215, -.215, "none")
    f.box("slate", X(a - 3), X(b + 3), Y(234), Y(230), -.9, -.18)
for a in (0, W - .3):
    f.box("slate:dark", a, a + .3, par, H + .4, -1.3, -.15)
# Drain pipe and its head.
f.box("iron", X(131), X(136), Y(565), par - .3, 0, .08)
f.box("iron", X(128), X(147), Y(300), Y(282), 0, .13)
# Shop.
h.face(T, 0, Y(595), [door, win, d2], .02)
h.door(door, T, "wood", .4, -.4, True, T)
h.door(d2, T, "sash", .4, -.2, False, T)
h.win(win, T, 3, 1, -.12, None, T, False, "clear")
for a, b in ((123, 127), (171, 188), (296, 317), (355, 373), (393, 406)):
    f.box(T, X(a), min(X(b), W), 0, Y(610), .02, .1)
f.cornice(T, 0, W, Y(605), Y(593), .15, ends=False)
for a, b in ((193, 233), (252, 290)):
    for k in range(3):
        f.box("wood", X(a), X(b), Y(737) + k * .12, Y(737) + k * .12 + .05, .02, .05, (4,))
f.box("sash:board", 0, W, Y(595), Y(565), 0, .08)
f.box("iron", 0, W, Y(565), Y(555), 0, .13)
h.sign("CU4TRO", X(190), X(312), Y(591), Y(570), .08, "sash:blue", .24)
for a in (145, 348):
    f.box("iron", X(a), X(a + 10), Y(548), Y(535), 0, .1)
h.counter(1.8, 4.2, d=-2.2)
h.goods(1.6, 4.0, (1.5, 2.0), ("wood", T, "sash"), 6)
h.cafe(2.0, -.9)
h.lights(1.4, 4.2, Y(565) - .15, -.8)
h.save()
