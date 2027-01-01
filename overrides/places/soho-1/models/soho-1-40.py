from rich_r2 import *

B, C, IN = "brick", "stone", "stucco:in"
a_, b_ = (529747.98, 180911.21), (529748.27, 180912.48)
h = Rich("40", {B: (0x7c3f31, 0, .9), C: (0xb3a796, 0, .85), IN: (0xe3d2b0, 0, .8), "dark": (0x26292c, 0, .5), "gold": (0xe0b73c, 0, .5),
                "green": (0x6f9a86, 0, .7), "red": (0xd8455f, 0, .6), "wood": (0x8a6238, 0, .7), "stucco:board": (0x5c6064, 0, .7)},
         [(75, 1700, 1185, 190), (118, 797, 1152, 65)], 19.6, [(a_, b_)], {"iron": "dark", "stucco:in": "sash", "stucco:board": "slate"})
h.slim = True
H, X = h.H, h.X
head = 4.75
h.body(B, head, inner=IN, floor="wood", cap=0)
h.back(head, IN, False)
h.mansard(21.3, 1.0, hips=[(0, 1.2), (1.2, 0), (.6, .6)])
F1, F2, F3, F4 = (5.0, 7.5), (8.75, 10.9), (12.35, 14.3), (15.75, 17.55)
ROWS = (F1, F2, F3, F4)
LEVELS = (8.1, 11.6, 15.2)


def pairs(px):
    return [s.box(h.X(a), lo, h.X(b), hi) for a, b in px for lo, hi in ROWS]


def side(x0, x1, px):
    """The plain brick ends of the front, with two windows on each floor."""
    h.face(B, head, H, [h.column(h.X(a), h.X(b), ROWS, B, high=1) for a, b in px], s0=x0, s1=x1)
    for lo, hi in ROWS:
        h.f.relief(C, s.box(h.X(px[0][0]) - .3, hi, h.X(px[1][1]) + .3, hi + .22), .05, .05, "none")
        if lo > 6:
            h.lip(C, x0, x1, lo - .22, lo - .05, .1)
    for a, b in px:
        h.f.relief("iron", s.box(h.X(a) - .05, 5.0, h.X(b) + .05, 5.55), .08, .08, "none")


def centre(a, b, p1, p2):
    """A slanted bay between two pilasters, with a curved pediment below and an arch above."""
    f = h.f
    h.bay(C, a, b, .6, .5, 6.06, 16.3, [(6.3, 7.5), F2, F3], 2, 1)
    for y in (LEVELS[1], 15.3):
        h.ring(C, a, b, .6, .5, y - .15, y + .12, .14, True)
    for u, v in (p1, p2):
        h.post(C, u, v, head, H - 1.1, .13)
        for y in (14.5,):
            f.box(C, u - .07, v + .07, y - .15, y + .25, .1, .24, (1, 4))
    f.relief(C, seg(p1[0], p2[1], 5.0, 6.05, .75, 3), 0, .26)
    h.lip(C, p1[0] - .1, p2[1] + .1, 4.8, 5.02, .27)
    arch = f.opening((a + b) / 2, 1.2, 16.4, 17.9, True, 5)
    f.relief("slate", arch.buffer(.16, join_style="mitre").intersection(s.box(a, 16.4, b, 19)), .01, .01, "none")
    h.flat(f, arch, 3, 1, .03)
    f.relief(C, s.box((a + b) / 2 - .14, 17.9, (a + b) / 2 + .14, 18.6), .12, .12, "none")


# Shaftesbury Avenue.
f = h.f
side(0, X(295), [(122, 172), (207, 258)])
side(X(1478), h.W, [(1508, 1562), (1602, 1655)])
wide = []
for a, b, c, e in ((553, 707, 577, 683), (1040, 1195, 1065, 1172)):
    m = (a + b) / 2
    wide += [(s.box(X(a), 5.0, X(b), 7.5), 4), (seg(X(a), X(b), *F2, .45), 4), (s.box(X(c), *F3, X(e), F3[1]) if False else s.box(X(c), F3[0], X(e), F3[1]), 3),
             (f.opening(X(a + 35), X(a + 35) - X(a + 2), F4[0], 17.7, True, 3), 1), (f.opening(X(b - 33), X(a + 35) - X(a + 2), F4[0], 17.7, True, 3), 1)]
