from util_h3 import *

B, R, C, D, Wd = "brick", "brick:red", "brick:cream", "sash:dark", "wood"
h = House("34", BASE | {B: (0x94744a, 0, .9), R: (0x874a3a, 0, .9), C: (0xc2a878, 0, .9), D: (0x1a1d1c, .1, .5), Wd: (0x5a2e1c, 0, .6),
                        "green": (0x3f6a34, 0, .8), "red": (0xb04560, 0, .8), "lamp": (0xffc060, 0, .4), "in": (0x9a7050, 0, .8)}, (35, 335, 945, 78, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(78), Y(690)
h.shell(B, head, H, floor=Wd)
ups = [h.rect(a, b, y0, y1) for y0, y1, xs in ((180, 252, ((70, 119), (213, 268))), (348, 442, ((70, 122), (212, 269)))) for a, b in xs]
arch = [arched(X(a), X(b), Y(670), Y(540), .25) for a, b in ((77, 124), (149, 197), (222, 272))]
h.face(B, head, H, ups + arch)


def voussoirs(cx, y, half, rise, tall, n=3):
    """Wedges of red and cream brick above a window."""
    for i in range(n):
        a = -1 + 2 * i / n
        b = a + 2 / n
        low = lambda t: (cx + t * half, y + rise * (1 - t * t))
        high = lambda t: (cx + t * (half + .17), y + rise * (1 - t * t) + tall)
        f.relief(C if i % 2 else R, s.Polygon([low(a), low(b), high(b), high(a)]), .016, .016, "none")


for w in ups:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 2, 2, -.14, "stone")
    voussoirs((x0 + x1) / 2, y1, (x1 - x0) / 2, .04, .38)
    for k in range(3):
        for a, b in ((x0 - .14, x0), (x1, x1 + .14)):
            yy = y0 + (k + .15) * (y1 - y0) / 3
            f.box(R, a, b, yy, yy + .18, 0, .018, (0, 1, 3, 4, 5))
for w in arch:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 1, 2, -.16, None)
    voussoirs((x0 + x1) / 2, y1 - .25, (x1 - x0) / 2, .25, .42)
for a, b in ((60, 77), (124, 149), (197, 222), (272, 288)):
    f.box(R, X(a), X(b), Y(670), Y(550), 0, .045)
    for py in (620,):
        f.box(C, X(a), X(b), Y(py), Y(py) + .1, .045, .055, (4,))
f.box("stone", X(55), X(295), Y(682), Y(670), 0, .09)
for py in (135, 205, 305, 385, 480):
    for a, b in ((35, 60), (135, 198), (285, 335)):
        f.box(C, X(a), min(W, X(b)), Y(py), Y(py) + .09, 0, .012, (0, 1, 2, 3, 4) if False else (4,))
f.cornice(R, 0, W, H - .45, H - .05, .16, ends=False)
h.parapet(B, H, "stone")
# The gabled roof storey behind the parapet.
h.prism(B, h.slab(.6, 2.2).intersection(s.Polygon([tuple(f.a + f.along * t + f.out * d) for t, d in ((X(140), 3), (X(205), 3), (X(205), -9), (X(140), -9))])), H - .3, Y(0), "slate")
f.box("glass", X(158), X(190), Y(68), Y(22), -.49, -.47, (0, 1, 2, 3, 5))
f.box("sash", X(154), X(194), Y(20), Y(15), -.5, -.45)
f.box("sash", X(173), X(175), Y(68), Y(22), -.47, -.45, (4,))
# Pub front in dark wood.
door = s.box(X(272), .05, X(310), 2.85)
w1 = s.box(X(46), .9, X(140), 2.75)
w2 = s.box(X(158), .9, X(250), 2.75)
h.face(Wd, DEEP, head, [door, w1, w2])
h.door(door, Wd, Wd, .5, -.35, True, Wd)
for w in (w1, w2):
    h.win(w, Wd, 3, 2, -.12, None, Wd, False, "clear")
    x0, y0, x1, y1 = w.bounds
    f.box(Wd, x0, x1, .2, y0 - .15, 0, .04)
for a, b in ((35, 44), (142, 156), (254, 268), (314, 333)):
    f.box(D, X(a), min(W, X(b)), 0, Y(745), 0, .09)
f.box("stone", X(255), X(266), 1.4, 1.9, .09, .11)
f.box(D, 0, W, Y(745), head, 0, .12)
f.box(D, 0, W, head - .08, head, .12, .2)
h.sign("GLASSHOUSE STORES", X(42), X(300), Y(737), Y(714), .135, "stone", .17)
for a in (75, 165, 250):
    h.lamp(a, 672)
for a, n in ((90, "green"), (170, "red")):
    f.bump(n, X(a), 2.6, .3, .1, .13, 5)
    f.bump("green", X(a) + .15, 2.35, .18, .1, .1, 4)
# Hanging sign, blank, above head height.
if Y(630) > 2.5:
    f.beam("iron", (X(262), Y(522), 0), (X(298), Y(548), .5), .05, .05, f.normal) if False else None
    f.box("iron", X(280), X(284), Y(532), Y(528), 0, .6)
    f.box(D, X(280), X(284), Y(632), Y(545), .1, .55)
h.counter(1.0, W - 1.4, Wd, Wd)
h.goods(.8, W - 1.2, (1.5, 2.1), ("lamp", "sash", "green", "red"), 2)
h.lights(.8, W - .8, 2.6, -.8, 2)
h.keep = ("green", "red")
h.save()
