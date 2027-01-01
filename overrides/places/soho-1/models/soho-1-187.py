from u_h9 import *
h = Block("187", BASE | {IN: (0xe8dcc2, 0, .8), "wood": (0x4e2c1c, 0, .6), "lamp": (0xffd890, 0, .4), "brick": (0x47423e, 0, .95),
                         "stucco": (0xd6ccb2, 0, .85), "green": (0x2c5030, 0, .8), "sash:dark": (0x181c18, 0, .5), "gold": (0xc8a860, .3, .4)},
          [(62, 966, 975, 225), (105, 838, 990, 140)], 15.6)
B, C, D = "brick", "stucco", "sash:dark"
head = 5.0
h.body(B, head, inner=IN, floor="wood", cap=1)
H = h.H
# Sutton Row: six bays of sashes in dark brick.
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
cols = [(205, 257), (380, 433), (550, 603), (646, 702), (750, 800), (866, 920)]
attic = h.wins([(204, 252), (380, 429), (550, 598), (646, 702), (754, 798), (868, 922)], 303, 352)
ups = h.wins(cols, 448, 542) + h.wins(cols, 626, 718)
low = h.wins([cols[0], cols[1], cols[3], cols[5]], 800, 905) + [h.rect(488, 599, 800, 905)]
door = px(h, 749, 800, .25, 3.9)
h.face(B, head, H, [])
h.face(B, DEEP, head, [door])
for w in attic:
    flat(h, w, "sash", 1, 1, None)
for w in ups + low:
    flat(h, w, "sash", 1 if w.bounds[2] - w.bounds[0] < 1.5 else 3, 2)
h.door(door, B, D, .9, -.25, False, D)
f.box("stone", X(740), X(822), 0, .25, 0, .15)
f.cornice(C, 0, W, Y(395), Y(345), .3, ends=False)
f.cornice(C, 0, W, Y(262), Y(228), .15, ends=False)
h.parapet(B, H)
f.box(B, X(280), X(350), 0, Y(395), 0, .1)
f.box(B, X(290), X(332), Y(345), Y(262), 0, .1)
f.box("iron", X(470), X(480), 0, Y(262), 0, .11)
f.box(B, X(296), X(338), H, H + 2.0, -1.0, -.1)
f.box(C, X(292), X(342), H + 2.0, H + 2.15, -1.05, -.05)
f.box("sash", X(117), X(155), Y(815), Y(793), 0, .03)
# Soho Square: Manor House, four bays over a cream ground floor with a porch.
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
cols = [(172, 231), (342, 404), (516, 578), (696, 757)]
attic = h.wins([(174, 227), (346, 402), (522, 578), (704, 760)], 216, 266)
first = h.wins(cols, 386, 520)
second = h.wins(cols, 584, 718)
h.face(B, head, H, [])
for w in attic:
    flat(h, w, "sash", 1, 1, None)
for w in first + second:
    flat(h, w, "sash", 2, 3, None if w in second else "stone")
    x0, y0, x1, y1 = w.bounds
    strip(h, "stone", x0 - .15, x1 + .15, y1, y1 + .3, .04)
for w in first:
    x0, y0, x1, y1 = w.bounds
    rail(f, x0 - .25, x1 + .25, y0, y0 + .65, .1, .7)
rail(f, X(145), X(348), Y(722), Y(682), .12, .8)
rail(f, X(572), X(788), Y(722), Y(682), .12, .8)
f.cornice(C, 0, W, Y(345), Y(285), .35, ends=False)
f.cornice(C, 0, W, Y(185), Y(145), .15, ends=False)
h.parapet(B, H)
bays = [px(h, a, b, 1.75, 3.9) for a, b in ((147, 251), (279, 380), (541, 648), (680, 797))]
door = px(h, 410, 506, .15, 4.3)
h.face(C, DEEP, head, bays + [door])
for w in bays:
    h.win(w, C, 2, 1, -.15, None, "sash", False, "clear")
h.door(door, C, "wood", .9, -.35, False, "sash")
f.box("sash", X(456), X(460), .15, 3.3, -.35, -.32)
f.cornice(C, 0, W, Y(745), Y(728), .14, ends=False)
for a in (118, 252, 380, 515, 655, 812):
    strip(h, C, X(a), X(a + 22), 0, Y(745), .03)
f.box(C, X(372), X(548), Y(752), Y(712), 0, .15)
f.relief(C, s.Polygon([(X(350), Y(712)), (X(570), Y(712)), (X(460), Y(632))]), .08, .15)
f.box(C, X(350), X(570), Y(716), Y(705), 0, .15)
h.sign("MANOR HOUSE", X(392), X(528), Y(749), Y(732), .152, "sash:dark", .12) if (Y(732) - Y(749)) >= .18 else None
for a, b in ((100, 362), (548, 830)):
    rail(f, X(a), X(b), .05, 1.15, .4)
    for k in range(2):
        x = X(a) + (k + .5) * (X(b) - X(a)) / 2
        f.box("green", x - .45, x + .45, 1.2, 1.75, 0, .12, (0, 4))
h.save()
