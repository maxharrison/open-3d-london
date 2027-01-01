from rich_r2 import *

B, IN, G, L = "brick", "stucco:in", "stucco:grey", "stucco:pale"
h = Rich("174", {B: (0x87492f, 0, .9), IN: (0xd9a25c, 0, .8), G: (0x6b6862, 0, .8), L: (0xa9b08c, 0, .8), "sash": (0x6e625a, 0, .6), "iron": (0x232526, 0, .5),
                 "cream": (0xd9c27c, 0, .6), "red": (0x7d2620, 0, .6), "wood": (0x6a4426, 0, .7), "brick:dark": (0x5e3125, 0, .9)},
         [(128, 798, 1022, 145), (92, 388, 1083, 33)], 18.7, [((529694.39, 180875.21), (529696.84, 180874.88))])
H, T = h.H, "brick:dark"
head, up = 3.05, 8.3
F1, F2, F3, F4 = (4.35, 6.75), (8.45, 10.4), (12.0, 13.85), (15.75, 17.4)
h.body(B, head, inner=IN, floor="wood", cap=0)


def floors(xs, posts, panes, trims):
    """Three brick floors on a grey painted first floor."""
    f, W = h.f, h.W
    q = [s.box(a, lo, b, hi) for a, b in xs for lo, hi in (F2, F4)] + [seg(a, b, *F3, .15) for a, b in xs]
    h.face(B, up, H, q)
    for w in q:
        h.w(w, B, 2 if w.bounds[2] - w.bounds[0] > .75 else 1, 2, d=-.25)
    for a, b in posts:
        h.post(B, a, b, 11.0, H - .5, .1)
    for lo, hi, d, m in ((8.3, 8.42, .07, T), (11.0, 11.14, .1, T), (11.5, 11.6, .06, T), (14.95, 15.15, .1, T)):
        h.bar(m, 0, W, lo, hi, d)
    f.cornice(T, 0, W, 15.15, 15.6, .2)
    f.cornice(T, 0, W, H - .5, H, .3)
    w = [s.box(a, *[F1[0]], b, F1[1]) for a, b in panes]
    h.face(G, head, up, w)
    for p in w:
        h.w(p, G, 1, 1, frame="iron")
    f.box(G, 0, W, 7.55, up, -.1, .14, (4,))
    h.bar(L, 0, W, 7.1, 7.25, .05)
    h.bar(L, 0, W, 4.05, 4.15, .05)
    for a in trims:
        f.box(L, a - .05, a + .05, 4.15, 7.1, 0, .04, (0, 1, 4))


# Wardour Street.
f, X, W = h.f, h.X, h.W
x = lambda *q: tuple(h.X(p) for p in q)
floors([x(217, 272), x(315, 348), x(411, 469), x(533, 565), x(616, 669)], [x(130, 147), x(371, 388), x(496, 512), x(772, 796)],
       [x(292, 340), x(420, 472), x(553, 677)], x(247, 353, 403, 490, 540, 700))
f.box("iron", *x(266, 292), 4.35, 6.75, 0, .03, (4,))
for a, b in (x(145, 210), x(683, 760)):
    f.box(B, a, b, H - .3, H + .75, -1.0, -.1, (0,))
    f.box(T, a - .08, b + .08, H + .75, H + .87, -1.08, -.02)
h.ends(G, head)
h.zone(0, X(250), G, head, doors=[(*x(168, 232), "iron", False, .4)], wt=2.75)
h.zone(X(250), W, G, head, [x(430, 487), x(547, 678)], [(*x(378, 426), "iron", True, .4)], wt=2.75, stall=.35, cols=None)
for a in x(160, 257, 375, 490, 540, 685):
    f.box(L, a - .04, a + .04, 0, head, 0, .04, (0, 1, 4))
h.bar("iron", 0, W, .0, .2, .04)
f.box("red", X(262), W, head - .2, head - .02, 0, .15, (4,))
f.box(L, X(523), W - .05, 3.15, 4.2, 0, .12, (4,))
f.box("cream", X(528), W - .12, 3.23, 4.12, .12, .14, (4,))
h.sign("SINGAPULAH", X(540), X(775), 3.45, 3.95, .145, "red", .2)
h.counter(8.0, 10.2, "stone", "wood")
h.goods(5.2, 10.2, (1.7, 2.2), ("cream", "red", "wood"), 8)
h.cafe(6.1, -.9)
h.lights(5.0, 10.2, 2.4, -.9, 4, "cream")
# The cut corner.
h.use(2)
W = h.W
floors([(W / 2 - .45, W / 2 + .45)], [(.02, .2), (W - .2, W - .02)], [(W / 2 - .5, W / 2 + .5)], (.45, W - .45))
h.ends(G, head)
h.zone(0, W, G, head)
# Shaftesbury Avenue.
h.use(1)
f, X, W = h.f, h.X, h.W
floors([x(155, 219), x(268, 332)], [x(105, 128), x(232, 252), x(360, 380)], [x(157, 341)], x(140, 357))
h.ends(G, head)
h.zone(0, W, G, head, [x(160, 340)], wt=2.75, stall=.3, cols=2)
f.box(L, .05, W - .05, 3.1, 4.1, 0, .12, (4,))
f.box("cream", .12, W - .3, 3.18, 4.02, .12, .14, (4,))
h.sign("SINGAPULAH", .3, W - .5, 3.38, 3.84, .145, "red", .2)
h.awning("red", .1, W - .25, 3.08, 2.65, .9, .15)
h.lights(1.0, 3.6, 2.4, -.9, 3, "cream")
h.save()
