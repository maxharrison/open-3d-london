from mine_h1 import *

B, W_, D, F = "brick", "stucco", "sash:dark", "sash:frame"
h = Block("14", MATS | {B: (0x665043, 0, .9), W_: (0xd8d6d0, 0, .85), D: (0x232629, 0, .6), F: (0x3f5a5c, 0, .6), "red": (0xa82a24, 0, .5)},
          [(173, 575, 900, 232)], 14.8)
f, X, Y, W = view(h)
H, head = 14.8, 4.3
h.body(B, head, inner=IN, floor="wood")
ups = [h.rect(a, b, t, u) for t, u, cols in ((268, 380, ((190, 270), (278, 358), (368, 447))), (422, 526, ((195, 274), (283, 360), (370, 446))),
                                            (566, 664, ((201, 277), (286, 361), (371, 445)))) for a, b in cols]
h.face(B, head, H, ups)
for w in ups:
    h.win(w.buffer(-.13, join_style="mitre"), B, 1, 1, -.12, None, F)
    f.relief("stone", w.difference(w.buffer(-.13, join_style="mitre")), 0, .05)
for k in range(0, 11, 2):
    for c in (462, 500) if k % 2 else (481, 520):
        f.box(D, X(c), X(c + 12), Y(290 + k * 36), Y(285 + k * 36), 0, .03, (0, 4))
h.parapet(B, H)
# The floor set back on the roof.
f.box("slate", .3, W - .3, H - .35, 16.4, -9.0, -2.0, (0,))
white = s.box(0, 1.25, X(440), head)
wins = [s.box(X(a), Y(b), X(c), Y(d)) for a, c in ((226, 292), (302, 362), (370, 432)) for b, d in ((742, 720), (846, 752))]
door = s.box(X(452), .15, X(552), 3.9)
h.face(W_, 1.25, head, wins + [door], s1=W)
h.face(D, DEEP, 1.25, [door])
for w in wins:
    h.shopwin(w, W_, 2, D)
for a in range(232, 432, 50):
    f.beam("iron", (X(a), 1.3), (X(a + 12), 2.0), .025, .02, .05)
f.box("iron", X(225), X(436), 2.0, 2.06, 0, .06)
h.sign("GOLDCREST", X(236), X(428), Y(783), Y(758), .03, "slate", .24)
# The curved glass entrance.
m, r = (X(445) + X(562)) / 2, (X(562) - X(445)) / 2
pts = [(m - r * np.cos(a), .02 + .13 * np.sin(a)) for a in np.linspace(0, np.pi, 5)]
for (a, da), (b, db) in zip(pts, pts[1:]):
    p = [f.at(a, .15, da), f.at(b, .15, db), f.at(b, 3.9, db), f.at(a, 3.9, da)]
    tris = [[p[0], p[1], p[2]], [p[0], p[2], p[3]]]
    f.m.add("clear", [t if np.dot(np.cross(t[1] - t[0], t[2] - t[0]), f.normal) > 0 else t[::-1] for t in tris])
    f.beam("iron", (a, .15), (a, 3.9), .05, .04, da)
    for y in (.15, 2.35, 3.9):
        f.m.beam(D, f.at(a, y, da), f.at(b, y, db), .1 if y > 3 else .06, .06, f.normal)
f.box(D, X(440), X(566), 3.95, 4.3, 0, .14)
h.sign("65-66", X(495), X(548), 2.6, 2.95, .15, "sash", .15)
inside(h, .4, X(430), 2, True)
h.save()
