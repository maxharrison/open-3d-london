from util_h1 import *

B, L, K = "brick", "sash:blue", "sash:dark"
h = Block("29", BASE | {B: (0x625040, 0, .9), L: (0x63aede, 0, .6), K: (0x1b1c1f, 0, .6), "iron:shut": (0x34363a, .3, .6), "brick:dark": (0x4e4034, 0, .9)},
          [(92, 415, 755, 78)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(598)
h.body(B, head)
xs = [(173, 225), (297, 349)]
ups = h.wins(xs, 138, 212) + h.wins(xs, 273, 372) + h.wins(xs, 437, 535)
h.face(B, head, H, ups)
for w in ups:
    h.win(w, "sash", 3, 4, -.18, "stone")
    x0, _, x1, y1 = w.bounds
    flatarch(h, w, "brick:dark")
for py in (158, 312, 445):
    f.relief("sash", s.Point(X(262), Y(py)).buffer(.17, quad_segs=2), 0, .04)
h.parapet(B, H)
f.railing("iron", 0, W, H + .07, H + .55, -.1, .45)
f.box(L, 0, W, Y(597), Y(550), 0, .09)
f.box("iron", 0, W, Y(550), Y(543), 0, .13)
h.sign("SOHO DRY CLEANER", X(115), X(392), Y(586), Y(564), .11, "iron", .2)
door = s.box(X(122), .05, X(165), Y(605))
shut = s.box(X(181), .05, X(395), Y(618))
h.face(K, DEEP, head, [door, shut], .02)
h.door(door, K, K, .5, -.4, False, K)
shutter(h, shut)
f.box(K, X(178), X(400), Y(617), Y(598), .02, .08)
h.sign("THE LAUNDRY ROOM", X(185), X(392), Y(617), Y(599), .1, "sash", .12)
for a, b in ((92, 118), (168, 181), (396, 415)):
    f.box(L, X(a), X(b), 0, Y(598), .02, .09)
h.save()
