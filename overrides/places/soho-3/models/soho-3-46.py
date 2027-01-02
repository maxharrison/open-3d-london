from util_h3 import *

P, Wh, D = "stucco", "stucco:white", "sash:dark"
h = House("46", BASE | {P: (0xaaa69a, 0, .85), Wh: (0xdedcd4, 0, .85), D: (0x18191d, .1, .5), "sash:brown": (0x55524a, 0, .6), "sash:blue": (0x1e8ca8, 0, .6),
                        "gold": (0xe0a040, .1, .4), "red": (0xd03028, 0, .5), "green": (0x4a6038, 0, .8), "wood": (0x8a5a35, 0, .7),
                        "lamp": (0xffd890, 0, .4)}, (145, 612, 598, 62, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(62), Y(356)
h.shell(P, head, H)
xs = ((187, 240), (296, 349), (403, 459), (515, 569))
wins = [h.rect(a, b, y0, y1) for y0, y1 in ((137, 215), (274, 352)) for a, b in xs]
h.face(P, head, H, wins)
for i, w in enumerate(wins):
    x0, y0, x1, y1 = w.bounds
    h.win(w, Wh, 2, 2 if i > 3 else 1, -.14, None, "sash:brown", False)
    f.relief(Wh, s.box(x0 - .18, y0, x1 + .18, y1 + .2).difference(w), .035, .035, "none")
    f.box(Wh, x0 - .24, x1 + .24, y0 - .14, y0, 0, .1)
    if i > 3:
        f.box(Wh, (x0 + x1) / 2 - .1, (x0 + x1) / 2 + .1, y1 + .02, y1 + .3, .035, .08, (4,))
f.box(Wh, 0, W, Y(112), Y(102), 0, .12)
f.box(Wh, 0, W, Y(82), Y(74), 0, .14)
f.box(Wh, 0, W, Y(74), H + .03, -.3, .24)
for k, (a, b) in enumerate(((150, 258), (262, 372), (398, 490), (494, 602))):
    f.box("iron", X(a), X(b), Y(362), Y(350), .02, .2)
    for i in range(5):
        f.bump("green", X(a) + (i + .5) * (X(b) - X(a)) / 5, Y(347) + .03 * (i % 2), .15, .12, .1, 4)
# Ramo on the left, the other bar on the right.
win = s.box(X(185), .65, X(272), 2.55)
door = s.box(X(282), .05, X(322), 2.6)
blue = s.box(X(332), .05, X(372), 2.95)
w2 = s.box(X(395), .6, X(505), 2.8)
d2 = s.box(X(512), .05, X(578), 2.8)
h.face(D, DEEP, head, [win, door, blue, w2, d2])
h.shopwin(win, D, 3, D)
h.door(door, D, D, .4, -.35, True, D)
h.door(blue, D, "sash:blue", 0, -.18, False, "sash:blue")
h.shopwin(w2, D, 2, D)
h.door(d2, D, D, .6, -.45, True, D)
x0 = win.bounds[0]
for k in range(4):
    f.box("red", x0 + .2, x0 + .42, 1.15 + k * .27, 1.35 + k * .27, -.2, -.18, (0, 1, 3, 4, 5))
for a, b in ((150, 176), (374, 392), (586, 608)):
    f.box(D, X(a), X(b), 0, 3.0, 0, .07)
f.box(D, X(146), X(372), 3.0, head - .1, 0, .1)
f.box(D, X(376), W, 3.0, head - .12, 0, .1)
f.box(D, 0, W, head - .12, head, 0, .18)
f.box("gold", X(170), X(355), Y(378), Y(376), .1, .16)
h.sign("RAMO", X(205), X(320), Y(401), Y(380), .115, "gold", .2)
h.goods(1.0, 3.2, (1.4, 2.0), ("wood", "sash", "red", "lamp"), 5)
for x in (1.6, 6.2):
    h.cafe(x, -.9)
h.lights(.8, 8.4, 2.4, -.9, 5)
h.keep = ("sash:blue", "gold", "red", "stucco")
h.save()
