from mine_h4 import *

B, IN, N = "brick", "stucco:in", "sash:navy"
h = Block("77", BASE | {B: (0x6e3f33, 0, .9), IN: (0xd8c8a8, 0, .8), N: (0x202d4c, 0, .5), "wood": (0x7a5434, 0, .7),
                        "green": (0x3f6b35, 0, .8), "red": (0x8c2c28, 0, .6), "gold": (0xd0a030, .3, .4), "lamp": (0xffd080, 0, .4)},
          [(190, 413, 712, 238)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(568)
h.body(B, head, inner=IN, floor="wood")
rows = [rects(h, [(232, 282), (319, 369)], a, b) for a, b in ((286, 336), (377, 450), (490, 567))]
wins = sum(rows, [])
h.face(B, head, H, wins)
for w in wins:
    h.win(w, B, 1, 2)
    trim(f, "sash", w, .1)
    x0, y0, x1, y1 = w.bounds
    f.box(B, x0 - .14, x1 + .14, y1 + .1, y1 + .24, 0, .025, (4,))
for w in rows[0] + rows[1]:
    x0, y0, x1, _ = w.bounds
    h.pots(x0, x1, y0, 2, .05, "green", "wood")
for px, py in ((214, 370), (386, 368), (214, 485), (386, 482)):
    f.box("iron", X(px) - .09, X(px) + .09, Y(py) - .09, Y(py) + .09, 0, .04, (4,))
h.parapet(B, H, "iron")
door = s.box(X(202), .05, X(247), Y(610))
win = s.box(X(251), Y(686), X(354), Y(615))
d2 = s.box(X(359), .05, X(397), Y(610))
h.face(N, DEEP, head, [door, win, d2])
f.box(N, 0, W, Y(605), head, 0, .08, (4,))
f.cornice(N, 0, W, head - .06, head + .06, .14, ends=False)
h.pots(.1, W - .1, head + .02, 6,  .06, "green", "wood")
h.door(door, N, N, .35, -.35, True, N, "gold")
h.shopwin(win, N, 4)
for k in (1, 2):
    y = win.bounds[1] + k * (win.bounds[3] - win.bounds[1]) / 3
    f.box("wood", win.bounds[0], win.bounds[2], y, y + .03, -.5, -.2)
    for i in range(6):
        c = win.bounds[0] + .2 + i * .42
        f.box(("gold", "red", "wood")[(i + k) % 3], c - .05, c + .05, y + .03, y + .32, -.4, -.3, (0, 3, 4, 5))
h.door(d2, N, N, .4, -.14, False, N, "gold")
for k in range(1, 4):
    f.box(N, win.bounds[0], win.bounds[2], k * .18, k * .18 + .05, 0, .05, (4,))
for a, b in ((190, 200), (398, 413)):
    f.box(N, X(a), min(X(b), W), 0, Y(605), 0, .07, (4,))
for px in (296,):
    h.lamp(px, 597)
f.box("iron", X(292), X(315), .5, .9, .06, .14)
h.counter(1.0, 4.4, "wood", N)
shop(h, (.8, 5.2), ("gold", "red", "wood", "green"))
h.cafe(1.4, -1.0)
h.chimneys(B, H)
h.save()
