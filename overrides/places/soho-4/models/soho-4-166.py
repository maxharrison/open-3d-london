from extra_r6 import *

B, K, T = "brick", "brick:dark", "brick:trim"
h = Big("166", BASE | {B: (0x7a4238, 0, .9), K: (0x4b2c28, 0, .9), T: (0x5e352d, 0, .85), "wood": (0x2a211e, 0, .6)}, [(180, 718, 945, .02)], 15.5)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, 15.5
g1 = Y(668)
h.mass(B, 4, [(-1, 10, H - .1), (10, 60, 10.9)], room=False)
# Ground floor of dark brick.
low = [ell((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, Y(845), Y(745) - .36, Y(745), 6) for a, b in ((310, 344), (370, 404), (466, 502), (530, 567))]
cellar = [ell(X(c), .75, .1, 1.0, 1.35, 6) for c in (355, 508)]
doors = [s.box(X(200), .4, X(236), Y(740)), s.box(X(620), .4, X(672), Y(740))]
oval = s.affinity.scale(s.Point(X(646), Y(727)).buffer(1, quad_segs=3), .42, .24)
h.face(K, DEEP, g1, low + cellar + doors)
for w in low:
    h.mwin(w, K, (), (.62,), "iron", .05, .05, -.2, (3, 3), "iron")
    x0, h0, x1, h1 = w.bounds
    h.flat(T, w.buffer(.14, join_style="mitre").difference(w).intersection(s.box(0, h1 - .36, W, 99)), .015)
for w in cellar:
    h.mwin(w, K, (), (), "iron", .05, .05, -.2, (4, 1), "iron")
for w in doors:
    h.door(w, K, "wood", .5, -.25, False, "wood")
for a, b in ((.1, .47), (.53, .9)):
    x0, x1 = X(620), X(672)
    h.flat("glass", s.box(x0 + (x1 - x0) * a, 1.15, x0 + (x1 - x0) * b, Y(740) - .62), -.2)
f.box(T, X(262), X(585), Y(858), Y(848), 0, .08, (4,))
f.railing("iron", X(262), X(585), 0, 1.6, .1, .42)
for a, b, c, d in ((182, 198, 238, 260), (588, 614, 678, 714)):
    for p, q in ((a, b), (c, d)):
        f.box(K, X(p), X(q), 0, Y(722), 0, .14, (0, 4))
        f.box(T, X(p) - .0, X(q) + .03, Y(735), Y(722), .0, .19, (4,))
    f.box(T, X(a), X(d), 0, .4, -.25, .16, (0, 4))
    f.box(T, X(a), min(X(d) + .1, W), Y(722), Y(712), 0, .24, (4,))
    f.gable(T, X(a), min(X(d) + .1, W), Y(712), .8, 0, .24)
f.relief("wood", oval.buffer(.07).simplify(.02), 0, .04)
h.flat("glass", oval, .05)
# The white hanging sign.
def words(g, L):
    h.sign("DIRTY", .03, L - .03, 4.72, 4.93, .005, "iron", .16)
    h.sign("BONES", .03, L - .03, 4.42, 4.63, .005, "iron", .16)
h.blade(X(428), .12, .97, 4.2, 5.15, "sash", words)
# Upper floors.
x4 = ((222, 260), (337, 375), (492, 537), (622, 670))
first = [h.rect(a, b, 535, 645) for a, b in (x4[0], x4[3])]
second, third = [h.rect(a, b, 372, 450) for a, b in x4], [h.rect(a, b, 210, 275) for a, b in x4]
h.face(B, g1, H, first + second + third)
for w in first + second + third:
    h.mwin(w, B, (), (.5,), "sash", .06, .07, -.14, (3, 4))
    x0, h0, x1, h1 = w.bounds
    f.box(T, x0 - .1, x1 + .1, h0 - .13, h0, 0, .1, (4,))
    f.box(T, x0 - .1, x1 + .1, h1 + .02, h1 + .2, 0, .07, (4,))
    h.flat(T, s.box((x0 + x1) / 2 - .09, h1 + .02, (x0 + x1) / 2 + .09, h1 + .34), .08) if w else f.box(T, (x0 + x1) / 2 - .09, (x0 + x1) / 2 + .09, h1 + .02, h1 + .34, .05, .13, (4,))
f.cornice(T, 0, W, Y(490), Y(472), .22, ends=False)
f.box(T, 0, W, Y(348), Y(290), 0, .05, (4,))
f.cornice(T, 0, W, Y(352), Y(340), .14, ends=False)
f.cornice(T, 0, W, Y(300), Y(284), .24, ends=False)
f.box(T, 0, W, H - .1, H + .06, 0, .12, (4,))
f.box(T, X(405), X(452), Y(435), Y(385), 0, .05, (4,))
h.flat(B, s.box(X(411), Y(429), X(446), Y(391)), .06)
# Two bays with curved heads.
for a, b in ((272, 424), (438, 590)):
    p = [(X(a), 0), (X(a) + .85, .65), (X(b) - .85, .65), (X(b), 0)]
    h.tray(T, p, 6.0, 6.2, .1)
    def draw(w, k, r):
        if k != 1:
            return h.pane(w, "sash", .06)
        h.mwin(w, T, (), (.5,), "sash", .06, .07, -.14, (3, 4))
        h.flat(T, s.box(w.bounds[0] - .08, w.bounds[1] - .1, w.bounds[2] + .08, w.bounds[1] - .01), .02)
    gs = h.bay(p, B, 6.2, Y(492), [(Y(628), Y(508))], draw, .22)
    h.tray(T, p, Y(492), Y(480), .1)
    h.tray(T, p, Y(480), Y(472), .2, top="slate")
    gs[1].gable(T, -.15, gs[1].length + .15, Y(472), .75, -.6, .17, True)
# Two curved gables.
side = [(1, 0), (1, .55), (.95, .95), (.8, 1.25), (.6, 1.42), (.5, 1.5), (.46, 1.85), (.3, 1.95), (.3, 2.6), (.15, 2.9), (0, 3.0)]
for c, r in ((X(298), 2.3), (X(580), 2.45)):
    q0 = [(c + q * r, H + y) for q, y in side] + [(c - q * r, H + y) for q, y in side[-2::-1]]
    shape = s.Polygon(q0).intersection(s.box(0, 0, W, 99))
    h.panel(B, shape, -.35, 0)
    h.flat(T, shape.difference(shape.buffer(-.15, join_style="mitre")), .03)
    h.flat(K, ell(c, .3, H + .95, H + 1.45, H + 1.75, 6), .02)
    f.box(T, c - .42, c + .42, H + .8, H + .92, 0, .1, (4,))
    h.pitch(B, "slate", c - r + .1, c + r - .1, H - .05, 1.9, -9, -.35)
h.chimneys(B, H)
h.save()
