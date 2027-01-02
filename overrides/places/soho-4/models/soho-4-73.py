from util_h4 import *

B, C, U = "brick", "stone", "sash:blue"
h = start("73", {B: (0x7a4b3a, 0, .9), C: (0xcfc6b2, 0, .85), U: (0x1f72c4, 0, .6), "red": (0xc42824, 0, .6), "green": (0x3c5a2c, 0, .9),
                 "green:light": (0x587a38, 0, .9), "sash:dark": (0x46484a, 0, .6), "wood": (0x9a6a3a, 0, .7), 
                 "stucco": (0xb4b2aa, 0, .85)}, (138, 440, 918, 128), 16.6)
h.keep = (U, "red", "lamp", "stucco")
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(185), Y(722)
h.H = H
h.body(B, head, inner="stucco:in", floor="wood")
cols = ((170, 219), (258, 306), (343, 390))
rows = ((272, 362), (418, 525), (572, 685))
ups = [px(h, a, b, c, d) for c, d in rows for a, b in cols]
door = s.box(X(146), .05, X(194), Y(790))
open_ = s.box(X(202), .2, X(320), Y(790))
h.face(B, head, H, ups)
for w in ups:
    x0, y0, x1, y1 = w.bounds
    h.f.relief(C, w.buffer(.13, join_style="mitre").difference(w), .03, .03, "none")
    for z in (y0, y1 - .2):
        f.box(C, x0 - .2, x1 + .2, z, z + .2, 0, .045, (4,))
    h.win(w, B, 2, 1, -.16, None, "sash:dark")
    f.box("sash:dark", x0, x1, y0 + (y1 - y0) * .27, y0 + (y1 - y0) * .27 + .06, -.16, -.12)
    if y1 - y0 > 1.7:
        f.box("stucco", x0 + .06, x1 - .06, y0 + .05, y0 + (y1 - y0) * .27, -.16, -.14, (4,))
    sill(h, w, C)
f.cornice(C, 0, W, Y(210), H, .18, ends=False)
h.parapet(B, H, C)
# Set-back attic.
att = h.Y(130)
f.box("slate", X(167), X(388), H - .35, att, -1.2, -.55)
f.box("stucco", X(162), X(392), att - .05, att + .08, -1.25, -.45)
for a, b in ((171, 215), (259, 311), (340, 381)):
    f.box("sash", X(a), X(b), H + .05, att - .25, -.55, -.52, (4,))
    f.box("glass", X(a) + .07, X(b) - .07, H + .1, att - .32, -.52, -.51, (4,))
h.chimneys(B, H)
# Shop.
h.face("stucco", DEEP, head, [door, open_])
f.box(U, 0, X(385), Y(785), head, 0, .07)
h.sign("HAVAIANAS", X(245), X(384), Y(772), Y(737), .085, "red", .19)
f.box(U, X(323), X(385), 0, Y(785), 0, .05, (0,))
h.door(door, "stucco", "sash", .0, -.2, True)
h.shopwin(open_, "stucco", 2, "sash")
f.box("sash", X(236), X(323), .2, Y(795), -.15, -.12)
f.box("lamp", X(250), X(318), .35, Y(803), -.12, -.11, (0, 1, 3, 4, 5))
f.box("stone", X(385), X(420), 0, head, 0, .09, (0, 4))
f.box("iron", 0, W, head - .05, head + .06, 0, .14)
foliage(h, X(148), X(440), Y(712), 9, .08, r=.3)
foliage(h, X(150), X(260), Y(735), 3, .08, r=.22)
foliage(h, X(262), X(440), Y(700), 4, .06, r=.2)
for a in (410, 428):
    f.box("green", X(a), X(a + 14), Y(745), Y(700), .02, .12)
for z, n in ((.75, 3),):
    for k in range(n):
        c = 3.9 + k * .34
        f.box(("red", "red", U, "green:light")[(k + int(z * 3)) % 4], c, c + .22, z, z + .1, -1.9, -1.7, (0, 5))
    f.box("wood", 3.85, W - .2, z - .04, z, -2.4, -1.65, (0, 3, 5))
h.goods(.5, 3.4, (1.1,), ("red", "red", U, "green:light"), 4)
h.lights(.5, W - .5, 2.4, -.9, 4)
h.save()
