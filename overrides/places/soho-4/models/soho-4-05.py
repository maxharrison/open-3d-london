from mine_h1 import *

Bl, C = "stucco", "stucco:cream"
h = Block("05", BASE | {Bl: (0x5882c0, 0, .85), C: (0xd8d2c4, 0, .85), "stucco:in": (0xe8d2a4, 0, .8), "green": (0x35592e, 0, .8),
                        "lamp": (0xffc060, 0, .4), "wood": (0x7a5434, 0, .7)}, [(122, 637, 600, -50)], 13.0)
f, X, Y, W = h.f, h.X, h.Y, h.W
H = h.H
head = Y(425)
h.body(Bl, head, inner="stucco:in", floor="wood", cap=0)
cols = ((167, 234), (268, 342), (450, 530))
ups = [h.wins(cols, 32, 88), h.wins(cols, 140, 230), h.wins([(168, 232), (270, 342), (450, 526)], 275, 378)]
h.face(Bl, Y(408), H, [w for r in ups for w in r])
for i, row in enumerate(ups):
    for w in row:
        h.win(w, Bl, 2, 2, -.16, "sash", glass="glass")
        f.surround("sash", w, .11, 0, .05, False)
        x0, y0, x1, y1 = w.bounds
        if i == 2:
            f.box("sash", x0 - .2, x1 + .2, y1 + .11, y1 + .25, 0, .12, (4,))
        else:
            for c in (x0 - .08, x1 + .08):
                f.box("sash", c - .05, c + .05, y0 - .22, y0 - .1, 0, .07, (4,))
f.cornice(Bl, 0, W, H - .25, H, .12, ends=False)
h.parapet(Bl, H)
shop = [s.box(X(a), Y(550), X(b), Y(450)) for a, b in ((150, 197), (224, 273), (303, 366), (393, 456), (483, 548))]
h.face(C, 0, Y(408), shop, .02)
for w in shop:
    h.shopwin(w, C, 2, "iron")
    x0, y0, x1, _ = w.bounds
    f.railing("sash", x0, x1, y0, y0 + 1.0, -.07, .15)
f.cornice(C, 0, W, Y(415), Y(400), .14, ends=False)
green(h, 135, 636, Y(403), .07, .38)
for a in (255,):
    box(h, "iron", a - 8, a + 8, 372, 385, .08, .14)
f.box("iron", X(124), X(128), 0, H - .3, 0, .06)
box(h, "sash", 578, 632, 345, 368, 0, .04)
h.lamp(600, 285)
h.lights(1.0, 8.5, 2.5, -1.0, 1)
h.save()
