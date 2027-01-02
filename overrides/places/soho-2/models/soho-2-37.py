from q_h2 import *
P, F, K, U = "stucco", "stucco:fin", "stone:slate", "iron:blue"
h = blk("37", [(40, 462, 900, 250)], {P: (0xcac8c0, 0, .85), F: (0x8e8c85, 0, .85), K: (0x45494d, 0, .8), U: (0x1f3558, .2, .5), "iron:frame": (0x34343a, .3, .5), "stone:gold": (0xd8c488, .2, .5)}, (900 - 250) * .0206)
h.keep = (F,)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(680)
h.body(P, head, inner="stucco:in", floor="wood")
rows = [((127, 170), (217, 310), (355, 403), 300, 378), ((122, 170), (213, 307), (352, 400), 450, 525), ((121, 165), (210, 304), (352, 397), 605, 680)]
wins = []
for *xs, y0, y1 in rows:
    wins += [(px(h, a, b, y0, y1), 3 if k == 1 else 2) for k, (a, b) in enumerate(xs)]
h.face(P, head, H, [w for w, _ in wins])
for w, n in wins:
    h.win(w, P, n, 1, -.16, None, "iron:frame")
f.relief(P, px(h, 108, 422, 434, 680).difference(px(h, 114, 416, 441, 681)), 0, .05)
board(h, F, 115, 397, 527, 600, .03)
for k in range(13):
    board(h, P, 120 + k * 22, 131 + k * 22, 531, 597, .07, .03)
board(h, P, 40, 462, 397, 403, .06)
f.cornice(P, 0, W, H - .3, H, .15, ends=False)
f.box("iron:frame", X(64), X(68), head, H, 0, .1, (4,))
# set-back top storey and its rail
h.prism(P, h.slab(1.2, 3.2), H - .35, Y(182), "slate")
for a in (167, 260, 355):
    board(h, "glass", a, a + 65, 198, 250, -1.06, -1.12)
    for k in range(1, 5):
        board(h, "iron:frame", a + k * 13 - 1, a + k * 13 + 1, 200, 250, -1.03, -1.07)
board(h, "iron", 80, 448, 226, 229, -.05, -.1)
for k in range(10):
    board(h, "iron", 82 + k * 40, 85 + k * 40, 229, 250, -.06, -.09)
# ground floor: grille of So High Soho and the door. The wall of Tyler's Court is left plain.
grille, door = px(h, 70, 268, 755, 893), door_box(h, 298, 332, 755)
h.face(K, DEEP, head, [grille, door])
h.shopwin(grille, K, 1, U)
for k in range(1, 10):
    y = 755 + k * 14
    board(h, U, 70, 268, y, y + 2.5, -.08, -.11)
h.door(door, K, "wood", .25, -.4, True, "iron:frame")
for a, b in ((270, 296), (335, 355)):
    board(h, U, a, b, 752, 900, .07)
board(h, K, 40, 462, 680, 690, .11)
board(h, U, 72, 268, 706, 745, .08)
word(h, "SO HIGH SOHO", 80, 260, 713, 738, .08, "stone:gold", .18)
interior(h, X(75), X(262), 0, ("sash", "wood", "stone:gold"), 1.5)
for c in (100, 150, 200):
    f.box("wood", X(c), X(c + 30), .04, 1.0, -1.5, -1.0, (0,))
h.save()
