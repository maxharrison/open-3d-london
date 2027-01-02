from block import *

C, K, G, IN = "stucco", "sash:black", "sash:green", "stucco:in"
h = Block("170", BASE | {C: (0xd8cc9c, 0, .85), "stone:trim": (0xc4b888, 0, .8), K: (0x17181a, 0, .5), G: (0x245c38, 0, .6),
                         IN: (0xa87848, 0, .8), "wood": (0x5c3a24, 0, .7), "gold": (0xe0bc6a, .3, .4), },
          [(118, 712, 850, 145)])
T = "stone:trim"
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(655)
def face(name, h0, h1, holes):  # reveals come with each window, so only the outer edges are added
    r = s.box(0, h0, h.W, h1)
    h.f.relief(name, r.difference(s.union_all(holes)), 0, 0, "none")
    h.f.relief(name, r, -.45, 0, "all", False)


h.face = face
def plain(w, wall, d=-.16):  # a small window: reveal, glass and one bar
    x0, y0, x1, y1 = w.bounds
    f.reveal(wall, w, d, 0)
    f.relief("glass", w, d, d, "none")
    f.relief("sash", s.box(x0, (y0 + y1) / 2 - .03, x1, (y0 + y1) / 2 + .03), d + .02, d + .02, "none")


h.body(C, head, inner=IN, floor="wood")
cols = [(180, 225), (272, 318), (400, 446), (618, 662)]
blind = [(505, 552)]
low = h.wins(cols[:3] + cols[3:], 553, 645)
up = h.wins(cols, 422, 489) + h.wins(cols, 299, 362)
attic = h.wins([(227, 268), (402, 444), (620, 662)], 166, 194)
h.face(C, head, H, low + up + attic)
h.glaze(low, C, 3, 2, d=-.16, sill=T)
for w in up:
    plain(w, C)
    f.box(T, w.bounds[0] - .07, w.bounds[2] + .07, w.bounds[1] - .1, w.bounds[1], -.05, .09, (0, 4))
for w in attic:
    plain(w, C)
for w in low + up:
    f.relief(T, w.buffer(.14, join_style="mitre").difference(w), .02, .02, "none")
for y0, y1 in ((552, 645), (422, 489), (305, 362)):
    f.box(T, X(505), X(552), Y(y1), Y(y0), 0, .03, (4,))
f.box(T, X(483), X(580), Y(520), Y(505), 0, .16, (4,))
for a in (492, 562):
    f.box(T, X(a), X(a + 10), Y(540), Y(520), 0, .1, (4,))
h.band(T, 378, .12, .07)
f.cornice(C, 0, W, Y(232), Y(200), .38, ends=False)
h.parapet(C, H, T)
# the little pedimented attic and the rail on the roof
f.box(C, X(200), X(295), H, Y(132), -.4, .03)
f.gable(T, X(196), X(299), Y(132), .5, -.4, .1)
for a in range(135, 392, 55):
    if not 190 < a < 300:
        f.box(T, X(a), X(a + 8), H, H + .5, -.2, -.1, (0,))
f.box(T, X(130), X(198), H + .5, H + .6, -.25, -.05)
f.box(T, X(300), X(390), H + .5, H + .6, -.25, -.05)
f.box(K, X(358), X(366), head, Y(215), 0, .1, (4,))
# the pub
wins = [h.rect(a, b, 730, 815) for a, b in ((140, 250), (330, 450), (470, 590))]
doors = [s.box(X(a), .06, X(b), Y(722)) for a, b in ((268, 312), (620, 672))]
h.face(K, DEEP, head, wins + doors)
for w in wins:
    h.shopwin(w, K, 3, K)
for w in doors:
    h.door(w, K, "wood", .4, -.22, True, K, "gold")
f.box(K, 0, W, Y(708), head + .03, 0, .12, (4,))
f.box(G, X(190), X(612), Y(686), Y(662), .12, .14)
h.sign("THE DUKE OF WELLINGTON", X(230), X(575), Y(684), Y(664), .145, "gold", .15)
f.box("gold", 0, W, head - .03, head + .02, .12, .15, (4,))
for a, b in ((122, 138), (252, 265), (315, 328), (452, 468), (595, 615), (678, 708)):
    f.box(K, X(a), X(b), 0, Y(708), 0, .08, (4,))
for a in (140, 585):
    f.box(K, X(a), X(a + 22), head + .05, head + .25, .12, .3)
for a in (143, 325):
    f.beam(K, (X(a), Y(505)), (X(a + 38), Y(625)), .05, .05, .15)
    flag = [(a, 505), (a + 22, 515), (a + 55, 590), (a + 28, 580)]
    for k, m in enumerate(("gold", "sash")):
        q = [(X(x + k * 6 - 4), Y(y + k * 9 - 6)) for x, y in flag]
        f.relief(m, s.Polygon(q).intersection(s.box(0, 0, W, Y(505))), .2 + k * .004, .2 + k * .004, "none")
f.box(K, X(466), X(470), Y(630), Y(540), 0, .14)
f.box(K, X(470), X(492), Y(615), Y(555), .1, .14)
h.counter(2.0, 10.0, "wood", "wood", -1.9)
for c in h.j["chimneys"]:
    a, b = (0, .45) if c["side"] == "left" else (W - .45, W)
    f.box(C, a, b, H - .35, c["top"], -max(c["to"], c["from_front"] + .6), -c["from_front"], (0,))
h.save()
