from mine_h1 import *

B, R, D = "brick", "brick:red", "sash:navy"
h = Block("02", MATS | {B: (0x5c5040, 0, .9), R: (0x8a4636, 0, .9), D: (0x1f2a44, 0, .6), "green": (0x4c6b34, 0, .8)},
          [(130, 412, 749, 65)], 12.7)
f, X, Y, W = view(h)
H, head = 12.7, 3.0
h.body(B, head, inner=IN, floor="wood")
ups = [h.rect(a, b, t, u) for t, u, cols in ((148, 202, ((192, 241), (300, 350))), (258, 340, ((193, 242), (303, 353))), (424, 506, ((193, 243), (303, 353))))
       for a, b in cols]
h.face(B, head, H, ups)
for w in ups:
    h.win(w, B, 2, 2, -.14, "stone")
for w in ups[2:]:
    f.box(R, w.bounds[0] - .06, w.bounds[2] + .06, w.bounds[3], w.bounds[3] + .28, 0, .02, (4,))
for w in ups[4:]:
    f.box("wood", w.bounds[0], w.bounds[2], w.bounds[1], w.bounds[1] + .14, 0, .14, (4,))
    for k in range(3):
        f.bump("green", w.bounds[0] + .2 + k * .3, w.bounds[1] + .2, .16, .07, .07, 5)
h.parapet(B, H)
door = s.box(X(240), .22, X(292), 2.5)
shop = [s.box(X(170), .8, X(230), 2.55), s.box(X(302), .8, X(368), 2.55)]
h.face(D, DEEP, head, [door, *shop])
h.door(door, D, D, .3, -.3, True, D)
for w in shop:
    h.shopwin(w, D, 2, D)
    x0, _, x1, _ = w.bounds
    h.sign("SUVLAKI", x0 + .05, x1 - .05, 1.75, 2.0, -.15, "stone", .18)
for a in (134, 372):
    for k in range(6):
        f.box("stone", X(a + 5), X(a + 30), .5 + k * .3, .54 + k * .3, 0, .012, (0, 1, 3, 4, 5))
f.box("stone", X(240), X(294), -.1, .22, -.3, .1)
f.box(D, 0, W, 3.35, Y(522), 0, .08)
f.cornice(D, 0, W, Y(532), Y(522), .14, ends=False)
h.awning("iron:awning" if False else "slate", X(134), X(412), 3.35, 2.75, .65, .2)
f.beam("iron", (W - .1, 3.4), (W - .1, H), .08, .08, .06)
for a in (362,):
    f.beam("iron", (X(a), 3.9), (X(a - 6), H - .3), .025, .025, .03)
inside(h, .4, W - .4, 2, True)
h.save()
