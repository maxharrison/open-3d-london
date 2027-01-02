from block import *
import cheap_h3 as cheap
B, G, IN = "brick", "stucco", "stucco:in"
H = 14.2
h = Block("57", BASE | {B: (0x8c7242, 0, .9), "brick:low": (0x6a4c36, 0, .9), G: (0x16442e, 0, .6), IN: (0xd8cdb4, 0, .8), "sash:green": (0x1d5a3a, 0, .6),
                        "wood": (0x7a5434, 0, .7), "red": (0xa8382a, 0, .6), "lamp": (0xffd080, 0, .4)},
          [(168, 676, 900, 235), (108, 460, 895, 262)], H)
head = 3.5
h.body(B, head, inner=IN, floor="wood")

def floors(cols, rows, brown, shop):
    f = h.f
    ups = [w for y0, y1 in rows for w in h.wins(cols, y0, y1)]
    low = h.Y(brown)
    h.face("brick:low", head, low, [w for w in ups if w.bounds[3] < low + .1])
    h.face(B, low, H, [w for w in ups if w.bounds[3] > low])
    for w in ups:
        h.win(w, B, 1, 2, -.14, "stone")
    return ups

def dormers(xs):
    f = h.f
    for a, b in xs:
        x0, x1 = h.X(a), h.X(b)
        f.box("sash", x0, x1, H + .15, H + 1.35, -1.6, -.6, (0,))
        f.box("glass", x0 + .15, x1 - .15, H + .3, H + 1.15, -.6, -.59, (0, 1, 3, 4, 5))
        f.box("slate", x0 - .08, x1 + .08, H + 1.35, H + 1.45, -1.7, -.52)

def shopfront(x0, x1, word, w0, w1):
    f, X = h.f, h.X
    f.box("sash:green", X(x0), X(x1), 3.75, 4.35, 0, .12)
    h.sign("PIZZA PILGRIMS", X(w0), X(w1), 3.9, 4.22, .12, "sash", .17)

def table(c):
    f = h.f
    f.box(G, c - .6, c + .6, .15, .9, .08, .12)
    h.sign("PIZZA", c - .42, c + .42, .58, .76, .12, "sash", .17)

h.use(0); f, X, Y, W = h.f, h.X, h.Y, h.W
a = s.box(X(180), .5, X(412), 2.75); b = s.box(X(488), .5, X(662), 2.75); door = s.box(X(380), .05, X(412), 2.75)
a = s.box(X(180), .5, X(372), 2.75)
floors([(235, 283), (352, 400), (488, 535), (590, 637)], ((292, 362), (422, 492), (570, 660)), 567, [a, b, door])
h.face(G, DEEP, 3.75, [a, b, door], .02)
h.shopwin(a, G, 3, G); h.shopwin(b, G, 2, G); h.door(door, G, G, .4, -.3, True, G)
shopfront(118, 425, "p", 208, 340); shopfront(483, 672, "p", 498, 632)
h.awning(G, X(110), X(412), 3.65, 2.85, 1.0, .25)
h.awning(G, X(480), min(X(710), W - .02), 3.55, 2.85, .9, .25)
for px in (215, 445):
    pass
f.box("iron", X(462), X(468), 4.4, Y(360), .02, .1)
f.box("sash", X(174), X(212), Y(660), Y(638), 0, .04)
None and h.sign("DEAN ST", X(176), X(210), Y(656), Y(642), .04, "iron", .15)
for px in (320,):
    h.table(X(px), -.9)
f = h.f; f.box("red", 1.5, 6.5, .04, 1.05, -1.9, -1.4, (0,))
h.lights(1.5, 9.5, 2.5, -.8, 4)
h.parapet(B, H)
dormers([(262, 320), (370, 430), (530, 590)])

h.use(1); f, X, Y, W = h.f, h.X, h.Y, h.W
a = s.box(X(215), .5, X(440), 2.75)
door = s.box(X(122), .05, X(182), 2.8)
floors([(150, 196), (259, 304), (368, 415)], ((320, 384), (444, 512), (588, 672)), 585, [a, door])
h.face(G, DEEP, 3.75, [a, door], .02)
h.shopwin(a, G, 2, G)
h.door(door, "iron", "iron", .4, -.35, False, "iron")
f.pediment("iron", X(112), X(192), 3.0, .5, 0, .14)
shopfront(192, 455, "p", 262, 425)
h.awning(G, X(192), min(X(475), W - .02), 3.65, 2.85, 1.0, .25)
f.box("sash", X(318), X(355), Y(676), Y(655), 0, .04)
None and h.sign("CARLISLE", X(320), X(353), Y(673), Y(659), .04, "iron", .16)
for px in (260,):
    h.table(X(px), -.9)
h.lights(1.5, 5.5, 2.5, -.8, 2)
h.parapet(B, H)
dormers([(205, 258), (308, 362)])
h.use(0)
h.prism("slate", h.plan.difference(h.strips(.9)), H - .35, 15.8)
h.save()
