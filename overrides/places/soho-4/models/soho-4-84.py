from shared_h5 import *
B, P, Y_ = "brick", "stucco:blue", "brick:yellow"
h = Block("84", BASE | {"wood": (0x7a5a38, 0, .7), B: (0x685a50, 0, .9), P: (0x1c2a7c, 0, .5), "brick:red": (0x86584a, 0, .9), "in": (0xe4ded2, 0, .9),
                        "green": (0x3f6436, 0, .8), "sash:dark": (0x1a1b1e, 0, .5), "stone:grey": (0xa8a89a, 0, .8)}, [(115, 587, 697, 52)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
sh = Y(505)
h.body(B, Y(557) + .05, inner="in")
cols = ((148, 187), (236, 283), (389, 436), (485, 533))
wins = []
for (y0, y1), c, r in (((120, 176), 2, 2), ((250, 328), 3, 4), ((394, 496), 3, 4)):
    row = [R(h, a, b, y0, y1) for a, b in cols]
    wins += row
upper(h, B, sh, wins, 2, 2, "stone")
for w in wins:
    flat_arch(h, "brick:red", w, .34)
    x0, y0, x1, y1 = w.bounds
    for a in (x0 - .08, x1):
        f.relief("stone:grey", s.box(a, y0, a + .08, y1), .015, .015, "none")
h.parapet(B, H)
f.box("slate", 0, W, H + .07, H + .18, -.5, -.05, (0,))
top = Y(560)
glass = [(R(h, 126, 148, 560, 668), 1), (R(h, 172, 206, 560, 668), 1), (R(h, 288, 320, 560, 668), 1), (R(h, 364, 392, 560, 668), 1),
         (R(h, 397, 475, 560, 668), 3), (R(h, 479, 508, 560, 668), 1)]
flat = s.box(X(522), .05, X(580), top)
doors = [(s.box(X(212), .05, X(282), top), P, .45, True), (flat, "sash:dark", .6, False)]
shopfront(h, P, sh, glass, doors, P, (Y(556), sh), P)
for a, b in ((115, 125), (150, 170), (323, 361), (510, 520)):
    pier(h, P, X(a), X(b), Y(556))
f.box("sash:dark", X(515), X(587), top, Y(512), .08, .12)
h.sign("K-WAY", X(155), X(315), Y(551), Y(511), .1, "sash", .24)
f.box(P, X(494), X(503), Y(528), Y(478), .1, .26)
for a, b in ((178, 238), (276, 376), (428, 494)):
    plants(h, X(a), X(b), Y(503), 3)
inside(h, .4, 2.5, ("sash", "stone:grey", P, "brick:red"))
clothes(h, X(390), X(505), ("sash", "stone:grey", P, "sash:dark"))
clothes(h, X(170), X(205), ("brick:red", "sash"), 3)
h.chimneys(B, H)
h.save()
