from extra_r6 import *

B, P = "brick", "stone"
h = Big("146", BASE | {B: (0xa0543a, 0, .9), P: (0xd6ccb4, 0, .8), "in": (0xd8d0c0, 0, .8), "wood": (0x9a6236, 0, .7), "green": (0x8fae5c, 0, .7),
                       "sash:dark": (0x1d1f21, 0, .5), "lamp": (0xffe7b0, 0, .4)}, [(234, 541, 1335, .0207)], 24.2)
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head, D = Y(165), Y(1092), "sash:dark"
h.mass(B, head, [(-1, 5, H - .3), (5, 9, 26.2), (9, 11, 23.8), (11, 60, 18.4)], rec=.28, floor="wood")
shop, door = s.box(X(262), .55, X(466), Y(1152)), s.box(X(472), .05, X(513), Y(1152))
h.face(P, DEEP, head, [shop, door])
h.mwin(shop, P, (.5,), (), D, .07, .05, -.18, glass="clear")
low = s.box(X(472), .05, X(513), 2.4)
f.reveal(P, door, -.2, 0)
h.flat("wood", s.box(X(472), 2.4, X(513), Y(1152)), -.18)
h.door(low, "wood", "wood", 0, -.2, frame="wood")
for a, b in ((236, 258), (517, 540)):
    f.box(P, X(a), X(b), 0, Y(1105), 0, .1, (0, 4))
    f.box(P, X(a) - .0, X(b), Y(1105), Y(1060), 0, .2, (4,))
f.cornice(P, 0, W, Y(1108), Y(1090), .2, ends=False)
f.box(P, 0, W, head - .02, head + .05, -.7, .05, (0,))
f.railing("iron", 0, X(468), 0, 1.3, .1, .2)
h.goods(.8, 5.2, (1.3, 1.9), ("green", "sash", "wood"), 7)
h.counter(2.6, 5.2, P, "wood")
h.cafe(1.6, -1.0)
h.lights(.9, 5.2, 3.1, -1.1, 3)
# Upper floors: a square bay over three floors and a smaller one on top of it.
f = h.step(.28)
slits = [h.rect(a, b, *r) for a, b in ((257, 283), (497, 521)) for r in ((665, 770), (822, 932), (985, 1075))] + [h.rect(497, 521, 530, 590)]
tops = [h.rect(a, b, *r) for a, b in ((287, 355), (402, 472)) for r in ((340, 400), (205, 282))]
h.face(B, head, H, slits + tops)
for w in slits:
    h.mwin(w, B, (), (.5,), "sash", .05, .05)
for w in tops:
    h.mwin(w, P, (.5,), (.68,), "sash", .08, .06)
    h.quoin(w, n=5, t=.2, long=.14, top=.3)
def draw(w, k, r):
    L = h.W
    if k != 1:
        return
    h.mwin(w, P, (.33, .67), (.7,), "sash", .08, .07)
    c, y = L / 2, w.bounds[1] + (w.bounds[3] - w.bounds[1]) * .7
    rr = (w.bounds[2] - w.bounds[0]) / 6
    arc = s.Point(c, y).buffer(rr, quad_segs=3).difference(s.Point(c, y).buffer(rr - .07, quad_segs=3)).intersection(s.box(0, y, L, 99))
    h.flat("sash", arc, -.095)
    h.quoin(w, n=5, t=.14, long=.14, top=.22)
b1 = [(X(290), 0), (X(290), .53), (X(490), .53), (X(490), 0)]
b2 = [(X(298), 0), (X(298), .4), (X(484), .4), (X(484), 0)]
h.bay(b1, B, Y(1072), Y(560), [(Y(1068), Y(962)), (Y(893), Y(782)), (Y(716), Y(600))], draw, .62)
h.bay(b2, B, Y(515), Y(425), [(Y(511), Y(442))], draw, .5)
h.tray(P, b1, Y(1092) + .05, Y(1072), .02)
for a in (308, 472):
    h.use(0).f.box(P, X(a) - .2, X(a) + .2, Y(1125), Y(1092), 0, .26, (4,))
f = h.step(.28)
for k, (y0, y1, g) in enumerate(((562, 545, .06), (545, 530, .18), (530, 515, .3))):
    h.tray(P, b1, Y(y0), Y(y1), g, k > 0)
for k, (y0, y1, g) in enumerate(((427, 408, .05), (408, 392, .14), (392, 378, .24))):
    h.tray(P, b2, Y(y0), Y(y1), g, k > 0)
for y in (975, 938, 805, 778, 650, 498):
    h.flat(P, s.box(0, Y(y) - .12, W, Y(y) + .12).difference(s.union_all([s.box(X(290), 0, X(490), 17.5)] + slits)), .015)
f.cornice(P, 0, X(290), Y(620), Y(595), .22)
f.cornice(P, X(490), W, Y(620), Y(595), .22)
# The top: two pointed gables and pale corners.
for a in (0, W):
    for k in range(8):
        w = .3 if k % 2 else .18
        y = Y(480) + k * (H - Y(480)) / 8
        h.flat(P, s.box(max(a - w, 0), y, min(a + w, W), y + (H - Y(480)) / 8), .02)
f.box(P, 0, W, H - .06, H + .06, -.75, .07)
for c in (X(320), X(436)):
    r = 55 * h.kx
    h.pitch(B, "slate", c - r, c + r, H, Y(62) - H, -4.6, .02)
    rake = s.Polygon([(c - r, H), (c, Y(62)), (c + r, H), (c + r - .2, H), (c, Y(62) - .32), (c - r + .2, H)])
    f.relief(P, rake, 0, .1)
    y = H + .75
    h.flat(P, s.Polygon([(c, y - .3), (c + .17, y), (c, y + .3), (c - .17, y)]), .04)
    f.box(P, c - .09, c + .09, Y(62) - .1, Y(62) + .25, -.1, .1)
h.pipe(378, Y(376), Y(150), .1)
f.box("iron", X(378) - .13, X(378) + .13, Y(170), Y(150), 0, .2)
h.pipe(237, head, Y(480))
h.save()
