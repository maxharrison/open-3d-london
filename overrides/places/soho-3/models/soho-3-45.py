from util_h3 import *

B, K, D, T = "brick", "brick:dark", "sash:dark", "stone:brown"
h = House("45", BASE | {B: (0x8c4b37, 0, .9), K: (0x6a352a, 0, .9), T: (0x6a4a40, 0, .85), D: (0x151617, .1, .5), "red": (0xc03028, 0, .6),
                        "green": (0x4a6a40, 0, .8), "sash:blue": (0x5a7aa0, 0, .7), "wood": (0x8a6a45, 0, .7), "lamp": (0xffd890, 0, .4)}, (183, 567, 1098, 225, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
top, H, head = Y(225), Y(380), Y(892)
h.shell(B, head, H)
one = [h.rect(a, b, 755, 880) for a, b in ((288, 345), (417, 470))]
two = [arched(X(a), X(b), Y(672), Y(583), .16) for a, b in ((290, 345), (415, 467))]
three = [arched(X(a), X(b), Y(495), Y(443), .12) for a, b in ((294, 340), (418, 461))]
h.face(B, head, H, one + two + three)
for w in one + two + three:
    x0, y0, x1, y1 = w.bounds
    c = (x0 + x1) / 2
    h.win(w, B, 2, 2, -.16, None)
    f.box(T, x0 - .12, x1 + .12, y0 - .16, y0 - .02, 0, .1)
    if w in one:
        f.relief(T, s.box(x0 - .12, y0, x1 + .12, y1 + .14).difference(w), .035, .035, "none")
        f.box(T, x0 - .22, x1 + .22, y1 + .45, y1 + .56, 0, .14)
        f.relief(T, s.Polygon([(x0 - .2, y1 + .56), (x1 + .2, y1 + .56), (c, y1 + .98)]), 0, .08, "all")
    else:
        f.relief(K, arched(x0 - .14, x1 + .14, y0, y1 + .2, .24).difference(w.buffer(.004)).intersection(s.box(0, y1 - .2, W, top)), .02, .02, "none")
        if w in two:
            f.box(T, c - .34, c + .34, y1 + .24, y1 + .36, 0, .1)
            f.box(T, c - .09, c + .09, y1 - .02, y1 + .48, 0, .12)
    if w in one:
        f.box("iron", x0, x1, y0 - .02, y0 + .14, 0, .12)
        f.box("green", x0 + .05, x1 - .05, y0 + .14, y0 + .3, .02, .14, (4,))
# Banded pilasters and cornices.
for a, b in ((185, 222), (530, 565)):
    for k in range(7):
        yy = head + .15 + k * (Y(520) - head - .15) / 7
        f.box(B if k % 2 else K, X(a), min(W, X(b)), yy, yy + (Y(520) - head - .15) / 7, 0, .11 if k % 2 else .08, (4,))
    f.box(B, X(a), min(W, X(b)), Y(520), H, 0, .09)
for py, t, o in ((520, .22, .26), (405, .16, .16), (375, .2, .28)):
    f.box(K, 0, W, Y(py), Y(py) + t, 0, o)
for a, b in ((185, 222), (530, 565)):
    f.box(K, X(a), min(W, X(b)), H + .2, H + .9, -.35, .08)
    f.box(T, X(a) - .03, min(W, X(b) + .03), H + .9, H + 1.05, -.4, .13)
f.box("iron", X(224), X(232), head, Y(418), 0, .09)
# The slate mansard and its dormers.
h.prism("slate", h.slab(1.15, 9.4), H - .35, top)
quad(f, "slate", [(0, H, -.15), (W, H, -.15), (W, top, -1.15), (0, top, -1.15)])
for a, b in ((0, 1), (W, -1)):
    p = [f.at(a, H, -.15), f.at(a, H, -1.15), f.at(a, top, -1.15)]
    f.m.add("slate", [p, p[::-1]])
for a, b, y0, y1, d in ((258, 312, 232, 296, -.45), (343, 400, 240, 302, -.45), (422, 466, 252, 308, -.45), (276, 338, 310, 347, -.25), (410, 470, 326, 358, -.2)):
    f.box("sash", X(a), X(b), Y(y1), Y(y0), d - .8, d, (0,))
    f.box("glass", X(a) + .12, X(b) - .12, Y(y1) + .1, Y(y0) - .12, d, d + .012, (0, 1, 2, 3, 5))
    f.box("sash", (X(a) + X(b)) / 2 - .02, (X(a) + X(b)) / 2 + .02, Y(y1) + .1, Y(y0) - .12, d + .012, d + .025, (4,))
# Shop.
w1 = s.box(X(229), .5, X(318), 2.85)
door = s.box(X(328), .05, X(430), 2.85)
w2 = s.box(X(440), .5, X(526), 2.85)
h.face(D, DEEP, head, [w1, door, w2])
for w in (w1, w2):
    h.shopwin(w, D, 1, "sash")
h.door(door, D, D, .45, -.35, True, D)
f.box(D, (door.bounds[0] + door.bounds[2]) / 2 - .04, (door.bounds[0] + door.bounds[2]) / 2 + .04, .05, 2.4, -.35, -.28)
f.box("red", X(250), X(292), 1.25, 1.7, -.22, -.2, (0, 1, 3, 4, 5))
for a, b in ((187, 222), (533, 565)):
    f.box(D, X(a), min(W, X(b)), 0, 3.0, 0, .09)
    f.box("iron", X(a), min(W, X(b)), 3.0, 3.2, .09, .16)
f.box(D, 0, W, 3.0, head - .12, 0, .1)
f.box(D, 0, W, head - .12, head, 0, .2)
h.sign("CARHARTT", X(322), X(440), Y(956), Y(928), .115, "stone", .15)
for x in (X(262),):
    f.box("wood", x - .03, x + .03, .04, .9, -.93, -.87, (0, 1))
    f.box("sash:blue" if x != X(290) else "red", x - .22, x + .22, .9, 1.6, -1.0, -.82)
    f.box("sash", x - .09, x + .09, 1.65, 1.88, -.98, -.84)
h.goods(1.2, 6.8, (1.5,), ("wood", "sash"), 1)
h.lights(1.0, 7.4, 2.7, -.8, 2)
h.chimneys(B, top)
h.keep = ("red",)
h.save()
