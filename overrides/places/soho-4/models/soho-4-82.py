from util_h4 import *

B, Y_, K = "brick", "brick:yellow", "sash:shop"
h = start("82", {B: (0x66443a, 0, .9), Y_: (0x9c8260, 0, .9), K: (0x363c40, 0, .6), "red": (0xe0186a, 0, .6), "green": (0x263a1c, 0, .95),
                 "green:light": (0x44562a, 0, .95), "wood": (0x8a6238, 0, .7), "gold": (0xd0b478, .2, .4), "stucco:in": (0xd8c0a0, 0, .85)},
          (142, 440, 750, 130), 12.0)
h.keep = (Y_, "red", "sash")
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(572)
h.body(B, head, inner="stucco:in", floor="wood")
cols = ((214, 265), (318, 370))
ups = [px(h, a, b, c, d) for c, d in ((473, 530), (338, 405), (218, 272)) for a, b in cols]
h.face(B, head, Y(200), ups)
h.face(Y_, Y(200), H, ups)
for w in ups:
    x0, y0, x1, y1 = w.bounds
    ring(h, "sash", w, .17, .04)
    h.win(w, B, 2, 2, -.14, None)
    f.box("sash", x0, x1, (y0 + y1) / 2 - .035, (y0 + y1) / 2 + .035, -.14, -.1)
    sill(h, w, "sash")
    f.box("sash", x0 - .24, x1 + .24, y1 + .17, y1 + .27, 0, .09, (4,))
for a, b in ((204, 274), (308, 380)):
    f.box("sash", X(a), X(b), Y(338), Y(298), 0, .03)
    f.box("sash", X(a), X(b), Y(470), Y(440), 0, .03)
for a, b in ((283, 298), (422, 440)):
    f.cornice("sash", 0, W, Y(b), Y(a), .12, ends=False)
h.parapet(Y_, H, "slate")
# The shop.
w1 = s.box(X(170), .55, X(241), Y(603))
door = s.box(X(247), .05, X(325), Y(603))
w2 = s.box(X(331), .55, X(412), Y(603))
h.face(K, DEEP, head, [w1, door, w2])
h.door(door, K, "iron", .45, -.3, True, K)
x0, y0, x1, y1 = door.bounds
f.box(K, (x0 + x1) / 2 - .03, (x0 + x1) / 2 + .03, y0, y1 - .45, -.3, -.24)
h.shopwin(w1, K, 1, K)
h.shopwin(w2, K, 2, K)
for a, b in ((142, 166), (416, 440)):
    f.box(K, X(a), X(b), 0, Y(590), 0, .1, (0,))
    f.box(K, X(a) - .03, min(X(b) + .03, W), Y(604), Y(590), 0, .14)
f.box(K, 0, W, Y(601), head, 0, .08)
f.cornice(K, 0, W, head - .02, Y(555), .15, ends=False)
h.sign("EASTPAK", X(240), X(338), Y(598), Y(577), .095, "sash", .18)
for a, b in ((170, 241), (331, 412)):
    f.box(K, X(a), X(b), .1, .5, 0, .04, (0,))
foliage(h, X(145), X(440), Y(555), 10, .08, r=.32, high=.3)
foliage(h, X(160), X(425), Y(532), 6, .05, ("green:light", "green"), .25)
f.box("red", X(185), X(228), .75, 2.3, -.5, -.45)
for k, c in enumerate((X(348), X(372), X(396))):
    f.box("iron", c - .18, c + .18, .9 + .15 * (k % 2), 1.6 + .15 * (k % 2), -.8, -.6)
    f.box("sash", c - .03, c + .03, .55, .9, -.72, -.68)
    f.box("red" if k == 1 else "iron", c - .09, c + .09, 1.65 + .15 * (k % 2), 1.85 + .15 * (k % 2), -.75, -.62)
h.goods(.5, W - .5, (1.6,), ("sash", "iron", "red", "wood"), 8)
h.lights(.5, W - .5, 2.5, -.9, 4)
f.box("iron", X(150), X(160), Y(440), Y(425), 0, .14)
h.save()
