from extra_r6 import *

B, P = "brick", "stone"
h = Big("144", BASE | {B: (0x98513c, 0, .9), P: (0xcfc8b8, 0, .8), "in": (0xd5ddd6, 0, .8), "wood": (0x6e4a30, 0, .7), "sash:blind": (0x5d716e, 0, .7),
                       "green": (0x4a6a34, 0, .8), "lamp": (0xffdf9c, 0, .4)}, [(236, 1300, 580, .02)], 18.6)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, 18.6
head = Y(350)
h.mass(B, head, [(-1, 60, H - .3)], rec=.28, floor="stone")
for a, b, y in ((2.6, 15, 22.2), (15, 60, 23.8)):
    h.prism("slate", h.slab(a, b), H - .35, y)
# Ground floor: shop, entrance and the part with blinds.
shop, door, blind = s.box(X(282), .1, X(524), Y(425)), s.box(X(590), .05, X(847), Y(415)), s.box(X(933), .25, X(1215), Y(408))
h.face(P, DEEP, head, [shop, door, blind])
h.mwin(shop, P, (.15, .86), (), "iron", .1, .04, -.2, glass="clear")
f.reveal(P, door, -.45, 0)
h.mwin(blind, P, (.18, .44, .7), (), "iron", .1, .05, -.2, glass="sash:blind")
for a, b in ((238, 262), (530, 553), (558, 586), (852, 884)):
    f.box(P, X(a), X(b), 0, Y(368), 0, .1, (0, 4))
    f.box(P, X(a) - .04, X(b) + .04, 0, .75, .1, .16, (0, 4))
for a, b in ((892, 928), (1262, 1298)):
    for k in range(2):
        f.box(P, X(a), X(b), .1 + k * 2, 2.0 + k * 2, 0, .09, (4,))
f.box(P, X(264), X(528), Y(402), Y(392), 0, .1, (4,))
f.box(P, X(588), X(850), Y(400), Y(388), 0, .1, (4,))
f.cornice(P, 0, W, Y(366), Y(345), .26, ends=False)
f.box(P, 0, W, head - .02, head + .06, -.7, .05, (0,))
for a in (670, 775):
    f.box(P, X(a) - .13, X(a) + .13, Y(380), Y(352), 0, .26, (4,))
h.sign("15", X(700), X(728), Y(412), Y(401) + .06, .06, "iron", .2)
# The revolving door in its glass front.
for a in (612, 660, 748, 795):
    f.box("iron", X(a) - .05, X(a) + .05, .04, Y(415), -.95, -.85, (0, 1, 4))
f.lathe("clear", X(704), -1.15, [(.85, .05), (.85, 2.5)], 8)
f.lathe("iron", X(704), -1.15, [(.9, 2.5), (.9, 2.7), (0, 2.71)], 8)
for q in (-.8, .8):
    f.box("iron", X(704) + q - .03, X(704) + q + .03, .05, 2.5, -1.18, -1.12, (0, 1))
f.box("iron", X(590), X(847), 2.75, 2.85, -.95, -.85, (4,))
h.lights(X(600), X(840), Y(418), -.6, 4)
# The lobby on the left: a dark screen with plants, chairs and a lamp.
f.box("iron", X(388), X(522), .04, 2.9, -2.3, -2.2, (0, 4))
for k in range(3):
    f.bump("green", X(420 + 36 * k), 1.3 + .45 * (k % 3), .5, -2.2, .2, 4)
for a in (405, 450, 495):
    f.box("wood", X(a) - .3, X(a) + .3, .3, .42, -1.5, -.95, (0,))
    f.box("wood", X(a) + .24, X(a) + .3, .42, .85, -1.5, -.95, (0,))
h.lights(X(360), X(375), 1.4, -1.4, 1)
f.box("iron", X(367) - .02, X(367) + .02, .04, 1.4, -1.42, -1.38, (0, 1))
# Upper floors, a little behind the ground floor so that the bays have room.
f = h.step(.28)
single = [h.rect(458, 520, *r) for r in ((232, 332), (72, 172), (-85, 15), (-275, -180))]
slits = [h.rect(a, b, *r) for a, b in ((572, 597), (833, 858)) for r in ((250, 332), (86, 176), (-72, 18), (-265, -180))]
fourth = [h.rect(300, 385, -275, -180), h.rect(668, 778, -275, -180)]
big = ell(X(1083), 2.66, Y(330), Y(285), Y(215), 10)
arches = [ell(X(c), 1.1, Y(146 - q), Y(100 - q), Y(52 - q), 6) for q in (0, 160) for c in (985, 1180)]
h.face(B, head, H, single + fourth + [big] + arches)
for w in single:
    h.mwin(w, P, (.5,), (.64,))
    h.quoin(w, n=3)
