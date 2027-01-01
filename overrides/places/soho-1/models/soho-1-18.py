from mine_h1 import *

B, D = "brick", "sash:dark"
h = Block("18", MATS | {B: (0x45433f, 0, .9), "brick:band": (0x393735, 0, .9), D: (0x1c1e20, 0, .6), "green": (0x47653a, 0, .8), "red": (0xa5262a, 0, .6)},
          [(115, 510, 760, 15)], 13.7)
f, X, Y, W = view(h)
H, head = 13.7, 3.6
h.body(B, head, inner=IN, floor="wood")
cols = ((182, 261), (286, 366), (394, 472))
ups = [h.rect(a, b, t, u) for t, u in ((75, 192), (259, 374), (433, 548)) for a, b in cols]
h.face(B, head, H, ups)
for w in ups:
    h.win(w, B, 2, 1, -.18, D, D)
    x0, y0, x1, y1 = w.bounds
    f.box(D, x0, x1, y1 - .42, y1 - .38, -.18, -.15, (4,))
    f.box(D, x0, x1, y0 + .38, y0 + .42, -.18, -.15, (4,))
for a, b in cols:
    for t, u in ((198, 250), (380, 424)):
        f.box("brick:band", X(a), X(b), Y(u), Y(t), 0, .02, (4,))
h.parapet(B, H, D)
door = s.box(X(163), .03, X(222), 2.55)
porch = s.box(X(145), .03, X(232), 3.15)
win = s.box(X(243), .7, X(462), 3.05)
h.face(B, DEEP, head, [porch, win])
f.reveal(B, porch, -.6, 0)
f.relief(D, porch.difference(door), -.6, -.6, "none")
h.door(door, D, D, 0, -.6, True, D)
h.sign("63-4", X(170), X(218), 2.7, 2.95, -.59, "stone", .15)
h.shopwin(win, B, 4, D)
x0, y0, x1, y1 = win.bounds
f.box("stone", x0, x1, y1 - .6, y1, -.15, -.1)
f.box("sash", x0, x1, y0, y0 + .45, -.15, -.12)
f.box("sash", X(121), X(137), 1.0, 1.9, 0, .04)
f.box("red", X(227), X(237), 1.95, 2.2, -.0, .03)
for k in range(4):
    h.pots(X(380) + k * .35, X(380) + k * .35 + .3, .75, 1, -.4, "green", "wood")
inside(h, X(250), X(455), 3, True)
h.save()
