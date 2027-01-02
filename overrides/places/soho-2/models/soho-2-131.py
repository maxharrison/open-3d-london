from block import *

B, R, IN, N = "brick", "brick:red", "stucco:in", "sash:navy"
D = "sash:dark"
h = Block("131", BASE | {B: (0x796148, 0, .9), R: (0x8c4a38, 0, .9), IN: (0xd8c098, 0, .8), D: (0x17191c, 0, .5), N: (0x1d2c52, 0, .7),
                         "wood": (0x8a6238, 0, .7), "sash:blue": (0x2a62b0, 0, .5), "lamp": (0xffc060, 0, .4), "stucco": (0xd8d6ce, 0, .85)},
          [(168, 368, 742, 293)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(635)
h.body(B, head, inner=IN, floor="wood")
rows = ((322, 378), (408, 481), (527, 600))
wins = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in ((188, 224), (251, 290), (318, 360))]
h.face(B, head, H, wins)
for k, w in enumerate(wins):
    h.win(w, B, 3, 2 if k < 3 else 4, -.12, D)
    if k >= 3:
        x0, _, x1, y1 = w.bounds
        f.box(R, x0 - .12, x1 + .12, y1, y1 + .3, 0, .012, (4,))
h.parapet(B, H, D)
f.relief("sash:blue", s.Point(X(236), Y(562)).buffer(.23, quad_segs=3), .02, .04)
# The dark shop front of the tailor.
door1 = s.box(X(178), .08, X(212), Y(645))
win = s.box(X(220), Y(716), X(308), Y(645))
door2 = s.box(X(318), .08, X(350), Y(645))
h.face(D, DEEP, head, [door1, win, door2], .03)
h.door(door1, D, D, .45, -.2, True, D)
h.door(door2, D, D, .45, -.2, True, D)
h.shopwin(win, D, 6, D, 3)
for a in (170, 214, 310, 354):
    f.box(D, X(a), X(a + 7), 0, Y(635), .03, .1, (0, 4))
f.cornice(D, .02, W - .02, Y(638), Y(612), .15, ends=False)
f.box("stucco", 0, .14, 0, Y(612), .03, .07, (0, 4))
f.box("stucco", W - .14, W, 0, Y(612), .03, .07, (0, 4))
f.box("stucco", 0, W, Y(612), Y(605), 0, .08, (4,))
h.awning(N, .15, W - .15, Y(636), Y(660), .85, .2)
f.box(D, -.0, .06, Y(660), Y(622), .1, .55)
h.goods(X(222), X(306), (.9, 1.5, 2.1), ("sash", "wood", "stone"), 5)
h.counter(X(228), X(300), "wood", D, -1.5)
h.lights(X(220), X(308), 2.55, -.8, 3)
h.chimneys(B, H)
h.save()
