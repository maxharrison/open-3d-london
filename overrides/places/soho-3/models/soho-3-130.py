from block import *

C, T, IN = "stucco", "stone:trim", "stucco:in"
# Read from 130a.jpg. The left end bay (door 32) is off the picture and repeats the right one.
h = Block("130", BASE | {C: (0xdcd8cc, 0, .85), T: (0xbcb6a6, 0, .8), IN: (0x8a8478, 0, .8), "sash:green": (0xc4d2cc, 0, .6),
                         "sash:black": (0x17181a, 0, .5)}, [(-160, 615, 1195, 268)], 18.8)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(1020)
def face(name, h0, h1, holes):  # reveals come with each window, so only the outer edges are added
    r = s.box(0, h0, h.W, h1)
    h.f.relief(name, r.difference(s.union_all(holes)), 0, 0, "none")
    h.f.relief(name, r, -.45, 0, "all", False)


h.face = face
h.body(C, head, inner=IN)
wide = [(49, 137), (177, 266), (308, 401)]
big = [w for a, b in ((808, 950), (640, 776), (462, 598)) for w in h.wins(wide, a, b)]
small = h.wins([(56, 128), (185, 257), (318, 390)], 368, 398)
ends = []
for a in (-160, 420):  # the two end bays
    m = 0 if a > 0 else -585 + 0
    for y0, y1, pairs in ((916, 955, [(455, 533)]), (748, 835, [(466, 557)]), (592, 656, [(464, 561)]),
                          (442, 492, [(466, 560)]), (357, 382, [(476, 548)])):
        shift = 0 if a > 0 else -575
        ends += h.wins([(p + shift, q + shift) for p, q in pairs], y0, y1)
shops = [h.rect(a, b, 1038, 1180) for a, b in ((40, 148), (172, 270), (298, 396))]
doors = [s.box(X(473 + d), .06, X(528 + d), Y(1072)) for d in (-575, 0)]
h.face(C, DEEP, head, shops + doors)
h.face(C, head, H, big + small + ends)
for w in shops:
    h.shopwin(w, C, 2, "sash:black")
for w in doors:
    h.door(w, C, "sash:black", .5, -.3, True, "sash:black")
for w in big:
    h.win(w, C, 3, 2, -.18, None, "sash:green", False)
    x0, _, x1, y1 = w.bounds
def plain(w, wall, d=-.16):  # a small window: reveal, glass and one bar
    x0, y0, x1, y1 = w.bounds
    f.reveal(wall, w, d, 0)
    f.relief("glass", w, d, d, "none")
    f.relief("sash", s.box(x0, (y0 + y1) / 2 - .03, x1, (y0 + y1) / 2 + .03), d + .02, d + .02, "none")


for w in ends + small:
    plain(w, C)
for a, b in wide:
    for py in (798, 630, 450):
        f.box(T, X(a - 14), X(b + 14), Y(py), Y(py - 22), 0, .14, (4,))
for d in (-575, 0):
    for py, grow in ((916, 0), (720, 0), (575, 0), (425, 0)):
        f.box(T, X(448 + d), X(588 + d), Y(py), Y(py - 24), 0, .13, (4,))
    f.box(T, X(432 + d), X(608 + d), Y(1000), Y(985), 0, .14, (4,))
    f.gable(T, X(440 + d), X(604 + d), Y(985), Y(955) - Y(985), 0, .12, True)
    for a, b in ((428, 452), (550, 600)):
        f.box(C, X(a + d), X(b + d), .04, Y(1000), 0, .09, (4,))
    # gable above the main cornice
    f.box(C, X(420 + d), min(X(600 + d), W), H - .1, H + 1.1, -.5, .06)
    f.gable(T, X(418 + d), min(X(602 + d), W), H + 1.1, 1.15, -.5, .18)
# columns and consoles of the ground floor
for c in (160, 285):
    f.box(C, X(c - 10), X(c + 10), 0, Y(1035), 0, .1, (4,))
f.box(T, X(35), X(420), Y(1035), Y(1015), 0, .1, (4,))
# railings
for y in (1130, 1180 - 8):
    f.box("iron", X(35), X(418), Y(y) - .03, Y(y) + .03, .1, .14, (4,))
for k in range(11):
    x = X(38) + k * (X(415) - X(38)) / 10
    f.relief("iron", s.box(x - .018, 0, x + .018, Y(1105)), .13, .13, "none")
f.box(T, X(520), X(598), Y(868), Y(790), 0, .45, (4,))
f.box("sash:black", X(527), X(590), Y(855), Y(800), .45, .47, (4,))
f.box("sash", X(505), X(535), Y(982), Y(968), .12, .13)
h.sign("28", X(508), X(532), Y(981), Y(981) + .2, .135, "sash:black", .15)
f.box("sash", X(505 - 575), X(535 - 575), Y(982), Y(968), .12, .13)
h.sign("32", X(508 - 575), X(532 - 575), Y(981), Y(981) + .2, .135, "sash:black", .15)
f.box(T, 0, W, Y(340), Y(325), 0, .12, (4,))
f.cornice(T, 0, W, Y(308), Y(280), .45, ends=False)
h.parapet(C, H, T)
for c in h.j["chimneys"]:
    a, b = (0, .45) if c["side"] == "left" else (W - .45, W)
    f.box(C, a, b, H - .35, c["top"], -max(c["to"], c["from_front"] + .6), -c["from_front"], (0,))
h.save()