for w in slits:
    h.pane(w.buffer(-.05, join_style="mitre"), P, .12, ())
for w in fourth:
    h.mwin(w, P, (.33, .67), (.64,))
    h.quoin(w, n=3)
bays = [[(X(a), 0), (X(a) + .55, .53), (X(b) - .55, .53), (X(b), 0)] for a, b in ((262, 428), (625, 812))]
rows = [(Y(330), Y(215)), (Y(165), Y(45)), (Y(5), Y(-105))]
keep = s.union_all([w.buffer(.14, join_style="mitre") for w in single + slits + fourth] + [s.box(p[0][0], 0, p[-1][0], 14.9) for p in bays])
for y in (5.9, 6.95, 7.95, 9.05, 10.05, 11.05, 12.3, 13.4, 14.5, 15.6, 17.0):
    h.flat(P, s.box(0, y - .09, X(885), y + .09).difference(keep), .015)
for i, p in enumerate(bays):
    h.tray(P, p, head + .02, Y(336), .05 if i else .02)
    def draw(w, k, r):
        if k != 1:
            return h.pane(w, P, .12, (.66,), bar=.1)
        h.mwin(w, P, (.33, .67), (.66,))
        h.flat(P, s.box(0, w.bounds[1] - .13, h.W, w.bounds[3] + .13).difference(w), .012)
    gs = h.bay(p, B, Y(336), 14.6, rows, draw)
    h.tray(P, p, 14.6, 14.85, .14)
    for g in [] if i else h.facets([(a, d - .08 if d else 0) for a, d in p]):
        g.railing("iron", 0, g.length, 14.85, 15.75, 0, .75)
    if i == 0:
        L = gs[1].length
        gs[1].gable(P, .1, L - .1, rows[0][1] + .15, .5, -.1, .08)
        gs[1].gable(P, .3, L - .3, rows[1][1] + .15, .6, -.1, .08, True)
# The part with the arches.
def ring(c, half, h0, spring, top, t, n):
    return ell(c, half + t, h0, spring, top + t, n).difference(ell(c, half, h0 - 1, spring, top, n))
f.relief(P, ring(X(1083), 2.66, Y(345), Y(285), Y(215), .6, 10), 0, .14)
h.mwin(big, P, (.2, .4, .6, .8), (.62,), "sash", .08, .07, -.2)
f.box(P, X(1083) - .22, X(1083) + .22, Y(215) - .05, Y(215) + .75, .1, .24, (0, 4))
for a in (-1, 1):
    f.box(P, X(1083) + a * 2.96 - .36, X(1083) + a * 2.96 + .36, Y(290), Y(280), 0, .2, (4,))
for q in (0, 160):
    for c in (985, 1180):
        f.relief(P, ring(X(c), 1.1, Y(146 - q), Y(100 - q), Y(52 - q), .36, 6), 0 if q == 0 else .12, .12, "all" if q == 0 else "none")
        f.box(P, X(c) - .14, X(c) + .14, Y(52 - q), Y(52 - q) + .45, .1, .2, (0, 4))
for w in arches:
    h.mwin(w, P, (.33, .67), (.6,), "sash", .07, 0, -.2)
for y0, y1 in ((182, 150), (16, -12), (-144, -172)):
    f.cornice(P, X(889), W, Y(y0), Y(y1), .28)
for a, b in ((890, 922), (1270, 1299)):
    for y0, y1 in ((345, 182), (150, 16), (-12, -144)):
        f.box(B, X(a), X(b), Y(y0), Y(y1), 0, .1, (0, 1, 4))
for a in (880,):
    h.pipe(a, head, H)
# Two curved gables over the bays.
f.box(P, 0, W, H, H + .08, -.75, .08)
for p in bays:
    c, r = (p[0][0] + p[-1][0]) / 2, 2.0
    side = [(1, 0), (.98, .5), (.86, 1.1), (.66, 1.6), (.42, 1.95), (.4, 2.5), (.2, 2.95), (0, 3.1)]
    shape = s.Polygon([(c + q * r, H + y) for q, y in side] + [(c - q * r, H + y) for q, y in side[-2::-1]])
    h.panel(B, shape, -.35, 0)
    f.relief(P, shape.difference(shape.buffer(-.17, join_style="mitre")).intersection(s.box(0, H + .05, W, 99)), 0, .05, "none")
h.save()
