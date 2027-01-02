from extra_r6 import *

B, K, P, O, C = "brick", "brick:dark", "stone", "stucco:olive", "stucco"
h = Big("165", BASE | {B: (0x70463a, 0, .9), K: (0x55352e, 0, .9), P: (0xb7ab92, 0, .8), O: (0x5f5943, 0, .7), C: (0xcfc19c, 0, .8), "in": (0xa8713c, 0, .8),
                       "wood": (0x57331f, 0, .6), "lamp": (0xffc870, 0, .4), "sash": (0xe8e0c8, 0, .6), "slate": (0x5a5c60, .1, .7)},
        [(120, 405, 748, .0194)], 12.6)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, 12.6
head = Y(525)
h.mass(B, head, [(-1, 60, H - .3)], rec=.28, floor="wood")
# The pub front.
w1, w2, door = s.box(X(146), .75, X(194), Y(577)), s.box(X(202), .75, X(312), Y(577)), s.box(X(322), .05, X(382), Y(577))
h.face("wood", DEEP, head, [w1, w2, door])
h.mwin(w1, "wood", (.5,), (.72,), "wood", .05, .05, -.14, None, "iron", "clear")
h.mwin(w2, "wood", (.33, .67), (.72,), "wood", .06, .05, -.14, None, "iron", "clear")
for w, n in ((w1, 6), (w2, 12)):
    x0, h0, x1, h1 = w.bounds
    for k in range(1, n):
        c = x0 + (x1 - x0) * k / n
        h.flat("iron", s.box(c - .012, h0 + (h1 - h0) * .72, c + .012, h1), -.1)
f.reveal("wood", door, -.5, 0)
f.box("wood", X(322), X(382), 2.5, 2.6, -.5, -.02, (4,))
h.flat("clear", s.box(X(322), 2.6, X(382), Y(577)), -.1)
for q in (.33, .67):
    c = X(322) + (X(382) - X(322)) * q
    f.box("wood", c - .025, c + .025, 2.6, Y(577), -.1, -.05, (0, 1, 4))
h.door(s.box(X(322), .05, X(382), 2.5), "wood", "wood", 0, -.5, True, "wood")
for a, b in ((148, 192), (205, 235), (241, 272), (278, 309)):
    p = s.box(X(a), .2, X(b), .65)
    f.relief("wood", p.difference(p.buffer(-.05, join_style="mitre")), 0, .03)
f.box("wood", X(144), X(314), .7, .78, -.05, .08, (4,))
for a, b in ((120, 142), (385, 405)):
    f.box(C, X(a), X(b), 0, Y(575), 0, .1, (0, 4))
    f.box(K, X(a), X(b), 0, .45, .1, .12, (0, 4))
    f.box(C, X(a), X(b), Y(575), Y(540), 0, .24, (4,))
f.box(O, 0, W, Y(572), Y(545), 0, .12, (4,))
f.box(O, 0, W, Y(562), Y(556), .12, .17, (4,))
f.cornice(O, 0, W, Y(545), Y(525), .27, ends=False)
f.box("slate", 0, W, head - .02, head + .06, -.7, .05, (0,))
for a in (150, 237, 313, 392):
    f.box("iron", X(a) - .02, X(a) + .02, Y(520), Y(512), 0, .24, (4,))
    f.box("lamp", X(a) - .09, X(a) + .09, Y(521), Y(515), .2, .32)
h.counter(1.0, 3.2, "wood", "wood")
h.goods(.6, 4.0, (1.4, 1.85, 2.3), ("lamp", "in", "sash", "wood"), 8)
h.lights(.7, 3.2, 2.5, -.9, 4)
h.cafe(1.9, -.9)
# Brick front with the tall oriel.
f = h.step(.28)
row = h.rect(198, 347, 128, 184)
h.face(B, head, H, [row])
h.mwin(row, P, (.2, .4, .6, .8), (), P, .09, .07, -.18, (10, 3), "iron")
p = [(X(188), 0), (X(188) + .5, .53), (X(347) - .5, .53), (X(347), 0)]
def draw(w, k, r):
    if k != 1:
        h.pane(w, P, .09, (.6,))
        x0, h0, x1, h1 = w.bounds
        h.flat("iron", s.box((x0 + x1) / 2 - .012, h0, (x0 + x1) / 2 + .012, h1), .035)
        for q in (.2, .4, .8):
            h.flat("iron", s.box(x0, h0 + (h1 - h0) * q - .012, x1, h0 + (h1 - h0) * q + .012), .035)
        return
    h.mwin(w, P, (.33, .67), (.6,), P, .08, .06, -.12, (6, 5), "iron")
    h.flat(P, s.box(0, w.bounds[1] - .14, h.W, w.bounds[3] + .14).difference(w), .012)
h.tray(P, p, head + .03, Y(506), .0)
h.bay(p, B, Y(506), Y(215), [(Y(500), Y(388)), (Y(340), Y(238))], draw, .1)
for k, (y0, y1, g) in enumerate(((217, 205, .05), (205, 196, .14), (196, 188, .05))):
    h.tray(P, p, Y(y0), Y(y1), g, k < 2)
for a, q in ((X(188), -1), (X(347), 1)):
    for k in range(17):
        y, w = Y(505) + k * .43, .26 if k % 2 else .13
        h.flat(P, s.box(min(a, a + q * w), y, max(a, a + q * w), y + .43), .015)
# The brick arch over the top window and the bowed parapet.
c, r = (X(198) + X(347)) / 2, 1.5
bow = lambda g: s.Polygon([(c - r, Y(125)), *((c + r * q, Y(125) + .12 + g * (1 - q * q)) for q in np.linspace(-1, 1, 9)), (c + r, Y(125))])
f.relief(K, bow(.45), 0, .1)
f.gable(P, c - r - .1, c + r + .1, Y(125) + .55, .0 + .12, -.05, .16, True)
f.gable(B, 0, W, H, .35, -.45, 0, True)
f.box(P, 0, W, H - .06, H + .02, -.75, .08)
for a in (355,):
    f.box("iron", X(a) + .35, X(a) + .5, Y(228), Y(216), 0, .03, (4,))
# The sign that hangs over the street, without its picture.
def words(g, L):
    h.flat("in", s.box(.05, 5.62, L - .05, 6.75), .004)
    h.sign("RED", .05, L - .05, 5.36, 5.56, .0, "sash", .17)
    h.sign("LION", .05, L - .05, 5.1, 5.3, .0, "sash", .17)
h.blade(W - .3, .35, 1.2, 5.02, 6.82, "iron", words)
h.chimneys(B, H)
h.save()
