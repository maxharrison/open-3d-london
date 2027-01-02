from q_h2 import *

B, C = "stucco", "stone"
# The second view's top pixel is where 18.9 m would be.
h = Block("27", BASE | {"wood": (0x6a4428, 0, .7), B: (0xc6c2b8, 0, .85), C: (0xd6d2c8, 0, .85), "brick": (0x80654a, 0, .9), "brick:red": (0x93503a, 0, .9),
                        "sash:dark": (0x1e2126, 0, .45), "stucco:in": (0xd8d0c0, 0, .9), "lamp": (0xffe0a0, 0, .4)},
          [(220, 575, 1049, 95), (35, 237, 950, -18)])
Bn, R, D, IN_ = "brick", "brick:red", "sash:dark", "stucco:in"
H = h.H
head_ = 3.9
h.body(B, head_, inner=IN_, floor="stone")

# Wardour Street
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
cols = [(277, 322), (374, 424), (476, 523)]
rows = [(185, 268), (348, 438), (528, 608)]
ws = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in cols]
mezz = [h.rect(a, b, 695, 790) for a, b in ((273, 312), (336, 351), (373, 420), (440, 458), (478, 528))]
h.face(B, head_, H, mezz)
for w in ws:
    win(h, w, B, 1, 1, d=.005, sill=C)
    x0, y0, x1, y1 = w.bounds
    f.box(C, x0 - .06, x1 + .06, y1, y1 + .22, 0, .05, (4,))
for k, w in enumerate(ws[6:]):
    x0, y0, x1, y1 = w.bounds
    f.box(C, x0 - .22, x1 + .22, y0 - .25, y0 - .1, 0, .12, (4,))
x0, _, x1, y1 = ws[7].bounds
f.box(C, x0 - .25, x1 + .25, y1 + .35, y1 + .6, 0, .14, (4,))
for w in mezz:
    win(h, w, B, 1, 1, d=-.18, sill=None, wood=D, glass="clear")
f.box(C, 0, W, Y(668), Y(655), 0, .08, (4,))
f.box(C, 0, W, Y(802), Y(790), 0, .1, (4,))
f.cornice(C, 0, W, Y(150), Y(112), .15, ends=False)
h.parapet(B, H, C)
glass = s.box(X(244), .35, X(527), Y(856))
way = s.box(X(331), .02, X(427), Y(913))
h.face(B, DEEP, head_, [glass], .02)
shop(h, glass, B, D, 6, True)
for px in (331, 379, 427):
    f.box(D, X(px) - .04, X(px) + .04, 0, Y(913), -.16, -.08, (0, 4))
f.box(D, X(331), X(427), Y(913), Y(905), -.16, -.08, (4,))
f.box("lamp", X(385), X(408), Y(911), Y(902), -.1, -.06, (4,))
h.goods(X(260), X(320), (1.0, 1.6), ("sash", "stone"), 3)
h.counter(X(440), X(515), d=-1.9)
h.cafe(X(285), -1.0)
h.lights(X(250), X(520), 3.0, -.9, 4)

# Berwick Street
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
top = 16.6
small = [h.rect(a, a + 27, 173, 231) for a in (39, 80, 122, 163)]
ws = [h.rect(a, b, y0, y1) for y0, y1 in ((317, 392), (473, 553), (630, 716)) for a, b in ((68, 114), (151, 197))]
h.face(Bn, head_, top, small + ws)
for w in small:
    win(h, w, Bn, 1, 1, sill=C)
for w in ws:
    win(h, w, Bn, 2, 3, sill=D)
    x0, _, x1, y1 = w.bounds
    f.relief(R, s.Polygon([(x0 - .08, y1), (x1 + .08, y1), (x1 + .18, y1 + .32), (x0 - .18, y1 + .32)]), .025, .025, "none")
f.cornice(R, 0, W, Y(262), Y(238), .12, ends=False)
f.box(R, 0, W, Y(157), Y(148), 0, .05, (4,))
f.box(C, 0, W, top, top + .07, -.4, .05)
for k in range(4):
    f.box(D, .2 + k * (W - .45) / 3, .25 + k * (W - .45) / 3, top, top + .8, -.3, -.25, (0,))
f.box(D, .15, W - .15, top + .75, top + .8, -.3, -.25)
f.box(C, 0, W, Y(730), Y(718), 0, .1, (4,))
glass = s.box(X(40), .2, X(128), Y(790))
way = s.box(X(141), .02, X(194), Y(790))
h.face(D, DEEP, head_, [glass, way], .02)
shop(h, glass, D, D, 1, True)
door(h, 141, 194, 790, D, D, light=.45, glazed=True)
bx = board(h, D, 35, 237, 733, 788)
words(h, "MISAN", bx, "sash", .36, .6)
h.goods(1.4, 2.4, (.9, 1.5), ("sash", "stone"), 3)
h.save()
