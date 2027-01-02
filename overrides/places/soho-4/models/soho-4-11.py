from mine_h1 import *

B, C = "brick", "stucco:cream"
h = Block("11", BASE | {B: (0x5f463c, 0, .9), C: (0xc4bca4, 0, .8), "stucco:in": (0xc89a6a, 0, .8), "green": (0x35592e, 0, .8),
                        "wood": (0x5a3c28, 0, .7), "lamp": (0xffb050, 0, .4)}, [(171, 438, 727, 42)], 12.8)
f, X, Y, W = h.f, h.X, h.Y, h.W
H = h.H
head = Y(548)
h.body(B, head, inner="stucco:in", floor="wood", cap=0)
xs = ((216, 265), (322, 377))
top, mid, low = h.wins(xs, 112, 166), h.wins(xs, 225, 320), h.wins(xs, 382, 500)
h.face(B, Y(515), H, top + mid + low)
for w in top + mid + low:
    h.win(w, B, 2, 2 if w not in low else 4, -.16, "sash" if w not in low else None)
    f.surround("sash", w, .07, -.02, .02, False)
    x0, _, x1, y1 = w.bounds
    f.box("stone" if w in low else B, x0 - .12, x1 + .12, y1 + .07, y1 + .27, 0, .03, (4,))
for a, b in ((180, 271), (296, 383)):
    x0, x1, y0 = X(a), X(b), Y(510)
    f.box("sash", x0, x1, y0 - .07, y0, -.02, .14)
    f.railing("sash", x0, x1, y0, y0 + 1.05, .12, .12)
    green(h, a + 10, b - 12, y0, .05, .3)
box(h, "stone", 171, 438, 40, 50, -.4, .07)
door = h.rect(197, 232, 583, 727)
light = h.rect(197, 232, 556, 578)
win = h.rect(245, 359, 552, 660)
door2 = h.rect(372, 406, 558, 727)
h.face(C, 0, Y(515), [door, light, win, door2], .02)
h.door(door, C, C, 0, -.2, False, C)
f.reveal(C, light, -.15)
f.relief("lamp", light, -.15, -.15, "none")
for k in (1, 2, 3):
    box(h, C, 196 + 9 * k, 199 + 9 * k, 556, 578, -.15, -.12)
h.door(door2, C, C, .5, -.2, True, C)
h.shopwin(win, C, 6, C, 4)
f.cornice(C, 0, W, Y(549), Y(538), .12, ends=False)
box(h, C, 245, 360, 663, 700, .02, .05)
h.sign("FFERN", X(362), X(412), Y(544) - .25, Y(544) - .04, .07, "iron", .16)
for a, b in ((180, 238), (366, 416)):
    box(h, "stone", a, b, 727, 745, -.1, .14)
h.cafe(X(300), -.9)
h.goods(1.3, 3.9, (1.5,), ("wood", "sash", "green"), 5)
h.lights(1.5, 3.8, 2.6, -.9, 2)
h.chimneys(B, H - 0)
h.save()
