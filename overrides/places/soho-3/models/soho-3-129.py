from block import *

# Read from 128a.jpg, which shows this house: number 34, right of door 36.
B, C, K, IN = "brick", "stone", "sash:black", "stucco:in"
h = Block("129", BASE | {B: (0xb08a52, 0, .9), "brick:red": (0x84503c, 0, .9), IN: (0xcbb894, 0, .8), K: (0x18191b, 0, .5),
                         "wood": (0x8a6a48, 0, .8), "gold": (0xc9a24e, .3, .4)}, [(250, 696, 938, 55)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(690)
h.body(B, head, inner=IN, floor="wood")
cols = [(320, 377), (442, 497), (572, 625)]
rows = [(540, 665), (348, 408), (186, 246)]
ups = [w for a, b in ((540, 665), (338, 412), (180, 250)) for w in h.wins(cols, a, b)]
h.face(B, head, H, ups)
h.glaze(ups, B, 1, 2, d=-.16, sill=None)
for k, w in enumerate(ups):
    x0, y0, x1, y1 = w.bounds
    h.lintel("brick:red", w, .24, .04, .1)
    f.box(C, x0 - .15, x1 + .15, y0 - (.22 if 2 < k < 6 else .12), y0, 0, .14 if 2 < k < 6 else .09, (4,))
    if 2 < k < 6:
        for c in (x0, x1):
            f.box(C, c - .07, c + .07, y0 - .45, y0 - .22, 0, .1, (1, 4))
for py in (485, 290):
    h.band("brick:red", py, .18, .08)
f.cornice("brick:red", 0, W, Y(115), Y(72), .25, ends=False)
h.parapet(B, H, C)
win = h.rect(285, 465, 735, 868)
door = s.box(X(480), .06, X(520), Y(735))
h.face(K, DEEP, Y(672), [win, door])
h.shopwin(win, K, 4, K)
f.box(K, win.bounds[0], win.bounds[2], Y(775), Y(771), -.16, -.12, (4,))
h.door(door, K, K, .45, -.22, True, K, "gold")
f.box(K, 0, W, Y(700), Y(675), 0, .14, (4,))
for a, b in ((256, 283), (525, 570)):
    f.box(K, X(a), X(b), 0, Y(700), 0, .08, (4,))
for a in (270, 358, 476, 568):
    f.box("gold", X(a) - .12, X(a) + .12, Y(712), Y(692), .14, .15)
# hoarding over the right part of the ground floor
f.box("wood", X(572), W - .05, 0, Y(735), 0, .06, (4,))
f.box("sash", X(590), W - .25, .25, Y(858), .06, .07, (4,))
f.box(K, X(572), W - .05, Y(830), Y(790), .06, .075, (4,))
h.goods(.6, 4.2, (1.3,), ("wood", "sash", "gold"), 7)
h.cafe(2.0, -1.1)
h.save()
