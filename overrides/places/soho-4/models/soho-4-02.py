from mine_h1 import *

B, Yb, Db, W, St, Bl, Rd = "brick", "brick:yellow", "brick:dark", "stucco", "stone", "sash:blue", "sash:red"
h = Block("02", BASE | {B: (0x774539, 0, .9), Yb: (0x86704f, 0, .9), Db: (0x55483f, 0, .9), W: (0xe2ded4, 0, .85), St: (0xb3a898, 0, .8),
                        Bl: (0x1d4f9e, 0, .6), Rd: (0x4e241f, 0, .6), "wood": (0x6a442c, 0, .7)},
          [(160, 1370, 800, 75), (205, 935, 900, 160), (140, 725, 750, 4)], 14.8)
h.keep = (Bl, Rd, Db, St)
h.sign = lambda word, x0, x1, h0, h1, d, name, thick: h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.014 if "CONTE" in word else .04), d + .015, d + .015, "none")
head = 3.4
cut1, cut2 = h.X(740), h.X(1120)
h.parts(head, [(0, cut1, 15.2, B, "slate"), (cut1, cut2, 15.3, Yb, "slate"), (cut2, h.W, 12.4, W, "slate")], inner=W)


def flat(w, wall, cols=2, *a, **k):
    """An upper window laid on the wall, to save triangles."""
    f = h.f
    x0, y0, x1, y1 = w.bounds
    f.relief("sash", w.buffer(.07, join_style="mitre"), .02, .02, "none")
    f.relief("glass", w, .03, .03, "none")
    if cols > 1:
        f.relief("sash", s.box((x0 + x1) / 2 - .025, y0, (x0 + x1) / 2 + .025, y1), .04, .04, "none")
    f.relief("stone", s.box(x0 - .12, y0 - .16, x1 + .12, y0 - .06), .05, .05, "none")


def strip(name, x0, x1, y0, y1, d):
    h.f.relief(name, s.box(x0, y0, x1, y1), d, d, "none")


def box(h, name, x0, x1, y0, y1, d0, d1, skip=()):
    h.f.relief(name, h.rect(x0, x1, y0, y1), d1, d1, "none")


def ledge(f, name, s0, s1, h0, h1, depth, **k):
    f.box(name, s0, s1, h0, h1, 0, depth, (3, 4, 5))


def red(x0, x1, y0, y1):
    return h.rect(x0, x1, y0, y1)


# Air Street: the red house.
h.use(0)
f, X, Y = h.f, h.X, h.Y
H = h.H
wins = [(red(a, b, y0, y1), c) for y0, y1 in ((470, 568), (298, 398)) for a, b, c in ((228, 310, 2), (408, 458, 1), (555, 662, 2))]
wins += [(red(245, 308, 150, 210), 3), (red(407, 450, 150, 210), 2), (red(553, 668, 140, 210), 3)]
door = s.box(X(210), .05, X(258), 2.9)
shop = [s.box(X(270), .45, X(478), 2.95), s.box(X(503), .45, X(708), 2.95)]
h.face(B, 0, H, shop + [door], s1=cut1)
for w, c in wins:
    flat(w, B, c)
    strip(St, w.bounds[0] - .12, w.bounds[2] + .12, w.bounds[3] + .07, w.bounds[3] + .25, .045)
for a, b in ((350, 372), (475, 497)):
    box(h, St, a, b, 75, 580, 0, .07, (4,))
for a, b in ((228, 310), (398, 466), (555, 662)):
    box(h, St, a, b, 400, 432, 0, .11, (4,))
for py, t, out in ((238, .3, .14), (437, .14, .1)):
    ledge(f, St, 0, cut1, Y(py) - t / 2, Y(py) + t / 2, out)
h.parapet(B, H, St) if False else f.box(St, 0, cut1, H, H + .12, -.4, .08)
for a, b in ((245, 308), (398, 458), (575, 645)):
    f.gable(St, X(a), X(b), Y(140), .45, -.2, .06)
f.box(Bl, X(160), X(722), Y(636), Y(578), -.2, .1, (4,))
h.sign("PREZZO ITALIAN", X(312), X(515), Y(625), Y(598), .11, W, .2)
for w in shop:
    h.shopwin(w, Bl, 2, Bl)
h.door(door, B, Bl, .45, -.3, True, Bl)
h.face(Bl, 0, head, shop + [door], .02, X(185), X(712))
h.lights(3.0, 10.5, 2.6, -1.2, 2, W)

# The yellow brick house.
ups = [seg(h, a, b, y0, y1, 8, 2) for y0, y1 in ((88, 180), (248, 346), (424, 534)) for a, b in ((811, 868), (976, 1038))]
door = s.box(X(768), .05, X(820), 2.8)
win = s.box(X(855), .65, X(1072), 2.75)
h.face(Yb, 4.6, H, [], s0=cut1, s1=cut2)
for w in ups:
    flat(w, Yb, 2)
    x0, _, x1, y1 = w.bounds
    strip(W, (x0 + x1) / 2 - .1, (x0 + x1) / 2 + .1, y1, y1 + .45, .045)
ledge(f, Db, cut1, cut2, Y(196), Y(196) + .2, .12)
f.box(St, cut1, cut2, H, H + .1, -.4, .06)
h.face(W, 0, 4.6, [door, win], .02, cut1, cut2)
ledge(f, W, cut1, cut2, 4.45, 4.62, .14)
h.door(door, W, W, .45, -.2)
h.shopwin(win, W, 3, W, 2)
h.awning(Rd, X(872), X(1078), Y(616), Y(636), .45, .16)
box(h, W, 770, 835, 578, 603, .02, .06)
h.sign("IL CONTE", X(772), X(833), Y(602), Y(579), .065, "iron", .17)

