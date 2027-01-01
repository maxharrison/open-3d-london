from u_h9 import *


def white(key, view, cols, rows, lanterns, sign=None, pipe=None):
    h = make(key, {"stucco": (0xdddbd2, 0, .9), "wood": (0x5e3418, 0, .6), "sash:blue": (0x22366a, 0, .6), "red": (0xc8382c, 0, .5),
                   "gold": (0xd8b878, .3, .4), "sash:dark": (0x2a1a12, 0, .6)}, view)
    f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
    C = "stucco"
    head = Y(492)
    h.body(C, head, inner=IN, floor="wood")
    wins = [w for a, b in rows for w in h.wins(cols, a, b)]
    h.face(C, head, H, wins)
    sashes(h, C, wins, 3, 6, "stone")
    for w in wins:
        x0, y0, x1, y1 = w.bounds
        f.box(C, x0 - .1, x1 + .1, y1 + .02, y1 + .12, 0, .05, (4,))
        for a in (x0 - .1, x1 + .02):
            f.box(C, a, a + .08, y0, y1 + .02, 0, .025, (4,))
    f.box(C, 0, W, Y(160), Y(152), 0, .07, (4,))
    h.parapet(C, H)
    if pipe:
        f.box("stone", X(pipe), X(pipe) + .09, Y(470), Y(185), 0, .1)
        f.box("stone", X(pipe) - .07, X(pipe) + .16, Y(190), Y(172), 0, .13)
    w1 = s.box(.15, .75, W * .36, 2.35)
    door = s.box(W * .4, .05, W * .62, 2.35)
    w2 = s.box(W * .66, .75, W - .15, 2.35)
    h.face("wood", DEEP, head, [w1, door, w2])
    h.shopwin(w1, "wood", 2, "wood"); h.shopwin(w2, "wood", 2, "wood")
    h.door(door, "wood", "wood", 0, -.25, True, "wood")
    for a in (.2, W * .36 - .55, W * .68, W - .7):
        f.box("sash:dark", a, a + .45, .15, .6, -.02, .025, (4,))
    # blue blind above the windows, then the board with its slats
    h.awning("sash:blue", .02, W - .02, Y(558), Y(575), .35, .14)
    f.box("sash:dark", 0, W, Y(556), Y(492), 0, .06)
    f.box("wood", 0, W, Y(492), Y(486), 0, .14)
    f.box("gold", 0, W, Y(486), Y(483), 0, .14)
    for k in range(int(W / .3)):
        f.box("wood", .1 + k * .3, .16 + k * .3, Y(552), Y(496), .06, .08, (0, 1, 4))
    for a in lanterns:
        f.box("red", X(a) - .13, X(a) + .13, Y(532), Y(513), .09, .15, (4,))
        f.box("red", X(a) - .08, X(a) + .08, Y(537), Y(509), .09, .14, (4,))
        f.box("gold", X(a) - .06, X(a) + .06, Y(510), Y(508), .09, .21)
    if sign:
        a, b = sign
        f.box("wood", X(a), X(b), Y(548), Y(500), .06, .12)
        h.sign("NOODLE INN", X(a) + .12, X(b) - .12, Y(537), Y(515), .122, "gold", .14)
    for c in (1.2, W - 1.2):
        h.cafe(c, -.9)
    h.counter(W / 2 - .8, W / 2 + .8, "wood", "sash:dark")
    h.goods(1.0, W - 1.0, (1.5, 1.95), ("sash", "gold", "red", "wood"), 6)
    h.lights(.5, W - .5, 2.35, -.9, 3)
    h.chimneys(C, H)
    h.save()
