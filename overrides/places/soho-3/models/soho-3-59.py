from block import *

B, C, G, D = "brick", "stone", "stucco:grey", "sash:dark"
h = Block("59", BASE | {B: (0x853c2e, 0, .9), C: (0xc4b9a2, 0, .8), G: (0x8c9092, 0, .8), D: (0x33353a, 0, .6),
                        "sash:yellow": (0xd8b030, 0, .6), "gold": (0xd8b868, .3, .4), "in": (0xd8d0c0, 0, .8)},
          [(80, 282, 848, 105), (0, 262, 848, 105)])
H, E, head = h.H, 13.5, 3.15
h.parts(head, [(0, h.W, E, B, "slate")])
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
ups = [h.rect(141, 225, 610, 672), h.rect(139, 223, 485, 551), h.rect(136, 220, 358, 419)]
h.face(B, head, E, ups)
for k, q in enumerate(ups):
    h.win(q, B, 4, 2, -.16, C)
    x0, y0, x1, y1 = q.bounds
    f.surround(C, q, .14, 0, .05, False)
    for i in range(4):
        y = y0 + .1 + i * (y1 - y0) / 4
        for a, b in ((x0 - .38, x0 - .14), (x1 + .14, x1 + .38)):
            f.box(C, a, b, y, y + .22, 0, .04, (4,))
    f.box(C, x0 - .3, x1 + .3, y1 + .14, y1 + .36, 0, .08, (4,))
    if k < 2:
        f.gable(C, x0 - .1, x1 + .1, y1 + .36, .42, 0, .07, True)
for py in (553, 425):
    h.band(C, py, .16, .04)
f.box(C, 0, W, Y(330), Y(290), 0, .06)
f.cornice(C, 0, W, Y(300), Y(285), .12, ends=False)
# The pointed gable with its round window, and the roof behind it.
f.gable("slate", .2, W - .2, E - .3, H - E, -9.5, -.35)
c = (X(178), Y(272))
half = s.Point(c).buffer(X(220) - X(178), quad_segs=5).intersection(s.box(0, c[1], W, 99))
gab = s.Polygon([(X(92), Y(285)), (X(267), Y(285)), (X(267), Y(225)), (X(240), Y(195)), (X(178), Y(108)), (X(118), Y(195)), (X(92), Y(225))])
f.relief(B, gab.difference(half), -.35, 0)
f.relief("glass", half, -.14, -.14, "none")
f.reveal(C, half, -.14, 0)
for a in (45, 90, 135):
    t = np.radians(a)
    line(f, "sash", c, (c[0] + 1.25 * np.cos(t), c[1] + 1.25 * np.sin(t)), .05, -.12)
ring = lambda r: s.Point(c).buffer(r, quad_segs=5).intersection(s.box(0, c[1], W, 99))
r0 = X(220) - X(178)
f.relief("sash", ring(r0 * .55).difference(ring(r0 * .45)), -.115, -.115, "none")
# Red brick and stone in turn round the arch.
for i in range(1, 12, 2):
    a, b = np.radians(i * 180 / 13 + 3), np.radians((i + 1) * 180 / 13 + 3)
    p = lambda t, r: (c[0] + r * np.cos(t), c[1] + r * np.sin(t))
    f.relief(C, s.Polygon([p(a, r0 + .05), p(a, r0 + 1.1), p(b, r0 + 1.1), p(b, r0 + .05)]).intersection(gab), .004, .004, "none")
for q in ([(92, 225), (118, 195), (178, 108)], [(178, 108), (240, 195), (267, 225)]):
    for a, b in zip(q, q[1:]):
        line(f, C, (X(a[0]), Y(a[1])), (X(b[0]), Y(b[1])), .2, .03)
for a in (92, 248):
    f.box(C, X(a), X(a + 19), Y(285), Y(222), -.35, .08)
# The shop
side = s.box(X(90), .04, X(118), Y(730))
win = s.box(X(130), .35, X(236), Y(736))
door = s.box(X(247), .04, X(270), Y(736))
h.face(G, DEEP, head, [side, win, door])
h.shopwin(win, G, 1, D)
for k in range(5):
    f.box(D, X(130), X(236), .6 + k * .45, .63 + k * .45, -.13, -.12, (0, 1, 3, 4, 5))
f.relief("sash:yellow", s.box(X(132), .4, X(234), Y(738)), -.5, -.5, "none")
h.door(side, G, D, 0, -.18, False, G)
h.door(door, G, D, 0, -.2, True, G)
f.box(G, 0, W, head - .02, Y(688), -.05, .1)
h.sign("JWANDERSON", X(110), X(256), 3.3, 3.68, .11, "gold", .14)
h.use(1)
h.face(B, DEEP, E, [])
h.f.box(C, 0, h.W, E, E + .07, -.55, .02)
h.use(0)
h.f.box(C, 0, h.W, E, E + .07, -.55, .02)
h.chimneys(B, H)
h.save()
