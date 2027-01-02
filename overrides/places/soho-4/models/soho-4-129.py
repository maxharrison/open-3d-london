from util_h7 import *

C, IN = "stucco", "stucco:in"
h = Block("129", BASE | {C: (0xd8d9d2, 0, .85), IN: (0xb4583c, 0, .8), "stone:grey": (0x9a9c9a, 0, .8), "red": (0xa62a2c, 0, .7),
                         "sash:red": (0x5c1c1e, 0, .6), "sash:dark": (0x26282a, 0, .6), "wood": (0x7a5232, 0, .7), "green": (0x3c6232, 0, .8),
                         "lamp": (0xffc060, 0, .4)}, [(140, 445, 850, 135)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
G, D = "stone:grey", "sash:dark"
head = Y(645)
h.body(C, head, inner=IN, floor="wood")
ups = [(h.rect(178, 397, 212, 303), 6, 2), (h.rect(178, 399, 346, 453), 4, 3), (h.rect(180, 396, 503, 583), 4, 2)]
door = s.box(X(172), .05, X(212), Y(730))
shop = s.box(X(236), .65, X(390), Y(728))
h.face(C, DEEP, H, [w for w, _, _ in ups] + [door, shop])
for w, bays, rows in ups:
    x0, y0, x1, y1 = w.bounds
    f.reveal(C, w, -.15, 0)
    f.relief("glass", w, -.15, -.15, "none")
    f.relief("sash", w.difference(w.buffer(-.07, join_style="mitre")), -.12, -.12, "none")
    step = (x1 - x0) / bays
    for k in range(1, bays):
        f.box("sash", x0 + k * step - .05, x0 + k * step + .05, y0, y1, -.15, -.09, (0, 1, 4))
    for k in range(bays):
        for q in (1, 2):
            c = x0 + (k + q / 3) * step
            f.relief("sash", s.box(c - .012, y0, c + .012, y1), -.135, -.135, "none")
    for k in range(1, rows + 1):
        yy = y0 + k * (y1 - y0) / (rows + 1)
        f.relief("sash", s.box(x0, yy - .02, x1, yy + .02), -.13, -.13, "none")
    f.box(G, x0 - .15, x1 + .15, y0 - .14, y0, 0, .09, (4,))
for y0, y1 in ((320, 345), (486, 503)):
    f.box(G, X(170), X(405), Y(y1), Y(y0), 0, .03, (4,))
f.box("slate", 0, W, Y(205), Y(155), 0, .03, (4,))
f.box(D, 0, W, Y(160), H + .02, 0, .14)
h.parapet(C, H, D)
plants(h, X(165), X(418), Y(608), .06, n=11)
f.box("stone", 0, W, Y(622), Y(606), 0, .15)
h.sign("ROSA'S", X(240), X(330), Y(645), Y(627), .012, "sash:red", .18)
for a in (175, 400):
    f.box("sash:red" if False else "stone", X(a) - .16, X(a) + .16, Y(645), Y(627), 0, .02)
f.box("sash:red", X(218), X(410), 0, Y(700), 0, .02, (4,)) if False else None
for a, b in ((218, 236), (390, 408)):
    f.box("sash:red", X(a), X(b), 0, Y(700), 0, .07, (4,))
f.box("sash:red", X(236), X(390), 0, .65, 0, .05, (4,))
h.door(door, C, D, .4, glazed=True, frame="sash")
h.shopwin(shop, "sash:red", 3, "sash:red")
h.awning("red", X(178), W - .02, Y(650), Y(702), 1.25, .42)
h.sign("ROSA'S THAI", X(330), X(440), Y(702) - .34, Y(702) - .1, 1.258, "sash", .15)
f.box("iron", X(146), X(150), Y(610), Y(606), 0, .7) if False else None
f.box("red", .02, .1, Y(660), Y(605), .15, .65)
for a in (148, 430):
    f.box("iron", X(a) - .1, X(a) + .1, Y(562), Y(548), 0, .14)
    f.box("lamp", X(a) - .07, X(a) + .07, Y(548), Y(545), .03, .12)
room(h, X(225), W - .2)
h.cafe(X(270), -.8)
h.cafe(X(355), -1.1)
bulbs(h, X(240), X(385), Y(735), -.25, 7)
h.chimneys(C, H)
h.save()
