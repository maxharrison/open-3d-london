from block import *

C, G, M, IN = "stucco", "stucco:dark", "sash:grey", "stucco:in"
# Laid out in metres: the ruler of the pictures is too large.
h = Block("136", BASE | {C: (0xdcdcd8, 0, .85), G: (0x55585c, 0, .85), M: (0x80848a, .4, .5), IN: (0xc8c4b8, 0, .8),
                         "wood": (0x7a5434, 0, .7)}, [(0, 26.62, 0, -12.4)])
f, W, H = h.f, h.W, h.H
head = 3.9
h.body(C, head, inner=IN)
pitch = W / 5
shops, doors, ups, bays = [], [], [], []
for k in range(5):
    c = (k + .5) * pitch
    if k == 1:
        doors.append(s.box(c - 1.3, .06, c + 1.3, 3.2))
    else:
        shops.append(s.box(c - 1.65, .25, c + 1.65, 3.15))
    bays.append((c - 1.7, c + 1.7))
    ups += [s.box(c - 1.55, y, c + 1.55, y + 1.65) for y in (4.6, 7.35, 10.1)]
h.face(G, DEEP, 4.25, shops + doors)
h.face(C, 4.25, H, ups)
for w in shops:
    h.shopwin(w, G, 1, "iron")
for w in doors:
    h.shopwin(w, G, 4, "sash")
    x0, _, x1, _ = w.bounds
    f.box("sash", x0, x1, 2.4, 2.5, -.16, -.11, (4,))
for a, b in bays:
    # louvres over each ground floor opening
    f.box("iron", a + .05, b - .05, 3.25, 3.55, 0, .03, (4,))
    for i in range(3):
        f.box(M, a + .05, b - .05, 3.29 + i * .09, 3.32 + i * .09, .03, .05, (1, 4))
for w in ups:
    x0, y0, x1, y1 = w.bounds
    f.reveal(M, w, -.25, 0)
    f.relief("glass", w, -.25, -.25, "none")
    for i in range(3):
        a = x0 + i * (x1 - x0) / 3
        pane = s.box(a + .12, y0 + .05, a + (x1 - x0) / 3 - .12, y1 - .25)
        f.relief("sash", pane.difference(pane.buffer(-.07, join_style="mitre")), -.23, -.23, "none")
        f.relief("sash", s.box(a + .19, y0 + .9, a + (x1 - x0) / 3 - .19, y0 + .96), -.22, -.22, "none")
    for i in (1, 2):
        a = x0 + i * (x1 - x0) / 3
        f.box(M, a - .05, a + .05, y0, y1, -.25, .3, (0, 1, 4))
# the metal boxes round the windows
for a, b in bays:
    for x in (a, b):
        f.box(M, x - .08, x + .08, 4.45, H - .45, 0, .38, (4,))
    f.box(M, a - .08, b + .08, 4.4, 4.6, 0, .4, (4,))
    for y in (6.25, 9.0):
        f.box(M, a + .08, b - .08, y, y + 1.1, 0, .34, (4,))
    f.box(M, a + .08, b - .08, 11.75, 11.95, 0, .38, (4,))
f.box(G, 0, W, 3.95, 4.2, 0, .1, (4,))
f.box("iron", pitch * 2 - .25, pitch * 2 + .05, 1.4, 1.65, 0, .03)
h.parapet(C, H)
for k in (0, 2, 3, 4):
    h.counter((k + .5) * pitch - 1.0, (k + .5) * pitch + 1.0, "stone", "wood", -1.8)
    h.cafe((k + .5) * pitch, -.9)
h.save()
