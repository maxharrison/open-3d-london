from util_h7 import *

C, L, K, D, IN = "stucco", "stucco:light", "stucco:deep", "sash:dark", "stucco:in"
h = Block("148", BASE | {C: (0x3c6ea8, 0, .85), L: (0x6c9cc8, 0, .85), K: (0x24447a, 0, .85), D: (0x151a26, 0, .6),
                         IN: (0xe4c89c, 0, .8), "wood": (0x7a5232, 0, .7), "green": (0x3c6232, 0, .8), "lamp": (0xffc060, 0, .4)},
          [(140, 495, 850, 170)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(695)
h.body(C, head, inner=IN, floor="wood")
ups = [h.rect(a, b, y0, y1) for y0, y1 in ((397, 468), (532, 606)) for a, b in ((234, 281), (347, 397))]
attic = h.rect(281, 350, 270, 304)
door = s.box(X(392), .1, X(452), Y(697))
shop = s.box(X(276), .1, X(385), Y(697))
court = s.box(X(196), .06, X(250), Y(706))
h.face(C, DEEP, H, ups + [attic, shop, door, court])
for w in ups + [attic]:
    h.win(w, K, 2, 2, -.14, None)
    f.surround(L, w, .16, 0, .05, False)
    x0, y0, x1, y1 = w.bounds
    f.box(L, x0 - .24, x1 + .24, y0 - .14, y0, 0, .11, (4,))
    f.box(L, x0 - .2, x1 + .2, y1 + .16, y1 + .26, 0, .1, (4,))
# Painted shapes of deeper and lighter blue.
for name, pts in ((K, [(182, 370), (215, 370), (215, 622), (182, 622)]), (K, [(405, 365), (450, 365), (420, 500), (420, 622), (405, 622)]),
                  (L, [(262, 310), (372, 310), (317, 368)]), (K, [(285, 515), (330, 560), (330, 622), (300, 622), (300, 560)]),
                  (L, [(182, 560), (215, 520), (215, 545), (182, 590)])):
    f.relief(name, s.Polygon([(X(x), Y(y)) for x, y in pts]), .008, .008, "none")
# The great round arch.
cx, cy, rx, ry = X(316), Y(300), X(450) - X(316), Y(212) - Y(300)
t = np.linspace(0, np.pi, 17)
outer = [(cx + rx * np.cos(a), cy + ry * np.sin(a)) for a in t]
inner = [(cx + (rx - .26) * np.cos(a), cy + (ry - .26) * np.sin(a)) for a in t[::-1]]
f.relief(L, s.Polygon(outer + inner), 0, .1)
# The two columns.
for a in (162, 473):
    x = X(a)
    f.box(L, x - .26, x + .26, Y(625), Y(605), 0, .14)
    f.lathe(L, x, .0, [(.2, Y(605)), (.16, Y(345))], 10, half=True)
    f.box("stone", x - .22, x + .22, Y(370), Y(345), 0, .14)
    f.box(L, x - .27, x + .27, Y(345), Y(312), 0, .13)
    f.box("stone", x - .32, x + .32, Y(312), Y(298), 0, .15)
    f.box("lamp", x - .07, x + .07, Y(607), Y(603), .1, .15)
f.cornice(L, 0, W, Y(196), Y(170), .14, ends=False)
h.parapet(C, H, L)
f.box(C, X(248), X(382), H, Y(125), -.5, -.05, (0,))
f.box(L, X(244), X(386), Y(130), Y(118), -.55, .06)
f.gable(L, X(246), X(384), Y(118), Y(92) - Y(118), -.5, .02)
# The dark front, the boards and the awning.
h.face(D, 0, Y(622), [shop, door, court], .02)
f.cornice(D, 0, W, Y(640), Y(622), .14, ends=False)
h.sign("KINGLY", X(160), X(262), Y(662), Y(648), .045, "sash", .17)
h.sign("COURT", X(166), X(256), Y(678), Y(664), .045, "sash", .17)
f.box(D, X(268), X(490), Y(682), Y(645), .02, .09)
h.sign("LA MARITXU", X(308), X(448), Y(672), Y(654), .1, "sash", .14)
h.awning("sash", X(268), X(480), Y(683), Y(692), .65, .16)
for a, b in ((140, 195), (252, 274), (454, 495)):
    f.box(C if a < 400 else D, X(a), X(b), 0, Y(690), .02, .1, (4,))
h.shopwin(shop, D, 3, D)
h.door(door, D, D, .35, glazed=True, frame=D)
f.reveal(D, court, -.35, 0)
f.relief(D, court, -.35, -.35, "none")
for a, b in ((140, 180), (220, 280), (332, 395)):
    plants(h, X(a), X(b), Y(622), .06)
f.box("sash", X(185), X(218), Y(607), Y(573), 0, .14)
f.box("sash", W - .3, W, Y(580), Y(553), 0, .03)
h.counter(2.6, 4.6, "stone", "wood")
h.goods(2.2, 4.9, (1.5, 1.95), ("sash", "wood", "lamp", "green"), 7)
h.cafe(2.4, -.9)
h.lights(2.0, 5.0, 2.3, -.8, 3)
bulbs(h, 2.1, 4.9, Y(712), -.25, 7)
h.save()
