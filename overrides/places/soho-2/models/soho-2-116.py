from util_h6 import *

B, R, G, D = "brick", "brick:red", "stucco:grey", "sash:black"
h = start("116", {B: (0x735a48, 0, .9), R: (0x8c4c3b, 0, .9), G: (0x4b4c4e, 0, .8), D: (0x18191c, 0, .6), "stucco:in": (0x4a2a36, 0, .9),
                  "wood": (0x4a7486, 0, .7), "red": (0x8c2c28, 0, .6), "lamp": (0xd060b0, 0, .4)}, [(110, 522)], 13.0)
f, X, H = h.f, h.X, h.H
h.body(B, 3.0, inner="stucco:in")
W = lambda *a: W_(h, *a)
xs = [(176, 246), (292, 363), (414, 488)]
ups = [W(a, b, y0, y1) for y0, y1 in ((4.15, 6.15), (7.5, 9.25)) for a, b in xs]
ups += [W(a + 4, b, 10.4, 12.1) for a, b in (xs[0], xs[2])]
blind = W(296, 367, 10.5, 12.2)
open_, left, right = W(225, 335, .05, 2.6), W(165, 215, .75, 2.5), W(345, 415, .75, 2.5)
flats = W(430, 482, .05, 2.6)
h.face(B, DEEP, H, ups + [blind, open_, left, right, flats])
for w in ups:
    h.win(w, B, 3, 3, -.13, "stone")
    h.lintel(R, w, .28, .015, .08)
f.reveal(B, blind, -.08, 0); f.relief(B, blind, -.08, -.08, "none")
h.lintel(R, blind, .28, .015, .08)
f.box("stone", blind.bounds[0] - .07, blind.bounds[2] + .07, blind.bounds[1] - .1, blind.bounds[1], -.05, .09, (0, 4))
h.face(G, 0, 3.95, [open_, left, right, flats], .03)
for w in (left, right):
    h.shopwin(w, G, 2, D)
h.door(open_, G, D, 0, -.3, True, "wood")
f.box("wood", open_.bounds[0] + .78, open_.bounds[0] + .84, .05, 2.6, -.28, -.22)
h.door(flats, G, D, .6, -.18, False, D)
f.cornice(G, 0, h.W, 3.75, 4.05, .14, ends=False)
for a, b in ((112, 160), (492, 522)):
    f.box(G, X(a), X(b), 0, 3.75, .03, .1, (4,))
f.box("sash", X(208), X(358), 3.1, 3.65, 0, .06, (4,))
h.sign("CIRCA", X(218), X(348), 3.18, 3.57, .075, "iron", .16)
h.awning(D, X(112), h.W - .02, 2.95, 2.7, .65, .25)
h.sign("CIRCA", X(140), X(200), 2.47, 2.67, .665, "sash", .13)
for a in (145, 405):
    f.box("wood", X(a), X(a + 60), .68, .74, .02, .14)
    f.box("red", X(a), X(a + 60), .4, .48, .02, .14)
f.box("lamp", X(178), X(200), 1.9, 2.1, -.9, -.87)
for c in (1.0, 4.4):
    h.cafe(c, -.9)
h.counter(2.0, 4.0, "wood", D)
h.chimneys(B, H)
h.parapet(B, H)
h.save()
