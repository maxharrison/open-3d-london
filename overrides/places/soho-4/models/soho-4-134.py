from util_h7 import *

C, D, IN = "stucco", "sash:dark", "stucco:in"
h = Block("134", BASE | {C: (0xd4c8b0, 0, .85), IN: (0xd8c4a0, 0, .8), D: (0x2a2422, 0, .6), "wood": (0x7a5232, 0, .7),
                         "green": (0x3c6232, 0, .8), "red": (0x8c2c28, 0, .6), "lamp": (0xffc060, 0, .4)},
          [(237, 408, 555, 243), (0, 500, 555, 240)])
H = h.H
head = h.use(0).Y(440)
h.body(C, head, inner=IN, floor="wood")
f, X, Y, W = h.f, h.X, h.Y, h.W
ups = [h.rect(a, b, y0, y1) for y0, y1 in ((297, 341), (374, 421)) for a, b in ((283, 305), (336, 360))]
shop = [s.box(X(250), .8, X(372), Y(459)), s.box(X(378), .8, X(402), Y(459))]
h.face(C, DEEP, H, ups + shop)
for w in ups:
    h.win(w, C, 2, 2, -.13, "stone")
    f.surround("sash", w, .06, 0, .025, False)
    h.lintel("stone", w, .14, .06, .09)
f.cornice(C, 0, W, Y(264), Y(247), .14, ends=False)
h.parapet(C, H)
h.face(D, 0, Y(430), shop, .02)
f.cornice(D, 0, W, Y(440), Y(427), .15, ends=False)
for x in (0, X(243), X(374), W - .18):
    f.box(D, max(x, 0), min(max(x, 0) + .18, W), 0, Y(450), .02, .1, (4,))
for w in shop:
    x0, y0, x1, _ = w.bounds
    h.shopwin(w, D, 4 if x1 - x0 > 2 else 1, D, 1)
    f.box(D, x0, x1, .15, y0 - .15, .02, .06, (4,))
    f.box(D, x0 - .05, x1 + .05, y0 - .07, y0, 0, .1, (4,))
for a, b in ((238, 282), (288, 336), (346, 404)):
    plants(h, X(a), X(b), Y(427), .06)
f.beam("iron", (X(358), Y(355)), (X(398), Y(396)), .03, .03, .1)
disc = s.Point(X(372), Y(385)).buffer(.34, quad_segs=3)
f.relief("sash", disc, .09, .13)
room(h, .2, W - .2)
for c in (1.3, 3.2):
    h.cafe(c, -.85)
# The return on Newburgh Street has no picture.
h.use(1)
h.face(C, DEEP, H, [s.box(0, 0, 0, 0)])
h.parapet(C, H)
h.use(0)
h.chimneys(C, H)
h.save()
