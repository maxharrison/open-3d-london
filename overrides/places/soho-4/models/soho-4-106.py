from block import *

B, C, D = "brick", "stone", "sash:dark"
h = Block("106", BASE | {B: (0x8c4a34, 0, .9), C: (0xc7b595, 0, .85), D: (0x17191a, 0, .6), "sash": (0xe6e4dc, 0, .6),
                         "wood": (0x6a4a32, 0, .7), "lamp": (0xffc872, 0, .4)}, [(127, 625, 895, 228)], H=13.5)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(678)
h.body(B, head, floor="wood")
wins = []
for a, b, xs in ((305, 390, [(180, 218), (243, 282), (338, 410), (468, 510), (537, 580)]),
                 (442, 537, [(182, 221), (247, 286), (342, 413), (470, 513), (539, 583)]),
                 (590, 678, [(183, 223), (249, 289), (345, 415), (473, 516), (542, 586)])):
    row = h.wins(xs, a, b)
    wins += row
    for i, w in enumerate(row):
        h.win(w, B, 3 if i == 2 else 1, 2, -.14, None)
    # A pale band that steps up over each window, with its keystones.
    pts = []
    for x0, x1 in xs:
        pts.append(s.box(X(x0) - .08, Y(a) + .04, X(x1) + .08, Y(a) + .27))
        f.box(C, (X(x0) + X(x1)) / 2 - .09, (X(x0) + X(x1)) / 2 + .09, Y(a) + .02, Y(a) + .38, 0, .06, (4,))
    f.box(C, 0, W, Y(a) + .09, Y(a) + .23, 0, .035, (4,))
    for p in pts:
        x0, y0, x1, y1 = p.bounds
        f.box(C, x0, x1, y0, y1, 0, .045, (4,))
for py in (398, 545):
    h.band(B, py, .12, .07)
    h.band(C, py - 7, .05, .05)
h.face(B, head, H, wins)
f.cornice(C, 0, W, Y(248), Y(228), .16, ends=False)
f.box(B, 0, W, H, H + .22, -.4, .05)
# The black pub front.
top = Y(678)
door = s.box(X(160), 0, X(208), Y(790))
shops = [s.box(X(222), .55, X(285), Y(785)), s.box(X(320), .6, X(520), Y(785)), s.box(X(565), .1, X(600), Y(760))]
h.face(D, DEEP, top, [door] + shops, .02)
h.door(door, D, D, .35, glazed=True, frame=D)
for w, c in zip(shops, (2, 4, 1)):
    h.shopwin(w, D, c, D)
f.cornice(D, 0, W, top - .18, top + .06, .15, ends=False)
for x in (130, 300, 535, 610):
    f.box(D, max(X(x) - .14, 0), min(X(x) + .14, W), 0, top - .18, .02, .1, (0, 4))
    f.box(D, max(X(x) - .16, 0), min(X(x) + .16, W), top - .75, top - .18, .1, .15, (4,))
h.sign("BODEAN'S", X(355), X(485), Y(720), Y(697), .06, "sash", .18)
for a, b in ((140, 294), (305, 523)):
    h.awning(D, X(a), X(b), Y(742), Y(783), .85, .2)
    m = (a + b) / 2
    h.sign("BODEAN'S", X(m - 36), X(m + 36), Y(783) - .19, Y(783) - .01, .86, "sash", .16)
h.cafe(3.9, -1.0)
h.counter(5.0, 8.0, "wood", D)
h.lights(2.0, 8.5, 2.5, -.9, 4)
# The attic with its dormers, the corner turret and the chimneys.
h.prism("slate", h.slab(1.0, 7.0), H - .35, H + .9)
for x0, x1 in ((213, 285), (345, 418)):
    c = (X(x0) + X(x1)) / 2
    f.box("slate", c - .85, c + .85, H + .1, H + 1.05, -1.6, -.35)
    w = s.box(c - .68, H + .35, c + .68, H + .9)
    f.window(w, -.34, 2, 1)
    f.box("iron", c - .95, c + .95, H + 1.05, H + 1.17, -1.7, -.25)
a, b = X(487), W
base, tip = H + .22, H + 1.9
f.box(B, a, b, H, H + .6, -1.7, .03)
f.box("iron", a - .08, b + .02, H + .6, H + .72, -1.8, .12)
m = f.m
lo = [f.at(a, H + .72, 0), f.at(b, H + .72, 0), f.at(b, H + .72, -1.7), f.at(a, H + .72, -1.7)]
hi = [f.at(a + .55, tip, -.45), f.at(b - .55, tip, -.45), f.at(b - .55, tip, -1.2), f.at(a + .55, tip, -1.2)]
m.hexa("slate", lo + hi, (0,))
c = (a + b) / 2
f.box("sash", c - .48, c + .48, H + .85, H + 1.95, -.7, -.1)
f.window(s.box(c - .38, H + .95, c + .38, H + 1.8), -.09, 2, 1)
f.box("sash", c - .6, c + .6, H + 1.95, H + 2.1, -.75, -.05)
f.beam("iron", (c, H + 2.1), (c, H + 3.6), .04, .04, -.6)
for x0, x1, top_, d in ((420, 466, 17.6, -.9), (195, 225, 15.9, -3.5)):
    p, q = X(x0), X(x1)
    f.box(B, p, q, H - .3, top_ - .55, d - .6, d, (0,))
    f.box(C, p - .05, q + .05, top_ - .55, top_ - .42, d - .65, d + .05)
    for k in (.28, .72):
        f.lathe(B, p + (q - p) * k, d - .3, [(.13, top_ - .42), (.09, top_)], 4)
f.box("iron", 0, .1, .1, H - .3, .01, .12, (4,))
h.save()
