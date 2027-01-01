from block import *

P, R, K = "stucco", "sash:red", "sash:black"
h = Block("55", BASE | {P: (0xcdc9ba, 0, .85), R: (0xbe2c26, 0, .6), K: (0x24211f, 0, .6), "wood": (0x7a5434, 0, .7),
                        "brick": (0x7a4a3a, 0, .9), "velvet:stucco": (0x6a2a2c, 0, .9)}, [(150, 402, 700, 95)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 2.9
h.body(P, head, floor="wood")
wins = [h.rect(a, b, *r) for r in ((150, 225), (276, 350), (408, 483)) for a, b in ((172, 214), (252, 294), (335, 377))]
h.face(P, Y(512), H, wins)
for i, w in enumerate(wins):
    x0, y0, x1, y1 = w.bounds
    h.win(w, P, 2 if i >= 6 else 1, 2, -.14, P)
    if i < 6:
        f.box("slate", x0, x1, y1 - .22, y1 + .02, -.1, .06)
h.band(P, 229, .14, .08)
h.band(P, 355, .16, .09)
h.parapet(P, H)
for k in range(5):
    f.box("iron", .2 + k * (W - .45) / 4, .24 + k * (W - .45) / 4, H, H + .8, -.3, -.26, (0,))
f.box("iron", .2, W - .2, H + .8, H + .84, -.3, -.26)
door, win1, sdoor, win2 = h.rect(160, 203, 550, 698), h.rect(210, 280, 552, 655), h.rect(284, 318, 552, 690), h.rect(322, 374, 552, 655)
h.face(K, DEEP, Y(512), [door, win1, sdoor, win2], .02)
h.door(door, K, K, .6, -.25, False, K)
h.door(sdoor, K, K, .5, -.2, True, "wood")
for w in (win1, win2):
    h.shopwin(w, K, 4, K)
    x0, y0, x1, y1 = w.bounds
    f.box(K, x0, x1, y1 - .55, y1 - .49, -.16, -.12, (4,))
f.box(R, X(153), X(388), Y(548), Y(514), .02, .12, (4,))
f.box(K, 0, W, Y(512), Y(500), 0, .14, (4,))
h.sign("CUTS", X(170), X(250), Y(541), Y(520), .135, "sash", .24)
f.box("sash", X(327), X(330), Y(547), Y(516), .12, .13, (4,))
h.sign("41", X(340), X(376), Y(541), Y(521), .135, "sash", .2)
for a in (142,):
    f.box("iron", X(150), X(152), 3.9, 3.94, 0, .15)
    f.box(R, X(150), X(156), 2.9, 3.9, .02, .14)
f.box("wood", X(290) if False else X(315), X(380), .42, .5, .02, .14)
f.box("velvet:stucco", X(215), X(260), .04, .55, -.8, -.4)
f.box("velvet:stucco", X(215), X(260), .55, 1.05, -.8, -.7)
for c in (X(240), X(345)):
    h.cafe(c, -1.6)
for c in (1.0, 2.5, 4.0):
    f.box("sash", c - .3, c + .3, 1.1, 2.0, -2.44, -2.41, (0, 1, 3, 4, 5))
    f.box("glass", c - .24, c + .24, 1.16, 1.94, -2.41, -2.4, (0, 1, 3, 4, 5))
h.lights(.4, W - .4, 2.4, -.8, 3, "sash")
h.chimneys("brick", H)
h.keep = (R, K)
h.save()
