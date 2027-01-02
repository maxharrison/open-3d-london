from block import *

B, K, IN = "brick", "brick:paint", "stucco:in"
D, G = "sash:dark", "sash:green"
h = Block("139", BASE | {B: (0x6e624e, 0, .9), K: (0x35383b, 0, .85), IN: (0xd0b890, 0, .8), D: (0x1b1d1f, 0, .5), G: (0x1f302c, 0, .6),
                         "stone:buff": (0xa8987a, 0, .8), "wood": (0x7a5434, 0, .7), "lamp": (0xffc060, 0, .4)},
          [(322, 565, 625, 192)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(390)
h.body(B, head, inner=IN, floor="wood")
door = s.box(X(372), .1, X(463), Y(458))
win = s.box(X(500), Y(566), X(558), Y(425))
h.face(K, DEEP, Y(318), [door, win], .03)
up = [h.rect(348, 424, 266, 313), h.rect(450, 524, 258, 307)]
h.face(B, Y(318), H, up)
for w in up:
    h.win(w, B, 5, 3, -.14, None, D)
    h.lintel("stone:buff", w, .28, .03, .1)
h.door(door, K, G, 0, -.22, False, G)
x0, y0, x1, y1 = door.bounds
pane = s.box(x0 + .14, y0 + 1.05, x1 - .14, y1 - .14)
f.relief("glass", pane, -.15, -.15, "none")
for k in (1, 2):
    c = x0 + .14 + k * (x1 - x0 - .28) / 3
    f.box(G, c - .02, c + .02, y0 + 1.05, y1 - .14, -.15, -.13, (0, 1, 4))
for k in (1, 2):
    y = y0 + 1.05 + k * (y1 - .14 - y0 - 1.05) / 3
    f.box(G, x0 + .14, x1 - .14, y - .02, y + .02, -.15, -.13, (3, 4, 5))
f.box("stone", x0 + .35, x1 - .35, .95, 1.05, -.16, -.13)
h.shopwin(win, K, 2, D, 3)
f.box("stone", win.bounds[0] - .06, win.bounds[2] + .06, win.bounds[1] - .1, win.bounds[1], -.05, .1)
f.box(D, 0, W, Y(325), Y(312), 0, .09)
f.box("stone:buff", 0, W, H - .05, H + .08, -.5, .05)
f.box(K, 0, .2, 0, Y(285), .03, .1, (0, 4))
f.beam("iron", (X(345), Y(385)), (X(345) + .02, Y(362)), .05, .05, .15)
f.box(D, X(340), X(356), Y(392), Y(362), .03, .12)
f.box(D, X(480), W - .03, Y(412), Y(392), .03, .06)
h.goods(X(470), W - .3, (.9, 1.5), ("sash", "wood", "stone"), 5)
h.counter(1.0, 3.2, "wood", D, -1.7)
h.cafe(W - 1.5, -.8)
h.lights(1.0, W - .5, 2.5, -.9, 4)
h.save()
