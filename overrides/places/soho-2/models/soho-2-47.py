from block import *
from strokes_h3 import sign
Block.sign = sign
B, R, D, IN = "brick", "brick:red", "stucco:dark", "stucco:in"
H = 13.2
h = Block("47", BASE | {B: (0x8c7244, 0, .9), R: (0x874534, 0, .9), D: (0x363a42, 0, .8), IN: (0xcdc6b4, 0, .8), "sash:green": (0x5c8a6c, 0, .6),
                        "wood": (0x8a6a48, 0, .7), "lamp": (0xffd890, 0, .4)}, [(138, 668, 945, 335)], H)
head = 3.6
h.body(B, head, inner=IN)
f, X, Y, W = h.f, h.X, h.Y, h.W
rows = [((177, 238), (301, 420), (481, 630)), ((175, 237), (298, 420), (482, 630)), ((173, 235), (297, 420), (481, 632))]
ups = []
for xs, (y0, y1), cols in zip(rows, ((372, 437), (510, 575), (645, 734)), ((3, 2),) * 3):
    for i, (a, b) in enumerate(xs):
        w = h.rect(a, b, y0, y1)
        ups.append((w, (3, 6, 8)[i]))
floor = Y(752)
h.face(B, floor, H, [w for w, _ in ups])
for w, n in ups:
    h.win(w, B, n, 2 if w.bounds[1] > 6 else 3, -.14, "stone")
    x0, _, x1, y1 = w.bounds
    f.box("sash", x0 - .15, x1 + .15, y1, y1 + .3, 0, .05, (4,))
for a, b in ((138, 163), (255, 276), (441, 462), (645, 668)):
    f.box(R, X(a), X(b), floor, H - .2, 0, .06)
for py in (346, 478, 618):
    f.box(R, 0, W, Y(py + 6), Y(py - 6), 0, .11, (4,))
door = s.box(X(170), .05, X(246), Y(808))
win = s.box(X(332), .35, X(440), Y(811))
door2 = s.box(X(460), .05, X(535), Y(808))
win2 = s.box(X(556), .35, X(641), Y(808))
h.face(D, DEEP, floor, [door, win, door2, win2])
for d in (door, door2):
    h.door(d, D, D, .5, -.3, True, "iron", "sash")
for w, n in ((win, 2), (win2, 1)):
    h.shopwin(w, D, n)
f.cornice("sash", 0, W, Y(757), Y(733), .14, ends=False)
for a in (155, 262, 450, 545, 650):
    f.box(D, X(a), X(a + 16), 0, Y(760), 0, .05)
h.sign("8-9 CARLISLE STREET", X(166), X(322), 3.0, 3.26, .05, "sash", .18)
f.box("iron", X(560), X(637), Y(880), Y(815), -.1, -.08)
h.sign("9", X(605), X(630), Y(860), Y(825), -.08, "sash:green", .2)
f.box("wood", X(345), X(430), .72, .78, -1.5, -.9, (0,))
for a in (355, 420):
    f.box("iron", X(a), X(a) + .05, .04, .72, -1.2, -1.15)
h.goods(X(330), X(445), (1.6,), ("sash", "wood", "sash:green"), 5)
h.lights(X(170), X(640), 2.9, -.9, 4)
h.parapet(B, H, "stone")
f.cornice(R, 0, W, H - .28, H - .02, .14, ends=False)
h.prism("stucco:dark", h.slab(1.6, 9), H - .35, 15.4, "slate")
for a in np.arange(X(180), X(640), 1.4):
    f.box("sash", a, a + 1.1, H + .4, H + 1.7, -1.6, -1.57, (4,))
f.box("sash", 0, W, H + 1.0, H + 1.07, -.2, -.14)
for a in np.linspace(.1, W - .1, 7):
    f.box("sash", a - .02, a + .02, H + .05, H + 1.0, -.19, -.15, (0, 1))
h.save()
