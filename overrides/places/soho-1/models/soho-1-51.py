from block import *

_box = Front.box


def lean(f, name, s0, s1, h0, h1, d0, d1, skip=()):
    """Thin trim keeps only the faces that are seen."""
    if not skip and d0 >= -.05:
        skip = (4, 0 if h1 < 2.2 else 1) + ((3, 5) if s1 - s0 > 4 * (h1 - h0) else ())
    _box(f, name, s0, s1, h0, h1, d0, d1, skip)


def win(h, shape, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
    f = h.f
    x0, h0, x1, h1 = shape.bounds
    f.reveal(wall, shape, d, 0)
    f.relief(glass, shape, d, d, "none")
    f.relief(wood, shape.difference(shape.buffer(-.07, join_style="mitre")), d + .02, d + .02, "none")
    if cols > 1:
        f.relief(wood, s.box((x0 + x1) / 2 - .02, h0, (x0 + x1) / 2 + .02, h1).intersection(shape), d + .02, d + .02, "none")
    if rows > 1:
        f.relief(wood, s.box(x0, (h0 + h1) / 2 - .025, x1, (h0 + h1) / 2 + .025).intersection(shape), d + .025, d + .025, "none")
    if sill:
        f.box(sill, x0 - .07, x1 + .07, h0 - .1, h0, -.05, .09, (0, 3, 4, 5))


def flat(h, shape, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
    """Upper windows lie on the whole wall, which saves the triangles of the openings."""
    x0, h0, x1, h1 = shape.bounds
    if h0 < 4:
        return win(h, shape, wall, cols, rows, d, sill, wood, split, glass)
    f = h.f
    f.relief(wood, shape, .008, .008, "none")
    f.relief(glass, shape.buffer(-.07, join_style="mitre"), .016, .016, "none")
    if cols > 1:
        f.relief(wood, s.box((x0 + x1) / 2 - .025, h0, (x0 + x1) / 2 + .025, h1).intersection(shape), .024, .024, "none")
    if rows > 1:
        f.relief(wood, s.box(x0, (h0 + h1) / 2 - .03, x1, (h0 + h1) / 2 + .03).intersection(shape), .028, .028, "none")
    if sill:
        f.box(sill, x0 - .07, x1 + .07, h0 - .1, h0, -.05, .09, (0, 3, 4, 5))


_face = Block.face


def face(h, name, h0, h1, holes, *a, **k):
    _face(h, name, h0, h1, [q for q in holes if q.bounds[1] < 4], *a, **k)


Block.face = face
Front.box = lean
Block.win = flat

A, B, C, Q = "brick:salmon", "brick", "stone", "stone:cream"
h = Block("51", BASE | {A: (0x9c6250, 0, .9), B: (0x9a7650, 0, .9), "brick:red": (0x8c5640, 0, .9), C: (0xdcd6c6, 0, .8),
                        Q: (0xcbbd94, 0, .8), "sash:green": (0x17281f, 0, .6), "wood": (0x7a5434, 0, .7), "green": (0x3e6a34, 0, .8)},
          [(195, 1170, 800, 120)], 13.6)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 3.6
cut = [0, X(480), X(843), W]
high = [13.25, 13.5, 13.7]
h.parts(head, [(cut[0], cut[1], high[0], A, "slate"), (cut[1], cut[2], high[1], B, "slate"), (cut[2], cut[3], high[2], B, "slate")], floor="wood")
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
R = lambda xs, y0, y1: [h.rect(a, b, y0, y1) for a, b in xs]
wa = (R(((231, 265), (313, 350), (400, 437)), 196, 270) + R(((224, 265), (308, 350), (397, 442)), 315, 408)
      + R(((228, 268), (315, 356), (402, 447)), 465, 562))
ga = R(((318, 360), (405, 448)), 632, 705)
wb = (R(((522, 810),), 172, 235) + R(((587, 635), (673, 723), (762, 812)), 305, 402)
      + R(((590, 638), (677, 727), (765, 813)), 452, 572))
gb = R(((592, 640), (678, 727)), 624, 712)
wc = (R(((857, 908), (950, 1004), (1044, 1097)), 157, 237) + R(((855, 908), (950, 1005), (1043, 1098)), 293, 392)
      + R(((857, 908), (953, 1005), (1045, 1098)), 440, 562))
gc = R(((958, 1005), (1048, 1096)), 618, 708)
porch = R(((768, 822), (856, 910)), 630, 768)
da = h.rect(208, 250, 655, 798)
for i, (wall, ws) in enumerate(((A, wa + ga + [da]), (B, wb + gb), (B, wc + gc))):
    h.face(wall, head, high[i], ws, s0=cut[i], s1=cut[i + 1])
    h.face(wall, DEEP, head, ws + porch, s0=cut[i], s1=cut[i + 1])
    f.box(C, cut[i], cut[i + 1], high[i], high[i] + .08, -.45, .05, (4,))
for i, w in enumerate(wa + ga + wb[1:] + gb + wc + gc):
    x0, y0, x1, y1 = w.bounds
    wall = A if w in wa + ga else B
    d = .008 if y0 >= 4 else -.12
    if y0 < 4:
        f.reveal(C, w, d, 0)
    f.relief("sash", w, d, d, "none")
    f.relief("glass", s.box(x0 + .07, y0 + .07, x1 - .07, y1 - .07), d + .008, d + .008, "none")
    f.relief("sash", s.box(x0, (y0 + y1) / 2 - .035, x1, (y0 + y1) / 2 + .035), d + .016, d + .016, "none")
    f.box(C, x0 - .05, x1 + .05, y0 - .09, y0, -.02, .06, (4, 0))
    if w not in wa + ga:
        f.relief("brick:red", s.box(x0 - .1, y1, x1 + .1, y1 + .3), .012, .012, "none")
w = wb[0]
x0, y0, x1, y1 = w.bounds
h.win(w, B, 12, 2, -.1, C, "sash", False)
h.door(da, A, "sash:green", .35)
f.box(C, X(195), X(300), Y(635), Y(615), 0, .13)
f.cornice(C, 0, cut[1], Y(292), Y(275), .14, ends=False)
h.band(C, 575, .35, .06, 0, cut[1])
f.cornice(C, cut[1], W, Y(262), Y(238), .22, ends=False)
h.band(C, 596, .24, .06, cut[1], W)
for a in (480, 545, 645, 732, 822, 1115):
    f.box("brick:red", X(a), X(a + 30), Y(585), Y(265), 0, .04)
for a in (845, 945, 1112):
    f.box("iron", X(a), X(a + 6), .2, H - .1, .04, .09, (0,))
# The porch with two doors.
h.face(Q, 0, Y(590), porch, .03, X(733), X(947))
for p in porch:
    x0, y0, x1, y1 = p.bounds
    f.reveal(Q, p, -.2, .03)
    f.relief("sash:green", s.box(x0, y0, x1, y1 - .65), -.2, -.2, "none")
    f.relief("glass", s.box(x0, y1 - .65, x1, y1), -.2, -.2, "none")
    f.box(Q, x0, x1, y1 - .7, y1 - .62, -.2, -.14, (4,))
    f.box("stone", x1 - .18, x1 - .12, 1.0, 1.08, -.2, -.14, (4,))
for a in (737, 826, 915):
    f.box(Q, X(a), X(a + 25), 0, Y(620), .03, .11, (4, 0))
f.box(Q, X(733), X(947), Y(620), Y(595), .03, .1, (4,))
f.cornice(C, X(725), X(950), Y(595), Y(580), .14)
f.box("sash", X(737), X(852), Y(620), Y(597), .1, .115, (4,))
h.sign("HAZLITT'S", X(741), X(848), Y(616), Y(601), .118, "iron", .16)
for a, b in ((478, 730), (948, 1165)):
    f.box("iron", X(a), X(b), Y(722), Y(718), .09, .13)
    for k in range(8):
        c = X(a) + (k + .5) * (X(b) - X(a)) / 8
        f.relief("iron", s.box(c - .02, 0, c + .02, Y(712)), .12, .12, "none")
for c in (745, 822):
    f.relief("green", s.Point(X(c), 1.6).buffer(.28, quad_segs=2), .1, .1, "none")
    f.box("iron", X(c) - .03, X(c) + .03, .8, 1.4, .06, .1, (0, 1, 4))
for c in (620, 700, 980, 1073):
    f.box("green", X(c - 22), X(c + 22), Y(728), Y(712), .02, .13)
h.lights(1, W - 1, 3.0, -1, 5, "sash")
h.keep = ("sash:green",)
h.save()
