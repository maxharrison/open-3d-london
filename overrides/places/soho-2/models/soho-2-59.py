from block import *
B, R = "brick", "brick:red"
h = Block("59", BASE | {B: (0x66493c, 0, .9), R: (0x8c4536, 0, .9), "stucco": (0xd2d2cd, 0, .8)}, [(143, 458, 899, 283)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(690)
h.body(B, head)
rows = [(350, 400), (454, 524), (593, 673), (722, 808)]
ups = [h.wins([(203, 243), (299, 340)], *r) for r in rows]
rails = []
flat = [w for r in ups for w in r]
h.face(B, DEEP, H, flat)
for i, r in enumerate(ups):
    for w in r:
        h.win(w, B, 3, 2 if i == 0 else 4, -.14, "stone")
        if i:
            h.lintel(R, w, .22, .02, .07)
h.band("stone", 677, .12, .06)
h.band(B, 325, .1, .08)
f.cornice("stucco", 0, W, Y(303), Y(298), .08, ends=False)
h.parapet(B, H, "stone")
# The corner pier of the parapet, the brick strip on the right and the drain pipe.
f.box(B, X(366), X(398), Y(680), Y(295), 0, .08)
f.box(B, 0, .35, H, H + .35, -.4, .06)
for py in (412, 538):
    f.box("iron", X(379), X(385), Y(py + 8), Y(py), 0, .05)
f.box("stucco", X(362), W, 0, Y(673), 0, .06)
f.box("stone", X(262), X(280), Y(790), Y(775), 0, .03)
# Railings of the area and the low black board.
f.railing("iron", 0, W, 0, 1.0, .11, .2)
h.save()
