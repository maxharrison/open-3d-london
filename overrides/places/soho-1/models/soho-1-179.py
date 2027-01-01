from rich_r2 import *

B, C, IN = "brick", "stone", "stucco:in"
h = Rich("179", {B: (0x80493a, 0, .9), C: (0xc9bea8, 0, .85), IN: (0xe6dcc6, 0, .8), "granite": (0x7d6a5c, 0, .7), "red": (0xa31c34, 0, .6), "mint": (0x86b596, 0, .6),
                 "dark": (0x2c201c, 0, .6), "gold": (0xd8b25a, 0, .5), "blue": (0x274a86, 0, .6), "wood": (0x8a6238, 0, .7)},
         [(157, 905, 932, 243)], 14.2, [((529768.03, 180902.88), (529767.88, 180900.78))], {"iron": "dark", "stucco:in": "sash", "wood": "gold"})
h.slim = True
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
x = lambda *q: tuple(X(p) for p in q)
head = 3.45
h.body(B, head, inner=IN, floor="wood", cap=0)
h.back(head, IN)
h.mansard(15.9, .9)
TOP = Y(122)


def storeys(cols, mezz, posts, hoods, balc):
    """Two brick floors with stone frames on a mezzanine of stone and glass."""
    f, W = h.f, h.W
    hi = [seg(a, b, Y(432), Y(352), .14) for a, b in cols]
    lo = [seg(a, b, Y(588), Y(488), .12) for a, b in cols]
    h.face(B, Y(640), H, hi + lo)
    h.ws(hi, B, 2, 2)
    h.ws(lo, B, 2, 2)
    for a, b in cols:
        c = (a + b) / 2
        f.relief(B, seg(a - .25, b + .25, Y(341), Y(325), .15), .05, .05, "none")
        for p in (c - .78, c + .78):
            h.post(C, p - .1, p + .1, Y(590), Y(466), .1, C)
        f.box(C, c - .95, c + .95, Y(622), Y(592), 0, .13, (4,))
        f.relief("granite", s.box(c - .6, Y(617), c + .6, Y(600)), .135, .135, "none")
        if c not in balc:
            f.cornice(C, c - 1.05, c + 1.05, Y(468), Y(449), .25)
            f.box(C, a - .1, b + .1, Y(445), Y(433), 0, .08, (4,))
    f.cornice(C, 0, W, Y(305), Y(265), .5)
    h.bar(C, 0, W, Y(322), Y(305), .06)
    h.bar(C, 0, W, Y(247), Y(241), .05, -.4)
    w = [s.box(a, Y(757), b, Y(670)) for a, b in mezz]
    h.face(C, head, Y(640), w)
    for q in w:
        h.w(q, C, 1, 1)
    f.cornice(C, 0, W, Y(642), Y(622), .15)
    for a, b in posts:
        h.post(C, a, b, Y(622), Y(305), .14, C)


cols = [x(237, 286), x(394, 443), x(523, 566), x(649, 701), x(805, 843)]
mid = lambda q: (q[0] + q[1]) / 2
storeys(cols, [x(208, 318), x(365, 475), x(522, 563), x(610, 733), x(780, 850)], [x(160, 187), x(319, 347), x(755, 784)], None, (mid(cols[2]), mid(cols[4])))
for a, b in (x(472, 613), (X(788), W)):
    f.box(C, a, b, Y(446), Y(433), 0, .85, (4,))
    h.rail(a, b, Y(433), Y(387), .83, .22)
    for c in (a + .35, b - .35):
        f.box(C, c - .1, c + .1, Y(465), Y(446), .1, .6, (1, 4))
f.cornice(C, *x(465, 625), Y(303), Y(258), .66)
for a, b in ((305, 358), (740, 790)):
    f.gable(C, *x(a, b), Y(640), .5, 0, .27)
for a, b in ((168, 200), (322, 355), (480, 512), (572, 602), (745, 778), (860, 892)):
    f.box("granite", *x(a, b), 0 if a < 580 else head, Y(660), 0, .06, (0, 1, 4))
    f.box(C, *x(a - 2, b + 2), Y(662), Y(640), 0, .15, (4,))
