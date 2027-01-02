from shared_h5 import *
B, P = "brick", "stucco:black"
h = Block("96", BASE | {B: (0x8e7a54, 0, .9), P: (0x1a1a1c, 0, .45), "brick:dark": (0x6c5a40, 0, .9), "in": (0xd8c4a0, 0, .85),
                        "green": (0x405c2e, 0, .8), "brick:red": (0xa81e28, 0, .6), "wood": (0x7a5a38, 0, .7)}, [(147, 375, 727, 220)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
sh = Y(562)
h.body(B, Y(607) + .05, inner="in")
cols = ((201, 240), (286, 325))
wins = [R(h, a, b, y0, y1) for y0, y1 in ((271, 320), (369, 437), (481, 545)) for a, b in cols]
upper(h, B, sh, wins, 3, 2)
for w in wins:
    flat_arch(h, "brick:dark", w, .26, .08)
    x0, y0, x1, y1 = w.bounds
    for a in (x0 - .07, x1):
        f.relief("sash", s.box(a, y0, a + .07, y1), .015, .015, "none")
h.parapet(B, H)
f.box("slate", 0, W, H + .07, H + .18, -.5, -.05, (0,))
for a in np.linspace(.3, 2.0, 4):
    f.box("iron", a - .025, a + .025, H, H + 1.3, -.6, -.55, (0,))
f.box("iron", .3, 2.0, H + 1.27, H + 1.32, -.6, -.55)
g = lambda a, b, n=1: (R(h, a, b, 612, 705), n)
doors = [(s.box(X(171), .05, X(202), Y(610)), P, .45, False), (s.box(X(219), .06, X(255), Y(630)), P, .0, True)]
shopfront(h, P, sh, [g(260, 350), (R(h, 219, 255, 611, 628), 1)], doors, P, (Y(607), sh), P)
for a, b in ((147, 168), (205, 216), (355, 375)):
    pier(h, P, X(a), X(b), Y(607))
f.box("brick:red", X(232), X(338), Y(602), Y(566), .1, .12, (4,))
h.sign("CAMPER", X(237), X(333), Y(597), Y(571), .12, "sash", .22)
f.box("brick:red", X(357), X(372), Y(592), Y(575), .1, .24)
for a, b in ((180, 250), (280, 350)):
    plants(h, X(a), X(b), Y(561), 3, True, .36)
f.box("iron", X(259), X(271), Y(545), Y(524), 0, .1)
f.beam("iron", (X(352), Y(505)), (W - .02, Y(460)), .05, .05, .1)
for a in (285, 310, 335):
    f.box("sash", X(a) - .12, X(a) + .12, .55, .68, -.6, -.35, (0,))
    f.box("brick:red", X(a) - .09, X(a) + .09, .68, .8, -.55, -.4, (0,))
h.goods(.4, 4.0, (1.0, 1.6), ("wood", "sash", "brick:red"), 6, -2.35, .12)
h.table(3.1, -1.3)
h.lights(.4, 4.0, 2.45, -.8, 3, "sash")
h.save()
