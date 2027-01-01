from block import *

P, R, N = "stucco", "sash:red", "sash:navy"
h = Block("34", BASE | {P: (0xdcdad2, 0, .85), R: (0x9a2a24, 0, .6), N: (0x1f2748, 0, .8), "brick": (0x884f3c, 0, .9),
                        "gold": (0xd8b262, .3, .4), "wood": (0x7a5434, 0, .7)}, [(143, 322, 700, 268)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 2.9
h.body(P, head, floor="wood")
wins = [h.rect(a, b, y0, y1) for y0, y1 in ((332, 384), (434, 497)) for a, b in ((176, 210), (250, 283))]
h.face(P, Y(515), H, wins)
for w in wins:
    h.win(w, P, 3, 4, -.14, P)
    f.surround(P, w, .09, 0, .04, False)
h.band(P, 410, .14, .08)
h.parapet(P, H)
door, shop = h.rect(150, 177, 578, 699), h.rect(190, 316, 570, 682)
h.face(R, DEEP, Y(515), [door, shop], .02)
h.door(door, R, "iron", .5, -.25, True, R)
h.shopwin(shop, R, 4, R)
f.box(R, 0, W, Y(547), Y(515), .02, .11, (4,))
h.sign("ROSA'S THAI", X(178), X(303), Y(540), Y(522), .12, "gold", .16)
f.box("gold", 0, W, Y(517), Y(515), .1, .14, (4,))
h.awning(N, X(172), W - .02, Y(550), Y(576), .9)
f.box("iron", X(318), X(324), .2, H - .2, 0, .08)
f.beam("iron", (W - .2, 4.6), (W - .2, 4.2), .04, .04, .1)
f.box(R, W - .22, W - .14, 3.6, 4.4, .02, .15)
for c in (X(220), X(285)):
    h.cafe(c, -.8)
    h.cafe(c - .2, -1.7)
h.goods(.6, W - .6, (1.6, 2.1), ("sash", R, "gold", "wood"), 6)
h.lights(.4, W - .4, 2.4, -.8, 3, "sash")
h.chimneys("brick", H)
h.keep = ("sash:red", "sash:navy", "gold")
h.save()
