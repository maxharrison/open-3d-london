from util_h7 import *

B, G, IN = "brick", "sash:shop", "stucco:in"
h = Block("125", BASE | {B: (0x625248, 0, .9), IN: (0xc9a47a, 0, .8), G: (0x1e332a, 0, .5), "sash:dark": (0x16211c, 0, .6),
                         "wood": (0x7a5232, 0, .7), "green": (0x3e6b35, 0, .8), "red": (0xc8742c, 0, .6), "lamp": (0xffc060, 0, .4)},
          [(127, 408, 695, 66)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(548)
h.j["roofs"][1]["height"] = head + .5
h.body(B, head, inner=IN, floor="wood")
rows = [(117, 176), (244, 325), (389, 478)]
ups = [h.rect(a, b, y0, y1) for y0, y1 in rows[:2] for a, b in ((181, 239), (302, 359))] + [h.rect(a, b, 389, 478) for a, b in ((179, 237), (301, 358))]
shop = [s.box(X(202), .75, X(262), Y(556)), s.box(X(322), .75, X(378), Y(556))]
door = s.box(X(272), .05, X(315), Y(556))
flat = s.box(X(147), .05, X(182), Y(551))
h.face(B, DEEP, H, ups + shop + [door, flat])
for w in ups:
    h.win(w, B, 3, 4, -.13, "stone")
    f.surround("sash", w, .07, -.02, .02, False)
    f.box("sash:dark", w.bounds[0] - .1, w.bounds[2] + .1, w.bounds[3] + .07, w.bounds[3] + .24, 0, .012, (4,))
f.box("stone", 0, W, H - .28, H - .18, 0, .07, (4,))
h.parapet(B, H, "stone")
h.face(G, 0, Y(495), shop + [door, flat], .02)
for w in shop:
    h.shopwin(w, G, 2, G, 2)
    x0, _, x1, _ = w.bounds
    f.box("stone", x0, x1, .15, .68, .02, .05, (4,))
    for k in (1, 2):
        f.box(G, x0, x1, .15 + k * .17, .165 + k * .17, .05, .06, (4,))
h.door(door, G, G, .35, glazed=True, frame=G)
h.door(flat, G, G, .45, frame=G)
for a, b in ((127, 146), (184, 200), (263, 271), (316, 321), (380, 406)):
    f.box(G, X(a), X(b), 0, Y(545), .02, .1, (4,))
f.box(G, 0, W, Y(548), Y(522), 0, .1)
h.sign("MOTHER MASH", X(195), X(360), Y(546), Y(546) + .27, .115, "red", .15)
f.box("sash:dark", 0, W, Y(497), Y(481), 0, .14)
f.cornice(G, 0, W, Y(522), Y(497), .14, ends=False)
for a, b in ((180, 238), (301, 357)):
    plants(h, X(a), X(b), Y(481), .04)
for a in (220, 350):
    h.f.box("iron", X(a) - .12, X(a) + .12, Y(550), Y(545), .1, .15)
x = X(385)
f.beam("iron", (x, Y(470)), (x + .15, Y(430)), .03, .03, .06)
room(h, .2, W - .2)
for c in (1.6, 4.0):
    h.cafe(c, -.9)
h.save()
