from block import *

B, K, IN, S = "brick", "brick:dark", "stucco:in", "slate:lead"
D = "sash:dark"
h = Block("137", BASE | {B: (0x6f6152, 0, .9), K: (0x4c4038, 0, .9), IN: (0xc8a878, 0, .8), D: (0x2b2a29, .2, .5), S: (0x70737a, .1, .7),
                         "wood": (0x6e4428, 0, .7), "lamp": (0xffc060, 0, .4)},
          [(245, 530, 1035, 320)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(928)
h.body(B, head, inner=IN, floor="wood")
bays = [s.box(X(308), Y(y1), X(470), Y(y0)) for y0, y1 in ((463, 563), (585, 684), (707, 804), (830, 926))]
eaves = Y(420)
h.face(B, head, eaves, bays)
for w in bays:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 8, 1, -.35, None, D)
    f.box(D, x0, x1, y1 - .48, y1, -.35, -.06, (4,))
    f.relief("stone", w.buffer(.07, join_style="mitre").difference(w), .012, .012, "none")
    f.box(D, x0, x1, y0 + 1.05, y0 + 1.12, -.04, .04, (3, 5))
    f.box(D, x0, x1, y0 + .06, y0 + .12, -.03, .03, (3, 5))
    for k in range(17):
        c = x0 + (k + .5) * (x1 - x0) / 17
        f.box(D, c - .018, c + .018, y0, y0 + 1.05, -.005, .02, (0, 1, 3, 4, 5))
for px, py in ((297, 490), (290, 607), (283, 727), (277, 845)):
    f.box(D, X(px), X(px) + .07, Y(py), Y(py) + .22, 0, .12)
f.box(D, 0, W, eaves - .08, eaves + .12, -.3, .1)
# The grey mansard storey with one window.
gw = s.box(X(374), Y(413), X(447), Y(366))
f.relief(S, s.box(0, eaves, W, H).difference(gw), -.25, -.25, "none")
f.relief(S, s.box(0, eaves, W, H), -.6, -.25, "all", False)
h.win(gw, S, 4, 1, -.4, None, D)
f.box(D, gw.bounds[0] - .05, gw.bounds[2] + .05, gw.bounds[3] - .25, gw.bounds[3], -.4, -.2, (4,))
for px in (440, 500):
    f.box(D, X(px), X(px) + .03, eaves, H, -.25, -.22, (0, 4))
f.box(D, 0, W, H - .06, H + .06, -.6, -.2)
# Ground floor in dark brick, with glazed doors under a louvre.
op = s.box(X(292), .08, X(455), Y(952) + .25)
h.face(K, DEEP, head, [op], .02)
x0, y0, x1, y1 = op.bounds
h.win(s.box(x0, y0, x1, y1 - .35), K, 5, 1, -.25, None, D, False, "clear")
f.box(D, x0, x1, y1 - .35, y1, -.25, -.1, (4,))
for k in range(4):
    f.box(S, x0, x1, y1 - .32 + k * .08, y1 - .29 + k * .08, -.1, -.08, (3, 4, 5))
f.box(D, x0, x0 + .07, .08, y1 - .35, -.2, .12, (0, 4))
f.box("sash", X(269), X(283), Y(948), Y(938), 0, .1)
h.counter(1.4, W - 1.4, "wood", D)
h.goods(1.2, W - 1.2, (1.5, 2.0), ("sash", "wood", "stone"), 6)
h.lights(1.0, W - 1.0, 2.5, -.9, 3)
h.save()
