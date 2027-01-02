from block import *
import cheap_h3 as cheap
B, P, IN = "brick", "stucco", "stucco:in"
H = 17.4
h = Block("52", BASE | {B: (0x52443a, 0, .9), P: (0xd8cc9c, 0, .85), IN: (0xcfc4ac, 0, .8), "brick:dark": (0x3c312b, 0, .9), "stucco:white": (0xd8d6ce, 0, .8)},
          [(155, 700, 958, 960 - 50 * H * 1), (195, 607, 975, 975 - 50 * H)], H)
T = "stucco:white"
head = 3.4
h.body(B, head, inner=IN, cap=4)
# Carlisle Street, the side wall.
f, X, Y, W = h.use(0).f, h.X, h.Y, h.W
h.y0 = 955; h.ky = 1 / 50
top = h.wins([(209, 256), (323, 371)], 318, 374)
mid = h.wins([(210, 257), (323, 370)], 432, 512)
low = h.wins([(213, 258), (324, 368)], 590, 695)
blind = h.wins([(468, 517), (589, 638)], 420, 500) + h.wins([(466, 512), (584, 634)], 590, 688)
gr = h.wins([(218, 258), (324, 365), (431, 472)], 778, 872)
niche = h.rect(578, 625, 773, 868)
cellar = h.wins([(224, 256), (326, 360)], 910, 955)
cream = Y(692)
h.face(B, cream, H, top + mid + low + blind)
h.face(P, DEEP, cream, gr + [niche], .03)
for w in top + mid + low:
    h.win(w, B, 2, 2, -.12, "stone")
    f.box(T, w.bounds[0] - .04, w.bounds[2] + .04, w.bounds[3], w.bounds[3] + .08, 0, .03, (4,))
for w in low:
    h.lintel(T, w, .24, .1, .14)
for w in blind:
    f.relief("brick:dark", w, .008, .008, "none")
    x0, _, x1, y1 = w.bounds
    f.box("brick:dark", x0 - .05, x1 + .05, y1, y1 + .2, 0, .012, (4,))
for w in gr:
    h.win(w, P, 2, 3, -.14, "stone")
f.reveal(P, niche, -.1, .03); f.relief(P, niche, -.1, -.1, "none")
for w in cellar:
    f.relief("iron", w, .04, .04, "none")
for k in range(1, 5):
    y = k * cream / 5
    f.relief(P, s.box(0, y, W, y + .07).difference(s.union_all(gr + [niche] + cellar).buffer(.05)), .055, .055, "none")
f.box(P, 0, W, cream - .08, cream + .06, 0, .1)
f.box("iron", X(636), X(684), Y(762), Y(742), .04, .08)
None and h.sign("CARLISLE ST", X(638), X(682), Y(759), Y(746) + .02, .08, "sash", .14)
f.railing("iron", X(170), W - .1, 0, 1.2, .12, .8)
# The tall gable on the right of the side wall.
xg = X(415)
f.relief(B, s.Polygon([(xg, H - .3), (W, H - .3), (W, 18.9), (W - .6, 20.4), (xg + .8, 20.2)]), -.45, 0)
f.box("stone", 0, xg, H, H + .08, -.4, .05)
# Dean Street, the front.
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
h.y0 = 975; h.ky = 1 / 50
gap = lambda a: a
top = h.wins([(380, 443), (510, 574)], 188, 250)
mid = h.wins([(385, 447), (515, 580)], 322, 415)
low = h.wins([(392, 452), (524, 590)], 525, 645) + h.wins([(262, 318)], 525, 645)
gr = h.wins([(401, 456), (262, 318)], 760, 876)
door = s.box(X(527), .3, X(598), Y(770))
fan = h.rect(525, 580, 703, 738)
h.face(B, Y(660), H, top + mid + low + h.wins([(262, 318)], 188, 250) + h.wins([(262, 318)], 322, 415))
h.face(P, DEEP, Y(660), gr + [door, fan], .03)
for w in top + mid + h.wins([(262, 318)], 188, 250) + h.wins([(262, 318)], 322, 415):
    h.win(w, B, 3, 2, -.12, "stone")
    f.box(T, w.bounds[0] - .06, w.bounds[2] + .06, w.bounds[3], w.bounds[3] + .12, 0, .04, (4,))
for i, w in enumerate(low):
    h.win(w, B, 3, 4, -.14, "stone")
    f.surround(T, w, .18, 0, .06, False)
    x0, _, x1, y1 = w.bounds
    if i == 0:
        f.pediment(T, x0 - .32, x1 + .32, y1 + .42, .5, 0, .13)
    else:
        f.box(T, x0 - .34, x1 + .34, y1 + .35, y1 + .55, 0, .14, (4,))
for w in gr:
    h.win(w, P, 2, 3, -.14, "stone")
h.win(fan, P, 3, 1, -.12, None, "iron", False)
h.door(door, P, "iron", .5, -.4, False, T)
for k in range(1, 5):
    y = k * Y(660) / 5
    f.relief(P, s.box(0, y, W, y + .07).difference(s.union_all(gr + [door, fan]).buffer(.4)), .055, .055, "none")
f.box(P, 0, W, Y(660) - .08, Y(660) + .06, 0, .1)
for a in (508, 607):
    f.lathe(T, X(a), .03, [(.14, .3), (.11, Y(775))], 5)
f.pediment(T, X(492), X(625), Y(760), .6, 0, .15)
f.box(T, 0, W, Y(300), Y(278), 0, .08)
f.cornice(T, 0, W, Y(282), Y(250) + .1, .15, ends=False)
for k in range(6):
    f.box(T, 0, .45, .2 + k * .84, .75 + k * .84, .03, .07, (4,))
f.railing("iron", .1, X(500), 0, 1.25, .12, .8)
f.box("iron", W - .2, W - .08, .1, H - .5, .03, .11)
h.parapet(B, H)
h.chimneys(B, H)
h.save()
