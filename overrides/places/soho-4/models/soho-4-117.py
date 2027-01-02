from block import *

B, T, D, P = "brick", "stucco:trim", "sash:dark", "stone"
h = Block("117", BASE | {B: (0x956456, 0, .9), T: (0x7d909c, 0, .8), D: (0x16181b, 0, .55), P: (0xc6ced2, 0, .8),
                         "sash": (0xd8dcda, 0, .6), "wood": (0x9a7a50, 0, .7), "green": (0x335025, 0, .9), 
                         "in": (0xe6e0d2, 0, .9)}, [(150, 682, 755, 40)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(590)
h.body(B, head, floor="wood")
cols = [(198, 303), (346, 420), (500, 592)]
low = h.wins(cols, 372, 482)
up = h.wins(cols, 188, 285)
h.face(B, head, H, low + up)
for i, w in enumerate(low + up):
    lower = i < 3
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 2, 3, -.18, None)
    frame = T if lower else P
    f.relief(frame, w.buffer(.16, join_style="mitre").difference(w).intersection(s.box(0, y0, W, 99)), 0, .06)
    if i % 3 != 1:
        f.box(frame, (x0 + x1) / 2 - .09, (x0 + x1) / 2 + .09, y0, y1, -.16, .06, (4,))
    # Quoins beside each window.
    for k in range(3):
        yy = y0 + k * (y1 - y0) / 3
        for a, b in ((x0 - .3, x0 - .16), (x1 + .16, x1 + .3)):
            f.box(frame, a, b, yy + .04, yy + .24, 0, .04, (0, 1, 4))
    if lower:
        c = (x0 + x1) / 2
        crown = s.Polygon([(x0 - .3, y1 + .2), (c - .45, y1 + .2), (c - .25, y1 + .42), (c, y1 + .3), (c + .25, y1 + .42), (c + .45, y1 + .2),
                           (x1 + .3, y1 + .2), (x1 + .3, y1 + .66), (x1 + .02, y1 + .66), (x1 + .02, y1 + .52), (x0 - .02, y1 + .52), (x0 - .02, y1 + .66), (x0 - .3, y1 + .66)])
        f.relief(D, crown, 0, .11)
    else:
        f.gable(P, x0 - .15, x1 + .15, y1 + .18, .45, 0, .07)
        f.box(D, x0 - .22, x1 + .22, y1 + .12, y1 + .2, 0, .12, (4,))
f.cornice(D, 0, W, Y(330), Y(298), .15, ends=False)
for x in (185, 318, 332, 434, 485, 606):
    f.box(D, X(x) - .08, X(x) + .08, Y(355), Y(330), 0, .12, (4,))
f.cornice(P, 0, W, Y(85), Y(55), .15, ends=False)
h.band(P, 160, .14, .04)
h.parapet(B, H, P)
for x in (152, 642):
    f.box(P, X(x), X(x + 30), Y(300), Y(88), 0, .05, (4,))
    f.box(T, X(x), X(x + 30), Y(520), Y(355), 0, .05, (4,))
# The black shop front.
top = Y(520)
show = s.box(X(192), .45, X(318), Y(598))
glass = [s.box(X(a), .1, X(b), Y(598)) for a, b in ((356, 408), (484, 552), (556, 636))]
door = s.box(X(413), 0, X(480), Y(598))
h.face(D, DEEP, top, [show, door] + glass, .02)
h.shopwin(show, D, 1, D)
for w in glass:
    h.shopwin(w, D, 1, D)
h.door(door, D, D, .3, glazed=True, frame=D)
f.cornice(D, 0, W, top - .16, top + .04, .15, ends=False)
for x in (160, 325, 660):
    f.box(D, X(x) - .17, X(x) + .17, 0, top - .16, .02, .09, (0, 4))
# Plants along the ledge.
f.box("iron", .05, W - .05, top + .04, top + .34, 0, .14)
for k in range(12):
    c = .3 + k * (W - .6) / 11
    f.bump("green", c, top + .55 + .1 * ((k * 5) % 3 - 1), .48 + .06 * (k % 3), 0, .14, 5)
    if k % 4 == 0:
        f.bump("green", c + .15, top + .15, .18, .1, .05, 5)
f.box("iron", X(150), X(160), 0, Y(330), .02, .12, (4,))
h.goods(.7, 2.4, (.7, 1.2, 1.7), ("sash", "iron", "wood"), 4, -2.1, .14)
h.goods(3.0, 8.4, (1.0, 1.7), ("sash", "iron", "wood"), 7)
for c in (4.6, 6.8):
    f.box("wood", c - .35, c + .35, .04, .8, -1.4, -.8, (0,))
h.lights(.8, 8.4, 2.6, -.8, 6, "sash")
h.save()
