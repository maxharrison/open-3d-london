from extra_r6 import *

B, P, G, D = "brick", "stucco", "stucco:green", "sash:dark"
h = Big("212", BASE | {B: (0x6a5a4a, 0, .9), P: (0xe4e3de, 0, .8), G: (0x7fb0a4, 0, .7), D: (0x23272a, 0, .5), "in": (0xd8d4cc, 0, .8),
                       "wood": (0x7c5a3c, 0, .7), "glass:grey": (0x5d6468, .2, .3), "lamp": (0xffe2a8, 0, .4)}, [(165, 822, 990, .0243)], 18.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, 18.0
head = Y(834)
h.keep = ("lamp",)
h.mass(B, head, [(-1, 3, H - .3), (3, 11, 20.4), (11, 14, 14.6), (14, 60, 5.0)], floor="wood")
# The grid of glass in its white frame.
grid = h.rect(240, 750, 342, 748)
h.face(B, Y(765), H, [grid])
h.face(P, head, Y(765), [])
f.reveal(P, grid, -.28, 0)
h.flat("glass", grid, -.28)
x0, h0, x1, h1 = grid.bounds
for a, b in ((425, 482), (588, 642)):
    h.flat("glass:grey", h.rect(240, 750, a, b), -.27)
for y in (346, 388, 425, 452, 482, 512, 538, 588, 615, 642, 677, 712, 745):
    t = .09 if y in (346, 425, 482, 588, 642) else .045
    f.box(D, x0, x1, Y(y) - t / 2, Y(y) + t / 2, -.28, -.2, (3, 4, 5))
for k in range(1, 7):
    c = x0 + (x1 - x0) * k / 7
    f.box(P, c - .09, c + .09, h0, h1, -.28, .06, (0, 1, 4))
frame = h.rect(224, 768, 312, 764)
f.relief(P, frame.difference(grid), 0, .12)
f.box(P, 0, W, Y(768), Y(752), 0, .2, (4,))
f.box(P, 0, X(186), 0, H - .3, 0, .1, (0, 4))
f.box(P, X(810), W, 0, Y(752), 0, .1, (0, 4))
f.box(G, X(203), X(808), Y(828), Y(770), 0, .06, (4,))
f.box(P, 0, W, Y(836), Y(828), 0, .2, (4,))
f.box(P, 0, W, H, H + .1, -.5, .08)
h.step(2.88)
h.f.box(P, .1, W - .1, 20.4, 20.48, -.3, .06)
f = h.use(0).f
# Two dark shops and the white door of the offices between them.
m0, m1 = X(422), X(580)
win1, door1 = s.box(X(228), .3, X(372), Y(882)), s.box(X(378), .05, X(417), Y(882))
off = s.box(X(446), .05, X(556), Y(872))
win2, door2, win3 = s.box(X(584), .75, X(696), Y(868)), s.box(X(701), .05, X(742), Y(868)), s.box(X(747), .75, X(788), Y(868))
h.face(D, DEEP, head, [win1, door1], s0=X(200), s1=m0)
h.face(P, DEEP, head, [], s1=X(200))
h.face(P, DEEP, head, [off], s0=m0, s1=m1)
h.face(D, DEEP, head, [win2, door2, win3], s0=m1, s1=X(794))
h.face(P, DEEP, head, [], s0=X(794))
h.mwin(win1, D, (.5,), (), D, .05, .04, -.15, glass="clear")
for w in (win2, win3):
    h.mwin(w, D, (), (), D, .05, .04, -.15, glass="clear")
    f.box(G, w.bounds[0], w.bounds[2], .1, .7, 0, .04, (4,))
for w in (door1, door2):
    h.door(w, D, D, .35, -.2, True, D)
f.reveal(P, off, -.28, 0)
xm = (X(446) + X(556)) / 2
for a, b in ((X(446), xm), (xm, X(556))):
    h.door(s.box(a, .05, b, 2.5), D, D, 0, -.26, True, D)
h.flat("clear", s.box(X(446), 2.5, X(556), Y(872)), -.26)
f.box(D, X(204), m0, Y(878), Y(838), 0, .1, (4,))
f.box(D, m1, X(794), Y(864), Y(838), 0, .1, (4,))
h.sign("HEADMASTERS", X(226), X(400), Y(870), Y(848), .1, P, .15)
h.sign("NOLAND HOUSE", X(450), X(552), Y(860), Y(844), .01, D, .15)
f.box(D, m0, X(442), 0, .6, 0, .05, (0, 4))
f.box(D, X(560), m1, 0, .6, 0, .05, (0, 4))
# Inside: a hairdresser on the left, clothes on the right.
f.box(D, 1.3, 5.0, .04, .5, -2.3, -2.0, (0, 4))
for k in range(4):
    c = 1.7 + k * .9
    f.box("lamp", c - .3, c - .26, .9, 2.3, -2.42, -2.38, (4,))
    f.box("glass", c - .24, c + .24, .9, 2.3, -2.42, -2.38, (4,))
    f.box("iron", c - .22, c + .22, .45, .55, -1.5, -1.05, (0,))
    f.box("iron", c - .22, c + .22, .55, 1.0, -1.12, -1.05, (0,))
h.goods(X(584), X(788), (1.2, 1.8), ("wood", "sash", G, "iron"), 9)
for a in (625, 670, 768):
    f.lathe("sash", X(a), -.7, [(.2, .8), (.13, 1.3), (.22, 1.75), (.05, 1.95)], 6)
h.lights(X(230), X(415), 2.65, -1.0, 4)
h.lights(X(590), X(785), 2.95, -.5, 6)
h.save()