# The narrow dark house, with its white and black ground floor.
ups = [seg(h, 1285, 1352, 800 - int(b / (H / 725)), 800 - int(a / (H / 725)), 14, 2) for a, b in ((9.0, 10.5), (6.7, 8.4), (4.6, 6.2))]
door = seg(h, 1172, 1210, 590, 768, 18)
win = s.box(X(1282), .6, X(1360), 2.7)
h.face(Db, 4.6, 12.4, [], s0=cut2)
for w in ups:
    flat(w, Db, 2)
f.box(W, cut2, h.W, 12.4, 12.55, -.4, .08)
h.face(W, 0, 4.6, [door], .02, cut2, X(1265))
h.face("iron", 0, 4.6, [win], .02, X(1265), h.W)
f.reveal(W, door, -.4, 0)
f.relief("iron", door, -.4, -.4, "none")
h.shopwin(win, "iron", 1, W)

# Glasshouse Street.
h.use(1)
f, X, Y = h.f, h.X, h.Y
wins = [(h.rect(a, b, y0, y1), c) for y0, y1 in ((558, 655), (388, 486)) for a, b, c in ((280, 382, 2), (502, 668, 3), (792, 898, 2))]
wins += [(h.rect(a, b, 232, 308), 3) for a, b in ((282, 386), (522, 645), (792, 898))]
h.face(B, 4.5, H, [])
for w, c in wins:
    flat(w, B, c)
    strip(St, w.bounds[0] - .12, w.bounds[2] + .12, w.bounds[3] + .07, w.bounds[3] + .25, .045)
for a, b in ((437, 456), (716, 736)):
    box(h, St, a, b, 160, 672, 0, .07, (4,))
for a, b in ((266, 398), (488, 682), (786, 914)):
    box(h, St, a, b, 486, 516, 0, .11, (4,))
for py, t, out in ((328, .3, .14), (522, .14, .1)):
    ledge(f, St, 0, h.W, Y(py) - t / 2, Y(py) + t / 2, out)
f.box(St, 0, h.W, H, H + .12, -.4, .08)
for a, b in ((305, 362), (815, 875)):
    f.gable(St, X(a), X(b), Y(228), .55, -.2, .06)
# The gable with its two windows.
gw = [h.rect(a, b, 88, 152) for a, b in ((537, 577), (592, 630))]
g = s.Polygon([(X(450), H), (X(720), H), (X(720), Y(120)), (X(660), Y(100)), (X(660), Y(30)), (X(510), Y(30)), (X(510), Y(100)), (X(450), Y(120))])
f.relief(B, g.difference(s.union_all(gw)), -.4, -.03)
for w in gw:
    h.win(w, B, 2, 2, -.2, None)
f.gable(St, X(505), X(665), Y(30), Y(3) - Y(30), -.4, .05)
for a in (448, 722, 515, 655, 584):
    box(h, St, a - 8, a + 8, 30 if 500 < a < 700 else 92, 160, -.4, .03)
f.box(Bl, X(268), X(935), Y(728), Y(672), -.2, .1, (4,))
h.sign("PREZZO ITALIAN", X(520), X(737), Y(714), Y(687), .11, W, .2)
h.face("iron", 0, 4.5, [], 0)

# Brewer Street.
h.use(2)
f, X, Y = h.f, h.X, h.Y
cut = X(305)
ups = [seg(h, a, b, y0, y1, 10, 2) for y0, y1 in ((222, 283), (342, 411), (456, 527)) for a, b in ((372, 422), (483, 534), (597, 648))]
top = Y(125)
h.face(W, 4.3, top, [], s0=cut)
for w in ups:
    flat(w, W, 2)
ledge(f, St, cut, h.W, Y(183), Y(160), .14)
f.box("slate", cut, h.W, top - .1, top + .08, -.4, .07)
small = [seg(h, a, b, y0, y1, 14, 2) for y0, y1 in ((248, 290), (342, 405), (465, 540)) for a, b in ((196, 223), (241, 270))]
h.face(Db, 4.3, Y(165), [], s1=cut)
for w in small:
    flat(w, Db, 1)
    x0, _, x1, y1 = w.bounds
    strip(W, (x0 + x1) / 2 - .08, (x0 + x1) / 2 + .08, y1, y1 + .3, .045)
ledge(f, W, 0, cut, Y(208), Y(192), .1)
win = h.rect(170, 285, 612, 692)
h.face("iron", 0, 4.3, [win], .02, 0, cut)
h.shopwin(win, "iron", 2, W)
h.face(Rd, 0, 4.3, [], 0, cut)
ledge(f, Rd, cut, h.W, Y(548), Y(524), .15)
for a, b in ((312, 330), (470, 490), (535, 555), (653, 668), (705, 722)):
    box(h, Rd, a, b, 580, 718, 0, .08, (4,))
for a, b in ((333, 468), (556, 653), (492, 532)):
    y1 = 715 if a == 492 else 690
    box(h, "iron", a, b, 612, y1, 0, .02, (4,))
    for py in range(630, y1, 40):
        box(h, Rd, a, b, py, py + 3, .02, .03, (0, 1, 2, 4))
box(h, Rd, 670, 696, 615, 715, 0, .03, (4,))
h.save()
