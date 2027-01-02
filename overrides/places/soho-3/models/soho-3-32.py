from q_h2 import *

B, R, C = "brick", "brick:red", "stone"
h = Block("32", BASE | {B: (0x855445, 0, .9), R: (0x8e4434, 0, .9), C: (0xd4cebe, 0, .85), "sash:green": (0x17251f, 0, .45),
                        "sash:yellow": (0xd8cc6e, 0, .6), "wood": (0x8a6038, 0, .7), "stucco:in": (0xd8b888, 0, .9),
                        "lamp": (0xffc060, 0, .4)},
          [(35, 665, 900, -120)])
G, Yl, IN_ = "sash:green", "sash:yellow", "stucco:in"
H = h.H
head_ = 4.2
h.body(B, head_, inner=IN_, floor="wood")
f, X, Y, W = h.f, h.X, h.Y, h.W
cols = [(50, 106), (173, 233), (298, 359), (423, 486), (550, 611)]
rows = [(-40, 55), (148, 230), (315, 415), (498, 603)]
ws = [seg(h, a, b, y0, y1, .12) for y0, y1 in rows for a, b in cols]
h.face(B, head_, H, [])
for w in ws:
    win(h, w, B, 1, 2, d=.005, sill=C)
    head(h, R, w, .3, .14, R, rise=.12)
for y in (90, 268, 452):
    f.box(R, 0, W, Y(y) - .06, Y(y) + .14, 0, .06, (4,))
f.cornice(R, 0, W, H - .65, H - .25, .14, ends=False)
h.parapet(B, H, C)

# shops: dark on the left, yellow on the right
g = lambda a, b, y0, y1: s.box(X(a), y0, X(b), Y(y1))
dark = [g(36, 72, .02, 705), g(95, 232, .55, 695), g(250, 310, .02, 750)]
yel = [g(348, 408, .02, 697), g(425, 562, .65, 695), g(586, 645, .02, 697)]
mid = X(326)
h.face(G, DEEP, head_, dark + [s.box(mid, DEEP, W, 9)], .02) if False else None
left = s.box(0, DEEP, mid, head_)
for name, clip, holes in ((G, left, dark), (Yl, s.box(mid, DEEP, W, head_), yel)):
    f.relief(name, clip.difference(s.union_all(holes)), .02, .02, "none")
    f.relief(name, clip, -.43, .02, "all", False)
door(h, 36, 72, 705, G, G)
shop(h, dark[1], G, G, 3, True)
door(h, 250, 310, 750, G, G, light=0, glazed=True)
door(h, 348, 408, 697, Yl, Yl, glazed=True)
shop(h, yel[1], Yl, Yl, 4, True)
door(h, 586, 645, 697, Yl, G, glazed=True)
for a, b, name in ((72, 92, G), (234, 248, G), (312, 326, G), (326, 345, Yl), (408, 423, Yl), (565, 584, Yl), (647, 665, Yl)):
    f.box(name, X(a), min(X(b), W), 0, Y(682), .02, .11, (0, 4))
bx = board(h, G, 35, 326, 637, 680)
words(h, "KIRA KIRA", (X(180), X(310), bx[2], bx[3]), "sash", .28, 0)
board(h, Yl, 326, 665, 637, 680)
f.cornice(G, 0, mid, Y(637), Y(620), .14, ends=False)
f.cornice(Yl, mid, W, Y(637), Y(620), .14, ends=False)
for c in (X(415), X(575)):
    h.lamp(c / h.kx + h.left, 730)
h.cafe(X(460), -.8)
h.counter(X(430), X(550), "stone", "wood", -2.0)
h.goods(X(100), X(230), (1.5,), ("sash", "wood"), 5)
h.lights(X(340), X(640), 2.7, -.9, 3)
h.save()
