from shared_h5 import *
B, P = "brick", "stucco:pale"
h = Block("90", BASE | {"wood": (0x7a5a38, 0, .7), B: (0x8d7b58, 0, .9), P: (0xdfe0dc, 0, .7), "brick:dark": (0x6d5540, 0, .9), "in": (0xd8c090, 0, .8),
                        "green": (0x3a5c30, 0, .8), "wood:lime": (0xc0c850, 0, .7)}, [(153, 408, 724, 197)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
sh = Y(567)
h.body(B, Y(601) + .05, inner="in")
cols = ((185, 223), (258, 297), (332, 371))
wins = [seg(h, a, b, y0, y1, .1) for y0, y1 in ((249, 302), (355, 420), (471, 522)) for a, b in cols]
upper(h, B, sh, wins, 2, 2)
for w in wins:
    curve_arch(h, "brick:dark", w, .22)
h.parapet(B, H, "brick:dark")
f.box("stone", 0, W, H + .07, H + .14, -.5, .07)
g = lambda a, b: (R(h, a, b, 608, 705), 1)
doors = [(s.box(X(226), .05, X(281), Y(626)), "wood:lime", .0, True), (s.box(X(349), .05, X(388), Y(608)), P, .45, False)]
shopfront(h, P, sh, [g(178, 215), g(288, 326)], doors, P, (Y(601), sh), "sash")
for a, b in ((155, 175), (217, 225), (282, 287), (329, 347), (391, 406)):
    pier(h, P, X(a), X(b), Y(601))
h.sign("NEW ERA", X(175), X(385), Y(597), Y(572), .1, "iron", .2)
for a, b in ((163, 236), (244, 311), (316, 382)):
    plants(h, X(a), X(b), Y(566), 4)
f.beam("iron", (X(152), 0), (X(152), Y(220)), .09, .09, .06)
for a, b in ((180, 213), (290, 324)):
    for k in range(5):
        f.box("wood:lime", X(a), X(b), .7 + k * .35, .96 + k * .35, -.5, -.42, (0, 3))
h.goods(.4, 4.1, (1.0, 1.5, 2.0), ("wood:lime", "iron", "sash"), 9)
h.table(2.0, -1.4)
h.lights(.4, 4.1, 2.45, -.8, 3, "sash")
f.box("stone", X(333), X(347), Y(620), Y(605), .07, .1)
h.chimneys(B, H)
h.save()