wide += [(seg(X(797), X(943), 5.0, 7.7, .7), 4), (s.box(X(805), F2[0], X(937), F2[1]), 3), (s.box(X(805), F3[0], X(937), F3[1]), 3),
         (f.opening(X(873), X(938) - X(873), F4[0], 17.8, True, 5), 3)]
deep = lambda q: q.bounds[1] < 6
f.relief(C, s.box(X(295), head, X(1478), H).difference(s.union_all([q for q, _ in wide if deep(q)])), 0, 0, "none")
for q, n in wide:
    plain = len(q.exterior.coords) == 5
    if deep(q):
        h.w(q, C, 3, 2, d=-.2)
    else:
        if plain:
            f.relief(B, q.buffer(.45, join_style="mitre", cap_style="flat").intersection(s.box(0, 12.1, h.W, 14.5)), .015, .015, "none")
        h.flat(f, q, n, 2 if plain else 1, .03)
    if 6 < q.bounds[1] < 14:
        h.lip(C, q.bounds[0] - .1, q.bounds[2] + .1, q.bounds[1] - .18, q.bounds[1], .12)
for a, b in ((540, 712), (783, 958), (1035, 1210)):
    for y in LEVELS:
        h.lip(C, X(a), X(b), y - .12, y + .1, .14)
    f.relief("iron", s.box(X(a), 4.9, X(b), 5.5), .1, .1, "none")
centre(X(340), X(500), (X(300), X(330)), (X(505), X(537)))
centre(X(1255), X(1432), (X(1217), X(1250)), (X(1440), X(1475)))
# The two striped shafts that end in small spires.
for a, b in ((716, 785), (960, 1032)):
    a, b = X(a), X(b)
    h.post(C, a, b, head, 6.08, .25)
    h.bay(B, a, b, .55, .42, 6.06, 18.4, side=False)
    for y in LEVELS:
        h.ring(C, a, b, .55, .42, y - .25, y + .2, .1, True)
    for y in (13.3,):
        h.ring(C, a, b, .55, .42, y, y + .25, .015, True)
    c = h.P((a + b) / 2, .02)
    phi = np.arctan2(f.out[1], f.out[0])
    h.loft(C, c, phi, [(.8, 18.5), (.76, 20.6), (.05, 22.6)], 6)
    f.box("iron", (a + b) / 2 - .03, (a + b) / 2 + .03, 22.4, 23.5, -.01, .05, (0, 1, 4))
f.cornice(C, 0, h.W, 18.5, 19.6, .45, ends=False)
for a, b in ((375, 480), (835, 915), (1275, 1390)):
    h.dorm(X(a) + .1, X(b) - .1, H - .1, 21.6, C, 2, head="gable", rise=.6, over=.2)
for a, b in ((145, 280), (568, 708), (1042, 1185), (1490, 1630)):
    h.dorm(X(a), X(b), H - .1, 20.7, "slate", 2, d1=-.35, rows=1, head="none")
# Dean Street.
h.use(1)
f, X = h.f, h.X
side(0, X(330), [(173, 222), (252, 302)])
side(X(573), h.W, [(608, 668), (690, 750)])
f.relief(C, s.box(X(330), head, X(573), H), 0, 0, "none")
centre(X(374), X(532), (X(333), X(365)), (X(540), X(570)))
f.cornice(C, 0, h.W, 18.5, 19.6, .45, ends=True)
h.dorm(X(410), X(515), H - .1, 21.6, C, 2, head="gable", rise=.6, over=.2)
for a, b in ((175, 325), (600, 760)):
    h.dorm(X(a), X(b), H - .1, 20.7, "slate", 2, d1=-.35, rows=1, head="none")
# The corner turret with its copper dome.
c, phi = h.corner(0, 1, .35)
h.loft(C, c, phi, [(.45, 5.95), (1.15, 6.4)])
h.turret(C, c, phi, 1.15, 6.4, 20.6, [(6.6, 7.6), F2, F3, F4], (-1, 0, 1), m=.14, high=1)
for y in (LEVELS[0], LEVELS[1], 15.2):
    h.disc(C, c, phi, 1.28, y - .12, y + .14)
h.loft("green", c, phi, [(1.25, 20.5), (1.0, 21.8), (.1, 22.9)])
# Ground floor. Each shop is one opening with bars and a low wall, and the doors go down to the pavement.
SH = (3.2, 4.2)
D, G = "dark", "stucco:board"


