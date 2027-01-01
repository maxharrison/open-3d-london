from mine_h4 import *

B, IN, P, D = "brick", "stucco:in", "stucco:pink", "wood:dark"
h = Block("87", BASE | {B: (0x82694a, 0, .9), IN: (0xe8d8b0, 0, .8), P: (0xd9a9bd, 0, .8), D: (0x3e2a1e, 0, .6), "wood": (0x8a6038, 0, .7),
                        "gold": (0xe0cc90, .2, .5), "red": (0x9a3028, 0, .6), "green": (0x3f6b35, 0, .8), "lamp": (0xffd890, 0, .4)},
          [(163, 428, 697, 48)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(503)
h.body(B, head, inner=IN, floor="wood")
rows = [rects(h, [(206, 257), (322, 376)], a, b) for a, b in ((107, 178), (240, 322), (384, 488))]
h.face(B, head, H, sum(rows, []))
for k, row in enumerate(rows):
    for w in row:
        h.win(w, B, 2, 2, -.14, P)
        trim(f, P, w, .24)
        x0, y0, x1, y1 = w.bounds
        if k:
            f.box(P, x0 - .3, x1 + .3, y1 + .34, y1 + .44, 0, .13, (4,))
            f.box(P, x0 - .24, x1 + .24, y1 + .24, y1 + .34, 0, .08, (4,))
        for c in (x0 - .2, x1 + .2):
            if k:
                f.box(P, c - .05, c + .05, y1, y1 + .24, .05, .1, (4,))
            f.box(P, c - .05, c + .05, y0 - .22, y0 - .06, 0, .07, (4,))
h.pots(rows[2][1].bounds[0], rows[2][1].bounds[2], rows[2][1].bounds[1], 2, .03, "green", "sash")
f.box(P, 0, W, Y(84), Y(70), 0, .08, (4,))
f.cornice(P, 0, W, Y(70), H, .24, ends=False)
h.parapet(B, H, P)
ld = s.box(X(178), .05, X(240), Y(575))
win = s.box(X(251), Y(640), X(343), Y(575))
rd = s.box(X(350), .05, X(399), Y(550))
h.face(D, DEEP, head, [ld, win, rd])
h.door(ld, D, D, 0, -.25, True, D, "gold")
h.shopwin(win, D, 3, D)
h.door(rd, D, D, .4, -.35, True, D, "gold")
f.box(D, 0, W, Y(533), Y(508), 0, .09, (4,))
h.sign("JAPANESE KNIFE COMPANY", X(180), X(415), Y(530), Y(511), .098, "gold", .18)
f.box("wood", 0, W, Y(508), head, 0, .12, (4,))
for k in range(4):
    f.box("wood", X(175), X(345), Y(547 + k * 7), Y(544 + k * 7), 0, .025, (0, 1, 3, 4, 5))
for k, y in enumerate((win.bounds[1] + .02, win.bounds[1] + .4, win.bounds[1] + .78)):
    f.box("wood", win.bounds[0], win.bounds[2], y, y + .03, -.5, -.2)
    for i in range(4):
        c = win.bounds[0] + .12 + i * .5
        f.box(("sash", "gold", "red")[(i + k) % 3], c - .08, c + .08, y + .05, y + .13, -.36, -.3, (0, 3, 4, 5))
for px in (262, 300):
    f.box("stone", X(px), X(px + 30), .15, .7, 0, .05, (4,))
shop(h, (.5, 4.8), ("wood", "sash", "iron"))
h.counter(1.6, 3.4, "wood", D)
f.beam("iron", (X(166), Y(500)), (X(166), Y(100)), .08, .08, .06)
h.save()
