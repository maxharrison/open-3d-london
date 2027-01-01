from h6_h6 import *
lean()
P, R, T, D = "stucco", "stucco:red", "stone:trim", "sash:dark"
h = Block("107", BASE | {P: (0xd6c9b8, 0, .85), R: (0x8e2a22, 0, .6), T: (0xb9ad9c, 0, .8), D: (0x2a1a18, 0, .6), "stucco:in": (0xb98a5a, 0, .8),
                         "wood": (0x6a3f26, 0, .7), "gold": (0xd8b260, .2, .5), "lamp": (0xffc060, 0, .4)},
          [(95, 687, 810, 108), (78, 268, 800, 268)], 13.2)
H = h.H
head = h.Y(638)
h.body(P, head, inner="stucco:in", floor="wood")
for i in (0, 1):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    if i == 0:
        cols, rows = [(185, 233), (366, 415), (553, 601)], [(195, 261), (322, 408), (473, 586)]
        cols3, rows3 = [(188, 232), (369, 418), (556, 606)], [(195, 261), (328, 412), (478, 586)]
        gy, band, col = 642, (272, 590), (115, 196, 276, 357, 437, 522, 606, 690)
        top = 615
    else:
        cols3, rows3 = [(104, 135), (187, 219)], [(326, 377), (420, 480), (525, 595)]
        band, col = (383, 605), (100, 148, 198, 248)
        top = 615
    ws = [h.rect(a, b, y0, y1) for y0, y1 in rows3 for a, b in cols3]
    head = h.Y(638 if i == 0 else 635)
    sh = [s.box(X(col[k]) + .16, .45, X(col[k + 1]) - .16, head - .1) for k in range(len(col) - 1)]
    if i == 0:
        sh[-1] = s.box(X(612), .05, X(684), head - .1)
    skin(h, P, head, H, ws)
    h.face(D, DEEP, head, sh)
    for k, w in enumerate(ws):
        cheap(h, w, P, D, cols=1, sill=None)
        x0, y0, x1, y1 = w.bounds
        f.box(T, x0 - .1, x1 + .1, y0 - .12, y0, -.05, .09, (0, 3, 4, 5))
        f.box(T, x0 - .09, x1 + .09, y1, y1 + .1, 0, .04, (4,))
        if k >= len(ws) - len(cols3):
            f.box(T, x0 - .15, x1 + .15, y1 + .15, y1 + .27, 0, .12)
    for py in band:
        h.band(T, py, .16, .08)
    f.cornice(T, 0, W, H - .3, H, .16, ends=False)
    for j, w in enumerate(sh):
        if i == 0 and j == len(sh) - 1:
            h.door(w, D, D, .45, -.25, True, D)
        else:
            cheap(h, w, D, D, rows=1, cols=1, sill=None) if False else h.win(w, D, 1, 1, -.16, None, D, False, "clear")
    for c in col:
        x = min(max(X(c), .13), W - .13)
        f.box(R, x - .09, x + .09, 0, head - .05, 0, .18)
        f.box(T, x - .13, x + .13, head - .33, head - .24, 0, .2, (4,))
    board(h, col[0] - 15, col[-1] + 12, 612 if i == 0 else 615, 640 if i == 0 else 636, R, "THE COACH & HORSES", "gold", .04,
          (280, 500) if i == 0 else (108, 245), .15)
h.use(0)
# The red board on the cut corner.
o = h.j["origin"]
g = Front(h.m, (-7.0, -2.0), (-4.8, -2.5), inside=h.mid)
g.box(R, g.length / 2 - .35, g.length / 2 + .35, 4.4, 9.0, 0, .05, (4,))
g.box(D, 0, g.length, DEEP, 3.0, 0, .02, (4,))
g.box(R, 0, g.length, 3.0, 3.5, 0, .1, (4,))
for x0, x1 in ((2.5, 8.0),):
    h.f.relief("wood", s.box(x0, .04, x1, 1.05), -1.6, -1.6, "none")
    for y in (1.55, 2.05):
        h.f.relief("wood", s.box(x0, y, x1, y + .09), -2.4, -2.4, "none")
h.save()