# The attic: three brick blocks between stone pilasters, with slate between them.
for a, b, wins, posts in ((200, 300, [(231, 279)], [(204, 218), (282, 296)]), (402, 695, [(425, 469), (523, 570), (625, 672)], [(403, 416), (474, 486), (504, 517), (577, 589), (607, 620), (680, 693)]),
                          (815, 905, [(835, 881)], [(818, 832), (888, 902)])):
    a, b = x(a, b)
    f.box(B, a, b, H - .1, TOP, -2.2, -.1, (0, 4))
    for u, v in wins:
        h.flat(f, s.box(X(u), Y(243), X(v), Y(190)), 2, 2, d=-.088)
    for u, v in posts:
        f.box(C, *x(u, v), H - .1, Y(160), -.1, .0, (0, 1, 4))
    f.box(C, a - .05, b + .05, Y(160), Y(148), -.1, .08, (4,))
    f.box(C, a - .06, b + .06, TOP - .08, TOP, -2.2, .0)
for p, g in ((300, 1), (400, -1), (697, 1), (813, -1)):
    c = X(p)
    f.relief(C, s.Polygon([(c, H), (c + g * .55, H), (c + g * .45, H + .5), (c + g * .1, H + .8), (c, Y(165))]), -.35, -.08)
for p in (172, 333, 770):
    f.box(C, X(p) - .22, X(p) + .22, H, H + .45, -.4, .05, (0,))
    f.lathe(C, X(p), -.18, [(.1, H + .45), (.2, H + .65), (.03, H + .9)], 5)
# The cut corner.
h.use(1)
V = h.W
c = (V / 2 - .45, V / 2 + .45)
storeys([c], [(.35, V - .35)], [], None, (V / 2,))
h.f.box(C, 0, V, Y(446), Y(433), 0, .85, (4,))
h.rail(-.3, V, Y(433), Y(387), .83, .22)
h.ends("red", head)
h.zone(0, V, "red", head, [(.3, V - .3)], wt=2.7, stall=.5, frame="red", board=(2.8, 3.4, "red"))
# Ground floor: three shops and the door of the flats.
h.use(0)
h.ends(C, head)
h.zone(0, X(350), C, head, [x(206, 275)], [(*x(280, 318), "dark", True, 0)], wt=2.5, stall=.4, board=(Y(806), Y(772), "dark"), bx=x(198, 322), word="BE HEALTH", ink="gold", lh=.36, frame="dark")
h.zone(X(350), X(490), C, head, [x(412, 473)], [(*x(370, 407), "blue", True, .4)], wt=2.5, stall=.75, board=(Y(812), Y(764), "mint"), bx=x(361, 476), word="DOUGHNUT|TIME", ink="dark", lh=.32, frame="mint",
       riser="blue")
h.zone(X(490), X(600), C, head, doors=[(*x(521, 563), "dark", False, 0)], wt=2.35)
f.gable(C, *x(506, 578), 2.7, .5, 0, .22, True)
h.bar(C, *x(504, 580), 2.55, 2.72, .2)
for a, b in ((508, 519), (565, 576)):
    f.box(C, *x(a, b), 0, 2.55, 0, .1, (0, 1, 4))
h.zone(X(600), W, "red", head, [x(775, 868)], [(*x(872, 900), "red", True, 0)], wt=2.35, stall=.8, board=(2.65, 3.4, "red"), word="CRISPINS", lh=.5, frame="red", bx=(X(602), W - .02))
for a, b in ((611, 651), (655, 694), (698, 740)):
    f.relief("sash", s.box(X(a), .7, X(b), 2.3), .02, .02, "none")
h.awning("red", X(775), W, 2.6, 2.3, .9, .15)
h.goods(1.2, 3.3, (1.0, 1.7), ("gold", "sash", "red"), 5)
h.goods(5.2, 6.8, (1.1, 1.6), ("gold", "red", "wood"), 5)
h.goods(13.3, 15.4, (.9, 1.5), ("gold", "sash", "blue", "red"), 6)
h.save()