def ground(shops, blank=()):
    """shops: (left, right, door or None, board left, board right, board colour, word, ink, letter height)."""
    f, W = h.f, h.W
    holes = [s.box(a, .04, b, 3.1) for a, b, *_ in shops]
    f.relief(D, s.box(0, DEEP, W, head).difference(s.union_all(holes)), 0, 0, "none")
    for q, (a, b, door, u, v, col, word, ink, lh) in zip(holes, shops):
        h.pane(q, D, 1, D)
        cuts = [a, b]
        if door:
            for c in door:
                if a < c < b:
                    f.relief(D, s.box(c - .05, .04, c + .05, 3.1), -.12, -.12, "none")
            f.relief(D, s.box(door[0], 2.45, door[1], 2.55), -.12, -.12, "none")
        for c, e in ((a, door[0]), (door[1], b)) if door else ((a, b),):
            if e - c > .2:
                f.relief(D, s.box(c, .04, e, .45), -.1, -.1, "none")
                if e - c > 2.5:
                    f.relief(D, s.box((c + e) / 2 - .03, .45, (c + e) / 2 + .03, 3.1), -.12, -.12, "none")
        f.relief(col, s.box(u, SH[0], v, SH[1]), .03, .03, "none")
        if word:
            h.sign(word, u + .08, v - .08, 3.7 - lh / 2, 3.7 + lh / 2, .035, ink, .18)
    h.lip(C, 0, W, 4.3, 4.5, .12)
    if W > 2:
        f.cornice(C, 0, W, 4.5, 4.85, .14, ends=False)


h.use(0)
f, X = h.f, h.X
x = lambda *q: tuple(X(p) for p in q)
ground([(*x(85, 275), x(160, 215), *x(80, 280), G, "MILKSHA", "sash", .34), (*x(312, 492), x(445, 492), *x(305, 497), D, "SOUVENIRS", "red", .36),
        (*x(540, 722), x(665, 722), *x(528, 730), "sash", "GAIL'S", "gold", .5), (*x(785, 948), x(835, 912), *x(770, 982), "sash", "MONTCALM", D, .3),
        (*x(1015, 1222), None, *x(1012, 1224), G, None, None, 0), (*x(1254, 1430), None, *x(1252, 1434), G, "PRETO", "gold", .45),
        (*x(1485, 1690), None, X(1478), h.W - .1, G, None, None, 0)])
h.tri("green", [f.at(X(80), 3.15, .02), f.at(X(228), 3.15, .02), f.at(X(228), 2.75, .9), f.at(X(80), 2.75, .9)], (0, 1, 0))
h.tri("green", [f.at(X(80), 3.14, .02), f.at(X(228), 3.14, .02), f.at(X(228), 2.74, .9), f.at(X(80), 2.74, .9)], (0, -1, 0))
f.relief("green", s.box(X(80), 2.6, X(228), 2.76), .9, .9, "none")
h.goods(4.6, 7.9, (1.0, 1.7), ("red", "gold", "green"), 4)
for a, b in ((1.0, 3.2), (9.4, 12.0), (14.9, 16.3), (27.6, 29.4)):
    f.box("wood", a, b, .04, 1.0, -1.9, -1.4, (0, 3, 4, 5))
h.use(1)
f, X = h.f, h.X
ground([(*x(140, 328), None, *x(135, 335), G, "PRETO", "gold", .45), (*x(362, 545), None, *x(358, 548), G, None, None, 0),
        (*x(590, 660), None, *x(570, 775), "sash", None, None, 0)])
f.relief("red", s.box(X(590), .04, X(660), 3.1), -.08, -.08, "none")
for k in range(4):
    f.relief(D, s.box(X(572), 3.35 + k * .22, X(773), 3.42 + k * .22), .05, .05, "none")
f.box("wood", 1.2, 3.2, .04, 1.0, -1.9, -1.4, (0, 3, 4, 5))
h.use(2)
ground([(.2, h.W - .2, (.25, h.W - .25), .05, h.W - .05, G, None, None, 0)])
f = h.sides[0][0]
f.box(B, .05, .6, 21.0, 22.75, -3.5, -2.5, (0,))
f.box(C, .02, .63, 22.75, 22.85, -3.55, -2.45, (0,))
h.save()
